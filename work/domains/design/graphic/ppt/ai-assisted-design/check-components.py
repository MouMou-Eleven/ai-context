"""PPTX 组件检查。默认只读。用法见 component-check.md，Python 3.10+。"""
import argparse
import hashlib
import html
import json
import math
import posixpath
import shutil
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import unquote
from zipfile import ZipFile

TAGS = {"sp", "pic", "grpSp", "graphicFrame", "cxnSp", "contentPart"}
BOOL = {"1", "true", "on"}
CHART_NAMESPACES = {
    "http://schemas.openxmlformats.org/drawingml/2006/chart":
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "http://purl.oclc.org/ooxml/drawingml/chart":
        "http://purl.oclc.org/ooxml/officeDocument/relationships",
}
LOCKS = {"noMove", "noSelect", "noUngrp", "noGrp", "noTextEdit", "noCrop", "noResize"}
ROLES = {"review", "move", "background", "shared", "fixed"}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as src:
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def local(tag):
    return tag.rsplit("}", 1)[-1]


def attr(node, name):
    return next((v for k, v in node.items() if local(k) == name and "}" in k), None)


def links(z, part, image_only=False, kinds=None):
    parent, file = posixpath.split(part)
    rel = posixpath.join(parent, "_rels", file + ".rels")
    if rel not in z.NameToInfo:
        return {}
    seen, result = set(), {}
    for el in ET.fromstring(z.read(rel)):
        if local(el.tag) != "Relationship":
            continue
        rid = el.get("Id")
        require(rid and rid not in seen, f"{rel} 关系 ID 缺失或重复，不能唯一定位")
        seen.add(rid)
        if el.get("TargetMode") == "External" or (image_only and not el.get("Type", "").endswith("/image")):
            continue
        if kinds is not None:
            kinds[rid] = el.get("Type", "")
        result[rid] = posixpath.normpath(posixpath.join(parent, unquote(el.get("Target")))).lstrip("/")
    return result


def content_type(types, name):
    return types.get(name, types.get(name.rsplit(".", 1)[-1].lower(), "")).lower()


def chart_data(z, chart_ref, rel, rel_types, types):
    """只确认标准图表与常见工作簿的内嵌关系，数据编辑另测。"""
    ns = chart_ref.tag.partition("}")[0].lstrip("{")
    office = CHART_NAMESPACES.get(ns)
    if not office:
        return "未确认图表命名空间，手查源图表"
    reference = chart_ref.get(f"{{{office}}}id")
    target = rel.get(reference)
    if target not in z.NameToInfo or rel_types.get(reference) != office + "/chart":
        return "图表关系缺失"
    if content_type(types, target) != "application/vnd.openxmlformats-officedocument.drawingml.chart+xml":
        return "未确认图表资源类型，手查源图表"
    chart = ET.fromstring(z.read(target))
    if chart.tag != f"{{{ns}}}chartSpace":
        return "图表内容与关系不符"
    ext = chart.find(f"{{{ns}}}externalData")
    kinds = {}
    refs = links(z, target, kinds=kinds)
    rid = ext.get(f"{{{office}}}id") if ext is not None else None
    data = refs.get(rid)
    if data not in z.NameToInfo:
        return "未见内嵌数据，手查外链或数据源"
    if kinds.get(rid) == office + "/package" and content_type(types, data) in {
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "application/vnd.ms-excel.sheet.macroenabled.12"}:
        with z.open(data) as stream:
            if stream.read(4) == b"PK\x03\x04":
                return "含内嵌数据关系"
    return "未确认内嵌工作簿关系或格式，手查数据源"


def image_part(z, name, content_types, svg=False):
    if name not in z.NameToInfo:
        return False
    mime = content_type(content_types, name)
    if not mime.startswith("image/") or (svg and mime != "image/svg+xml"):
        return False
    with z.open(name) as src:
        header = src.read(256)
    signatures = {"image/png": b"\x89PNG\r\n\x1a\n", "image/jpeg": b"\xff\xd8\xff",
                  "image/gif": b"GIF8", "image/bmp": b"BM",
                  "image/tiff": (b"II*\0", b"MM\0*")}
    if mime == "image/svg+xml":
        try:
            return local(ET.fromstring(z.read(name)).tag) == "svg"
        except ET.ParseError:
            return False
    if mime in ("image/emf", "image/x-emf"):
        return header[40:44] == b" EMF"
    if mime in ("image/wmf", "image/x-wmf"):
        return header.startswith((b"\xd7\xcd\xc6\x9a", b"\x01\x00\x09\x00"))
    return mime in signatures and header.startswith(signatures[mime])


