#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""htmlppt.py — Unified single-DOM compiler, validator & atomic surgery CLI for html-ppt v2.

Eliminates the Channel A / Channel B schism and Node/Python dual-stack:
- Single declarative Deck IR (JSON; 100% compatible with legacy slides-example.json arrays)
- 6 orthogonal CSS-token themes (TH-01 ~ TH-06) with zero hardcoded inline colors
- 8 pluggable motion presets (MO-00 ~ MO-07) with ?static / S / @media print fallback
- 25 single-DOM components (19 rigid components + COVER/SECTION_DARK/SECTION_LIGHT/TOGGLE_COMPARE/IMG_GRID/THANKS)
- Automatic topological graph layout for DF & LR when x/y coordinates are omitted
- Content-addressed SHA-256 asset pool + size-gated PNG/JPEG optimization (zero WebP PDF bloat)
- Built-in single-DOM drag-reorder / delete / E-key image & text editor (zero iframes)
- Atomic Gate 5 CLI subcommands: build, validate, theme, motion, delete, reorder, patch
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import html as html_lib
import io
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

SKILL_DIR = Path(__file__).resolve().parent.parent
MANIFEST_PATH = SKILL_DIR / "templates/slots/manifest.json"
EXPORT_VERIFY = SKILL_DIR / "scripts/export_and_verify.py"

AI_CLICHES = ("赋能", "抓手", "闭环", "一站式", "让工具回归工具")

# ── 6 Orthogonal Token Themes (TH-01 ~ TH-06) ──
THEMES: dict[str, dict[str, str]] = {
    "TH-01": {
        "name": "暖白深蓝珊瑚红",
        "bg": "#FAF9F6", "surface": "#FFFFFF", "surface2": "#F3F1EC",
        "ink": "#14223B", "ink2": "#4A586E", "muted": "#657184",
        "line": "#DDE3EA", "accent": "#E85035", "accent2": "#14223B", "accent3": "#B0861C",
        "ok": "#26734E", "risk": "#D9442B", "tag_bg": "#FFF3F0", "tag_ink": "#D9442B",
        "dark_bg": "#162746", "dark_ink": "#FFFFFF", "dark_sub": "#FFB15E",
        "is_dark_default": "0", "title_size": "40px", "body_lh": "1.68", "pad_x": "88px",
    },
    "TH-02": {
        "name": "银灰雾白功能色",
        "bg": "#F2F7F8", "surface": "#FFFFFF", "surface2": "#DBE1E4",
        "ink": "#181C20", "ink2": "#3B444D", "muted": "#5A6570",
        "line": "#C4CDD2", "accent": "#6764E7", "accent2": "#181C20", "accent3": "#FBBA56",
        "ok": "#1F7A54", "risk": "#D9442B", "tag_bg": "#ECEBFC", "tag_ink": "#4E4BC7",
        "dark_bg": "#181C20", "dark_ink": "#F2F7F8", "dark_sub": "#ADFE01",
        "is_dark_default": "0", "title_size": "38px", "body_lh": "1.64", "pad_x": "84px",
    },
    "TH-03": {
        "name": "深蓝灰亮橙",
        "bg": "#1A2730", "surface": "#263844", "surface2": "#314958",
        "ink": "#FFFFFF", "ink2": "#E8EEF1", "muted": "#C4CCD0",
        "line": "rgba(232,238,241,0.16)", "accent": "#F2743A", "accent2": "#E8EEF1", "accent3": "#FFB15E",
        "ok": "#4EC994", "risk": "#FF6B57", "tag_bg": "rgba(242,116,58,0.18)", "tag_ink": "#FFB18A",
        "dark_bg": "#121C23", "dark_ink": "#FFFFFF", "dark_sub": "#F2743A",
        "is_dark_default": "1", "title_size": "42px", "body_lh": "1.70", "pad_x": "88px",
    },
    "TH-04": {
        "name": "冰白灰蓝柠檬黄",
        "bg": "#F0F1F6", "surface": "#FFFFFF", "surface2": "#E6E9F2",
        "ink": "#181D26", "ink2": "#3C4659", "muted": "#566075",
        "line": "#DDE1EC", "accent": "#5A6D94", "accent2": "#181D26", "accent3": "#94A2C0",
        "ok": "#26734E", "risk": "#C84C4C", "tag_bg": "#FDF4A5", "tag_ink": "#181D26",
        "dark_bg": "#1F293D", "dark_ink": "#FFFFFF", "dark_sub": "#FDF4A5",
        "is_dark_default": "0", "title_size": "40px", "body_lh": "1.68", "pad_x": "88px",
    },
    "TH-05": {
        "name": "电影叙事纸墨风",
        "bg": "#F4EFE3", "surface": "#FBF6EC", "surface2": "#EAE2D2",
        "ink": "#151412", "ink2": "#4A453E", "muted": "#7A7368",
        "line": "#D8D1C2", "accent": "#EF4129", "accent2": "#151412", "accent3": "#2B5CFF",
        "ok": "#26734E", "risk": "#EF4129", "tag_bg": "#F9E9E5", "tag_ink": "#C8321E",
        "dark_bg": "#1D1A17", "dark_ink": "#FBF6EC", "dark_sub": "#E6A96B",
        "is_dark_default": "0", "title_size": "44px", "body_lh": "1.78", "pad_x": "84px",
    },
    "TH-06": {
        "name": "深空作品集蓝",
        "bg": "#05142B", "surface": "rgba(242,245,251,0.10)", "surface2": "rgba(242,245,251,0.14)",
        "ink": "#F2F5FB", "ink2": "rgba(242,245,251,0.82)", "muted": "rgba(242,245,251,0.58)",
        "line": "rgba(242,245,251,0.18)", "accent": "#4D8EFF", "accent2": "#F2F5FB", "accent3": "#2A558E",
        "ok": "#5ED6A3", "risk": "#FF7A6B", "tag_bg": "rgba(42,85,142,0.45)", "tag_ink": "#F2F5FB",
        "dark_bg": "#030D1C", "dark_ink": "#F2F5FB", "dark_sub": "#8BB8FF",
        "is_dark_default": "1", "title_size": "42px", "body_lh": "1.72", "pad_x": "88px",
    },
}

MOTIONS = ("MO-00", "MO-01", "MO-02", "MO-03", "MO-04", "MO-05", "MO-06", "MO-07")


def esc(val: Any) -> str:
    return "" if val is None else html_lib.escape(str(val), quote=True)


