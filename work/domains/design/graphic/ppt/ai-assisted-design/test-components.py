"""组件检查器回归测试。使用内存中的最小 XML 样本，不含客户文件。"""
import importlib.util
from io import BytesIO
from pathlib import Path
import unittest
import tempfile
import json
from zipfile import ZipFile

spec = importlib.util.spec_from_file_location("component_check", Path(__file__).with_name("check-components.py"))
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


def xml_shape(i, kind="sp", body="", lock="", x=0):
    return (f'<{kind}><nv><cNvPr id="{i}" name="项{i}"/><spLocks {lock}/></nv>'
            f'<spPr><xfrm><off x="{x}" y="0"/><ext cx="127000" cy="127000"/></xfrm></spPr>'
            f'{body}</{kind}>')


def text(i, label, **kwargs):
    return xml_shape(i, body=f"<txBody><p><r><t>{label}</t></r></p></txBody>", **kwargs)


def deck(*pages):
    buf = BytesIO()
    with ZipFile(buf, "w") as z:
        rels, ids = [], []
        for i, body in enumerate(pages):
            # 演示次序与文件名倒序，含绝对关系。
            dest = f"ppt/slides/slide{len(pages)-i}.xml"
            rels.append(f'<Relationship Id="s{i}" Target="/{dest}"/>')
            ids.append(f'<sldId r:id="s{i}"/>')
            z.writestr(dest, f'<sld xmlns:r="urn:r"><cSld><spTree>{body}</spTree></cSld></sld>')
        z.writestr("ppt/presentation.xml", f'<presentation xmlns:r="urn:r"><sldIdLst>{"".join(ids)}</sldIdLst>'
                   '<sldSz cx="12192000" cy="6858000"/></presentation>')
        z.writestr("ppt/_rels/presentation.xml.rels", f'<Relationships>{"".join(rels)}</Relationships>')
    return check.parse_deck(buf)


def unit(*ids, page=1, role="move", **options):
    return dict(page=page, ids=list(ids), role=role, **options)


def audit(d, *units, expect=None):
    return check.audit(d, dict(sha256="x", units=list(units),
                               expect=[dict(page=1, id=k, kind=v) for k, v in (expect or {}).items()]), "x")


