"""组件检查器回归测试。使用内存中的最小 XML 样本，不含客户文件。"""
import importlib.util
from io import BytesIO
from pathlib import Path
import unittest
from unittest.mock import patch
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


def sample(*pages, hidden=False):
    buf = BytesIO()
    with ZipFile(buf, "w") as z:
        rels, ids = [], []
        for i, body in enumerate(pages):
            # 演示次序与文件名倒序，含绝对关系。
            dest = f"ppt/slides/slide{len(pages)-i}.xml"
            rels.append(f'<Relationship Id="s{i}" Target="/{dest}"/>')
            ids.append(f'<sldId r:id="s{i}"/>')
            show = ' show="0"' if hidden else ""
            z.writestr(dest, f'<sld xmlns:r="urn:r"{show}><cSld><spTree>{body}</spTree></cSld></sld>')
        z.writestr("ppt/presentation.xml", f'<presentation xmlns:r="urn:r"><sldIdLst>{"".join(ids)}</sldIdLst>'
                   '<sldSz cx="12192000" cy="6858000"/></presentation>')
        z.writestr("ppt/_rels/presentation.xml.rels", f'<Relationships>{"".join(rels)}</Relationships>')
    return buf


def filled_sample(linked=False):
    link = ' r:link="r2"' if linked else ""
    fill = f'<blipFill><blip r:embed="r1"{link}/></blipFill>'
    shape = text(2, "有图底的文字").replace("</spPr>", fill + "</spPr>")
    buf = sample(shape, shape)
    with ZipFile(buf, "a") as z:
        z.writestr("[Content_Types].xml", '<Types><Default Extension="png" ContentType="image/png"/></Types>')
        z.writestr("ppt/media/fill.png", bytes.fromhex("89 50 4e 47 0d 0a 1a 0a"))
        refs = '<Relationship Id="r1" Target="../media/fill.png" Type="test/image"/>'
        if linked:
            refs += '<Relationship Id="r2" Target="https://example.invalid/" TargetMode="External" Type="test/image"/>'
        for i in (1, 2):
            z.writestr(f"ppt/slides/_rels/slide{i}.xml.rels", f"<Relationships>{refs}</Relationships>")
    return buf