def load_deck(path: Path) -> tuple[dict[str, Any], bool]:
    """Load Deck IR (either object {title, theme, motion, slides} or legacy array)."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return {
            "title": path.stem,
            "theme": "TH-01",
            "motion": "MO-00",
            "slides": raw,
        }, True
    if not isinstance(raw, dict) or "slides" not in raw:
        raise ValueError("Deck JSON must be an object with 'slides' or a list of slides")
    raw.setdefault("title", path.stem)
    raw.setdefault("theme", "TH-01")
    raw.setdefault("motion", "MO-00")
    return raw, False


def save_deck(path: Path, deck: dict[str, Any], was_list: bool) -> None:
    payload = deck["slides"] if was_list else deck
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# ── Content-Addressed Asset Pool (SHA-256 dedup + Size-Gated PNG/JPEG Opt) ──
class AssetPool:
    def __init__(self, base_dir: Path, max_w: int = 1600):
        self.base_dir = base_dir
        self.max_w = max_w
        self.pool: dict[str, str] = {}

    def register(self, src: str) -> tuple[str, bool]:
        """Returns (asset_id_or_uri, is_pooled_id)."""
        s = (src or "").strip()
        if not s:
            return "", False
        if s.startswith("data:"):
            h = hashlib.sha256(s.encode("utf-8")).hexdigest()[:12]
            self.pool.setdefault(h, s)
            return h, True
        if s.startswith(("http://", "https://", "//")):
            raise ValueError(f"禁止外部图片依赖（违反离线零依赖红线）: {s}")
        p = Path(s)
        if not p.is_absolute():
            p = (self.base_dir / p).resolve()
        if not p.is_file():
            raise FileNotFoundError(f"找不到本地图片: {p}")
        raw = p.read_bytes()
        h = hashlib.sha256(raw).hexdigest()[:12]
        if h not in self.pool:
            ext = p.suffix.lower().lstrip(".")
            mime = "svg+xml" if ext == "svg" else ("jpeg" if ext in ("jpg", "jpeg") else (ext or "png"))
            best_bytes, best_mime = raw, mime
            if ext not in ("svg", "gif"):
                try:
                    from PIL import Image
                    im = Image.open(io.BytesIO(raw))
                    if im.width > self.max_w:
                        im = im.resize((self.max_w, max(1, int(im.height * self.max_w / im.width))), Image.LANCZOS)
                    has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
                    cands = [("PNG", "png", {"optimize": True})]
                    if not has_alpha:
                        cands.append(("JPEG", "jpeg", {"quality": 84, "optimize": True}))
                    for fmt, cmime, kw in cands:
                        buf = io.BytesIO()
                        (im if fmt == "PNG" else im.convert("RGB")).save(buf, format=fmt, **kw)
                        b = buf.getvalue()
                        if len(b) < len(best_bytes):
                            best_bytes, best_mime = b, cmime
                except Exception:
                    pass
            self.pool[h] = f"data:image/{best_mime};base64," + base64.b64encode(best_bytes).decode()
        return h, True

    def img_tag(self, src: str, alt: str = "", cls: str = "", style: str = "") -> str:
        aid, pooled = self.register(src)
        cls_attr = f' class="{esc(cls)}"' if cls else ""
        st_attr = f' style="{esc(style)}"' if style else ""
        if pooled:
            return f'<img data-asset="{aid}" src="" alt="{esc(alt)}"{cls_attr}{st_attr}>'
        return f'<img src="{esc(src)}" alt="{esc(alt)}"{cls_attr}{st_attr}>'


# ── Auto-Layout Graph Engine for DF & LR ──
def _auto_layout_layered(nodes: list[dict], edges: list[dict], box_w: int, box_h: int, W: int = 1424, H: int = 500) -> dict[str, tuple[int, int]]:
    # If all nodes already have explicit numeric x, y, preserve user override
    if nodes and all(isinstance(n.get("x"), (int, float)) and isinstance(n.get("y"), (int, float)) for n in nodes):
        return {n["id"]: (int(n["x"]), int(n["y"])) for n in nodes}

    children = {n["id"]: [] for n in nodes}
    indeg = {n["id"]: 0 for n in nodes}
    for e in edges:
        u, v = e.get("from"), e.get("to")
        if u in children and v in indeg and u != v:
            children[u].append(v)
            indeg[v] += 1

    layer: dict[str, int] = {}
    q = [nid for nid, d in indeg.items() if d == 0] or ([nodes[0]["id"]] if nodes else [])
    for nid in q:
        layer[nid] = 0
    idx = 0
    while idx < len(q):
        u = q[idx]; idx += 1
        for v in children[u]:
            if layer.get(v, -1) < layer[u] + 1 and layer[u] + 1 < len(nodes):
                layer[v] = layer[u] + 1
            indeg[v] -= 1
            if indeg[v] <= 0 and v not in q:
                q.append(v)
    for n in nodes:
        layer.setdefault(n["id"], 0)

    cols: dict[int, list[dict]] = {}
    for n in nodes:
        cols.setdefault(layer[n["id"]], []).append(n)
    max_col = max(cols.keys()) if cols else 0
    pos: dict[str, tuple[int, int]] = {}
    margin_x = 48
    usable_w = max(1, W - 2 * margin_x - box_w)
    for c, col_nodes in sorted(cols.items()):
        x = margin_x if max_col == 0 else int(margin_x + c * (usable_w / max_col))
        step_y = H / (len(col_nodes) + 1)
        for r, n in enumerate(col_nodes):
            y = max(16, min(H - box_h - 16, int(step_y * (r + 1) - box_h / 2)))
            pos[n["id"]] = (x, y)
    return pos


# ── Unified 25-Component Renderers ──
def _hdr(title: str, kicker: str = "") -> str:
    if not title and not kicker:
        return ""
    k = f'<div class="kicker">{esc(kicker)}</div>' if kicker else ""
    t = f'<div class="title">{esc(title)}</div>' if title else ""
    return f'<div class="hdr">{k}{t}</div>'


def _beat(idx: int, use_beats: bool) -> str:
    return f' data-beat="{idx}"' if use_beats else ""


def render_component(slide: dict[str, Any], page_no: int, total: int, chapter: str, assets: AssetPool, use_beats: bool) -> tuple[str, str]:
    """Returns (section_html, updated_chapter)."""
    comp = (slide.get("component") or "HTML").upper()
    data = slide.get("data") or {}
    if slide.get("chapter"):
        chapter = str(slide["chapter"])
    kicker = slide.get("kicker") or data.get("kicker") or ""
    ch_html = f'<div class="ch-tag">{esc(chapter)}</div>' if chapter else ""
    foot_dark = comp in ("SECTION_DARK", "THANKS") or bool(slide.get("dark"))
    foot_cls = "foot dark" if foot_dark else "foot"
    foot_html = f'<div class="{foot_cls}"><b>{page_no:02d}</b>&nbsp; / {total}</div>'
    motion_attr = f' data-motion="{esc(slide["motion"])}"' if slide.get("motion") else ""

    def wrap(inner: str, dark: bool = False, extra_id: str = "") -> str:
        cls = "slide dark" if dark else "slide"
        id_attr = f' id="{extra_id}"' if extra_id else ""
        return f'<section class="{cls}" data-page="{page_no}"{id_attr}{motion_attr}>{inner}{foot_html}</section>'

    def std_page(title: str, body_html: str) -> str:
        return wrap(f'{ch_html}<div class="pad">{_hdr(title, kicker)}<div class="body">{body_html}</div></div>', dark=bool(slide.get("dark")))

    # Channel A narrative slides
    if comp == "COVER":
        hi = esc(data.get("title_hi", ""))
        sub = esc(data.get("title_sub", data.get("title", "")))
        spk = esc(data.get("speaker", ""))
        titles = "".join(f"<span>{esc(x)}</span>" for x in data.get("titles", []))
        eyebrow = f'<div class="cover-eyebrow">{esc(data["eyebrow"])}</div>' if data.get("eyebrow") else ""
        return wrap(f'{eyebrow}<div class="cover-title"><span class="hi">{hi}</span>{"<br>" if hi and sub else ""}{sub}</div><div class="speaker"><strong>{spk}</strong>{titles}</div>', dark=bool(slide.get("dark"))), chapter

    if comp == "SECTION_DARK":
        num = int(data.get("num", page_no))
        name = esc(data.get("name", data.get("title", "")))
        if name:
            chapter = f"第 {num} 部分 · {name}"
        return wrap(f'<div class="sec-bg-num">{num:02d}</div><div class="sec-kicker">第 {num} 部分</div><div class="sec-rule"></div><div class="sec-name">{name}</div>', dark=True), chapter

    if comp == "SECTION_LIGHT":
        lc = data.get("left_card", ["", "", ""])
        rc = data.get("right_card", ["", "", ""])
        body = f'''<div class="sl-kicker">{esc(data.get("kicker", kicker))}</div>
<div class="sl-title">{esc(data.get("line1", ""))}<br><span class="hi">{esc(data.get("line2_hi", ""))}</span></div>
<div class="sl-rule"></div>
<div class="sl-cards">
  <div class="card"><div class="card-k">{esc(lc[0])}</div><div class="card-title">{esc(lc[1])}</div><div class="card-text">{esc(lc[2])}</div></div>
  <div class="card accent-card"><div class="card-k hi">{esc(rc[0])}</div><div class="card-title">{esc(rc[1])}</div><div class="card-text">{esc(rc[2])}</div></div>
</div>'''
        return wrap(f'{ch_html}<div class="pad pad-center">{body}</div>'), chapter

    if comp == "THANKS":
        tag = esc(data.get("tagline", data.get("title", "感谢聆听")))
        spk = esc(data.get("speaker", ""))
        return wrap(f'<canvas id="thanks-particles" width="1600" height="900"></canvas><div class="pad pad-thanks"><div class="thanks-eyebrow">T H A N K S</div><div class="thanks-title">{tag}</div><div class="thanks-speaker">{spk}</div></div>', dark=True, extra_id="slide-thanks"), chapter

    if comp == "TOGGLE_COMPARE":
        bad = data.get("bad_opt", ["旧方案", "", ""])
        good = data.get("good_opt", ["新方案", "", ""])
        tabs = data.get("tab_labels", ["对照组", "优化组"])
        body = f'''<div class="p10-demo">
  <div class="p10-left">
    <div class="p10-hint">点击左侧条件或右侧按钮，现场切换产出对比：</div>
    <button type="button" class="p10-opt" data-mode="bad">
      <div class="p10-opt-top"><span>{esc(bad[0])}</span><span class="p10-badge">点击看产出</span></div>
      <div class="p10-opt-h">{esc(bad[1])}</div><div class="p10-opt-p">{esc(bad[2])}</div>
    </button>
    <button type="button" class="p10-opt active" data-mode="good">
      <div class="p10-opt-top"><span class="hi">{esc(good[0])}</span><span class="p10-badge on">当前展示</span></div>
      <div class="p10-opt-h">{esc(good[1])}</div><div class="p10-opt-p">{esc(good[2])}</div>
    </button>
  </div>
  <div class="panel p10-right">
    <div class="p10-right-head"><span>产出结果预览</span>
      <div class="p10-tabs">
        <button type="button" class="p10-tab" data-mode="bad">{esc(tabs[0])}</button>
        <button type="button" class="p10-tab active" data-mode="good">{esc(tabs[1])}</button>
      </div>
    </div>
    <div class="p10-pane" data-pane="bad" style="display:none">{data.get("bad_pane_html", "")}</div>
    <div class="p10-pane" data-pane="good" style="display:flex">{data.get("good_pane_html", "")}</div>
  </div>
</div>'''
        return std_page(data.get("title", ""), body), chapter

    if comp == "IMG_GRID":
        images = data.get("images", [])
        layout = data.get("layout", "auto")
        if layout == "auto":
            n = len(images)
            layout = "IMG-1" if n <= 1 else ("IMG-2" if n == 2 else ("IMG-3" if n == 3 else ("IMG-4" if n == 4 else "IMG-6")))
        slots = []
        for item in images:
            src = item["src"] if isinstance(item, dict) else item[0]
            cap = item.get("caption", "") if isinstance(item, dict) else (item[1] if len(item) > 1 else "")
            cap_h = f'<div class="cap">{esc(cap)}</div>' if cap else ""
            slots.append(f'<div class="img-slot"><button type="button" class="img-del" title="删除此图">×</button>{assets.img_tag(src, alt=cap)}{cap_h}</div>')
        bar = '''<div class="img-bar no-print"><span><b>图片编辑：</b>拖入图片框替换</span><button type="button" class="img-add primary">＋ 加图</button><select class="img-layout-sel"><option value="auto">自动适配</option><option value="IMG-1">IMG-1 单图</option><option value="IMG-2">IMG-2 双图</option><option value="IMG-3">IMG-3 一主两副</option><option value="IMG-4">IMG-4 四宫格</option><option value="IMG-6">IMG-6 六图墙</option></select></div>'''
        return std_page(data.get("title", ""), f'{bar}<div class="img-grid" data-layout="{esc(layout)}">{"".join(slots)}</div>'), chapter

    # 19 Rigid Components (100% compatible with manifest.json & slides-example.json)
    if comp in ("C2", "C3", "C4"):
        cards = "".join(
            f'<div class="card"{_beat(i+1, use_beats)}><div class="card-title">{esc(c.get("heading"))}</div><div class="card-text">{esc(c.get("desc"))}</div></div>'
            for i, c in enumerate(data.get("cards", []))
        )
        return std_page(data.get("title", ""), f'<div class="cards-grid {comp.lower()}">{cards}</div>'), chapter

    if comp in ("T1", "T2", "T3"):
        ths = "".join(f"<th>{esc(h.get('text') if isinstance(h, dict) else h)}</th>" for h in data.get("headers", []))
        rows_html = []
        for r in data.get("rows", []):
            cells = r.get("cells", r) if isinstance(r, dict) else r
            tds = "".join(f"<td>{esc(c.get('text') if isinstance(c, dict) else c)}</td>" for c in cells)
            rows_html.append(f"<tr>{tds}</tr>")
        return std_page(data.get("title", ""), f'<table class="tbl {comp.lower()}"><thead><tr>{ths}</tr></thead><tbody>{"".join(rows_html)}</tbody></table>'), chapter

    if comp == "FH":
        parts = []
        steps = data.get("steps", [])
        for i, s in enumerate(steps):
            desc = f'<div class="flow-desc">{esc(s.get("desc"))}</div>' if s.get("desc") else ""
            parts.append(f'<div class="flow-step"{_beat(i+1, use_beats)}><div class="flow-circle">{i+1}</div><div class="flow-label">{esc(s.get("label"))}</div>{desc}</div>')
            if i < len(steps) - 1:
                parts.append('<div class="flow-arrow">→</div>')
        return std_page(data.get("title", ""), f'<div class="flow-h">{"".join(parts)}</div>'), chapter

    if comp == "FV":
        parts = []
        for i, it in enumerate(data.get("items", [])):
            desc_html = f'<div class="tl-desc">{esc(it.get("desc"))}</div>' if it.get("desc") else ""
            parts.append(f'<div class="tl-item"{_beat(i+1, use_beats)}><div class="tl-dot"></div><div class="tl-year">{esc(it.get("year"))}</div><div class="tl-content"><div class="tl-title">{esc(it.get("heading"))}</div>{desc_html}</div></div>')
        return std_page(data.get("title", ""), f'<div class="timeline">{"".join(parts)}</div>'), chapter

    if comp == "BA":
        li = "".join(f'<div class="compare-item">{esc(it.get("text") if isinstance(it, dict) else it)}</div>' for it in data.get("left", {}).get("items", []))
        ri = "".join(f'<div class="compare-item">{esc(it.get("text") if isinstance(it, dict) else it)}</div>' for it in data.get("right", {}).get("items", []))
        body = f'<div class="compare"><div class="compare-side compare-left"{_beat(1, use_beats)}><div class="compare-label">{esc(data.get("left", {}).get("label"))}</div>{li}</div><div class="compare-side compare-right"{_beat(2, use_beats)}><div class="compare-label">{esc(data.get("right", {}).get("label"))}</div>{ri}</div></div>'
        return std_page(data.get("title", ""), body), chapter

    if comp == "ST":
        stats = data.get("stats", [])
        cols = "s3" if len(stats) <= 3 else "s4"
        boxes = []
        for i, s in enumerate(stats):
            unit_html = f'<span class="stat-unit">{esc(s.get("unit"))}</span>' if s.get("unit") else ""
            boxes.append(f'<div class="stat-box"{_beat(i+1, use_beats)}><div><span class="stat-number">{esc(s.get("number"))}</span>{unit_html}</div><div class="stat-label">{esc(s.get("label"))}</div></div>')
        return std_page(data.get("title", ""), f'<div class="stats-grid {cols}">{"".join(boxes)}</div>'), chapter

    if comp == "QT":
        src = f'<div class="quote-source">—— {esc(data.get("source"))}</div>' if data.get("source") else ""
        return std_page(data.get("title", ""), f'<div class="quote-box"><div class="quote-text">{esc(data.get("text"))}</div>{src}</div>'), chapter

    if comp == "IL":
        items = "".join(
            f'<div class="icon-item"{_beat(i+1, use_beats)}><div class="icon-badge">{esc(it.get("icon"))}</div><div class="icon-item-text">{esc(it.get("text"))}</div></div>'
            for i, it in enumerate(data.get("items", []))
        )
        return std_page(data.get("title", ""), f'<div class="icon-list">{items}</div>'), chapter

    if comp == "KV":
        pairs = "".join(
            f'<div class="kv-item"><span class="kv-key">{esc(p.get("key"))}</span><span class="kv-value">{esc(p.get("value"))}</span></div>'
            for p in data.get("pairs", [])
        )
        return std_page(data.get("title", ""), f'<div class="kv-list">{pairs}</div>'), chapter

    if comp in ("TI", "IT"):
        txt = f'<div class="split-text"><h3>{esc(data.get("heading"))}</h3><p>{esc(data.get("paragraph"))}</p></div>'
        img = f'<div class="split-image">{assets.img_tag(data.get("imageSrc", ""), alt=data.get("heading", ""), style="width:100%;height:100%;object-fit:contain;border-radius:10px")}</div>'
        inner = f"{txt}{img}" if comp == "TI" else f"{img}{txt}"
        return std_page(data.get("title", ""), f'<div class="split-layout {comp.lower()}">{inner}</div>'), chapter

    if comp == "PG":
        rows = []
        for i, p in enumerate(data.get("phases", [])):
            pct = max(0, min(100, float(p.get("percent", 0))))
            disp = p.get("display") or f"{p.get('percent', 0)}%"
            rows.append(f'<div class="phase-row"{_beat(i+1, use_beats)}><span class="phase-label">{esc(p.get("label"))}</span><div class="phase-track"><div class="phase-bar" style="width:{pct}%"></div></div><span class="phase-value">{esc(disp)}</span></div>')
        return std_page(data.get("title", ""), f'<div class="phases">{"".join(rows)}</div>'), chapter

    if comp == "EC":
        evs = "".join(f'<div class="evidence-item"><strong>{esc(e.get("label"))}</strong><span>{esc(e.get("desc"))}</span></div>' for e in data.get("evidence", []))
        fact = data.get("fact", {})
        conc = data.get("conclusion", {})
        body = f'<div class="evidence-chain"><div class="evidence-stack"{_beat(1, use_beats)}>{evs}</div><div class="chain-arrow">→</div><div class="fact-node"{_beat(2, use_beats)}><strong>{esc(fact.get("label"))}</strong><span>{esc(fact.get("desc"))}</span></div><div class="chain-arrow">→</div><div class="result-node"{_beat(3, use_beats)}><strong>{esc(conc.get("label"))}</strong><span>{esc(conc.get("desc"))}</span></div></div>'
        return std_page(data.get("title", ""), body), chapter

    if comp == "DF":
        nodes = data.get("nodes", [])
        edges = data.get("edges", [])
        box_w, box_h = 240, 96
        pos = _auto_layout_layered(nodes, edges, box_w, box_h, W=1424, H=500)
        lmap = {"risk": ("var(--risk)", ' stroke-dasharray="10 7"', "dfR"), "result": ("var(--ok)", "", "dfG"), "default": ("var(--accent2)", "", "dfA")}
        lines, tags = [], []
        for e in edges:
            if e.get("from") in pos and e.get("to") in pos:
                x1, y1 = pos[e["from"]]; x2, y2 = pos[e["to"]]
                sx, sy = x1 + box_w, y1 + box_h // 2
                tx, ty = x2, y2 + box_h // 2
                if tx < sx:
                    sx, tx = x1 + box_w // 2, x2 + box_w // 2
                cx = (sx + tx) // 2
                col, dash, mk = lmap.get(e.get("kind", "default"), lmap["default"])
                lines.append(f'<path d="M{sx},{sy} C{cx},{sy} {cx},{ty} {tx},{ty}" fill="none" stroke="{col}" stroke-width="3"{dash} marker-end="url(#{mk})"/>')
                if e.get("label"):
                    tags.append(f'<span class="decision-tag" style="left:{(sx+tx)//2-26}px;top:{(sy+ty)//2-15}px;color:{col}">{esc(e["label"])}</span>')
        defs = '<defs><marker id="dfA" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="var(--accent2)"/></marker><marker id="dfG" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="var(--ok)"/></marker><marker id="dfR" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="var(--risk)"/></marker></defs>'
        ndivs = "".join(f'<div class="decision-node {esc(n.get("kind",""))}" style="left:{pos[n["id"]][0]}px;top:{pos[n["id"]][1]}px;width:{box_w}px;min-height:{box_h}px">{esc(n.get("text"))}</div>' for n in nodes)
        return std_page(data.get("title", ""), f'<div class="decision-flow"><svg viewBox="0 0 1424 500">{defs}{"".join(lines)}</svg>{ndivs}{"".join(tags)}</div>'), chapter

    if comp == "LR":
        ents = data.get("entities", [])
        edges = data.get("edges", [])
        box_w, box_h = 210, 96
        pos = _auto_layout_layered(ents, edges, box_w, box_h, W=1424, H=500)
        lmap = {"contract": ("var(--accent2)", 3.5, "", "lrA"), "money": ("var(--accent3)", 4.5, "", "lrG"), "dispute": ("var(--risk)", 3.5, ' stroke-dasharray="10 7"', "lrR")}
        lines, tags = [], []
        for e in edges:
            if e.get("from") in pos and e.get("to") in pos:
                x1, y1 = pos[e["from"]]; x2, y2 = pos[e["to"]]
                sx, sy = x1 + box_w, y1 + box_h // 2
                tx, ty = x2, y2 + box_h // 2
                if tx < sx:
                    sx, tx = x1 + box_w // 2, x2 + box_w // 2
                cx = (sx + tx) // 2
                col, w, dash, mk = lmap.get(e.get("kind", "contract"), lmap["contract"])
                lines.append(f'<path d="M{sx},{sy} C{cx},{sy} {cx},{ty} {tx},{ty}" fill="none" stroke="{col}" stroke-width="{w}"{dash} marker-end="url(#{mk})"/>')
                if e.get("label"):
                    tags.append(f'<span class="legal-line-label" style="left:{(sx+tx)//2-30}px;top:{(sy+ty)//2-15}px">{esc(e["label"])}</span>')
        defs = '<defs><marker id="lrA" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="var(--accent2)"/></marker><marker id="lrG" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="var(--accent3)"/></marker><marker id="lrR" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="var(--risk)"/></marker></defs>'
        edivs = "".join(f'<div class="legal-entity {esc(n.get("kind",""))}" style="left:{pos[n["id"]][0]}px;top:{pos[n["id"]][1]}px;width:{box_w}px;min-height:{box_h}px"><strong>{esc(n.get("label"))}</strong><span>{esc(n.get("meta",""))}</span></div>' for n in ents)
        leg = ""
        if data.get("legend"):
            leg = '<div class="legal-legend">' + "".join(f'<span><i style="background:{esc(l.get("color"))}"></i>{esc(l.get("text"))}</span>' for l in data["legend"]) + "</div>"
        return std_page(data.get("title", ""), f'<div class="legal-map"><svg viewBox="0 0 1424 500">{defs}{"".join(lines)}</svg>{edivs}{"".join(tags)}{leg}</div>'), chapter

    # Raw HTML fallback
    raw_html = slide.get("html") or data.get("html") or ""
    return std_page(data.get("title", ""), raw_html), chapter


def build_css(theme_id: str, motion_id: str) -> str:
    t = THEMES.get(theme_id, THEMES["TH-01"])
    return f"""