class Components(unittest.TestCase):
    def test_order_and_simple(self):
        d = deck(text(9, "课题"), text(2, "第二页"))
        report = audit(d, unit(9), expect={9: "text"})
        self.assertFalse(report["issues"])
        self.assertEqual(report["unclassified"], [(2, 2)])

    def test_missed_effect(self):
        d = deck(xml_shape(6, "grpSp", text(2, "选项")+xml_shape(3))+xml_shape(4))
        self.assertIn("分散", audit(d, unit(2, 3, 4))["issues"][0])
        self.assertIn("未找到", audit(d, unit(2, 10))["issues"][0])

    def test_nested(self):
        d = deck(xml_shape(7, "grpSp", xml_shape(6, "grpSp", text(2, "选项")+xml_shape(3))+xml_shape(4)))
        report = audit(d, unit(2, 3, 4))
        self.assertEqual(check.select(d, report, "plan"), [(1, 7)])
        self.assertIn("同一顶层", audit(d, unit(2, 3), unit(4))["issues"][0])
        self.assertTrue(any("未逐件" in m for m in audit(d, unit(2, 3))["review"]))
        with self.assertRaises(ValueError):
            check.select(d, report, "1:2")

    def test_shared_and_lock(self):
        d = deck(text(1, "题目")+xml_shape(2, lock='noMove="true"'))
        self.assertFalse(audit(d, unit(1), unit(2, role="shared", reason="共用轴线"))["issues"])
        self.assertIn("限制", audit(d, unit(2))["issues"][0])

    def test_picture_or_data(self):
        d = deck(xml_shape(2, "pic")+xml_shape(3, "graphicFrame", "<tbl/>"))
        self.assertFalse(audit(d, unit(2), unit(3), expect={2: "trend", 3: "table"})["issues"])
        for kind in ("chart", "table", "text"):
            with self.subTest(kind=kind):
                self.assertTrue(audit(d, unit(2), expect={2: kind})["issues"])

    def test_broken_chart(self):
        d = deck(xml_shape(2, "graphicFrame", '<chart r:id="noRel"/>'))
        self.assertIn("关系缺失", audit(d, unit(2), expect={2: "chart"})["issues"][0])

    def test_title_text_and_exception(self):
        d = deck(text(1, "目录", x=25400), text(2, "销售"), text(3, "经营分析"))
        r = audit(d, unit(2, page=2, repeat="标题"), unit(3, page=3, repeat="标题"))
        self.assertFalse(r["issues"])
        self.assertFalse(any("直接格式" in m for m in r["review"]))
        self.assertTrue(audit(d, unit(1, repeat="标题"), unit(2, page=2, repeat="标题"))["issues"])

    def test_title_format(self):
        d = deck(text(1, "A"), text(2, "B").replace("<r>", '<r><rPr sz="2600"/>'))
        r = audit(d, unit(1, repeat="标题"), unit(2, page=2, repeat="标题"))
        self.assertTrue(any("直接格式" in m for m in r["review"]))

    def test_no_fake_pass(self):
        d = deck(text(1, "单页"))
        r = check.audit(d, None, "x")
        self.assertEqual(r["unclassified"], [(1, 1)])
        for option in ("groups", "plan", "1:2", "1:1,1:1"):
            with self.assertRaises(ValueError):
                check.select(d, r, option)

    def test_reject_stale_or_ambiguous(self):
        d = deck(text(1, "题签"))
        with self.assertRaises(ValueError):
            check.audit(d, check.template(d, "old"), "new")
        with self.assertRaises(ValueError):
            deck(text(1, "重复")+text(1, "重复"))
        with self.assertRaises(ValueError):
            audit(d, unit(1, role="mov"))

    def test_member_change_or_sibling_loss(self):
        def state(shape):
            stream = BytesIO()
            with ZipFile(stream, "w") as z:
                z.writestr("slide.xml", f"<sld><cSld><spTree>{shape}</spTree></cSld></sld>")
            with ZipFile(stream) as z:
                return check.group_state(z, "slide.xml")

        members = text(13, "结论") + xml_shape(14)
        reference = state(xml_shape(12, "grpSp", members))
        self.assertEqual(reference, state(xml_shape(12, "grpSp", members, x=12700)))
        with_glow = members.replace("</spPr>", '<effectLst><glow rad="100"/></effectLst></spPr>')
        self.assertNotEqual(reference, state(xml_shape(12, "grpSp", with_glow)))
        for edited in (text(13, "结论"), text(13, "结论", x=12700)+xml_shape(14),
                       text(13, "不同")+xml_shape(14)):
            self.assertNotEqual(reference, state(xml_shape(12, "grpSp", edited)))

    def test_roles_and_repeated_page(self):
        d = deck(text(1, "标题")+text(2, "副题")+xml_shape(3, "pic"))
        r = audit(d, unit(1, repeat="题签"), unit(2, repeat="题签"),
                  unit(3, role="fixed", reason=None), expect={3: "trend"})
        for term in ("跨页", "理由", "内嵌图片"):
            self.assertTrue(any(term in note for note in r["review"]))

    def test_images_and_media_changes(self):
        def snapshot(data, mime):
            stream = BytesIO()
            with ZipFile(stream, "w") as z:
                z.writestr("pic.png", data)
                z.writestr("_rels/s.xml.rels", '<Relationships><Relationship Id="r1" '
                           'Target="pic.png" Type="test/image"/></Relationships>')
                img = xml_shape(2, "pic", '<blip r:embed="r1"/>')
                group = xml_shape(3, "grpSp", img)
                z.writestr("s.xml", f'<sld xmlns:r="r"><cSld><spTree>{group}</spTree></cSld></sld>')
            with ZipFile(stream) as z:
                target = check.links(z, "s.xml", image_only=True)["r1"]
                return check.image_part(z, target, {"png": mime}), check.group_state(z, "s.xml")
        mock_header = bytes.fromhex("89 50 4e 47 0d 0a 1a 0a")
        ok, a = snapshot(mock_header + b"a", "image/png")
        self.assertTrue(ok)
        self.assertNotEqual(a, snapshot(mock_header + b"b", "image/png")[1])
        self.assertFalse(snapshot(b"<slide/>", "image/png")[0])
        self.assertFalse(snapshot(mock_header, "application/xml")[0])

    def test_svg_relationship(self):
        stream = BytesIO()
        with ZipFile(stream, "w") as z:
            z.writestr("fallback.png", bytes.fromhex("89 50 4e 47 0d 0a 1a 0a"))
            z.writestr("vector.svg", '<svg xmlns="http://www.w3.org/2000/svg"/>')
            z.writestr("bad.svg", "<slide/>")
        with ZipFile(stream) as z:
            types = {"png": "image/png", "svg": "image/svg+xml"}
            self.assertFalse(check.image_part(z, "fallback.png", types, svg=True))
            self.assertFalse(check.image_part(z, "bad.svg", types, svg=True))
            self.assertTrue(check.image_part(z, "vector.svg", types, svg=True))

    def test_progress(self):
        with tempfile.TemporaryDirectory(dir=".") as temp:
            folder = Path(temp)
            office = dict(cases=[])
            check.progress(folder, office, "预检")
            office.update(executed=1)
            check.progress(folder, office, "等待验证")
            state = json.loads((folder / "progress.json").read_text("utf-8"))
            self.assertEqual(state, dict(stage="等待验证", executed=1, verified=0))

            office["cases"] = [{"verified": True}, {"verified": False}]
            office["executed"] = 2
            check.progress(folder, office, "结束")
            self.assertEqual(json.loads((folder / "progress.json").read_text("utf-8"))["verified"], 1)

    def test_undeclared_type(self):
        d = deck(text(1, "变化")+xml_shape(2, "pic"))
        self.assertEqual(audit(d, unit(1), unit(2), expect={1: "text"})["undeclaredTypes"], [(1, 2)])

    def test_verify_reopened_geometry(self):
        a = [[1, 6, "组", 0, 0, 10, 10]]
        check.compare(a, [[1, 6, "组", 0, .01, 10, 10]])
        for b in ([], [[1, 6, "组", 0, 1, 10, 10]], [[2, 6, "组", 0, 0, 10, 10]]):
            with self.assertRaises(ValueError):
                check.compare(a, b)


if __name__ == "__main__":
    unittest.main()