def box(el):
    tr = el.find("./*/{*}xfrm")
    if tr is None:
        tr = el.find("{*}xfrm")
    if tr is not None:
        off, ext = tr.find("{*}off"), tr.find("{*}ext")
        if off is not None and ext is not None:
            return [round(int(n.get(k)) / 12700, 4)
                    for n, k in ((off, "x"), (off, "y"), (ext, "cx"), (ext, "cy"))]


def walk(el):
    yield el
    for child in el["children"]:
        yield from walk(child)


def parse_deck(path, *, brief=False):
    """按演示顺序读实际关系。子对象的坐标保留在组内坐标系。"""
    pages = []
    with ZipFile(path) as z:
        require(len(z.infolist()) == len(z.NameToInfo), "包内存在同名条目，不能唯一定位")
        root = "ppt/presentation.xml"
        pres = ET.fromstring(z.read(root))
        slides = links(z, root)
        size = pres.find("{*}sldSz")
        width, height = [int(size.get(k)) / 12700 for k in ("cx", "cy")]
        media = {}
        types = {e.get("PartName", "").lstrip("/") or e.get("Extension", "").lower(): e.get("ContentType", "")
                 for e in ET.fromstring(z.read("[Content_Types].xml"))} if "[Content_Types].xml" in z.NameToInfo else {}
        for page, ref in enumerate(pres.findall("./{*}sldIdLst/{*}sldId"), 1):
            part = slides[attr(ref, "id")]
            xml = ET.fromstring(z.read(part))
            kinds = {}
            rel = links(z, part, kinds=kinds)
            pictures = links(z, part, image_only=True)
            notes = []

            def style(node):
                # 比较直接格式与图像内容，忽略页内编号、文案和编辑器元数据。
                tag = local(node.tag)
                if tag == "extLst" and node.find(".//{*}svgBlip") is None:
                    return None
                if tag in ("cNvPr", "t", "endParaRPr"):
                    return None
                attrs = []
                for k, v in node.items():
                    if k.startswith("{") and local(k) in ("embed", "link", "id"):
                        dest = rel.get(v)
                        if dest in z.NameToInfo and dest not in media:
                            media[dest] = hashlib.sha256(z.read(dest)).hexdigest()
                        v = media.get(dest, "unresolved")
                    if k not in ("dirty", "smtClean", "err"):
                        attrs.append((k, v))
                return tag, sorted(attrs), [s for ch in node if (s := style(ch)) is not None]

            def children(parent):
                result = []
                for el in parent:
                    tag = local(el.tag)
                    if tag in ("nvGrpSpPr", "grpSpPr", "extLst"):
                        continue
                    if tag not in TAGS:
                        notes.append(f"未解析 {tag}，手查兼容分支和遮挡")
                        continue
                    meta = el.find("./*/{*}cNvPr")
                    sid = int(meta.get("id"))
                    kind = {"sp": "shape", "grpSp": "group", "pic": "picture"}.get(tag, tag)
                    if tag == "sp" and any((t.text or "").strip() for t in el.findall("./{*}txBody//{*}t")):
                        kind = "text"
                    extra = {}
                    # 形状可同时含原生文字和图片填充。保留 kind，单独记录填充。
                    fill = el.find("./{*}spPr/{*}blipFill") if tag == "sp" else None
                    if fill is not None:
                        extra["pictureFill"] = True
                    if tag == "graphicFrame":
                        chart = el.find(".//{*}chart")
                        if el.find(".//{*}tbl") is not None:
                            kind = "table"
                        elif chart is not None:
                            kind = "chart"
                            if not brief:
                                extra["data"] = chart_data(z, chart, rel, kinds, types)
                    if tag == "pic" and any(local(e.tag) in ("videoFile", "audioFile", "media")
                                             for e in el.iter()):
                        kind = "media"
                    if not brief and (kind == "picture" or fill is not None):
                        source = el if fill is None else fill
                        refs = [e for e in source.iter() if local(e.tag) in ("blip", "svgBlip")]
                        extra["embedded"] = bool(refs) and all(
                            image_part(z, pictures.get(attr(b, "embed")), types, local(b.tag) == "svgBlip")
                            for b in refs)
                        if any(attr(b, "link") for b in refs):
                            extra["linked"] = True

                    locks = sorted({k for sub in el[0].iter() if local(sub.tag).endswith("Locks")
                                    for k, v in sub.items() if k in LOCKS and v in BOOL})
                    result.append(dict(id=sid, name=meta.get("name", ""), kind=kind, box=box(el),
                                       hidden=meta.get("hidden") in BOOL, locks=locks,
                                       style=None if brief else hashlib.sha256(repr(style(el)).encode()).hexdigest(),
                                       children=children(el) if tag == "grpSp" else [], **extra))
                return result

            objects = children(xml.find("./{*}cSld/{*}spTree"))
            ids = [c["id"] for o in objects for c in walk(o)]
            require(len(ids) == len(set(ids)), f"第 {page} 页对象 ID 重复，不能唯一定位")
            pages.append(dict(page=page, objects=objects, notes=notes,
                              hidden=xml.get("show") in {"0", "false", "off"},
                              timing=xml.find("{*}timing") is not None,
                              background=xml.find("./{*}cSld/{*}bg") is not None))
        require(pages and width > 0 and height > 0, "未找到可分析的页面或尺寸")
        return dict(size=[width, height], slides=pages)