def deck(*pages):
    return check.parse_deck(sample(*pages))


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

    def test_picture_fill_with_text_and_external_ref(self):
        fill = '<blipFill><blip r:link="external"/></blipFill>'
        shape = text(2, "原生标题").replace("</spPr>", fill + "</spPr>")
        d = deck(xml_shape(7, "grpSp", shape + xml_shape(3, "pic")))
        r = audit(d, unit(2, 3), expect={2: "text", 3: "picture"})
        self.assertFalse(r["issues"])
        self.assertEqual(r["pictureFills"], [(1, 2)])
        self.assertEqual(r["undeclaredFills"], [(1, 2)])
        plan = check.template(d, "x")
        plan["expect"] = [dict(page=1, id=2, kind=k) for k in ("text", "pictureFill")]
        ok = check.audit(d, plan, "x")
        self.assertFalse(ok["issues"] or ok["undeclaredFills"])
        self.assertTrue(audit(d, unit(2, 3), expect={3: "pictureFill"})["issues"])
        plan["expect"].append(plan["expect"][-1])
        with self.assertRaises(ValueError):
            check.audit(d, plan, "x")
        self.assertTrue(any("(1, 2)" in m and "链接" in m for m in r["review"]))
        self.assertTrue(audit(d, unit(2, 3), expect={2: "picture"})["issues"])

    def test_hidden_slide(self):
        with tempfile.TemporaryDirectory(dir=".") as folder:
            src = Path(folder) / "课件.pptx"
            for hidden in (True, False):
                src.write_bytes(sample(text(1, "示例"), hidden=hidden).getvalue())
                self.assertEqual(check.catalog_entry(src)["pages"][0]["hidden"], hidden)
                r = audit(check.parse_deck(src), unit(1))
                self.assertEqual(any("隐藏页" in m for m in r["review"]), hidden)
                self.assertFalse(r["issues"])

    def test_embedded_and_also_linked_fill(self):
        for linked in (False, True):
            d = check.parse_deck(filled_sample(linked))
            o = d["slides"][0]["objects"][0]
            self.assertTrue(o["embedded"])
            self.assertEqual(o.get("linked", False), linked)
            r = audit(d, unit(2), expect={2: "pictureFill"})
            self.assertEqual(any("链接" in m for m in r["review"]), linked)

    def test_old_plan_and_strict_fill_review(self):
        # 仅模拟 Office 调用，隔离严格模式下填充声明的影响。
        def mock_office(src, out, deck, report, keys, dy, width):
            cases = [dict(page=p, id=k, action=a, verified=True) for p, k in keys for a in ("move", "delete")]
            report["office"].update(status="模拟实测", executed=len(cases), cases=cases)

        with tempfile.TemporaryDirectory(dir=".") as folder:
            src = Path(folder) / "样页.pptx"
            src.write_bytes(filled_sample().getvalue())
            rows = [dict(page=i, id=2, kind="text") for i in (1, 2)]
            data = dict(sha256=check.sha(src), units=[unit(2, page=i, repeat="标题") for i in (1, 2)], expect=rows)
            for i, (declared, strict, code) in enumerate([(False, False, 0), (False, True, 1), (True, True, 0)]):
                if declared:
                    rows.extend(dict(page=p, id=2, kind="pictureFill") for p in (1, 2))
                plan = src.with_suffix(f".{i}.json")
                check.dump(plan, data)
                out = src.parent / str(i)
                argv = ["check", str(src), "--out", str(out), "--plan", str(plan), "--move", "plan"]
                with (patch("sys.argv", argv + (["--strict"] if strict else [])),
                      patch.object(check, "proof", side_effect=mock_office) as run):
                    self.assertEqual(check.main(), code)
                    run.assert_called_once()
                result = json.loads((out / "report.json").read_text("utf-8"))
                self.assertFalse(result["issues"] or result["unclassified"])
                self.assertEqual(result["expected"], len(rows))
                self.assertEqual(result["undeclaredFills"], [] if declared else [[1, 2], [2, 2]])
                self.assertEqual(len(result["review"]), 0 if declared else 1)
                if not declared:
                    self.assertIn("图片填充", result["review"][0])

    def test_incomplete_actions_cannot_pass(self):
        with tempfile.TemporaryDirectory(dir=".") as folder:
            src = Path(folder) / "样页.pptx"
            src.write_bytes(sample(text(2, "试验")).getvalue())
            out = src.parent / "result"
            argv = ["check", str(src), "--out", str(out), "--move", "1:2"]
            with patch("sys.argv", argv), patch.object(check, "proof"):
                self.assertEqual(check.main(), 2)
            report = json.loads((out / "report.json").read_text("utf-8"))
            self.assertIn("动作记录不完整", report["office"]["error"])

    def test_catalog_order_groups_and_partial_failure(self):
        fill = xml_shape(3).replace("</spPr>", "<blipFill/></spPr>")
        nested = xml_shape(6, "grpSp", text(2, "内部原文") + fill)
        with tempfile.TemporaryDirectory(dir=".") as folder:
            src = Path(folder) / "候选.pptx"
            src.write_bytes(sample(xml_shape(9, "grpSp", nested), xml_shape(8, "pic")).getvalue())
            broken = src.with_name("坏包.pptx")
            broken.write_bytes(b"broken")
            out = Path(folder) / "result"
            self.assertEqual(check.catalog([broken, src], out), 1)
            raw = (out / "catalog.json").read_text("utf-8")
            self.assertNotIn("内部原文", raw)
            report = json.loads(raw)
            self.assertEqual(len(report["errors"]), 1)
            p, q = report["decks"][0]["pages"]
            self.assertEqual(p["groups"][0]["fillIds"], [3])
            self.assertEqual(p["groups"][0]["kinds"]["text"], 1)
            self.assertEqual(q["kinds"], {"picture": 1})
            self.assertFalse(q["fillIds"])
            with self.assertRaises(FileExistsError):
                check.catalog([src], out)

    def test_duplicate_zip_parts(self):
        buf = sample(text(2, "题目"))
        with ZipFile(buf, "a") as z, self.assertWarns(UserWarning):
            z.writestr("ppt/slides/slide1.xml", "<sld/>")
        for brief in (True, False):
            with self.assertRaisesRegex(ValueError, "同名条目"):
                check.parse_deck(buf, brief=brief)

    def test_chart_data_relationship(self):
        c = "http://schemas.openxmlformats.org/drawingml/2006/chart"
        r = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
        for case in ("standard", "default", "xlsm", "other-chart", "other-package", "wrong-namespace",
                     "other-mime", "other-header", "external", "reference-ns", "reference-id-ns",
                     "data-ns", "data-id-ns", "bad-chart-type", "override"):
            with self.subTest(case=case):
                ref_ns = "urn:other" if case == "reference-ns" else c
                ref_r = "urn:other" if case == "reference-id-ns" else r
                ref = f'<c:chart xmlns:c="{ref_ns}" xmlns:r="{ref_r}" r:id="chart1"/>'
                buf = sample(xml_shape(2, "graphicFrame", ref))
                chart_type = "test/chart" if case == "other-chart" else r + "/chart"
                kind = "test/package" if case == "other-package" else r + "/package"
                ns = "urn:wrong" if case == "wrong-namespace" else c
                mime = {"xlsm": "application/vnd.ms-excel.sheet.macroEnabled.12",
                        "other-mime": "image/png"}.get(case, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                chart_mime = "application/vnd.openxmlformats-officedocument.drawingml.chart+xml"
                override = f'<Override PartName="/ppt/charts/a.xml" ContentType="{chart_mime}"/>'
                default = f'<Default Extension="xml" ContentType="{chart_mime}"/>'
                bad = '<Override PartName="/ppt/charts/a.xml" ContentType="image/png"/>'
                xml = {"default": default, "bad-chart-type": bad, "override": default + bad}.get(case, override)
                data_ns = "urn:other" if case == "data-ns" else c
                data_r = "urn:other" if case == "data-id-ns" else r
                mode = 'TargetMode="External"' if case == "external" else ""
                suffix = "xlsm" if case == "xlsm" else "xlsx"
                with ZipFile(buf, "a") as z:
                    z.writestr("[Content_Types].xml", f'<Types><Default Extension="{suffix}" ContentType="{mime}"/>'
                               f'{xml}</Types>')
                    z.writestr("ppt/slides/_rels/slide1.xml.rels", '<Relationships><Relationship Id="chart1" '
                               f'Type="{chart_type}" Target="../charts/a.xml"/></Relationships>')
                    z.writestr("ppt/charts/a.xml", f'<chartSpace xmlns="{ns}" xmlns:r="{data_r}">'
                               f'<externalData xmlns="{data_ns}" r:id="s"/></chartSpace>')
                    z.writestr("ppt/charts/_rels/a.xml.rels", f'<Relationships><Relationship Id="s" {mode} '
                               f'Type="{kind}" Target="data.{suffix}"/></Relationships>')
                    z.writestr("ppt/charts/data." + suffix, b"PNG" if case == "other-header" else b"PK\x03\x04")
                d = check.parse_deck(buf)
                ok = case in ("standard", "default", "xlsm")
                entry = d["slides"][0]["objects"][0]["data"]
                self.assertEqual(entry == "含内嵌数据关系", ok)
                result = audit(d, unit(2), expect={2: "chart"})
                self.assertEqual(any(entry in m for m in result["review"]), not ok)

    def test_broken_chart(self):
        r = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
        chart = f'<chart xmlns="http://schemas.openxmlformats.org/drawingml/2006/chart" xmlns:r="{r}" r:id="noRel"/>'
        d = deck(xml_shape(2, "graphicFrame", chart))
        self.assertIn("关系缺失", audit(d, unit(2), expect={2: "chart"})["issues"][0])

    def test_title_text_and_exception(self):
        d = deck(text(1, "目录", x=25400), text(2, "销售"), text(3, "经营分析"))
        r = audit(d, unit(2, page=2, repeat="标题"), unit(3, page=3, repeat="标题"))
        self.assertFalse(r["issues"])
        self.assertEqual(r["repeatPages"], {"标题": [2, 3]})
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

        window = '<prstGeom prst="rect"/><blipFill><stretch><fillRect l="50"/></stretch></blipFill>'

        def framed(spec):
            shape = xml_shape(4).replace("</spPr>", spec + "</spPr>")
            return state(xml_shape(3, "grpSp", shape))

        for changed in (window.replace("rect", "ellipse"), window.replace("50", "0"),
                        window.replace('<prstGeom prst="rect"/>', '<custGeom><pathLst/></custGeom>')):
            self.assertNotEqual(framed(window), framed(changed))
        self.assertNotEqual(framed('<blipFill><tile tx="1"/></blipFill>'),
                            framed('<blipFill><tile tx="2"/></blipFill>'))

    def test_repeated_relationship_and_same_shape_names(self):
        d = deck(text(1, "A") + text(2, "B").replace("项2", "项1"))
        self.assertEqual(check.select(d, audit(d, unit(1), unit(2)), "1:2"), [(1, 2)])
        buf = sample(text(3, "图注"))
        with ZipFile(buf, "a") as z:
            z.writestr("ppt/slides/_rels/slide1.xml.rels",
                       '<Relationships><Relationship Id="r1" Type="test/image" Target="a.png"/>'
                       '<Relationship Id="r1" Type="test/image" Target="b.png" TargetMode="External"/></Relationships>')
        for brief in (True, False):
            with self.assertRaisesRegex(ValueError, "关系 ID"):
                check.parse_deck(buf, brief=brief)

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