:root{{
  --bg:{t['bg']};--surface:{t['surface']};--surface2:{t['surface2']};
  --ink:{t['ink']};--ink2:{t['ink2']};--muted:{t['muted']};--line:{t['line']};
  --accent:{t['accent']};--accent2:{t['accent2']};--accent3:{t['accent3']};
  --ok:{t['ok']};--risk:{t['risk']};--tag-bg:{t['tag_bg']};--tag-ink:{t['tag_ink']};
  --dark-bg:{t['dark_bg']};--dark-ink:{t['dark_ink']};--dark-sub:{t['dark_sub']};
  --title-size:{t['title_size']};--body-lh:{t['body_lh']};--pad-x:{t['pad_x']};
  --ease-out:cubic-bezier(.16,1,.3,1);
}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{height:100%;background:var(--bg);color:var(--ink);overflow:hidden;
  font-family:"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC",system-ui,sans-serif;
  -webkit-font-smoothing:antialiased;transition:background .2s ease}}
body{{display:flex;align-items:center;justify-content:center}}
body.is-dark{{background:radial-gradient(rgba(255,255,255,.065) 1px, transparent 1px), var(--dark-bg);background-size:28px 28px,100% 100%}}
#deck{{position:relative;width:1600px;height:900px;transform-origin:center center;flex:0 0 auto}}
.slide{{position:absolute;inset:0;width:1600px;height:900px;background:var(--bg);overflow:hidden;opacity:0;pointer-events:none;transition:opacity .22s ease,transform .28s var(--ease-out)}}
.slide.on{{opacity:1;pointer-events:auto;z-index:2}}
.slide.dark{{background:radial-gradient(rgba(255,255,255,.065) 1px, transparent 1px), var(--dark-bg);background-size:28px 28px,100% 100%;color:var(--dark-ink)}}
.pad{{position:absolute;left:var(--pad-x);right:var(--pad-x);top:62px;bottom:56px;display:flex;flex-direction:column}}
.pad-center{{justify-content:center}}
.pad-thanks{{position:relative;z-index:2;justify-content:center;align-items:center;text-align:center}}
.hdr{{flex:0 0 auto;border-bottom:1px solid var(--line);padding-bottom:16px;margin-bottom:24px}}
.kicker{{font-size:14px;letter-spacing:2px;color:var(--accent);font-weight:800;margin-bottom:8px;text-transform:uppercase}}
.h1,.title{{font-size:var(--title-size);line-height:1.2;font-weight:800;color:var(--ink);letter-spacing:-0.8px}}
.body{{flex:1 1 auto;min-height:0;display:flex;flex-direction:column;justify-content:center}}
.foot{{position:absolute;right:var(--pad-x);bottom:24px;font-size:13px;color:var(--muted);letter-spacing:.5px}}
.foot.dark{{color:rgba(255,255,255,.55)}}
.ch-tag{{position:absolute;right:var(--pad-x);top:34px;font-size:13px;font-weight:600;letter-spacing:.08em;color:var(--muted);user-select:none}}
/* Cover / Section / Thanks */
.cover-eyebrow{{position:absolute;left:var(--pad-x);top:150px;font-size:14px;font-weight:700;letter-spacing:.22em;color:var(--muted);text-transform:uppercase}}
.cover-title{{position:absolute;left:var(--pad-x);top:198px;font-size:66px;line-height:1.26;font-weight:800;color:var(--ink);letter-spacing:-1.6px;max-width:1100px}}
.cover-title .hi,.hi{{color:var(--accent)}}
.speaker{{position:absolute;left:var(--pad-x);top:560px;padding-left:20px;border-left:5px solid var(--accent)}}
.speaker strong{{display:block;color:var(--ink);font-size:25px}}
.speaker span{{display:block;margin-top:7px;color:var(--ink2);font-size:18px}}
.sec-bg-num{{position:absolute;right:96px;top:50%;transform:translateY(-50%);font-family:Georgia,"Songti SC",serif;font-size:300px;font-weight:700;line-height:1;color:rgba(255,255,255,.06);pointer-events:none;user-select:none}}
.sec-kicker{{position:absolute;left:var(--pad-x);top:296px;font-size:16px;font-weight:800;letter-spacing:3.5px;color:var(--dark-sub)}}
.sec-rule{{position:absolute;left:var(--pad-x);top:338px;width:96px;height:4px;background:var(--accent);border-radius:2px}}
.sec-name{{position:absolute;left:var(--pad-x);top:376px;font-size:60px;line-height:1.28;font-weight:750;color:var(--dark-ink);max-width:900px}}
.sl-kicker{{font-size:15px;font-weight:800;letter-spacing:3px;color:var(--accent);margin-bottom:18px}}
.sl-title{{font-size:54px;font-weight:800;line-height:1.28;color:var(--ink);max-width:1120px}}
.sl-rule{{width:76px;height:5px;border-radius:3px;background:var(--accent);margin:30px 0 34px}}
.sl-cards{{display:grid;grid-template-columns:1fr 1fr;gap:28px;max-width:1140px}}
.thanks-eyebrow{{font-size:16px;letter-spacing:.35em;color:var(--dark-sub);font-weight:700}}
.thanks-title{{font-size:52px;font-weight:800;color:var(--dark-ink);margin-top:22px;line-height:1.35}}
.thanks-speaker{{font-size:20px;color:rgba(255,255,255,.72);margin-top:24px}}
#thanks-particles{{position:absolute;inset:0;width:1600px;height:900px;pointer-events:none;z-index:1}}
/* Cards C2/C3/C4 */
.panel{{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:26px 30px}}
.cards-grid{{display:grid;gap:22px}}
.cards-grid.c2{{grid-template-columns:repeat(2,1fr)}}
.cards-grid.c3{{grid-template-columns:repeat(3,1fr)}}
.cards-grid.c4{{grid-template-columns:repeat(4,1fr)}}
.card{{background:var(--surface);border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:14px;padding:24px 26px;display:flex;flex-direction:column;gap:10px}}
.accent-card{{background:var(--tag-bg);border-color:var(--accent)}}
.card-k{{font-size:13px;font-weight:800;letter-spacing:.1em;color:var(--muted)}}
.card-title{{font-size:22px;font-weight:800;color:var(--ink)}}
.card-text{{font-size:18px;line-height:var(--body-lh);color:var(--ink2)}}
/* Tables T1/T2/T3 */
table.tbl{{width:100%;border-collapse:collapse;background:var(--surface);border-radius:12px;overflow:hidden;font-size:18px}}
table.tbl th,table.tbl td{{padding:16px 18px;text-align:left;border-bottom:1px solid var(--line)}}
table.t1 th{{color:var(--ink);border-bottom:2px solid var(--accent2);font-weight:700}}
table.t2 th,table.t3 th{{background:var(--dark-bg);color:var(--dark-ink);font-weight:700}}
table.t2 tbody tr:nth-child(even) td{{background:var(--surface2)}}
table.tbl td{{color:var(--ink2)}}
/* Flow FH / Timeline FV */
.flow-h{{display:flex;align-items:center;justify-content:center;gap:8px}}
.flow-step{{flex:1;display:flex;flex-direction:column;align-items:center;gap:10px;background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:22px 16px}}
.flow-circle{{width:48px;height:48px;border-radius:50%;background:var(--accent);color:#fff;display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:800}}
.flow-label{{font-size:20px;font-weight:700;color:var(--ink);text-align:center}}
.flow-desc{{font-size:16px;color:var(--ink2);text-align:center;line-height:1.5}}
.flow-arrow{{font-size:28px;color:var(--accent);font-weight:800;flex:0 0 auto}}
.timeline{{display:flex;flex-direction:column;gap:14px;position:relative;padding-left:40px}}
.timeline::before{{content:'';position:absolute;left:16px;top:16px;bottom:16px;width:2px;background:var(--line)}}
.tl-item{{display:flex;align-items:flex-start;gap:20px;position:relative;padding:10px 16px;background:var(--surface);border:1px solid var(--line);border-radius:12px}}
.tl-dot{{width:14px;height:14px;border-radius:50%;background:var(--accent);position:absolute;left:-31px;top:20px}}
.tl-year{{font-size:19px;font-weight:800;color:var(--accent);min-width:90px}}
.tl-title{{font-size:20px;font-weight:700;color:var(--ink)}}
.tl-desc{{font-size:17px;color:var(--ink2);margin-top:4px;line-height:1.55}}
/* Compare BA / Stats ST / Quote QT / Icon List IL / KV / Split TI-IT / Progress PG */
.compare{{display:grid;grid-template-columns:1fr 1fr;gap:26px}}
.compare-side{{border-radius:14px;padding:26px 30px;display:flex;flex-direction:column;gap:12px}}
.compare-left{{background:var(--surface);border:1px solid var(--line)}}
.compare-right{{background:var(--dark-bg);color:var(--dark-ink)}}
.compare-label{{font-size:15px;font-weight:800;letter-spacing:2px;text-transform:uppercase;color:var(--muted)}}
.compare-right .compare-label{{color:var(--dark-sub)}}
.compare-item{{font-size:19px;line-height:1.55;display:flex;align-items:center;gap:10px}}
.compare-left .compare-item::before{{content:'✕';color:var(--risk);font-weight:800}}
.compare-right .compare-item::before{{content:'✓';color:var(--dark-sub);font-weight:800}}
.stats-grid{{display:grid;gap:24px}}
.stats-grid.s3{{grid-template-columns:repeat(3,1fr)}}
.stats-grid.s4{{grid-template-columns:repeat(4,1fr)}}
.stat-box{{text-align:center;background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:34px 20px}}
.stat-number{{font-size:62px;font-weight:800;color:var(--accent);line-height:1.05}}
.stat-unit{{font-size:22px;color:var(--ink);font-weight:700;margin-left:4px}}
.stat-label{{font-size:18px;color:var(--ink2);margin-top:12px}}
.quote-box{{border-left:6px solid var(--accent);background:var(--surface);border-radius:0 16px 16px 0;padding:36px 40px}}
.quote-text{{font-size:28px;line-height:1.62;color:var(--ink);font-weight:600}}
.quote-source{{font-size:18px;color:var(--muted);margin-top:18px}}
.icon-list{{display:flex;flex-direction:column;gap:14px}}
.icon-item{{display:flex;align-items:center;gap:16px;background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:16px 20px;font-size:19px;color:var(--ink)}}
.icon-badge{{width:40px;height:40px;border-radius:10px;background:var(--accent);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:800;flex-shrink:0}}
.kv-list{{display:grid;grid-template-columns:1fr 1fr;gap:14px 28px}}
.kv-item{{display:flex;justify-content:space-between;align-items:center;padding:16px 22px;background:var(--surface);border:1px solid var(--line);border-radius:12px}}
.kv-key{{font-size:17px;color:var(--muted)}}
.kv-value{{font-size:20px;font-weight:700;color:var(--ink)}}
.split-layout{{display:grid;gap:36px;align-items:center;height:100%}}
.split-layout.ti{{grid-template-columns:1.15fr 1fr}}
.split-layout.it{{grid-template-columns:1fr 1.15fr}}
.split-text h3{{font-size:28px;color:var(--ink);margin-bottom:14px}}
.split-text p{{font-size:19px;line-height:var(--body-lh);color:var(--ink2)}}
.split-image{{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:14px;height:480px;display:flex;align-items:center;justify-content:center}}
.phases{{display:flex;flex-direction:column;gap:18px}}
.phase-row{{display:flex;align-items:center;gap:18px}}
.phase-label{{font-size:19px;font-weight:700;color:var(--ink);min-width:140px}}
.phase-track{{flex:1;height:16px;background:var(--surface2);border-radius:999px;overflow:hidden}}
.phase-bar{{height:100%;border-radius:999px;background:linear-gradient(90deg,var(--accent2),var(--accent))}}
.phase-value{{font-size:18px;font-weight:700;color:var(--ink2);min-width:70px;text-align:right}}
/* Legal EC / DF / LR */
.evidence-chain{{display:grid;grid-template-columns:1.15fr 64px 1fr 64px 1fr;align-items:center;gap:8px}}
.evidence-stack{{display:flex;flex-direction:column;gap:14px}}
.evidence-item{{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:18px 20px}}
.evidence-item strong{{display:block;font-size:19px;color:var(--ink)}}
.evidence-item span{{display:block;margin-top:6px;font-size:16px;color:var(--ink2)}}
.chain-arrow{{text-align:center;font-size:36px;color:var(--accent);font-weight:800}}
.fact-node{{background:var(--tag-bg);border:2px solid var(--accent);border-radius:14px;padding:26px;text-align:center}}
.fact-node strong,.result-node strong{{display:block;font-size:23px}}
.fact-node span,.result-node span{{display:block;margin-top:10px;font-size:17px;line-height:1.55}}
.result-node{{background:var(--dark-bg);color:var(--dark-ink);border-radius:14px;padding:28px;text-align:center}}
.decision-flow,.legal-map{{position:relative;height:500px;background:var(--surface);border:1px solid var(--line);border-radius:16px;overflow:hidden}}
.decision-flow svg,.legal-map svg{{position:absolute;inset:0;width:100%;height:100%;z-index:1}}
.decision-node,.legal-entity{{position:absolute;z-index:2;border-radius:12px;padding:12px 16px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;font-size:17px;font-weight:700;background:var(--bg);border:2px solid var(--accent2);color:var(--ink)}}
.decision-node.start,.legal-entity.start{{background:var(--dark-bg);border-color:var(--dark-bg);color:var(--dark-ink)}}
.decision-node.risk,.legal-entity.risk{{background:var(--risk);border-color:var(--risk);color:#fff}}
.decision-node.result,.legal-entity.result{{background:var(--ok);border-color:var(--ok);color:#fff}}
.legal-entity span{{font-size:14px;opacity:.8;margin-top:4px;font-weight:500}}
.decision-tag,.legal-line-label{{position:absolute;z-index:3;padding:4px 10px;border-radius:999px;background:var(--surface);border:1px solid var(--line);font-size:13px;font-weight:700;color:var(--ink)}}
.legal-legend{{position:absolute;left:20px;bottom:14px;z-index:3;display:flex;gap:18px;font-size:13px;color:var(--muted)}}
.legal-legend i{{display:inline-block;width:24px;height:3px;margin-right:6px;vertical-align:middle}}
/* Interactive Toggle Compare */
.p10-demo{{display:grid;grid-template-columns:0.9fr 1.1fr;gap:36px;align-items:stretch}}
.p10-left{{display:flex;flex-direction:column;gap:16px;justify-content:center}}
.p10-hint{{font-size:14px;font-weight:700;color:var(--muted)}}
.p10-opt{{text-align:left;cursor:pointer;background:var(--surface2);border:1.5px solid var(--line);border-left:5px solid var(--muted);border-radius:12px;padding:20px 22px;color:var(--ink);transition:all .18s}}
.p10-opt.active{{background:var(--tag-bg);border:2px solid var(--accent);border-left:5px solid var(--accent)}}
.p10-opt-top{{display:flex;justify-content:space-between;align-items:center;font-size:13px;font-weight:800}}
.p10-badge{{font-size:12px;padding:3px 10px;border-radius:999px;background:var(--line);color:var(--ink2)}}
.p10-badge.on{{background:var(--accent);color:#fff}}
.p10-opt-h{{font-size:20px;font-weight:700;margin-top:8px}}
.p10-opt-p{{font-size:16px;color:var(--ink2);margin-top:6px;line-height:1.55}}
.p10-right{{display:flex;flex-direction:column}}
.p10-right-head{{display:flex;justify-content:space-between;align-items:center;padding-bottom:12px;margin-bottom:14px;border-bottom:1px solid var(--line);font-weight:700}}
.p10-tabs{{display:flex;gap:6px;background:var(--surface2);padding:4px;border-radius:10px}}
.p10-tab{{cursor:pointer;border:none;padding:6px 14px;border-radius:7px;font-size:14px;font-weight:700;background:transparent;color:var(--muted)}}
.p10-tab.active{{background:var(--dark-bg);color:var(--dark-ink)}}
.p10-pane{{flex:1;flex-direction:column;justify-content:center}}
/* IMG-1~6 + Edit Mode */
.img-grid{{display:grid;gap:20px;width:100%}}
.img-grid[data-layout="IMG-1"]{{grid-template-columns:1fr}}
.img-grid[data-layout="IMG-2"]{{grid-template-columns:repeat(2,1fr)}}
.img-grid[data-layout="IMG-3"]{{grid-template-columns:1.35fr 1fr;grid-template-rows:repeat(2,1fr)}}
.img-grid[data-layout="IMG-3"] .img-slot:first-child{{grid-row:1 / span 2}}
.img-grid[data-layout="IMG-4"]{{grid-template-columns:repeat(2,1fr)}}
.img-grid[data-layout="IMG-6"]{{grid-template-columns:repeat(3,1fr)}}
.img-slot{{position:relative;background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:10px;display:flex;flex-direction:column;justify-content:center;overflow:hidden}}
.img-slot img{{width:100%;height:100%;max-height:460px;object-fit:contain;border-radius:6px;cursor:zoom-in}}
.img-grid[data-layout="IMG-4"] .img-slot img{{max-height:220px}}
.img-grid[data-layout="IMG-6"] .img-slot img{{max-height:175px}}
.img-slot .cap{{font-size:13px;color:var(--muted);text-align:center;margin-top:8px}}
.img-del{{display:none;position:absolute;top:8px;right:8px;z-index:5;width:26px;height:26px;border-radius:50%;border:none;background:var(--risk);color:#fff;font-size:15px;font-weight:800;cursor:pointer}}
.img-bar{{display:none;align-items:center;gap:8px;margin-bottom:12px;padding:8px 12px;background:var(--tag-bg);border:1px solid var(--line);border-radius:10px;font-size:13px}}
.img-bar button,.img-bar select{{padding:5px 10px;border-radius:6px;border:1px solid var(--line);background:var(--surface);color:var(--ink);font-size:13px;font-weight:700;cursor:pointer}}
.img-bar button.primary{{background:var(--accent);color:#fff;border-color:var(--accent)}}
body.img-edit .img-bar{{display:flex}}
body.img-edit .img-del{{display:block}}
#img-edit-banner{{display:none;position:fixed;top:14px;left:50%;transform:translateX(-50%);z-index:999;background:var(--dark-bg);color:#fff;padding:8px 16px;border-radius:999px;font-size:13px;font-weight:700;gap:10px;align-items:center}}
body.img-edit #img-edit-banner{{display:flex}}
#img-edit-banner button{{border:none;border-radius:999px;padding:5px 12px;font-size:12px;font-weight:800;cursor:pointer}}
/* Motions MO-01 ~ MO-07 */
[data-beat]{{opacity:0;transform:translateY(14px);transition:opacity .42s var(--ease-out),transform .42s var(--ease-out)}}
[data-beat].shown,body.static [data-beat]{{opacity:1!important;transform:none!important;transition:none!important}}
body[data-motion="MO-03"] .slide:not(.on){{transform:scale(.96)}}
body[data-motion="MO-04"] .slide.on{{animation:moSlam .28s var(--ease-out)}}
@keyframes moSlam{{0%{{transform:scale(1.03)}}70%{{transform:scale(.995)}}100%{{transform:scale(1)}}}}
/* HUD / Drawer / Lightbox */
#bar{{position:fixed;left:0;bottom:0;height:3px;background:var(--accent);width:0;transition:width .15s;z-index:900}}
#hint{{position:fixed;left:16px;bottom:12px;font-size:12px;color:var(--muted);transition:opacity .6s;z-index:900;user-select:none}}
#thumb-btn{{position:fixed;left:16px;top:14px;z-index:1000;padding:7px 13px;border-radius:8px;border:1px solid rgba(255,255,255,.16);background:rgba(20,32,56,.82);color:#E8EEF7;font-size:13px;font-weight:600;cursor:pointer;opacity:.72}}
#thumb-btn:hover{{opacity:1}}
#thumb-drawer{{position:fixed;left:0;top:0;bottom:0;width:320px;z-index:990;background:rgba(15,22,38,.96);border-right:1px solid rgba(255,255,255,.1);transform:translateX(-100%);transition:transform .22s ease;display:flex;flex-direction:column}}
#thumb-drawer.open{{transform:translateX(0)}}
#thumb-head{{padding:58px 16px 12px;border-bottom:1px solid rgba(255,255,255,.1);display:flex;justify-content:space-between;color:#AEBACB;font-size:13px}}
#thumb-list{{flex:1;overflow-y:auto;padding:10px 12px 24px;display:flex;flex-direction:column;gap:8px}}
.thumb-item{{display:flex;align-items:center;gap:8px;cursor:grab;border-radius:8px;padding:8px 10px;border:1.5px solid rgba(255,255,255,.08);background:rgba(255,255,255,.04);color:#E8EEF7;font-size:12.5px;text-align:left}}
.thumb-item.active{{border-color:var(--accent);background:rgba(232,80,53,.18)}}
.thumb-item .tp-num{{font-weight:800;color:var(--accent);font-family:ui-monospace,Menlo,monospace}}
.thumb-item .tp-title{{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.thumb-item .tp-del{{border:none;background:transparent;color:#9AA2AE;cursor:pointer;font-size:14px;padding:0 4px}}
.thumb-item .tp-del:hover{{color:#FF6B57}}
#lightbox{{position:fixed;inset:0;z-index:2000;background:rgba(10,16,28,.88);display:none;align-items:center;justify-content:center;padding:36px;cursor:zoom-out}}
#lightbox.open{{display:flex}}
#lightbox img{{max-width:94vw;max-height:92vh;border-radius:10px;background:#fff}}
/* Exact 16:9 Print */
@page{{size:16.667in 9.375in;margin:0}}
@media print{{
  html,body{{background:#fff;overflow:visible;display:block}}
  #deck{{transform:none!important;width:1600px;height:auto}}
  .slide{{position:relative!important;opacity:1!important;display:block!important;width:1600px;height:900px;break-after:page;page-break-after:always;transition:none!important;transform:none!important}}
  .slide:last-child{{break-after:auto;page-break-after:auto}}
  [data-beat]{{opacity:1!important;transform:none!important;transition:none!important}}
  #bar,#hint,#thumb-btn,#thumb-drawer,#lightbox,#img-edit-banner,.img-bar,.img-del,.no-print{{display:none!important}}
  *{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
}}
"""


RUNTIME_JS = r"""
(function(){
  const assets = window.__ASSETS__ || {};
  document.querySelectorAll('img[data-asset]').forEach(el => {
    const uri = assets[el.dataset.asset];
    if (uri) el.src = uri;
  });
  if (location.search.includes('static')) document.body.classList.add('static');
  const deck = document.getElementById('deck');
  const bar = document.getElementById('bar');
  const thumbBtn = document.getElementById('thumb-btn');
  const thumbDrawer = document.getElementById('thumb-drawer');
  const thumbList = document.getElementById('thumb-list');
  const lb = document.getElementById('lightbox'), lbImg = lb ? lb.querySelector('img') : null;
  let i = 0, beat = 0;

  function getSlides(){ return [...deck.querySelectorAll('.slide')]; }
  function getTitle(s, idx){
    const el = s.querySelector('.title,.sec-name,.cover-title,.thanks-title');
    return el ? el.textContent.replace(/\s+/g,' ').trim().slice(0,28) : ('第 '+(idx+1)+' 页');
  }
  function renumber(){
    const ss = getSlides(), N = ss.length;
    ss.forEach((s, idx) => {
      s.dataset.page = idx + 1;
      const ft = s.querySelector('.foot');
      if (ft) ft.innerHTML = '<b>' + String(idx+1).padStart(2,'0') + '</b>&nbsp; / ' + N;
    });
    const hd = document.getElementById('thumb-count');
    if (hd) hd.textContent = '全部页面（' + N + ' 页 · 可拖拽调序）';
  }
  function buildThumbs(){
    if (!thumbList) return;
    thumbList.innerHTML = '';
    const ss = getSlides();
    let dragFrom = -1;
    ss.forEach((s, idx) => {
      const row = document.createElement('div');
      row.className = 'thumb-item' + (idx === i ? ' active' : '');
      row.draggable = true;
      row.dataset.idx = idx;
      const ttl = getTitle(s, idx);
      row.dataset.search = (String(idx+1) + ' ' + ttl).toLowerCase();
      row.innerHTML = `<span class="tp-num">${String(idx+1).padStart(2,'0')}</span><span class="tp-title">${ttl}</span><button type="button" class="tp-del" title="删除此页">×</button>`;
      row.addEventListener('click', e => {
        if (e.target.closest('.tp-del')) return;
        e.stopPropagation(); go(idx); toggleThumbs(false);
      });
      row.querySelector('.tp-del').addEventListener('click', e => {
        e.stopPropagation();
        if (getSlides().length <= 1) return;
        s.remove(); renumber(); go(Math.min(i, getSlides().length - 1)); buildThumbs();
      });
      row.addEventListener('dragstart', () => { dragFrom = idx; });
      row.addEventListener('dragover', e => e.preventDefault());
      row.addEventListener('drop', e => {
        e.preventDefault();
        if (dragFrom < 0 || dragFrom === idx) return;
        const curSlides = getSlides();
        const moved = curSlides[dragFrom], target = curSlides[idx];
        deck.insertBefore(moved, dragFrom < idx ? target.nextSibling : target);
        renumber(); go(idx); buildThumbs();
      });
      thumbList.appendChild(row);
    });
  }
  function toggleThumbs(force){
    if (!thumbDrawer) return;
    const open = force !== undefined ? force : !thumbDrawer.classList.contains('open');
    if (open) buildThumbs();
    thumbDrawer.classList.toggle('open', open);
  }
  if (thumbBtn) thumbBtn.addEventListener('click', e => { e.stopPropagation(); toggleThumbs(); });
  const sf = document.getElementById('thumb-filter');
  if (sf) {
    sf.addEventListener('click', e => e.stopPropagation());
    sf.addEventListener('input', () => {
      const q = sf.value.trim().toLowerCase();
      thumbList.querySelectorAll('.thumb-item').forEach(el => {
        el.style.display = (!q || el.dataset.search.includes(q)) ? '' : 'none';
      });
    });
  }

  function showBeats(sl, level){
    sl.querySelectorAll('[data-beat]').forEach(el => {
      el.classList.toggle('shown', Number(el.dataset.beat) <= level);
    });
  }
  function go(k){
    const ss = getSlides(), N = ss.length;
    if (!N) return;
    i = Math.max(0, Math.min(N - 1, k));
    beat = 0;
    ss.forEach((s, idx) => s.classList.toggle('on', idx === i));
    const cur = ss[i];
    showBeats(cur, document.body.classList.contains('static') ? 999 : 0);
    document.body.classList.toggle('is-dark', cur.classList.contains('dark'));
    if (bar) bar.style.width = ((i + 1) / N * 100) + '%';
    if (thumbList) thumbList.querySelectorAll('.thumb-item').forEach(el => el.classList.toggle('active', Number(el.dataset.idx) === i));
    history.replaceState(null, '', '#' + (i + 1));
    if (window.__syncParticles) window.__syncParticles();
  }
  function stepForward(){
    const cur = getSlides()[i];
    if (!document.body.classList.contains('static') && cur) {
      const beats = [...cur.querySelectorAll('[data-beat]')].map(el => Number(el.dataset.beat));
      const maxBeat = beats.length ? Math.max(...beats) : 0;
      if (beat < maxBeat) { beat++; showBeats(cur, beat); return; }
    }
    go(i + 1);
  }
  function stepBack(){
    const cur = getSlides()[i];
    if (!document.body.classList.contains('static') && beat > 0 && cur) {
      beat--; showBeats(cur, beat); return;
    }
    go(i - 1);
  }
  function fit(){ deck.style.transform = 'scale(' + Math.min(innerWidth/1600, innerHeight/900) + ')'; }
  addEventListener('resize', fit);
  addEventListener('keydown', e => {
    if (document.body.classList.contains('img-edit') && e.target.isContentEditable) return;
    if (e.key === 'Escape') {
      if (lb && lb.classList.contains('open')) { lb.classList.remove('open'); return; }
      if (thumbDrawer && thumbDrawer.classList.contains('open')) { toggleThumbs(false); return; }
    }
    if (e.key === 'g' || e.key === 'G') { e.preventDefault(); toggleThumbs(); return; }
    if (e.key === 's' || e.key === 'S') { e.preventDefault(); document.body.classList.toggle('static'); go(i); return; }
    if (e.key === 'e' || e.key === 'E') { e.preventDefault(); toggleEdit(); return; }
    if (['ArrowRight','PageDown',' ','Enter'].includes(e.key)) { e.preventDefault(); stepForward(); }
    else if (['ArrowLeft','PageUp','Backspace'].includes(e.key)) { e.preventDefault(); stepBack(); }
    else if (e.key === 'Home') go(0);
    else if (e.key === 'End') go(getSlides().length - 1);
    else if (e.key === 'f' || e.key === 'F') document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
    else if (e.key === 'p' || e.key === 'P') window.print();
  });
  function toggleEdit(force){
    const on = force !== undefined ? force : !document.body.classList.contains('img-edit');
    document.body.classList.toggle('img-edit', on);
    deck.querySelectorAll('.title,.card-title,.card-text,.cover-title,.sec-name').forEach(el => {
      el.contentEditable = on ? 'true' : 'false';
    });
  }
  if (lb) lb.addEventListener('click', () => lb.classList.remove('open'));
  deck.addEventListener('click', e => {
    if (e.target.closest('.p10-opt,.p10-tab,.img-bar,.img-del')) return;
    if (document.body.classList.contains('img-edit')) return;
    const imgEl = e.target.closest('img');
    if (imgEl && !imgEl.closest('#slide-thanks') && lb && lbImg) { e.stopPropagation(); lbImg.src = imgEl.src; lb.classList.add('open'); return; }
    if (thumbDrawer && thumbDrawer.classList.contains('open')) { toggleThumbs(false); return; }
    const r = deck.getBoundingClientRect();
    ((e.clientX - r.left) / r.width) > 0.5 ? stepForward() : stepBack();
  });
  // Interactive toggle compare
  document.querySelectorAll('.p10-demo').forEach(demo => {
    function setMode(m){
      demo.querySelectorAll('.p10-pane').forEach(p => { p.style.display = p.dataset.pane === m ? 'flex' : 'none'; });
      demo.querySelectorAll('.p10-tab,.p10-opt').forEach(b => {
        const on = b.dataset.mode === m;
        b.classList.toggle('active', on);
        const bg = b.querySelector('.p10-badge');
        if (bg) { bg.textContent = on ? '当前展示' : '点击看产出'; bg.classList.toggle('on', on); }
      });
    }
    demo.querySelectorAll('.p10-opt,.p10-tab').forEach(btn => btn.addEventListener('click', e => { e.stopPropagation(); setMode(btn.dataset.mode); }));
  });
  // Export clean edited HTML
  const expBtn = document.getElementById('img-export-btn'), exitBtn = document.getElementById('img-exit-btn');
  if (exitBtn) exitBtn.addEventListener('click', e => { e.stopPropagation(); toggleEdit(false); });
  if (expBtn) expBtn.addEventListener('click', e => {
    e.stopPropagation(); toggleEdit(false); toggleThumbs(false);
    const html = '<!doctype html>\n' + document.documentElement.outerHTML;
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([html], {type:'text/html;charset=utf-8'}));
    a.download = (document.title || 'slides') + '-edited.html';
    a.click();
  });
  // Idle-paused batched particles on #slide-thanks
  (function(){
    const cv = document.getElementById('thanks-particles'), sl = document.getElementById('slide-thanks');
    if (!cv || !sl) return;
    const ctx = cv.getContext('2d'), W = 1600, H = 900, N = 115;
    const pts = Array.from({length:N}, () => ({x:Math.random()*W, y:Math.random()*H, vx:(Math.random()-.5)*.45, vy:(Math.random()-.5)*.45, r:1.6+Math.random()*2.4}));
    let rafId = 0;
    function draw(){
      ctx.clearRect(0,0,W,H);
      for (const p of pts) { p.x = (p.x+p.vx+W)%W; p.y = (p.y+p.vy+H)%H; }
      ctx.lineWidth = 1; ctx.strokeStyle = 'rgba(255,190,140,0.14)'; ctx.beginPath();
      for (let a=0;a<N;a++) for (let b=a+1;b<N;b++) { const dx=pts[a].x-pts[b].x, dy=pts[a].y-pts[b].y; if (dx*dx+dy*dy<14500){ ctx.moveTo(pts[a].x,pts[a].y); ctx.lineTo(pts[b].x,pts[b].y); } }
      ctx.stroke();
      ctx.fillStyle = 'rgba(255,255,255,0.65)'; ctx.beginPath();
      for (const p of pts) { ctx.moveTo(p.x+p.r, p.y); ctx.arc(p.x, p.y, p.r, 0, Math.PI*2); }
      ctx.fill();
    }
    function loop(){ if (!sl.classList.contains('on') || document.body.classList.contains('static')) { rafId = 0; return; } draw(); rafId = requestAnimationFrame(loop); }
    window.__syncParticles = () => { if (sl.classList.contains('on') && !document.body.classList.contains('static')) { if (!rafId) rafId = requestAnimationFrame(loop); } else if (rafId) { cancelAnimationFrame(rafId); rafId = 0; } };
    draw();
  })();

  const h = parseInt((location.hash || '').slice(1), 10);
  go(h ? h - 1 : 0);
  fit();
  setTimeout(() => { const el = document.getElementById('hint'); if (el) el.style.opacity = 0; }, 4000);
})();
"""


def validate_deck(deck: dict[str, Any]) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    theme = deck.get("theme", "TH-01")
    motion = deck.get("motion", "MO-00")
    if theme not in THEMES:
        errors.append(f"未知配色编号 {theme}（可选：{', '.join(THEMES)}）")
    if motion not in MOTIONS:
        errors.append(f"未知动效编号 {motion}（可选：{', '.join(MOTIONS)}）")

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8")) if MANIFEST_PATH.exists() else {"components": {}, "globalRules": {}}
    comps = manifest.get("components", {})

    def check_cliche(val: Any, loc: str) -> None:
        if isinstance(val, str):
            for c in AI_CLICHES:
                if c in val:
                    warnings.append(f"[{loc}] 含去 AI 味禁用套话「{c}」")

    for idx, sl in enumerate(deck.get("slides", []), 1):
        comp = (sl.get("component") or "").upper()
        data = sl.get("data") or {}
        for k, v in data.items():
            check_cliche(v, f"Slide {idx}.{k}")
        if comp in comps:
            spec = comps[comp]["slots"]
            for sname, sdef in spec.items():
                val = data.get(sname)
                stype = sdef.get("type")
                if stype == "text":
                    if (val is None or val == "") and sdef.get("required"):
                        errors.append(f"Slide {idx} ({comp}).{sname}: 必填字段为空")
                    elif isinstance(val, str) and sdef.get("maxLength") and len(val) > sdef["maxLength"]:
                        errors.append(f"Slide {idx} ({comp}).{sname}: 超长 {len(val)}/{sdef['maxLength']} 字")
                elif stype == "array":
                    if val is None and sdef.get("minItems", 1) == 0:
                        continue
                    if not isinstance(val, list):
                        errors.append(f"Slide {idx} ({comp}).{sname}: 期望数组")
                    else:
                        if sdef.get("minItems") and len(val) < sdef["minItems"]:
                            errors.append(f"Slide {idx} ({comp}).{sname}: 至少 {sdef['minItems']} 项，实际 {len(val)}")
                        if sdef.get("maxItems") and len(val) > sdef["maxItems"]:
                            errors.append(f"Slide {idx} ({comp}).{sname}: 最多 {sdef['maxItems']} 项，实际 {len(val)}（请拆页）")
                        item_schema = sdef.get("itemSchema", {})
                        for j, it in enumerate(val):
                            if isinstance(it, dict):
                                for fk, fdef in item_schema.items():
                                    # DF/LR x,y are now OPTIONAL thanks to auto-layout!
                                    if comp in ("DF", "LR") and fk in ("x", "y"):
                                        continue
                                    fv = it.get(fk)
                                    check_cliche(fv, f"Slide {idx}.{sname}[{j}].{fk}")
                                    if (fv is None or fv == "") and fdef.get("required"):
                                        errors.append(f"Slide {idx} ({comp}).{sname}[{j}].{fk}: 必填为空")
                                    elif isinstance(fv, str) and fdef.get("maxLength") and len(fv) > fdef["maxLength"]:
                                        errors.append(f"Slide {idx} ({comp}).{sname}[{j}].{fk}: 超长 {len(fv)}/{fdef['maxLength']} 字")
    return errors, warnings


def compile_deck(deck: dict[str, Any], base_dir: Path, out_html: Path) -> None:
    theme_id = deck.get("theme", "TH-01")
    motion_id = deck.get("motion", "MO-00")
    use_beats = motion_id == "MO-07"
    assets = AssetPool(base_dir)
    slides_list = deck.get("slides", [])
    total = len(slides_list)
    chapter = ""
    rendered = []
    for idx, sl in enumerate(slides_list, 1):
        sec_html, chapter = render_component(sl, idx, total, chapter, assets, use_beats)
        rendered.append(sec_html)

    css = build_css(theme_id, motion_id)
    assets_js = f"window.__ASSETS__={json.dumps(assets.pool)};" if assets.pool else ""
    doc = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(deck.get("title", "HTML PPT"))}</title>
<style>{css}</style>
</head>
<body data-theme="{esc(theme_id)}" data-motion="{esc(motion_id)}">
<div id="img-edit-banner" class="no-print">
  <span>编辑模式（点文字原地改字 · G 拖拽调序/删页 · 导出干净新版 HTML）</span>
  <button id="img-export-btn" type="button" style="background:var(--accent);color:#fff">导出新版 HTML</button>
  <button id="img-exit-btn" type="button" style="background:rgba(255,255,255,.16);color:#fff">退出 (E)</button>
</div>
<button id="thumb-btn" type="button" title="展开/收起目录与拖拽排序 (G)">☰ 页面目录</button>
<aside id="thumb-drawer" aria-label="页面目录与拖拽编排">
  <div id="thumb-head"><span id="thumb-count">全部页面（{total} 页 · 可拖拽调序）</span><span>G / Esc</span></div>
  <div style="padding:10px 12px 4px"><input id="thumb-filter" type="text" placeholder="搜页码或关键词…" style="width:100%;padding:7px 10px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.08);color:#fff;border-radius:8px;font-size:13px;outline:none"></div>
  <div id="thumb-list"></div>
</aside>
<div id="deck">
{''.join(rendered)}
</div>
<div id="lightbox" title="点击或按 Esc 关闭"><img src="" alt=""></div>
<div id="bar"></div>
<div id="hint">← → 翻页 · G 目录/拖拽排序 · E 原地编辑 · S 静态 · F 全屏 · P 打印</div>
<script>{assets_js}{RUNTIME_JS}</script>
</body>
</html>"""
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(doc, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="html-ppt v2 统一单 DOM 编译器与原子局部手术 CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_val = sub.add_parser("validate", help="按 manifest.json + 去 AI 味规则校验 Deck JSON")
    p_val.add_argument("deck")

    p_bld = sub.add_parser("build", help="编译 Deck JSON 为单文件 HTML（可选一键换肤/动效与 Gate 4 验证）")
    p_bld.add_argument("deck")
    p_bld.add_argument("-o", "--out", help="输出 HTML 路径（默认同名 .html）")
    p_bld.add_argument("--theme", choices=list(THEMES))
    p_bld.add_argument("--motion", choices=list(MOTIONS))
    p_bld.add_argument("--verify", action="store_true", help="编译后自动运行 CDP 全页审计与 16:9 PDF 导出")
    p_bld.add_argument("--overview", action="store_true", help="同步生成全景总览拼图 overview.jpg")

    p_th = sub.add_parser("theme", help="原子换肤（修改 Deck JSON 的 theme 字段）")
    p_th.add_argument("deck")
    p_th.add_argument("theme_id", choices=list(THEMES))

    p_mo = sub.add_parser("motion", help="原子切换动效（修改 Deck JSON 的 motion 字段）")
    p_mo.add_argument("deck")
    p_mo.add_argument("motion_id", choices=list(MOTIONS))

    p_del = sub.add_parser("delete", help="Gate 5 原子删页（1-based 页码）")
    p_del.add_argument("deck")
    p_del.add_argument("page", type=int)

    p_reo = sub.add_parser("reorder", help="Gate 5 原子调序（1-based 页码）")
    p_reo.add_argument("deck")
    p_reo.add_argument("src", type=int)
    p_reo.add_argument("dst", type=int)

    p_pat = sub.add_parser("patch", help="Gate 5 原子局部改页（合并 JSON 补丁到指定页 data）")
    p_pat.add_argument("deck")
    p_pat.add_argument("page", type=int)
    p_pat.add_argument("--json", required=True, help="要合并到该页 data 的 JSON 字符串")

    args = ap.parse_args()
    deck_path = Path(args.deck).resolve()
    deck, was_list = load_deck(deck_path)

    if args.cmd == "validate":
        errs, warns = validate_deck(deck)
        for w in warns:
            print(f"  WARN: {w}")
        for e in errs:
            print(f"  ERROR: {e}")
        if errs:
            print(f"❌ 校验未通过：{len(errs)} 错误，{len(warns)} 警告")
            return 1
        print(f"✅ 校验通过：{len(deck['slides'])} 页，0 错误，{len(warns)} 警告")
        return 0

    if args.cmd == "theme":
        deck["theme"] = args.theme_id
        save_deck(deck_path, deck, False)
        print(f"✅ 已切换皮肤为 {args.theme_id}（{THEMES[args.theme_id]['name']}）")
        return 0

    if args.cmd == "motion":
        deck["motion"] = args.motion_id
        save_deck(deck_path, deck, False)
        print(f"✅ 已切换动效为 {args.motion_id}")
        return 0

    if args.cmd == "delete":
        ss = deck["slides"]
        if not (1 <= args.page <= len(ss)):
            print(f"❌ 页码越界：{args.page}（共 {len(ss)} 页）"); return 1
        ss.pop(args.page - 1)
        save_deck(deck_path, deck, was_list)
        print(f"✅ 已删除第 {args.page} 页，剩余 {len(ss)} 页")
        return 0

    if args.cmd == "reorder":
        ss = deck["slides"]
        if not (1 <= args.src <= len(ss) and 1 <= args.dst <= len(ss)):
            print(f"❌ 页码越界：{args.src} -> {args.dst}（共 {len(ss)} 页）"); return 1
        item = ss.pop(args.src - 1)
        ss.insert(args.dst - 1, item)
        save_deck(deck_path, deck, was_list)
        print(f"✅ 已将第 {args.src} 页移动到第 {args.dst} 页")
        return 0

    if args.cmd == "patch":
        ss = deck["slides"]
        if not (1 <= args.page <= len(ss)):
            print(f"❌ 页码越界：{args.page}（共 {len(ss)} 页）"); return 1
        patch_obj = json.loads(args.json)
        ss[args.page - 1].setdefault("data", {}).update(patch_obj)
        save_deck(deck_path, deck, was_list)
        print(f"✅ 已局部更新第 {args.page} 页")
        return 0

    if args.cmd == "build":
        if args.theme:
            deck["theme"] = args.theme
        if args.motion:
            deck["motion"] = args.motion
        errs, warns = validate_deck(deck)
        for w in warns:
            print(f"  WARN: {w}")
        if errs:
            for e in errs:
                print(f"  ERROR: {e}")
            return 1
        out_html = Path(args.out).resolve() if args.out else deck_path.with_suffix(".html")
        compile_deck(deck, deck_path.parent, out_html)
        print(f"✅ 编译完成：{out_html}（{len(deck['slides'])} 页 · {deck['theme']} · {deck['motion']} · {out_html.stat().st_size/1024:.1f} KB）")
        if args.verify:
            cmd = [sys.executable, str(EXPORT_VERIFY), str(out_html)]
            if args.overview:
                cmd.append("--overview")
            return subprocess.run(cmd).returncode
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