def template(deck, digest):
    return dict(sha256=digest, units=[
        dict(page=s["page"], ids=[o["id"]], role="review", name=o["name"])
        for s in deck["slides"] for o in s["objects"]], expect=[])


def audit(deck, plan, digest):
    """计划按意图列出应同组的对象，可用组内任一 ID 定位。"""
    issues, reviews, assigned, repeated = [], [], {}, {}
    owners, items, tops, declared = {}, {}, {}, {}
    fills, declared_fills = [], set()
    width, height = deck["size"]
    for s in deck["slides"]:
        page = s["page"]
        reviews.extend(f"{page} 页 {msg}" for msg in s["notes"])
        if s["hidden"]:
            reviews.append(f"{page} 页为隐藏页，按交付范围核对用途和放映状态")
        if s["timing"]:
            reviews.append(f"{page} 页含动画，核对顺序、触发和播放")
        for top in s["objects"]:
            key = page, top["id"]
            tops[key] = top
            b = top["box"]
            if b and b[2] >= .9 * width and b[3] >= .9 * height:
                reviews.append(f"{key} 大面积对象，确认纯环境、整图或过度成组")
            for o in walk(top):
                k = page, o["id"]
                owners[k], items[k] = key, o
                if o["locks"] or o["hidden"]:
                    reviews.append(f"{k} 隐藏或限制 {o['locks']}，核对预期操作")
                if o.get("pictureFill"):
                    fills.append(k)
                if "embedded" in o and (not o["embedded"] or o.get("linked")):
                    reviews.append(f"{k} 有链接引用或未确认内嵌图片格式，检查资源、换图与离线可用性")
                if o["kind"] == "chart" and o.get("data") != "含内嵌数据关系":
                    reviews.append(f"{k} {o.get('data', '未核对图表资源')}")
    if plan is not None:
        require(set(plan) == {"sha256", "units", "expect"} and plan["sha256"] == digest,
                "清单字段或源文件指纹不匹配，请按本版重新核对")
        require(type(plan["units"]) is list and type(plan["expect"]) is list, "清单需要数组")
        for u in plan["units"]:
            require(set(u) <= {"page", "ids", "name", "role", "repeat", "reason"},
                    f"组件字段未知 {u}")
            page, ids, role = u["page"], u["ids"], u["role"]
            require(type(page) is int and type(ids) is list and ids and role in ROLES
                    and all(type(i) is int for i in ids) and len(ids) == len(set(ids)),
                    f"页号、对象列表或角色有误 {u}")
            keys = {(page, i) for i in ids}
            missing = keys - owners.keys()
            if missing:
                issues.append(f"未找到预期成员 {sorted(missing)}")
                continue
            roots = {owners[k] for k in keys}
            if len(roots) != 1:
                issues.append(f"{page} 页 {ids} 分散在不同顶层对象 {sorted(roots)}")
                continue
            key = roots.pop()
            if key in assigned:
                issues.append(f"{key} 多个独立组件指向同一顶层对象，检查过度成组或重复声明")
                continue
            assigned[key] = role
            t = tops[key]
            if role == "move":
                if set(t["locks"]) & {"noSelect", "noMove"} or t["hidden"]:
                    issues.append(f"{key} 目标隐藏或限制选中、移动")
                if t["kind"] == "group":
                    leaves = {(page, leaf["id"]) for leaf in walk(t) if not leaf["children"]}
                    extras = sorted(i for _, i in leaves - keys)
                    if extras:
                        reviews.append(f"{key} 组内未逐件声明的成员 {extras}，核对是否误收或漏验")
            reason = u.get("reason")
            if role in ("background", "fixed", "shared") and not (isinstance(reason, str) and reason.strip()):
                reviews.append(f"{key} 补充保留理由，并核对是否误收专属效果")
            if "repeat" in u:
                label = u["repeat"]
                require(isinstance(label, str) and label.strip(), "repeat 应为非空样式名称")
                repeated.setdefault(label, []).append(key)
        for row in plan["expect"]:
            require(set(row) == {"page", "id", "kind"} and type(row["page"]) is int
                    and type(row["id"]) is int, f"对象要求格式有误 {row}")
            k, kind = (row["page"], row["id"]), row["kind"]
            if kind == "pictureFill":
                require(k not in declared_fills, f"重复声明图片填充 {k}")
                declared_fills.add(k)
                if not items.get(k, {}).get("pictureFill"):
                    issues.append(f"{k} 未找到形状直接图片填充")
                continue
            require(kind in ("text", "picture", "chart", "table", "trend") and k not in declared,
                    f"重复或未知用途 {row}")
            declared[k] = kind
            o = items.get(k)
            allowed = ("picture", "shape", "chart", "group") if kind == "trend" else (kind,)
            if not o or o["kind"] not in allowed:
                issues.append(f"{k} 需要 {kind}，实际 {o['kind'] if o else '缺失'}")
            elif kind == "chart" and o.get("data") in ("图表关系缺失", "图表内容与关系不符"):
                issues.append(f"{k} {o['data']}")
            elif kind == "text" and "noTextEdit" in o["locks"]:
                issues.append(f"{k} 限制改字")
    for label, keys in repeated.items():
        ref = tops[keys[0]]
        if len({k[0] for k in keys}) < 2:
            reviews.append(f"{label} 只在一页声明，未作跨页比较")
        for k in keys[1:]:
            obj = tops[k]
            if not ref["box"] or not obj["box"]:
                reviews.append(f"{label} {k} 缺直接坐标，手查母版或占位符")
            elif max(abs(x-y) for x, y in zip(ref["box"], obj["box"])) > .1:
                issues.append(f"{label} {keys[0]} 与 {k} 位置或尺寸偏差超过 0.1 磅")
            if ref["style"] != obj["style"]:
                reviews.append(f"{label} {keys[0]} 与 {k} 直接格式、结构或图片不同，叠图复核")
    unknown = sorted(k for k in tops if assigned.get(k, "review") == "review")
    types_not_checked = sorted(k for k, o in items.items()
                               if k not in declared and o["kind"] in {"text", "picture", "chart", "table"})
    if types_not_checked:
        reviews.append(f"{len(types_not_checked)} 个文本、图片或数据对象未声明类型要求，详见 undeclaredTypes")
    unchecked_fills = sorted(set(fills) - declared_fills)
    if unchecked_fills:
        reviews.append(f"{len(unchecked_fills)} 处图片填充未声明，详见 undeclaredFills，另核换图与装饰用途")
    if plan is None or not (declared or declared_fills):
        reviews.append("未核对类型要求，需声明哪些字、图片和数据要能编辑")
    if not repeated:
        reviews.append("未声明复用样式，未核对跨页一致性")
    if plan is not None and not any(role == "move" for role in assigned.values()):
        reviews.append("未声明可实测组件，核对固定或共享的理由")
    return dict(issues=issues, review=reviews, unclassified=unknown,
                expected=len(declared) + len(declared_fills), undeclaredTypes=types_not_checked,
                pictureFills=fills, undeclaredFills=unchecked_fills,
                repeatPages={label: sorted({k[0] for k in keys}) for label, keys in repeated.items()},
                targets=sorted(k for k, r in assigned.items() if r == "move"),
                coverage=dict(pages=len(deck["slides"]), top=len(tops), allObjects=len(items),
                              kinds=dict(Counter(o["kind"] for o in items.values())),
                              roles=dict(Counter(assigned.values()))))


def select(deck, report, option):
    lookup = {(s["page"], o["id"]): o for s in deck["slides"] for o in s["objects"]}
    if option == "groups":
        keys = [k for k, obj in lookup.items() if obj["kind"] == "group"]
    elif option == "plan":
        keys = report["targets"]
    else:
        keys = [tuple(map(int, spec.split(":"))) for spec in option.split(",")]
    require(keys and len(keys) == len(set(keys)), "没有目标或选择重复")
    for key in keys:
        require(key in lookup, f"{key} 不是有效的页号和顶层 ID，组内件需单独手查")
    return keys


@contextmanager
def open_copy(app, file):
    # PowerPoint 可复用用户的进程，安全设置仅在打开副本时临时改变。
    old = app.AutomationSecurity
    doc = None
    try:
        try:
            app.AutomationSecurity = 3
            doc = app.Presentations.Open(str(file), True, False, False)
        finally:
            app.AutomationSecurity = old
        yield doc
    finally:
        if doc is not None:
            doc.Saved = True
            doc.Close()


def state(slide):
    result = []
    shapes = slide.Shapes
    for i in range(1, shapes.Count + 1):
        sh = shapes.Item(i)
        result.append([sh.Id, sh.Type, sh.Name, sh.Left, sh.Top, sh.Width, sh.Height])
    return result


def compare(expected, seen):
    require(len(expected) == len(seen), "对象数与预期不同")
    for a, b in zip(expected, seen):
        require(a[:3] == b[:3] and all(abs(x-y) < .1 for x, y in zip(a[3:], b[3:])),
                f"对象顺序、标识或几何发生额外变化 {a} -> {b}")


def gallery(out, report):
    office = report["office"]
    lines = ['<!doctype html><meta charset="utf-8"><title>组件检查</title>',
             '<style>body{font:16px system-ui;margin:2%}section{display:flex;gap:1%}'
             'a{width:33%;color:#035}img{width:100%;display:block}h3{margin-top:2em}</style>',
             '<h1>组件检查 · 点击图片查看原尺寸</h1>',
             '<p>先看旧位置及前后遮挡，再看新位置的光、边缘和文字。只验证标明的动作。</p>',
             '<p>' + html.escape(office["status"]) + '，纵向位移 ' + str(office["dy"]) + ' 磅</p>']
    verified = {(r["page"], r["id"], r["action"]) for r in office["cases"] if r["verified"]}
    for note in report["issues"] + report["review"]:
        lines.append(f"<div>{html.escape(note)}</div>")
    for p, sid in office["selected"]:
        lines.append(f"<h3>第 {p} 页 · ID {sid}</h3><section>")
        for action, label in (("original", "原页"), ("move", "仅移动"), ("delete", "仅删除")):
            path = f"p{p}-original.png" if action == "original" else f"p{p}-{sid}-{action}.png"
            if (out / path).is_file() and (action == "original" or (p, sid, action) in verified):
                lines.append(f'<a href="{path}">{label}<img loading="lazy" src="{path}"></a>')
            else:
                lines.append(f"<a>{label}未验证，见 report.json</a>")
        lines.append("</section>")
    (out / "index.html").write_text("\n".join(lines), encoding="utf-8")


def group_state(z, part, media=None):
    """核对组内层序、成员、文本及局部变换。顶层平移不改变子坐标系。"""
    tree = ET.fromstring(z.read(part)).find("./{*}cSld/{*}spTree")

    def transform(el, root):
        tr = el.find("./*/{*}xfrm")
        if tr is None:
            tr = el.find("{*}xfrm")
        if tr is None:
            return None
        return sorted(tr.items()), [(local(t.tag), sorted(t.items())) for t in tr
                                    if not root or local(t.tag) != "off"]

    rel = links(z, part)
    if media is None:
        media = {}

    def appearance(el):
        result = []
        for branch in el:
            if local(branch.tag) in TAGS:
                continue
            for node in branch.iter():
                tag = local(node.tag)
                if tag in ("blip", "svgBlip"):
                    name = rel.get(attr(node, "embed"))
                    if name in z.NameToInfo and name not in media:
                        media[name] = hashlib.sha256(z.read(name)).hexdigest()
                    result.append((tag, media.get(name, "missing")))
                if tag in ("effectLst", "effectDag", "srcRect", "fillRect", "tile", "alphaModFix",
                           "prstGeom", "custGeom"):
                    result.append((tag, [(local(e.tag), sorted(e.items())) for e in node.iter()]))
        return result

    def nested(el, root=False):
        meta = el.find("./*/{*}cNvPr")
        tag = local(el.tag)
        kids = [nested(c) for c in el if local(c.tag) in TAGS] if tag == "grpSp" else []
        text = [t.text for t in el.findall(".//{*}t")] if not kids else []
        return (tag, meta.get("id"), meta.get("name"), transform(el, root), text, appearance(el), kids)

    return {int(g.find("./*/{*}cNvPr").get("id")): nested(g, True) for g in tree.findall("{*}grpSp")}


def ordered_parts(z):
    root = "ppt/presentation.xml"
    rels = links(z, root)
    return [rels[attr(s, "id")] for s in ET.fromstring(z.read(root)).findall("./{*}sldIdLst/{*}sldId")]


def group_cases(file, cases, src, report):
    results = {}
    with ZipFile(file) as z, ZipFile(src) as baseline:
        parts, original = ordered_parts(z), ordered_parts(baseline)
        media, source_media = {}, {}
        ref = {p: group_state(z, parts[p-1], media) for p in {c[0] for c in cases}}
        for p, page_state in sorted(ref.items()):
            before = group_state(baseline, original[p-1], source_media)
            changed = sorted(i for i in before.keys() | page_state.keys() if before.get(i) != page_state.get(i))
            if changed:
                report["review"].append(f"{p} 页组 {changed} 保存前后结构或素材有差异，复核格式转换与效果")
        for page, sid, action, index, _ in cases:
            expect = ref[page].copy()
            if action == "delete":
                expect.pop(sid, None)
            results[index] = expect == group_state(z, parts[index-1], media)
    return results


def progress(out, office, stage):
    office["stage"] = stage
    data = {"stage": stage, "executed": office.get("executed", 0),
            "verified": sum(c["verified"] for c in office["cases"])}
    temp = out / "progress.tmp"
    temp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    temp.replace(out / "progress.json")


def proof(src, out, deck, report, keys, step, width):
    progress(out, report["office"], "实测预检")
    tmp = out / "input.pptx"
    try:
        run_office(src, out, deck, report, keys, step, width, tmp)
    finally:
        # 工作目录为本轮独占。即使外链等导致中断，也只清理自己的临时输入。
        tmp.unlink(missing_ok=True)


def run_office(src, out, deck, report, keys, step, width, tmp):
    import win32com.client as win
    require(math.isfinite(step) and abs(step) >= 1, "位移至少 1 磅")
    require(320 <= width <= 7680, "导出宽度需在 320 至 7680 之间")
    saved = out / "proof.pptx"
    height = round(width * deck["size"][1] / deck["size"][0])
    estimate = 2 * src.stat().st_size + (len(keys)*2 + len({p for p, _ in keys})) * width * height * 4
    free = shutil.disk_usage(out).free
    report["office"].update(estimatedBytes=estimate, freeBytes=free)
    require(free > estimate, "剩余空间低于本批粗估需求，请分批或降低导出宽度")
    shutil.copyfile(src, tmp)
    require(sha(tmp) == report["sha256"], "原文件已变化")
    with ZipFile(tmp) as z:
        require(not any(name.lower().endswith("vbaproject.bin") for name in z.namelist()),
                "发现宏，仅做结构检查")
        for name in z.namelist():
            if name.endswith(".rels"):
                require(not any(link.get("TargetMode") == "External" and
                                not link.get("Type", "").endswith("/hyperlink")
                                for link in ET.fromstring(z.read(name))), "含外链资源，仅做结构检查，请用已核实的离线副本")
    app = win.Dispatch("PowerPoint.Application")
    office = report["office"]
    office.update(version=str(app.Version), status="进行中")
    cases, originals = [], {}
    progress(out, office, "打开临时副本")

    def export(slide, name):
        path = out / (name + ".png")
        slide.Export(str(path), "PNG", width, height)
        require(path.is_file() and path.stat().st_size, f"{name} 导出失败")

    # 每个动作都从未改动的原页复制，其他组件保持原位。测试页统一存到文末。
    with open_copy(app, tmp) as doc:
        require(doc.Slides.Count == len(deck["slides"]), "页数不一致")
        for p, sid in keys:
            progress(out, office, f"{p}:{sid} 核对原页")
            slide = doc.Slides(p)
            if p not in originals:
                originals[p] = state(slide)
                require([a[0] for a in originals[p]] ==
                        [o["id"] for o in deck["slides"][p-1]["objects"]],
                        f"{p} 页 PowerPoint 对象与源文件不一致，停止以免测试错对象")
                export(slide, f"p{p}-original")
            ix = next(i for i, a in enumerate(originals[p]) if a[0] == sid)
            for action in ("move", "delete"):
                progress(out, office, f"{p}:{sid} {action} 复制页与操作")
                dup = slide.Duplicate().Item(1)
                dup.MoveTo(doc.Slides.Count)
                expected = [a.copy() for a in originals[p]]
                obj = dup.Shapes.Item(ix+1)
                require(obj.Id == sid and obj.Name == expected[ix][2], f"{p}:{sid} 复制后标识变化")
                if action == "move":
                    expected[ix][4] += step
                    y, h = expected[ix][4], expected[ix][6]
                    if y < 0 or y + h > deck["size"][1]:
                        report["review"].append(f"{p}:{sid} 移后包围框越过页边，请另选位移复测")
                    obj.Top = y
                else:
                    obj.Delete()
                    expected.pop(ix)
                cases.append((p, sid, action, dup.SlideIndex, expected))
                office["executed"] = len(cases)
        progress(out, office, "保存测试副本")
        doc.SaveCopyAs(str(saved), 24)
    progress(out, office, "比对源稿与保存副本的组内结构、图片及效果")
    group_ok = group_cases(saved, cases, tmp, report)
    progress(out, office, "重开测试副本")
    with open_copy(app, saved) as doc:
        for p, orig in originals.items():
            progress(out, office, f"重开后核对第 {p} 页")
            compare(orig, state(doc.Slides(p)))
        for p, sid, action, index, expected in cases:
            progress(out, office, f"{p}:{sid} {action} 重开验证")
            row = dict(page=p, id=sid, action=action, slide=index, verified=False)
            office["cases"].append(row)
            try:
                tested = doc.Slides(index)
                compare(expected, state(tested))
                row["groupsStable"] = group_ok[index]
                require(group_ok[index], "保存副本中组内层序、成员、变换、文字、图片或效果有差异，需复核")
                export(tested, f"p{p}-{sid}-{action}")
                row["verified"] = True
            except Exception as exc:
                row["error"] = str(exc)
                report["issues"].append(f"{p}:{sid} {action} 验证失败，见报告")
    office["status"] = "已重开并逐项记录"
    progress(out, office, "结束")


def dump(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write("\n")


def catalog_entry(src):
    """只汇总候选页与顶层分组的结构，不载入素材，也不输出原文。"""
    require(src.is_file() and src.suffix.lower() == ".pptx", "需要现有的 .pptx 文件")
    deck = parse_deck(src, brief=True)

    def summary(objects):
        nodes = [n for o in objects for n in walk(o)]
        return dict(kinds=dict(Counter(n["kind"] for n in nodes)),
                    fillIds=[n["id"] for n in nodes if n.get("pictureFill")])

    pages = []
    for s in deck["slides"]:
        groups = [dict(id=o["id"], box=o["box"], **summary(o["children"]))
                  for o in s["objects"] if o["kind"] == "group"]
        pages.append(dict(page=s["page"], hidden=s["hidden"], groups=groups,
                          notes=s["notes"], **summary(s["objects"])))
    return dict(file=str(src), size=deck["size"], pages=pages)


def catalog(files, out):
    out.mkdir(parents=True, exist_ok=False)
    results, errors = [], []
    for src in files:
        try:
            results.append(catalog_entry(src))
        except Exception as exc:
            errors.append(dict(file=str(src), error=str(exc)))
    dump(out / "catalog.json", dict(decks=results, errors=errors))
    print(f"仅查结构，读取 {len(results)} 份，失败 {len(errors)} 份。", out / "catalog.json")
    return 1 if errors else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--catalog", action="store_true", help="只读一份或多份候选模板，列页和组的结构")
    parser.add_argument("--out", required=True, type=Path, help="新建的证据目录，不可已存在")
    parser.add_argument("--plan", type=Path, help="本版确认过的 JSON 意图清单")
    parser.add_argument("--move", help="启动 PowerPoint，选 plan、groups 或 页:顶层ID,页:顶层ID")
    parser.add_argument("--strict", action="store_true", help="缺清单、未实测、未分类或有待复核项时返回 1")
    parser.add_argument("--dy", type=float, default=12, help="纵向位移，磅，负数向上")
    parser.add_argument("--width", type=int, default=1600, help="证据图宽度，像素")
    args = parser.parse_args()
    out = args.out.resolve()
    if args.catalog:
        if args.move is not None or args.plan or args.strict:
            parser.error("模板检索只读，不与实测或清单检查混用")
        return catalog([f.resolve() for f in args.files], out)
    if len(args.files) != 1:
        parser.error("组件检查每次只验一份 PPTX，多份模板检索用 --catalog")
    src = args.files[0].resolve()
    require(src.is_file() and src.suffix.lower() == ".pptx", "需要现有的 .pptx 文件")
    digest = sha(src)
    deck = parse_deck(src)
    plan = json.loads(args.plan.read_text("utf-8-sig")) if args.plan else None
    require(not args.plan or isinstance(plan, dict), "无效的清单")
    report = audit(deck, plan, digest)
    report.update(sha256=digest, planProvided=bool(args.plan), office=dict(status="未运行", stage="选择目标", executed=0, cases=[]),
                  limits="仅报告结构、声明及实测几何与组内对照。需看原稿与实导图，另验内容、残影、组内操作和放映。")
    keys = []
    out.mkdir(parents=True, exist_ok=False)
    dump(out / "inventory.json", deck)
    dump(out / "template.json", template(deck, digest))
    if args.plan:
        dump(out / "plan.json", plan)
    failure = None
    try:
        if args.move is not None:
            keys = select(deck, report, args.move)
            report["office"].update(selected=keys, dy=args.dy, width=args.width)
            proof(src, out, deck, report, keys, args.dy, args.width)
            actions = Counter((r["page"], r["id"], r["action"]) for r in report["office"]["cases"])
            require(actions == Counter((p, sid, a) for p, sid in keys for a in ("move", "delete")),
                    "实测动作记录不完整或重复，不能确认已完成")
    except Exception as exc:
        failure = str(exc)
        report["office"].update(status="中断", error=failure)
    report["sourceUnchanged"] = src.is_file() and sha(src) == digest
    if keys and args.plan and set(keys) != set(report["targets"]):
        report["review"].append("实测对象与清单 move 范围不同，核对遗漏和额外测试的对象")
    if not report["sourceUnchanged"]:
        report["issues"].append("运行期间源文件改变，按新版重查")
    dump(out / "report.json", report)
    if keys:
        gallery(out, report)
    print("已按清单核对声明的项目" if plan else "仅盘点，未核对组件归属。", report["office"]["status"])
    print(f"{report['coverage']['pages']} 页，明确问题 {len(report['issues'])}，"
          f"风险提示 {len(report['review'])}，未分类 {len(report['unclassified'])}，"
          f"实测动作 {sum(row['verified'] for row in report['office']['cases'])}/{2*len(keys)}")
    print(report["limits"], out / "report.json")
    if failure is not None:
        print(f"实测中断：{failure}", file=sys.stderr)
        return 2
    pending = not plan or report["unclassified"] or report["review"] or not keys
    return int(bool(report["issues"] or (args.strict and pending)))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        print(f"未完成检查：{error}", file=sys.stderr)
        sys.exit(2)
