#!/usr/bin/env python3
"""Zero-dependency Python 3 static site generator for Cognitive Horizon Local Reader.

Features:
  - Pure Python 3.9+ stdlib compilation -> dist/ (zero npm, zero pip)
  - Lightweight Apple Newsroom personal magazine homepage (above-the-fold lead issue + 2x2 gallery)
  - Flagship article detail reader:
      * Frosted glass top bar, reading progress bar, light/dark semantic dual theme
      * Wide-screen sticky mini TOC (>=1260px) with Scroll Spy
      * Inline dashed-underline glossary annotations, inline ID-namespaced dual-theme SVGs
      * Built-in & custom article-defined zero-dependency interactive micro-labs
      * 3-question self-check quiz + 1-click copyable structured feedback loop (before references)
      * A4 @media print morning newspaper layout + clean per-article index.md
  - Complete RSS 2.0, sitemap.xml, articles.json, llms.txt, llms-full.txt & local preview ready
"""

from __future__ import annotations

import argparse
import datetime
import email.utils
import hashlib
import html
import json
import math
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
SITE_JSON = ROOT / "site.json"
CONTENT_DIR = ROOT / "content" / "articles"
TEMPLATES_DIR = ROOT / "templates"
DIST_DIR = ROOT / "dist"

FAVICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<rect width="64" height="64" rx="16" fill="#1D1D1F"/>'
    '<circle cx="32" cy="32" r="20" fill="none" stroke="#2997FF" stroke-opacity=".35" stroke-width="2"/>'
    '<circle cx="32" cy="32" r="12" fill="none" stroke="#2997FF" stroke-width="3"/>'
    '<circle cx="32" cy="32" r="4.5" fill="#F5F5F7"/></svg>'
)

THEME_TOGGLE_LABELS = (
    '<span class="t-light"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg><span class="t-txt">浅色</span></span>'
    '<span class="t-dark"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg><span class="t-txt">深色</span></span>'
)


def build_fouc_script(default_theme: str) -> str:
    return (
        "<script>(function(){try{var s=localStorage.getItem('color-scheme');"
        f"var d=(s==='light'||s==='dark')?s:{default_theme};"
        "document.documentElement.dataset.theme=d;"
        "document.querySelector('meta[name=\"color-scheme\"]').content=d;}catch(e){}})();</script>"
    )


SPECULATION_RULES = (
    '<script type="speculationrules">'
    '{"prefetch":[{"tag":"ch-prefetch","where":{"and":['
    '{"href_matches":"/*"},'
    '{"not":{"href_matches":"/*.xml"}},'
    '{"not":{"href_matches":"/*.json"}},'
    '{"not":{"href_matches":"/*.txt"}},'
    '{"not":{"href_matches":"/*.md"}},'
    '{"not":{"href_matches":"/*.svg"}}'
    ']},"eagerness":"moderate"}],'
    '"prerender":[{"tag":"ch-prerender","where":{"and":['
    '{"href_matches":"/*"},'
    '{"not":{"href_matches":"/*.xml"}},'
    '{"not":{"href_matches":"/*.json"}},'
    '{"not":{"href_matches":"/*.txt"}},'
    '{"not":{"href_matches":"/*.md"}},'
    '{"not":{"href_matches":"/*.svg"}}'
    ']},"eagerness":"moderate"}]}'
    "</script>"
)


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def json_ld_tag(obj: Dict[str, Any]) -> str:
    serialized = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    serialized = serialized.replace("</", "<\\/")
    return f'<script type="application/ld+json">{serialized}</script>'


def fmt_date_dot(date_str: str) -> str:
    return date_str.replace("-", ".")


def fmt_date_cn(date_str: str) -> str:
    parts = date_str.split("-")
    if len(parts) == 3:
        return f"{parts[0]}年{int(parts[1])}月{int(parts[2])}日"
    return date_str


def estimate_reading_minutes(body_md: str) -> int:
    """Dynamically estimate reading minutes from actual finished length (~400 CN chars/min or ~220 EN words/min)."""
    cjk_chars = len(re.findall(r"[\u4e00-\u9fff]", body_md))
    en_words = len(re.findall(r"[A-Za-z0-9]+", body_md))
    mins = cjk_chars / 400.0 + en_words / 220.0
    return max(3, int(math.ceil(mins)))


def resolve_reading_time(article: Dict[str, Any], body_md: str) -> int:
    raw = article.get("reading_time")
    if isinstance(raw, int) and raw > 0:
        return raw
    if isinstance(raw, str) and raw.isdigit() and int(raw) > 0:
        return int(raw)
    return estimate_reading_minutes(body_md)


# ============================================================================
# Pure-stdlib Minifiers & SVG ID Namespacer
# ============================================================================
def minify_css(css: str) -> str:
    preserved: List[str] = []

    def stash_url(m: re.Match) -> str:
        idx = len(preserved)
        preserved.append(m.group(0))
        return f"__URL{idx}__"

    css = re.sub(r"url\([^)]+\)", stash_url, css)
    css = re.sub(r"/\*[\s\S]*?\*/", "", css)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>~])\s*", r"\1", css)
    css = css.replace(";}", "}")
    for idx, val in enumerate(preserved):
        css = css.replace(f"__URL{idx}__", val)
    return css.strip()


def extract_page_css(raw_css: str, keep_section: str) -> str:
    result = raw_css
    for sec in ("home", "article", "404"):
        if sec != keep_section:
            result = re.sub(
                rf"/\*\s*@section:{sec}:start\s*\*/[\s\S]*?/\*\s*@section:{sec}:end\s*\*/",
                "",
                result,
            )
    return minify_css(result)


def minify_js(js: str) -> str:
    out: List[str] = []
    n = len(js)
    i = 0
    while i < n:
        ch = js[i]
        if ch in ('"', "'", "`"):
            quote = ch
            buf = [ch]
            i += 1
            while i < n:
                c = js[i]
                buf.append(c)
                if c == "\\" and i + 1 < n:
                    i += 1
                    buf.append(js[i])
                elif c == quote:
                    i += 1
                    break
                i += 1
            out.append("".join(buf))
            continue
        if ch == "/" and i + 1 < n and js[i + 1] == "*":
            end = js.find("*/", i + 2)
            i = n if end == -1 else end + 2
            out.append(" ")
            continue
        if ch == "/" and i + 1 < n and js[i + 1] == "/":
            nl = js.find("\n", i + 2)
            i = n if nl == -1 else nl + 1
            out.append("\n")
            continue
        if ch in " \t\r\n":
            has_nl = False
            while i < n and js[i] in " \t\r\n":
                if js[i] == "\n":
                    has_nl = True
                i += 1
            out.append("\n" if has_nl else " ")
            continue
        out.append(ch)
        i += 1

    lines = [ln.strip() for ln in "".join(out).split("\n") if ln.strip()]
    return "\n".join(lines)


def namespace_and_minify_svg(svg: str, prefix: str) -> str:
    """Validate XML, namespace all internal IDs/url(#...)/aria-labelledby to prevent collisions, and minify."""
    ET.fromstring(svg)
    svg = re.sub(r"^<\?xml[^?]*\?>\s*", "", svg.strip())
    svg = re.sub(r"<!--[\s\S]*?-->", "", svg)

    safe_prefix = re.sub(r"[^a-zA-Z0-9_-]+", "-", prefix).strip("-")
    ids = re.findall(r'\bid="([^"]+)"', svg)
    id_map = {old_id: f"{safe_prefix}-{old_id}" for old_id in dict.fromkeys(ids)}

    if id_map:
        svg = re.sub(
            r'\bid="([^"]+)"',
            lambda m: f'id="{id_map.get(m.group(1), m.group(1))}"',
            svg,
        )
        svg = re.sub(
            r"url\(#([^)]+)\)",
            lambda m: f"url(#{id_map.get(m.group(1), m.group(1))})",
            svg,
        )
        svg = re.sub(
            r'\b(href|xlink:href)="#([^"]+)"',
            lambda m: f'{m.group(1)}="#{id_map.get(m.group(2), m.group(2))}"',
            svg,
        )
        svg = re.sub(
            r'\b(aria-labelledby|aria-describedby)="([^"]+)"',
            lambda m: f'{m.group(1)}="'
            + " ".join(id_map.get(tok, tok) for tok in m.group(2).split())
            + '"',
            svg,
        )

    svg = re.sub(
        r"(<style[^>]*>)([\s\S]*?)(</style>)",
        lambda m: m.group(1) + minify_css(m.group(2)) + m.group(3),
        svg,
    )
    svg = re.sub(r">\s+<", "><", svg)
    svg = re.sub(r"[ \t]{2,}", " ", svg)
    ET.fromstring(svg)
    return svg.strip()


def minify_html(doc: str) -> str:
    preserved: List[str] = []

    def stash(m: re.Match) -> str:
        idx = len(preserved)
        preserved.append(m.group(0))
        return f"\x01HTMLBLK{idx}\x01"

    doc = re.sub(
        r"<(pre|code|script|style|svg)\b[^>]*>[\s\S]*?</\1>",
        stash,
        doc,
        flags=re.IGNORECASE,
    )
    doc = re.sub(r"<!--[\s\S]*?-->", "", doc)
    doc = re.sub(r">\s+<", "><", doc)
    doc = re.sub(r"[ \t\r\n]{2,}", " ", doc)
    for idx, block in enumerate(preserved):
        doc = doc.replace(f"\x01HTMLBLK{idx}\x01", block)
    return doc.strip()


# ============================================================================
# Cover Image + AVIF/WebP <picture> + Inline 24px Base64 LQIP (Raster Only; Graceful No-Cover)
# ============================================================================
RASTER_COVER_EXTS = {".webp", ".avif", ".png", ".jpg", ".jpeg"}


def has_valid_cover(article: Dict[str, Any], article_dir: Path) -> bool:
    cover = article.get("cover")
    if not isinstance(cover, dict):
        return False
    src_rel = str(cover.get("src") or "").strip()
    if not src_rel:
        return False
    p = article_dir / src_rel
    if not p.is_file() or p.stat().st_size == 0:
        return False
    return p.suffix.lower() in RASTER_COVER_EXTS


def read_lqip_b64(article_dir: Path) -> str:
    lqip_path = article_dir / "assets" / "cover-lqip.b64"
    if lqip_path.is_file():
        return lqip_path.read_text(encoding="utf-8").strip()
    return ""


def get_avif_sources(article_dir: Path) -> Tuple[Optional[str], Optional[str]]:
    a640 = "assets/cover-640.avif" if (article_dir / "assets" / "cover-640.avif").is_file() else None
    a1200 = "assets/cover-1200.avif" if (article_dir / "assets" / "cover-1200.avif").is_file() else None
    return a640, a1200


def render_cover_picture(
    article: Dict[str, Any],
    article_dir: Path,
    prefix: str,
    *,
    sizes: str,
    lcp: bool = True,
) -> str:
    if not has_valid_cover(article, article_dir):
        return ""

    cover = article["cover"]
    src_rel = cover["src"]
    lqip_b64 = read_lqip_b64(article_dir)
    a640, a1200 = get_avif_sources(article_dir)

    img_large = f"{prefix}{src_rel}"
    small_rel = str(cover.get("src_small") or "").strip()
    small_path = article_dir / small_rel if small_rel else None
    img_small = (
        f"{prefix}{small_rel}"
        if small_path and small_path.is_file() and small_path.suffix.lower() in RASTER_COVER_EXTS
        else ""
    )
    w = int(cover.get("width", 1200))
    h = int(cover.get("height", 675))

    source_tags: List[str] = []
    if a640 and a1200:
        source_tags.append(
            f'<source type="image/avif" srcset="{esc(prefix + a640)} 640w, {esc(prefix + a1200)} 1200w" sizes="{esc(sizes)}">'
        )
    if img_small and src_rel.lower().endswith(".webp"):
        source_tags.append(
            f'<source type="image/webp" srcset="{esc(img_small)} 640w, {esc(img_large)} 1200w" sizes="{esc(sizes)}">'
        )

    srcset_attr = (
        f' srcset="{esc(img_small)} 640w, {esc(img_large)} 1200w" sizes="{esc(sizes)}"'
        if img_small
        else ""
    )
    priority_attrs = (
        ' fetchpriority="high" decoding="async"'
        if lcp
        else ' loading="lazy" decoding="async"'
    )
    img_cls = "lqip-img" if lqip_b64 else ""
    onload_attr = ' onload="this.closest(\'.lqip-frame\')?.classList.add(\'is-loaded\')"' if lqip_b64 else ""
    img_tag = (
        f'<img class="{img_cls}" src="{esc(img_large)}"{srcset_attr} '
        f'alt="{esc(cover.get("alt", article["title"]))}" width="{w}" height="{h}"{priority_attrs}{onload_attr}>'
    )
    style_attr = (
        f' style="--lqip:url(\'data:image/webp;base64,{lqip_b64}\')"' if lqip_b64 else ""
    )
    return (
        f'<div class="lqip-frame"{style_attr}>'
        f'<picture>{"".join(source_tags)}{img_tag}</picture>'
        f"</div>"
    )


def build_preload_tag(article: Dict[str, Any], article_dir: Path, prefix: str, sizes: str) -> str:
    if not has_valid_cover(article, article_dir):
        return ""
    a640, a1200 = get_avif_sources(article_dir)
    if a640 and a1200:
        return (
            f'<link rel="preload" as="image" type="image/avif" '
            f'href="{esc(prefix + a1200)}" '
            f'imagesrcset="{esc(prefix + a640)} 640w, {esc(prefix + a1200)} 1200w" '
            f'imagesizes="{esc(sizes)}" fetchpriority="high">'
        )
    cover = article["cover"]
    src_rel = cover["src"]
    w1200 = prefix + src_rel
    small_rel = str(cover.get("src_small") or "").strip()
    w640 = prefix + small_rel if small_rel and (article_dir / small_rel).is_file() else ""
    srcset_part = f' imagesrcset="{esc(w640)} 640w, {esc(w1200)} 1200w" imagesizes="{esc(sizes)}"' if w640 else ""
    ext = Path(src_rel).suffix.lower()
    mime = "image/webp" if ext == ".webp" else "image/avif" if ext == ".avif" else "image/jpeg" if ext in (".jpg", ".jpeg") else "image/png"
    return f'<link rel="preload" as="image" type="{mime}" href="{esc(w1200)}"{srcset_part} fetchpriority="high">'


# ============================================================================
# Markdown Compiler & Interactive Micro-Lab Renderer (Built-in + Custom)
# ============================================================================
def slugify_heading(text: str, idx: int) -> str:
    cleaned = re.sub(r"[^\w\u4e00-\u9fff-]+", "-", text.strip()).strip("-")
    return f"sec-{idx}-{cleaned[:24]}" if cleaned else f"sec-{idx}"


def render_inline(text: str, glossary: Dict[str, Dict[str, str]]) -> str:
    placeholders: List[str] = []

    def stash(html_fragment: str) -> str:
        token = f"\x00PH{len(placeholders)}\x00"
        placeholders.append(html_fragment)
        return token

    text = re.sub(r"`([^`]+)`", lambda m: stash(f"<code>{esc(m.group(1))}</code>"), text)

    def repl_glossary(match: re.Match) -> str:
        raw = match.group(1).strip()
        if "|" in raw:
            term_key, display = [part.strip() for part in raw.split("|", 1)]
        else:
            term_key, display = raw, raw
        entry = glossary.get(term_key)
        if not entry:
            raise ValueError(f"Glossary term '[[{raw}]]' not found in article.json glossary.")
        btn = (
            f'<button type="button" class="glossary-term" aria-expanded="false" '
            f'data-term="{esc(term_key)}" '
            f'data-en="{esc(entry.get("en", ""))}" '
            f'data-short="{esc(entry.get("short", ""))}" '
            f'data-def="{esc(entry.get("detail", ""))}">'
            f"{esc(display)}</button>"
        )
        return stash(btn)

    text = re.sub(r"\[\[([^\]]+)\]\]", repl_glossary, text)

    def repl_link(match: re.Match) -> str:
        label, url = match.group(1), match.group(2).strip()
        is_ext = url.startswith("http://") or url.startswith("https://")
        extra = ' target="_blank" rel="noopener noreferrer"' if is_ext else ""
        return stash(f'<a href="{esc(url)}"{extra}>{esc(label)}</a>')

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)

    escaped = esc(text)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)

    for idx, fragment in enumerate(placeholders):
        escaped = escaped.replace(f"\x00PH{idx}\x00", fragment)
    return escaped


def render_figure(fig_key: str, fig_idx: int, article: Dict[str, Any], article_dir: Path) -> str:
    figures = article.get("figures", {})
    if fig_key not in figures:
        raise ValueError(f"Figure key '::figure[{fig_key}]' not found in article.json figures.")
    fig = figures[fig_key]
    rel_src = fig["src"]
    asset_path = article_dir / rel_src
    if not asset_path.is_file():
        raise FileNotFoundError(f"Missing figure asset: {asset_path}")

    if asset_path.suffix.lower() == ".svg":
        prefix = f"svg-{asset_path.stem}"
        media_html = namespace_and_minify_svg(asset_path.read_text(encoding="utf-8"), prefix)
    else:
        media_html = (
            f'<img src="{esc(rel_src)}" alt="{esc(fig.get("alt", fig.get("title", "")))}" '
            f'loading="lazy" decoding="async">'
        )

    raw_title = re.sub(r"^图解\s*\d+\s*[｜|·]\s*", "", fig.get("title", ""))
    title_html = f'<p class="diagram-figure__head">图 {fig_idx} · {esc(raw_title)}</p>' if raw_title else ""
    caption_html = f'<figcaption>{esc(fig["caption"])}</figcaption>' if fig.get("caption") else ""
    return (
        f'<figure class="diagram-figure" id="figure-{esc(fig_key)}">'
        f"{title_html}"
        f'<div class="diagram-figure__canvas">{media_html}</div>'
        f"{caption_html}"
        f"</figure>"
    )


MICROLAB_GEO_SUMMARIES: Dict[str, Tuple[str, str]] = {
    "clone-sim": (
        "交互微实验 · 克隆体操控实时模拟器",
        "拖动滑块往石头剪刀布赛池塞入 0–15 个剪刀克隆体：传统平均胜率下石头一路飙升至 94%、布暴跌至 6%，而 Nash Averaging 下三方得分始终锁定 0.00，直观体现克隆不变性。",
    ),
    "littles-law": (
        "交互微实验 · 利特尔法则排队拥堵模拟器",
        "调节并行在制品数（WIP 2–24）与串行审核关卡数（1–5）：团队有效吞吐量触顶饱和，单任务交付周期却顺着曲棍球棒曲线急剧拉长。",
    ),
    "motion-rhythm": (
        "交互微实验 · 匀速 PPT vs 预测违背节律对比器",
        "切换线性匀速缓动与蓄力微停顿到位动效，并调节 0–260ms 停顿留白，实时观察大脑预测误差波形的起伏变化。",
    ),
    "roofline-sim": (
        "交互微实验 · Roofline 算力墙 vs 显存带宽墙实时滑块",
        "切换 Decode 逐字生成与 Prefill 首字处理并拖动 Batch Size（1–128），观察工作点从红色显存带宽斜坡爬过屋脊拐点进入蓝色算力平顶。",
    ),
    "mdl-sim": (
        "交互微实验 · 奥卡姆剃刀 / MDL 过拟合平衡仪",
        "拖动多项式复杂度滑块（1 阶到 9 阶），实时观察拟合曲线变化以及模型长度 L(H) + 误差长度 L(D|H) 在 3 阶附近触达全局最低点。",
    ),
}


def render_microlab(lab_key: str, article: Dict[str, Any], article_dir: Path) -> str:
    # Support custom AI-authored interactive micro-labs declared in article.json["microlabs"][lab_key]
    custom_labs = article.get("microlabs", {})
    if isinstance(custom_labs, dict) and lab_key in custom_labs:
        spec = custom_labs[lab_key]
        safe_key = re.sub(r"[^a-zA-Z0-9_-]+", "-", lab_key).strip("-") or "custom"
        kicker = esc(spec.get("kicker", "互动微实验 · 亲手试一下"))
        title = esc(spec.get("title", "互动微实验"))
        lead = esc(spec.get("lead", ""))
        body_inner = spec.get("html", "")
        if not body_inner and spec.get("html_file"):
            body_inner = (article_dir / spec["html_file"]).read_text(encoding="utf-8")
        script_code = spec.get("script", "")
        if not script_code and spec.get("script_file"):
            script_code = (article_dir / spec["script_file"]).read_text(encoding="utf-8")
        print_note = esc(spec.get("print_note", "【纸质早报实验结论】本互动实验可在浏览器中拖动控件实时体验核心机制。"))
        lead_html = f'<p class="microlab__lead">{lead}</p>' if lead else ""
        script_tag = f"<script>(function(){{{script_code}}})();</script>" if script_code.strip() else ""
        return (
            f'<section class="microlab" id="microlab-{safe_key}" data-microlab="{safe_key}" aria-labelledby="ml-{safe_key}-title">'
            f'<div class="microlab__head">'
            f'<span class="microlab__kicker">{kicker}</span>'
            f'<h3 class="microlab__title" id="ml-{safe_key}-title">{title}</h3>'
            f"{lead_html}"
            f"</div>"
            f"{body_inner}"
            f'<p class="microlab__print-note">{print_note}</p>'
            f"{script_tag}"
            f"</section>"
        )

    if lab_key == "clone-sim":
        return (
            '<section class="microlab" id="microlab-clone-sim" data-microlab="clone-sim" aria-labelledby="ml-clone-title">'
            '<div class="microlab__head">'
            '<span class="microlab__kicker">互动微实验 · 亲手试一下</span>'
            '<h3 class="microlab__title" id="ml-clone-title">克隆体操控实时模拟器</h3>'
            '<p class="microlab__lead">往「石头 / 剪刀 / 布」赛池里不断塞入剪刀克隆体，对比传统胜率榜与 Nash Averaging 的反应：</p>'
            "</div>"
            '<div class="microlab__controls">'
            '<div class="ml-ctrl">'
            '<div class="ml-ctrl__top"><label for="ml-clone-k">塞入的「剪刀」克隆体数量</label><output class="ml-val" data-clone-val>9 个克隆体（池内共 12 选手）</output></div>'
            '<input type="range" id="ml-clone-k" class="ml-range" min="0" max="15" step="1" value="9" data-clone-slider>'
            "</div></div>"
            '<div class="ml-split">'
            '<div class="ml-box">'
            '<p class="ml-box__title">传统平均胜率 / Elo（被刷爆）</p>'
            '<div class="ml-bar-row"><span>石头</span><div class="ml-track"><div class="ml-fill ml-fill--coral" data-bar-trad="rock" style="width:91%"></div></div><strong data-pct-trad="rock">90.9%</strong></div>'
            '<div class="ml-bar-row"><span>剪刀</span><div class="ml-track"><div class="ml-fill ml-fill--muted" data-bar-trad="scissors" style="width:50%"></div></div><strong data-pct-trad="scissors">50.0%</strong></div>'
            '<div class="ml-bar-row"><span>布</span><div class="ml-track"><div class="ml-fill ml-fill--gold" data-bar-trad="paper" style="width:9%"></div></div><strong data-pct-trad="paper">9.1%</strong></div>'
            '<p class="ml-box__foot" data-clone-trad-note>石头靠狂刷 10 个剪刀胜率暴涨，布惨遭误杀垫底。</p>'
            "</div>"
            '<div class="ml-box ml-box--accent">'
            '<p class="ml-box__title">Nash Averaging（免疫克隆）</p>'
            '<div class="ml-bar-row"><span>石头</span><div class="ml-track"><div class="ml-fill ml-fill--sage" style="width:50%"></div></div><strong>0.00</strong></div>'
            '<div class="ml-bar-row"><span>剪刀</span><div class="ml-track"><div class="ml-fill ml-fill--sage" style="width:50%"></div></div><strong>0.00</strong></div>'
            '<div class="ml-bar-row"><span>布</span><div class="ml-track"><div class="ml-fill ml-fill--sage" style="width:50%"></div></div><strong>0.00</strong></div>'
            '<p class="ml-box__foot" data-clone-nash-note>每个剪刀克隆体权重被自动摊薄为 3.3%，三方得分纹丝不动。</p>'
            "</div></div>"
            '<p class="microlab__print-note">【纸质早报实验结论】往石头剪刀布塞入 9 个剪刀克隆体时，传统平均胜率会把石头抬高至 90.9%、把布压低至 9.1%；Nash Averaging 自动将全部剪刀总权重锁在 1/3，三者净分始终保持 0.00。</p>'
            "</section>"
        )

    if lab_key == "littles-law":
        return (
            '<section class="microlab" id="microlab-littles-law" data-microlab="littles-law" aria-labelledby="ml-little-title">'
            '<div class="microlab__head">'
            '<span class="microlab__kicker">互动微实验 · 亲手试一下</span>'
            '<h3 class="microlab__title" id="ml-little-title">利特尔法则排队拥堵模拟器</h3>'
            '<p class="microlab__lead">调高「同时塞入的并行任务数（WIP）」与「串行审核关卡」，观察吞吐量何时触顶、交付周期何时失控：</p>'
            "</div>"
            '<div class="microlab__controls ml-ctrl-grid">'
            '<div class="ml-ctrl">'
            '<div class="ml-ctrl__top"><label for="ml-wip">并行在制品任务数（WIP）</label><output class="ml-val" data-little-wip-val>12 个任务</output></div>'
            '<input type="range" id="ml-wip" class="ml-range" min="2" max="24" step="1" value="12" data-little-wip>'
            "</div>"
            '<div class="ml-ctrl">'
            '<div class="ml-ctrl__top"><label for="ml-gates">串行审核关卡数</label><output class="ml-val" data-little-gate-val>3 道关卡</output></div>'
            '<input type="range" id="ml-gates" class="ml-range" min="1" max="5" step="1" value="3" data-little-gates>'
            "</div></div>"
            '<div class="ml-svg-wrap">'
            '<svg viewBox="0 0 560 210" role="img" aria-label="吞吐量饱和与交付周期曲棍球棒曲线">'
            '<line x1="48" y1="176" x2="532" y2="176" stroke="var(--border-strong)" stroke-width="1.2"/>'
            '<line x1="48" y1="22" x2="48" y2="176" stroke="var(--border-strong)" stroke-width="1.2"/>'
            '<path data-little-th-path fill="none" stroke="var(--accent)" stroke-width="2.5" stroke-linecap="round"/>'
            '<path data-little-lt-path fill="none" stroke="var(--coral)" stroke-width="2.8" stroke-linecap="round"/>'
            '<circle data-little-th-dot r="5.5" fill="var(--accent)" stroke="var(--surface)" stroke-width="2"/>'
            '<circle data-little-lt-dot r="6.5" fill="var(--coral)" stroke="var(--surface)" stroke-width="2"/>'
            '<text x="530" y="196" text-anchor="end" font-size="11" fill="var(--ink-muted)">并行任务数 WIP（2 → 24）</text>'
            '<text x="58" y="34" font-size="11" font-weight="600" fill="var(--coral)">— 平均交付周期（天）</text>'
            '<text x="206" y="34" font-size="11" font-weight="600" fill="var(--accent)">— 有效周吞吐量</text>'
            "</svg></div>"
            '<div class="ml-kpis">'
            '<div class="ml-kpi"><span>有效周吞吐量</span><strong data-little-kpi-th>3.3 个/周</strong></div>'
            '<div class="ml-kpi"><span>单任务交付周期</span><strong class="is-coral" data-little-kpi-lt>21.4 天</strong></div>'
            '<div class="ml-kpi"><span>队列健康诊断</span><strong data-little-kpi-state>严重排队拥堵</strong></div>'
            "</div>"
            '<p class="microlab__print-note">【纸质早报实验结论】根据利特尔法则 W = L ÷ λ，当并行在制品与串行审核不断叠加时，团队周吞吐量很快触顶甚至因切换损耗下降，单任务交付周期则呈曲棍球棒式拉长。</p>'
            "</section>"
        )

    if lab_key == "motion-rhythm":
        return (
            '<section class="microlab" id="microlab-motion-rhythm" data-microlab="motion-rhythm" aria-labelledby="ml-motion-title">'
            '<div class="microlab__head">'
            '<span class="microlab__kicker">互动微实验 · 亲手试一下</span>'
            '<h3 class="microlab__title" id="ml-motion-title">匀速 PPT vs 预测违背节律对比器</h3>'
            '<p class="microlab__lead">切换两种动效节奏并调节「蓄力后的微停顿留白」，看上方运动质感与下方大脑预测误差波形如何联动：</p>'
            "</div>"
            '<div class="microlab__controls">'
            '<div class="ml-btn-row">'
            '<div class="ml-seg" role="group" aria-label="切换动效模式">'
            '<button type="button" class="ml-seg__btn" data-motion-mode="linear" aria-pressed="false">匀速线性（PPT 感）</button>'
            '<button type="button" class="ml-seg__btn" data-motion-mode="rhythm" aria-pressed="true">蓄力 + 微停顿 + 到位（电影感）</button>'
            "</div>"
            '<button type="button" class="ml-replay-btn" data-motion-replay>重播一次 ↻</button>'
            "</div>"
            '<div class="ml-ctrl">'
            '<div class="ml-ctrl__top"><label for="ml-pause">停顿留白时长（ms）</label><output class="ml-val" data-motion-pause-val>120 ms（黄金悬念窗）</output></div>'
            '<input type="range" id="ml-pause" class="ml-range" min="0" max="260" step="10" value="120" data-motion-pause>'
            "</div></div>"
            '<div class="ml-stage">'
            '<div class="ml-stage__track"><div class="ml-orb" data-motion-orb></div></div>'
            '<div class="ml-stage__meta"><span data-motion-phase>蓄力回撤 → 120ms 悬念停顿 → 爆发过冲落定</span><strong data-motion-score>大脑注意力峰值：高</strong></div>'
            "</div>"
            '<div class="ml-svg-wrap">'
            '<svg viewBox="0 0 560 130" role="img" aria-label="大脑预测误差实时波形">'
            '<line x1="24" y1="98" x2="536" y2="98" stroke="var(--border-strong)" stroke-width="1" stroke-dasharray="4 4"/>'
            '<path data-motion-wave fill="none" stroke="var(--accent)" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
            '<text x="26" y="22" font-size="11" font-weight="600" fill="var(--ink-secondary)" data-motion-wave-label>大脑预测误差曲线：微停顿制造预期违背，瞬间锁死注意力</text>'
            '<text x="26" y="116" font-size="10.5" fill="var(--ink-muted)">0s 起动</text>'
            '<text x="280" y="116" text-anchor="middle" font-size="10.5" fill="var(--ink-muted)">停顿与爆发点</text>'
            '<text x="534" y="116" text-anchor="end" font-size="10.5" fill="var(--ink-muted)">1.2s 落定</text>'
            "</svg></div>"
            '<p class="microlab__print-note">【纸质早报实验结论】线性匀速动画在 0.2 秒内即被大脑猜透、预测误差归零；加入约 100–160ms 的蓄力停顿与清脆过冲，会激发清晰的预测误差波峰，赋予画面生命力。</p>'
            "</section>"
        )

    if lab_key == "roofline-sim":
        return (
            '<section class="microlab" id="microlab-roofline-sim" data-microlab="roofline-sim" aria-labelledby="ml-roof-title">'
            '<div class="microlab__head">'
            '<span class="microlab__kicker">互动微实验 · 亲手试一下</span>'
            '<h3 class="microlab__title" id="ml-roof-title">Roofline 算力墙 vs 显存带宽墙实时滑块</h3>'
            '<p class="microlab__lead">切换 Decode / Prefill 阶段或拖动并发批大小（Batch Size），亲眼看工作点如何爬上 GPU 算力屋顶：</p>'
            "</div>"
            '<div class="microlab__controls">'
            '<div class="ml-btn-row">'
            '<div class="ml-seg" role="group" aria-label="切换推理阶段">'
            '<button type="button" class="ml-seg__btn" data-roof-mode="decode" aria-pressed="true">Decode 逐字生成</button>'
            '<button type="button" class="ml-seg__btn" data-roof-mode="prefill" aria-pressed="false">Prefill 首字处理</button>'
            "</div></div>"
            '<div class="ml-ctrl">'
            '<div class="ml-ctrl__top"><label for="ml-batch">并发批大小（Batch Size）</label><output class="ml-val" data-roof-batch-val>Batch = 4（单人/小并发）</output></div>'
            '<input type="range" id="ml-batch" class="ml-range" min="1" max="128" step="1" value="4" data-roof-batch>'
            "</div></div>"
            '<div class="ml-svg-wrap">'
            '<svg viewBox="0 0 560 220" role="img" aria-label="Roofline 屋顶性能模型实时工作点">'
            '<line x1="52" y1="184" x2="532" y2="184" stroke="var(--border-strong)" stroke-width="1.2"/>'
            '<line x1="52" y1="24" x2="52" y2="184" stroke="var(--border-strong)" stroke-width="1.2"/>'
            '<line x1="68" y1="176" x2="318" y2="48" stroke="var(--coral)" stroke-width="3.2" stroke-linecap="round"/>'
            '<line x1="318" y1="48" x2="522" y2="48" stroke="var(--accent)" stroke-width="3.2" stroke-linecap="round"/>'
            '<line x1="318" y1="48" x2="318" y2="184" stroke="var(--gold)" stroke-width="1.4" stroke-dasharray="5 4"/>'
            '<circle cx="318" cy="48" r="4.5" fill="var(--gold)"/>'
            '<text x="318" y="34" text-anchor="middle" font-size="11" font-weight="600" fill="var(--gold)">屋脊拐点（156 FLOPs/B）</text>'
            '<text x="112" y="88" font-size="11" font-weight="600" fill="var(--coral)">显存带宽受限斜坡</text>'
            '<text x="432" y="34" text-anchor="middle" font-size="11" font-weight="600" fill="var(--accent)">峰值算力平顶</text>'
            '<circle data-roof-halo cx="128" cy="145" r="14" fill="var(--coral)" opacity=".22"/>'
            '<circle data-roof-dot cx="128" cy="145" r="7" fill="var(--coral)" stroke="var(--surface)" stroke-width="2.2"/>'
            '<text x="530" y="204" text-anchor="end" font-size="11" fill="var(--ink-muted)">算术强度（对数尺度 FLOPs / Byte）</text>'
            "</svg></div>"
            '<div class="ml-kpis">'
            '<div class="ml-kpi"><span>当前算术强度</span><strong data-roof-ai>7.2 FLOPs/B</strong></div>'
            '<div class="ml-kpi"><span>GPU 算力利用率</span><strong class="is-coral" data-roof-util>4.6%</strong></div>'
            '<div class="ml-kpi"><span>实时瓶颈诊断</span><strong data-roof-zone>显存带宽受限 · 算力发呆</strong></div>'
            "</div>"
            '<p class="microlab__print-note">【纸质早报实验结论】Decode 单人/小批量生成算术强度极低，卡在左侧显存带宽斜坡（GPU 算力利用率常低于 5%）；增大 Batch Size 或进入 Prefill 阶段可越过屋脊拐点，直达算力平顶。</p>'
            "</section>"
        )

    if lab_key == "mdl-sim":
        return (
            '<section class="microlab" id="microlab-mdl-sim" data-microlab="mdl-sim" aria-labelledby="ml-mdl-title">'
            '<div class="microlab__head">'
            '<span class="microlab__kicker">互动微实验 · 亲手试一下</span>'
            '<h3 class="microlab__title" id="ml-mdl-title">奥卡姆剃刀 / MDL 过拟合平衡仪</h3>'
            '<p class="microlab__lead">拖动滑块改变曲线复杂度（1 阶直线 → 9 阶曲折），观察「模型长度 + 误差长度」在哪里达到全局最低：</p>'
            "</div>"
            '<div class="microlab__controls">'
            '<div class="ml-ctrl">'
            '<div class="ml-ctrl__top"><label for="ml-deg">拟合曲线复杂度（多项式阶数）</label><output class="ml-val" data-mdl-deg-val>3 阶曲线 · 全局最优谷底</output></div>'
            '<input type="range" id="ml-deg" class="ml-range" min="1" max="9" step="1" value="3" data-mdl-deg>'
            "</div></div>"
            '<div class="ml-svg-wrap">'
            '<svg viewBox="0 0 560 190" role="img" aria-label="不同复杂度多项式拟合散点对比">'
            '<line x1="36" y1="162" x2="532" y2="162" stroke="var(--border-strong)" stroke-width="1.1"/>'
            '<line x1="36" y1="18" x2="36" y2="162" stroke="var(--border-strong)" stroke-width="1.1"/>'
            '<path data-mdl-curve fill="none" stroke="var(--accent)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
            '<g data-mdl-pts></g>'
            '<text x="530" y="180" text-anchor="end" font-size="11" fill="var(--ink-muted)">样本观测数据（含现实世界轻微噪声）</text>'
            "</svg></div>"
            '<div class="ml-mdl-meter">'
            '<div class="ml-mdl-bar"><div class="ml-mdl-seg ml-mdl-seg--model" data-mdl-bar-m style="width:24%"></div><div class="ml-mdl-seg ml-mdl-seg--err" data-mdl-bar-e style="width:20%"></div></div>'
            '<div class="ml-kpis">'
            '<div class="ml-kpi"><span>模型本身长度 L(H)</span><strong data-mdl-lh>24 bits</strong></div>'
            '<div class="ml-kpi"><span>误差编码长度 L(D|H)</span><strong data-mdl-ld>18 bits</strong></div>'
            '<div class="ml-kpi"><span>总描述长度 MDL</span><strong class="is-sage" data-mdl-total>42 bits（最优）</strong></div>'
            "</div></div>"
            '<p class="microlab__print-note">【纸质早报实验结论】1 阶直线虽模型极短但误差编码巨大（欠拟合），8–9 阶曲折虽误差接近 0 但模型参数极度臃肿（过拟合）；唯有 3 阶左右让 L(H) + L(D|H) 达到全局谷底，泛化力最强。</p>'
            "</section>"
        )

    raise ValueError(f"Unknown microlab key: '{lab_key}'. Define it in article.json['microlabs'] or use a built-in key.")


def parse_table_row(line: str) -> List[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def is_table_separator(line: str) -> bool:
    s = line.strip()
    if "|" not in s:
        return False
    cells = parse_table_row(s)
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", c) for c in cells)


def render_markdown(md_text: str, article: Dict[str, Any], article_dir: Path) -> str:
    glossary = article.get("glossary", {})
    lines = md_text.replace("\r\n", "\n").split("\n")
    out: List[str] = []
    i = 0
    heading_counter = 0
    figure_counter = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue

        if re.fullmatch(r"-{3,}|\*{3,}", stripped):
            out.append("<hr>")
            i += 1
            continue

        if "|" in stripped and i + 1 < len(lines) and is_table_separator(lines[i + 1]):
            headers = parse_table_row(stripped)
            i += 2
            rows: List[List[str]] = []
            while i < len(lines) and "|" in lines[i].strip() and lines[i].strip():
                rows.append(parse_table_row(lines[i]))
                i += 1
            th_html = "".join(f'<th scope="col">{render_inline(h, glossary)}</th>' for h in headers)
            tr_html = "".join(
                "<tr>" + "".join(f"<td>{render_inline(c, glossary)}</td>" for c in row) + "</tr>"
                for row in rows
            )
            out.append(
                f'<div class="table-wrap"><table><thead><tr>{th_html}</tr></thead>'
                f"<tbody>{tr_html}</tbody></table></div>"
            )
            continue

        callout_match = re.match(r"^:::callout\s*(.*)$", stripped)
        if callout_match:
            callout_title = callout_match.group(1).strip()
            i += 1
            inner_lines: List[str] = []
            while i < len(lines) and lines[i].strip() != ":::":
                inner_lines.append(lines[i])
                i += 1
            if i < len(lines) and lines[i].strip() == ":::":
                i += 1
            inner_html = render_markdown("\n".join(inner_lines), article, article_dir)
            title_part = f'<p class="callout-box__title">{render_inline(callout_title, glossary)}</p>' if callout_title else ""
            out.append(f'<aside class="callout-box">{title_part}{inner_html}</aside>')
            continue

        fig_match = re.fullmatch(r"::figure\[([^\]]+)\]", stripped)
        if fig_match:
            figure_counter += 1
            out.append(render_figure(fig_match.group(1).strip(), figure_counter, article, article_dir))
            i += 1
            continue

        lab_match = re.fullmatch(r"::microlab\[([^\]]+)\]", stripped)
        if lab_match:
            out.append(render_microlab(lab_match.group(1).strip(), article, article_dir))
            i += 1
            continue

        h_match = re.match(r"^(#{2,4})\s+(.+)$", stripped)
        if h_match:
            level = len(h_match.group(1))
            text = h_match.group(2).strip()
            heading_counter += 1
            hid = slugify_heading(text, heading_counter)
            out.append(f'<h{level} id="{esc(hid)}">{render_inline(text, glossary)}</h{level}>')
            i += 1
            continue

        if stripped.startswith(">"):
            q_lines: List[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            out.append(f"<blockquote><p>{render_inline(' '.join(q_lines).strip(), glossary)}</p></blockquote>")
            continue

        if re.match(r"^[-*]\s+", stripped):
            items: List[str] = []
            while i < len(lines) and re.match(r"^[-*]\s+", lines[i].strip()):
                item_text = re.sub(r"^[-*]\s+", "", lines[i].strip())
                i += 1
                while (
                    i < len(lines)
                    and lines[i].strip()
                    and not re.match(r"^([-*]\s+|\d+\.\s+|#{2,4}\s+|:::|::figure|::microlab|>|---|\|)", lines[i].strip())
                    and lines[i].startswith("  ")
                ):
                    item_text += " " + lines[i].strip()
                    i += 1
                items.append(f"<li>{render_inline(item_text, glossary)}</li>")
            out.append("<ul>" + "".join(items) + "</ul>")
            continue

        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                item_text = re.sub(r"^\d+\.\s+", "", lines[i].strip())
                i += 1
                while (
                    i < len(lines)
                    and lines[i].strip()
                    and not re.match(r"^([-*]\s+|\d+\.\s+|#{2,4}\s+|:::|::figure|::microlab|>|---|\|)", lines[i].strip())
                    and lines[i].startswith("  ")
                ):
                    item_text += " " + lines[i].strip()
                    i += 1
                items.append(f"<li>{render_inline(item_text, glossary)}</li>")
            out.append("<ol>" + "".join(items) + "</ol>")
            continue

        para_lines: List[str] = []
        while (
            i < len(lines)
            and lines[i].strip()
            and not re.match(
                r"^(#{2,4}\s+|[-*]\s+|\d+\.\s+|>\s?|:::|::figure\[|::microlab\[|-{3,}$|\*{3,}$)",
                lines[i].strip(),
            )
            and not ("|" in lines[i].strip() and i + 1 < len(lines) and is_table_separator(lines[i + 1]))
        ):
            para_lines.append(lines[i].strip())
            i += 1
        out.append(f"<p>{render_inline(' '.join(para_lines), glossary)}</p>")

    return "\n".join(out)


def clean_markdown_for_geo(body_md: str, article: Dict[str, Any]) -> str:
    lines = body_md.replace("\r\n", "\n").split("\n")
    out: List[str] = []
    figures = article.get("figures", {})
    custom_labs = article.get("microlabs", {})
    for line in lines:
        s = line.strip()
        m_fig = re.fullmatch(r"::figure\[([^\]]+)\]", s)
        if m_fig:
            fig = figures.get(m_fig.group(1).strip(), {})
            if fig:
                out.append(f"> **{fig.get('title', '')}** — {fig.get('caption', '')}")
            continue
        m_lab = re.fullmatch(r"::microlab\[([^\]]+)\]", s)
        if m_lab:
            key = m_lab.group(1).strip()
            if isinstance(custom_labs, dict) and key in custom_labs:
                spec = custom_labs[key]
                out.append(f"> **{spec.get('title', key)}** — {spec.get('print_note', spec.get('lead', ''))}")
            else:
                lab_info = MICROLAB_GEO_SUMMARIES.get(key)
                if lab_info:
                    out.append(f"> **{lab_info[0]}** — {lab_info[1]}")
            continue
        m_call = re.match(r"^:::callout\s*(.*)$", s)
        if m_call:
            clean_title = re.sub(
                r"\[\[([^\]]+)\]\]",
                lambda m: m.group(1).split("|")[-1].strip(),
                m_call.group(1).strip(),
            )
            out.append(f"### {clean_title}")
            continue
        if s == ":::":
            continue
        cleaned = re.sub(
            r"\[\[([^\]]+)\]\]",
            lambda m: f"**{m.group(1).split('|')[-1].strip()}**",
            line,
        )
        out.append(cleaned)
    return "\n".join(out).strip()


def build_article_markdown_doc(site: Dict[str, Any], article: Dict[str, Any], article_dir: Path) -> str:
    base_url = site["base_url"].rstrip("/")
    slug = article["slug"]
    body_md = (article_dir / "body.md").read_text(encoding="utf-8")
    clean_body = clean_markdown_for_geo(body_md, article)

    tldr_lines = "\n".join(f"- {item}" for item in article.get("tldr", []))
    glossary_lines = "\n".join(
        f"- **{term}** ({info.get('en', '')}): {info.get('short', '')} {info.get('detail', '')}"
        for term, info in article.get("glossary", {}).items()
    )
    faq_lines = "\n\n".join(
        f"### Q: {f['question']}\n\n{f['answer']}" for f in article.get("faq", [])
    )
    ref_lines = "\n".join(
        f"- [{r['title']}]({r['url']}) — {r.get('source', '')} ({r.get('year', '')}) [{r.get('tier', '')}]: {r.get('summary', '')}"
        for r in article.get("resources", [])
    )

    return f"""# {article['title']}

> {article['subtitle']}

- **Journal**: {site['name']} (`{base_url}`)
- **Issue**: #{int(article.get('issue', 1)):03d}
- **Date**: {article['date']}
- **Category**: {article['category']}
- **Reading Time**: ~{resolve_reading_time(article, body_md)} min
- **Tags**: {', '.join(article.get('tags', []))}
- **Canonical URL**: {base_url}/articles/{slug}/
- **Markdown URL**: {base_url}/articles/{slug}/index.md

## 30 秒核心结论（TL;DR）

{tldr_lines}

---

{clean_body}

---

## 核心概念词条（Glossary）

{glossary_lines}

## 常见问题解答（FAQ）

{faq_lines}

## 核实参考来源（Verified References）

{ref_lines}
"""


# ============================================================================
# Loaders & Shared Templates
# ============================================================================
def load_site() -> Dict[str, Any]:
    site = json.loads(SITE_JSON.read_text(encoding="utf-8"))
    site_name = site.get("name") or site.get("title") or "我的认知边界"
    site["name"] = site_name
    site["short_name"] = site.get("short_name") or site_name
    site["tagline"] = site.get("tagline") or "每天跨出舒适区半步，按主题深度自然讲透"
    site["description"] = site.get("description") or site["tagline"]
    site["base_url"] = site.get("base_url") or "http://127.0.0.1:8787"
    return site


def load_articles(articles_dir: Path = CONTENT_DIR) -> List[Tuple[Dict[str, Any], Path]]:
    if not articles_dir.is_dir():
        return []
    entries: List[Tuple[Dict[str, Any], Path]] = []
    seen_slugs = set()
    for folder in sorted(articles_dir.iterdir()):
        if not folder.is_dir() or folder.name.startswith("."):
            continue
        meta_file = folder / "article.json"
        body_file = folder / "body.md"
        if not meta_file.is_file() or not body_file.is_file():
            continue
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
        slug = meta["slug"]
        if slug != folder.name:
            raise ValueError(f"Slug mismatch: folder '{folder.name}' != article.json slug '{slug}'")
        if slug in seen_slugs:
            raise ValueError(f"Duplicate article slug: {slug}")
        seen_slugs.add(slug)
        entries.append((meta, folder))
    entries.sort(key=lambda pair: (pair[0]["date"], pair[0].get("issue", 0)), reverse=True)
    return entries


def tier_short_label(tier: str) -> str:
    if "入门" in tier:
        return "入门"
    if "论文" in tier:
        return "论文"
    return "进阶"


def render_head(
    *,
    title: str,
    description: str,
    canonical_url: str,
    asset_prefix: str,
    inline_css: str,
    site: Dict[str, Any],
    og_type: str = "website",
    og_image: Optional[str] = None,
    extra_head: str = "",
    json_ld: Optional[Dict[str, Any]] = None,
    default_theme_expr: str = "(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light')",
    html_default_theme: str = "light",
) -> str:
    if og_image:
        og_img_tags = (
            f'<meta property="og:image" content="{esc(og_image)}">'
            f'<meta property="og:image:width" content="1200">'
            f'<meta property="og:image:height" content="675">'
            f'<meta name="twitter:card" content="summary_large_image">'
            f'<meta name="twitter:title" content="{esc(title)}">'
            f'<meta name="twitter:description" content="{esc(description)}">'
            f'<meta name="twitter:image" content="{esc(og_image)}">'
        )
    else:
        og_img_tags = (
            f'<meta name="twitter:card" content="summary">'
            f'<meta name="twitter:title" content="{esc(title)}">'
            f'<meta name="twitter:description" content="{esc(description)}">'
        )
    ld_html = json_ld_tag(json_ld) if json_ld else ""
    return (
        f'<!DOCTYPE html><html lang="{esc(site.get("language", "zh-CN"))}" data-theme="{esc(html_default_theme)}"><head>'
        f'<meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<meta name="color-scheme" content="{esc(html_default_theme)}">'
        f"{build_fouc_script(default_theme_expr)}"
        f"<title>{esc(title)}</title>"
        f'<meta name="description" content="{esc(description)}">'
        f'<link rel="canonical" href="{esc(canonical_url)}">'
        f'<link rel="icon" type="image/svg+xml" href="{esc(asset_prefix)}assets/favicon.svg">'
        f'<link rel="alternate" type="application/rss+xml" title="{esc(site["name"])} RSS" href="{esc(asset_prefix)}rss.xml">'
        f'<meta property="og:site_name" content="{esc(site["name"])}">'
        f'<meta property="og:locale" content="zh_CN">'
        f'<meta property="og:type" content="{esc(og_type)}">'
        f'<meta property="og:title" content="{esc(title)}">'
        f'<meta property="og:description" content="{esc(description)}">'
        f'<meta property="og:url" content="{esc(canonical_url)}">'
        f"{og_img_tags}"
        f"{extra_head}"
        f"<style>{inline_css}</style>"
        f"<noscript><style>.lqip-img{{opacity:1}}</style></noscript>"
        f"{ld_html}"
        f"{SPECULATION_RULES}"
        f"</head>"
    )


def render_colophon(site: Dict[str, Any], asset_prefix: str, js_filename: str) -> str:
    return (
        f'<footer class="apple-footer"><div class="wrap apple-footer__inner">'
        f'<p class="apple-footer__note"><strong>{esc(site["short_name"])}</strong> · 本地个人认知扩展阅读站。'
        f"70% 主线深化 + 30% 跨界偶遇，隐私不出本机，按主题深度自然讲透。</p>"
        f'<nav class="apple-footer__links" aria-label="页脚链接">'
        f'<a href="{esc(asset_prefix)}index.html#archive">全部期刊</a>'
        f'<a href="{esc(asset_prefix)}rss.xml">RSS 订阅</a>'
        f'<a href="{esc(asset_prefix)}llms.txt">llms.txt</a>'
        f'<a href="{esc(asset_prefix)}llms-full.txt">纯文本合集</a>'
        f'<a href="{esc(asset_prefix)}sitemap.xml">Sitemap</a>'
        f"</nav></div></footer>"
        f'<script src="{esc(asset_prefix)}assets/{esc(js_filename)}" defer></script>'
        f"</body></html>"
    )


# ============================================================================
# Lightweight Personal Magazine Homepage (3 Compact Sections, Lead Issue Above Fold)
# ============================================================================
def render_index(
    site: Dict[str, Any],
    articles: List[Tuple[Dict[str, Any], Path]],
    inline_css: str,
    js_filename: str,
) -> str:
    base_url = site["base_url"].rstrip("/")
    home_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": f"{base_url}/#website",
                "url": f"{base_url}/",
                "name": site["name"],
                "description": site["description"],
                "inLanguage": "zh-CN",
            },
            {
                "@type": "Blog",
                "@id": f"{base_url}/#blog",
                "url": f"{base_url}/",
                "name": site["name"],
                "description": site["description"],
                "inLanguage": "zh-CN",
            },
            {
                "@type": "ItemList",
                "@id": f"{base_url}/#article-list",
                "name": f"{site['name']} 期刊目录",
                "numberOfItems": len(articles),
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": idx,
                        "url": f"{base_url}/articles/{a['slug']}/",
                        "name": a["title"],
                    }
                    for idx, (a, _) in enumerate(articles, start=1)
                ],
            },
        ],
    }

    preload_lead = ""
    og_image: Optional[str] = None
    cta_html = ""
    if articles:
        latest_article, latest_dir = articles[0]
        latest_slug = latest_article["slug"]
        latest_href = f"articles/{latest_slug}/"
        preload_lead = build_preload_tag(
            latest_article, latest_dir, f"articles/{latest_slug}/", "(max-width: 799px) 92vw, 640px"
        )
        if has_valid_cover(latest_article, latest_dir):
            og_image = f"{base_url}/articles/{latest_slug}/{latest_article['cover']['src']}"
        cta_html = f'<a class="btn-apple" href="{esc(latest_href)}">阅读最新一期 <span aria-hidden="true">›</span></a>'

    head = render_head(
        title=f"{site['name']} — {site['tagline']}",
        description=site["description"],
        canonical_url=f"{base_url}/",
        asset_prefix="",
        inline_css=inline_css,
        site=site,
        og_type="website",
        og_image=og_image,
        extra_head=(
            '<link rel="alternate" type="text/markdown" title="LLMs Index" href="llms.txt">'
            + preload_lead
        ),
        json_ld=home_ld,
    )

    present_cats = list(dict.fromkeys(a["category"] for a, _ in articles))
    ordered_cats = ["全部"] + [
        c for c in site.get("categories", []) if c != "全部" and c in present_cats
    ]
    for c in present_cats:
        if c not in ordered_cats:
            ordered_cats.append(c)

    segmented_html = ""
    if articles:
        segmented_btns = "".join(
            f'<button type="button" class="seg-btn" data-filter-category="{esc(cat)}" '
            f'aria-pressed="{"true" if idx == 0 else "false"}">'
            f'{esc(f"全部 ({len(articles)})" if cat == "全部" else cat)}</button>'
            for idx, cat in enumerate(ordered_cats)
        )
        segmented_html = (
            f'<div class="segmented" data-segmented role="group" aria-label="按领域筛选期刊">'
            f'<span class="seg-slider" aria-hidden="true"></span>{segmented_btns}</div>'
        )

    news_rows: List[str] = []
    for idx, (a, adir) in enumerate(articles):
        no_str = f"NO. {int(a.get('issue', 1)):02d}"
        slug = a["slug"]
        href = f"articles/{slug}/"
        is_lead = " is-lead" if idx == 0 else ""
        card_sizes = "(max-width: 799px) 92vw, 640px" if idx == 0 else "(max-width: 799px) 92vw, 540px"
        has_cover = has_valid_cover(a, adir)
        card_media_html = (
            f'<div class="news-card__media">{render_cover_picture(a, adir, href, sizes=card_sizes, lcp=(idx == 0))}</div>'
            if has_cover
            else ""
        )
        card_cls = "news-card" if has_cover else "news-card news-card--typo"
        body_md = (adir / "body.md").read_text(encoding="utf-8")
        rtime = resolve_reading_time(a, body_md)
        news_rows.append(
            f'<li class="news-item{is_lead}" data-article-category="{esc(a["category"])}">'
            f'<a class="{card_cls}" href="{esc(href)}">'
            f"{card_media_html}"
            f'<div class="news-card__body">'
            f"<div>"
            f'<div class="news-meta"><span>{esc(no_str)} · {esc(a["category"])}</span>'
            f'<time class="news-meta__date" datetime="{esc(a["date"])}">{esc(fmt_date_dot(a["date"]))}</time></div>'
            f'<h3 class="news-title">{esc(a["title"])}</h3>'
            f'<p class="news-sub">{esc(a["subtitle"])}</p>'
            f'<p class="news-hook">{esc(a["hook"])}</p>'
            f"</div>"
            f'<div class="news-foot">'
            f'<span>约 {esc(rtime)} 分钟阅读 · 含图解与互动实验</span>'
            f'<span class="news-read">阅读全文 <span aria-hidden="true">›</span></span>'
            f"</div></div></a></li>"
        )

    if news_rows:
        archive_body_html = (
            f'<ol class="news-grid">{"".join(news_rows)}</ol>'
            f'<p class="filter-empty" data-filter-empty hidden>该领域暂无已出版期刊，可先切换回「全部」浏览。</p>'
        )
    else:
        archive_body_html = (
            '<div class="empty-archive">'
            '<p class="empty-archive__kicker">READY FOR ISSUE #001</p>'
            '<h3 class="empty-archive__title">你的个人阅读站已就绪，正在等待第 1 期创刊</h3>'
            '<p class="empty-archive__desc">直接让你的本地 AI 助手按 <code>SKILL.md</code> 完成 1 轮极简初始化，为你量身采编第 1 期专属跨学科长文放入 <code>content/articles/</code>，再运行 <code>python3 scripts/new_article.py validate --build</code> 即可在这里呈现。</p>'
            "</div>"
        )

    raw_html = (
        f'{head}<body class="page-home">'
        f'<a href="#main-content" class="skip-link visually-hidden">跳到正文内容</a>'
        f'<header class="gnav"><div class="wrap gnav__inner">'
        f'<a class="gnav__brand" href="index.html" aria-current="page">'
        f'<span class="gnav__dot" aria-hidden="true"></span><span>{esc(site["short_name"])}</span></a>'
        f'<div class="gnav__actions">'
        f'<nav class="gnav__links" aria-label="主导航">'
        f'<a href="#archive">全部期刊</a>'
        f'<a href="rss.xml">RSS</a>'
        f"</nav>"
        f'<button type="button" class="theme-toggle" data-theme-toggle aria-label="切换浅色或深色主题">{THEME_TOGGLE_LABELS}</button>'
        f"</div></div></header>"
        f'<main id="main-content" tabindex="-1">'
        # Section 1: Compact Personal Masthead (clean & restrained, lead issue immediately below)
        f'<section class="masthead" aria-labelledby="masthead-heading"><div class="wrap masthead__grid">'
        f'<div class="masthead__copy">'
        f'<p class="masthead__kicker"><span class="masthead__kicker-dot" aria-hidden="true"></span>本地个人早报 · 70% 主线深化 + 30% 跨界偶遇</p>'
        f'<h1 class="masthead__title" id="masthead-heading">{esc(site["name"])}</h1>'
        f'<p class="masthead__tagline">{esc(site["tagline"])}</p>'
        f"</div>"
        f'<div class="masthead__side">'
        f'<div class="masthead__stats" aria-label="刊物概览">'
        f'<span>已收录 <strong>{len(articles)}</strong> 期</span>'
        f'<span class="masthead__sep" aria-hidden="true">·</span>'
        f'<span>覆盖 <strong>{len(present_cats)}</strong> 个领域</span>'
        f'<span class="masthead__sep" aria-hidden="true">·</span>'
        f"<span>每日按最近发展区拓展</span>"
        f"</div>"
        f"{cta_html}"
        f"</div></div></section>"
        # Section 2: Segmented Category Filter + 1 Large Lead + 2x2 Apple Newsroom Gallery (or Empty State)
        f'<section class="archive-sec" id="archive" aria-labelledby="archive-heading"><div class="wrap">'
        f'<div class="archive-head">'
        f'<h2 class="archive-head__title" id="archive-heading">全部期刊</h2>'
        f"{segmented_html}"
        f"</div>"
        f"{archive_body_html}"
        f"</div></section>"
        f'<div class="visually-hidden" aria-live="polite" data-live-announcer></div>'
        f"</main>"
        f"{render_colophon(site, '', js_filename)}"
    )
    return minify_html(raw_html)


# ============================================================================
# Article Detail Page (100% Flagship Reader Craft)
# ============================================================================
def extract_article_toc(body_html: str) -> List[Tuple[str, str]]:
    items: List[Tuple[str, str]] = []
    for m in re.finditer(
        r'<h2 id="([^"]+)">([\s\S]*?)</h2>|<section class="microlab" id="([^"]+)"',
        body_html,
    ):
        if m.group(1):
            label = re.sub(r"<[^>]+>", "", m.group(2)).strip()
            short_label = re.sub(r"^[一二三四五六七八九十]+[、.．]\s*", "", label)
            for sep in ("：", "——", "？"):
                if sep in short_label and len(short_label) > 16:
                    head = short_label.split(sep, 1)[0]
                    if len(head) >= 5:
                        short_label = head + ("？" if sep == "？" else "")
                        break
            if len(short_label) > 22:
                short_label = short_label[:21].rstrip("「（、，") + "…"
            items.append((m.group(1), short_label or label))
        elif m.group(3):
            items.append((m.group(3), "互动微实验"))
    items.append(("sec-quiz", "随堂三题"))
    items.append(("sec-resources", "延伸溯源"))
    return items


def render_article(
    site: Dict[str, Any],
    article: Dict[str, Any],
    article_dir: Path,
    inline_css: str,
    js_filename: str,
    prev_article: Optional[Dict[str, Any]] = None,
    next_article: Optional[Dict[str, Any]] = None,
) -> str:
    base_url = site["base_url"].rstrip("/")
    slug = article["slug"]
    no_str = f"NO. {int(article.get('issue', 1)):02d}"
    canonical = f"{base_url}/articles/{slug}/"
    has_cover = has_valid_cover(article, article_dir)
    og_img = (
        f"{base_url}/articles/{slug}/{article['cover']['src']}"
        if has_cover
        else None
    )

    body_md = (article_dir / "body.md").read_text(encoding="utf-8")
    body_html = render_markdown(body_md, article, article_dir)
    word_count = len(re.findall(r"[\u4e00-\u9fff]|[A-Za-z0-9]+", body_md))
    rtime = resolve_reading_time(article, body_md)

    graph: List[Dict[str, Any]] = [
        {
            "@type": "Article",
            "@id": f"{canonical}#article",
            "mainEntityOfPage": {"@type": "WebPage", "@id": canonical},
            "headline": article["title"],
            "alternativeHeadline": article["subtitle"],
            "description": article["hook"],
            "datePublished": f"{article['date']}T09:00:00+08:00",
            "dateModified": f"{article.get('updated_date', article['date'])}T09:00:00+08:00",
            "inLanguage": "zh-CN",
            "articleSection": article["category"],
            "keywords": ", ".join(article.get("tags", [])),
            "wordCount": word_count,
            "author": {"@type": "Organization", "name": site.get("author", site["name"]), "url": f"{base_url}/"},
            "publisher": {"@type": "Organization", "name": site["name"], "url": f"{base_url}/"},
            "citation": [r["url"] for r in article.get("resources", [])],
        },
        {
            "@type": "BreadcrumbList",
            "@id": f"{canonical}#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "首页", "item": f"{base_url}/"},
                {"@type": "ListItem", "position": 2, "name": article["category"], "item": f"{base_url}/#archive"},
                {"@type": "ListItem", "position": 3, "name": article["title"], "item": canonical},
            ],
        },
    ]

    faqs = article.get("faq", [])
    if faqs:
        graph.append(
            {
                "@type": "FAQPage",
                "@id": f"{canonical}#faq",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": f["question"],
                        "acceptedAnswer": {"@type": "Answer", "text": f["answer"]},
                    }
                    for f in faqs
                ],
            }
        )

    glossary = article.get("glossary", {})
    if glossary:
        graph.append(
            {
                "@type": "DefinedTermSet",
                "@id": f"{canonical}#glossary",
                "name": f"{article['title']} 核心大白话词条",
                "hasDefinedTerm": [
                    {
                        "@type": "DefinedTerm",
                        "name": term,
                        "alternateName": info.get("en", ""),
                        "description": f"{info.get('short', '')} {info.get('detail', '')}".strip(),
                    }
                    for term, info in glossary.items()
                ],
            }
        )

    article_ld = {"@context": "https://schema.org", "@graph": graph}
    preload_cover = build_preload_tag(article, article_dir, "", "(max-width: 720px) 92vw, 680px")
    article_meta_tags = (
        '<link rel="alternate" type="text/markdown" href="index.md">'
        + preload_cover
        + f'<meta property="article:published_time" content="{esc(article["date"])}T09:00:00+08:00">'
        + f'<meta property="article:section" content="{esc(article["category"])}">'
        + "".join(
            f'<meta property="article:tag" content="{esc(t)}">' for t in article.get("tags", [])
        )
    )

    head = render_head(
        title=f"{article['title']} | {site['name']}",
        description=article["hook"],
        canonical_url=canonical,
        asset_prefix="../../",
        inline_css=inline_css,
        site=site,
        og_type="article",
        og_image=og_img,
        extra_head=article_meta_tags,
        json_ld=article_ld,
    )

    cover_figure_html = ""
    if has_cover:
        cover_html = render_cover_picture(
            article, article_dir, "", sizes="(max-width: 720px) 92vw, 680px", lcp=True
        )
        cap_text = str(article.get("cover", {}).get("caption") or "").strip()
        cap_html = f"<figcaption>{esc(cap_text)}</figcaption>" if cap_text else ""
        cover_figure_html = f'<figure class="cover-figure">{cover_html}{cap_html}</figure>'
    tldr_items = "".join(f"<li>{esc(item)}</li>" for item in article.get("tldr", []))

    bib_items = "".join(
        f'<li class="bib-item">'
        f'<a class="bib-link" href="{esc(res["url"])}" target="_blank" rel="noopener noreferrer">'
        f'<span class="bib-tier">{esc(tier_short_label(res.get("tier", "")))}</span>'
        f"<div>"
        f'<h3 class="bib-title">{esc(res["title"])} ↗</h3>'
        f'<p class="bib-meta">{esc(res.get("source", ""))} · {esc(res.get("year", ""))}</p>'
        f'<p class="bib-summary">{esc(res["summary"])}</p>'
        f"</div></a></li>"
        for res in article.get("resources", [])
    )

    opt_letters = ["A", "B", "C", "D", "E"]
    quiz_blocks = []
    for q_idx, q in enumerate(article.get("quiz", []), start=1):
        opts_html = "".join(
            f'<button type="button" class="quiz-opt">'
            f'<span class="quiz-opt__key" aria-hidden="true">{opt_letters[o_idx] if o_idx < len(opt_letters) else o_idx + 1}.</span>'
            f'<span>{esc(opt_text)}</span></button>'
            for o_idx, opt_text in enumerate(q["options"])
        )
        quiz_blocks.append(
            f'<div class="quiz-question" data-quiz-question data-answer="{int(q["answer"])}">'
            f'<p class="quiz-q-title"><span class="quiz-q-num">{q_idx:02d}.</span>{esc(q["question"])}</p>'
            f'<div class="quiz-options">{opts_html}</div>'
            f'<div class="quiz-explain" data-quiz-explain hidden>'
            f'<strong data-explain-prefix></strong>{esc(q["explanation"])}</div></div>'
        )

    toc_items = extract_article_toc(body_html)
    toc_links_html = "".join(
        f'<li><a class="toc-link{" is-active" if idx == 0 else ""}" href="#{esc(tid)}" data-toc-link>{esc(lbl)}</a></li>'
        for idx, (tid, lbl) in enumerate(toc_items)
    )

    pager_cards: List[str] = []
    if prev_article:
        pager_cards.append(
            f'<a class="pager-card" href="../{esc(prev_article["slug"])}/">'
            f'<span class="pager-card__dir">← 上一篇</span>'
            f'<strong class="pager-card__title">{esc(prev_article["title"])}</strong>'
            f'<span class="pager-card__meta">{esc(prev_article["category"])}</span>'
            f"</a>"
        )
    if next_article:
        pager_cards.append(
            f'<a class="pager-card pager-card--next" href="../{esc(next_article["slug"])}/">'
            f'<span class="pager-card__dir">继续阅读下一篇 →</span>'
            f'<strong class="pager-card__title">{esc(next_article["title"])}</strong>'
            f'<span class="pager-card__meta">{esc(next_article["category"])}</span>'
            f"</a>"
        )
    pager_html = (
        f'<nav class="article-pager" aria-label="继续阅读">{"".join(pager_cards)}</nav>'
        if pager_cards
        else ""
    )

    raw_html = (
        f"{head}<body>"
        f'<div class="reading-progress" aria-hidden="true"></div>'
        f'<a href="#article-content" class="skip-link visually-hidden">跳到文章正文</a>'
        f'<header class="gnav"><div class="wrap gnav__inner">'
        f'<a class="gnav__brand" href="../../index.html">'
        f'<span class="gnav__dot" aria-hidden="true"></span><span>‹ {esc(site["short_name"])}</span></a>'
        f'<p class="header-article-title">{esc(article["title"])}</p>'
        f'<div class="gnav__actions">'
        f'<nav class="gnav__links" aria-label="文章导航">'
        f'<a href="../../index.html#archive">全部期刊</a>'
        f"</nav>"
        f'<button type="button" class="theme-toggle" data-theme-toggle aria-label="切换深浅模式">{THEME_TOGGLE_LABELS}</button>'
        f"</div></div></header>"
        f'<main id="article-content" class="article-shell" tabindex="-1">'
        f'<aside class="article-toc" aria-label="本文大纲" data-article-toc>'
        f'<p class="article-toc__title">本文大纲</p>'
        f'<ol class="article-toc__list">{toc_links_html}</ol>'
        f"</aside>"
        f'<article class="article-main">'
        f'<div class="print-masthead" aria-hidden="true">'
        f'<strong>{esc(site["short_name"])} · 每日早报</strong>'
        f'<span>{esc(no_str)} · {esc(fmt_date_dot(article["date"]))} · {esc(site["name"])}</span>'
        f"</div>"
        f'<header class="article-header">'
        f'<p class="article-kicker">{esc(no_str)} · {esc(article["category"])}</p>'
        f'<h1 class="article-title">{esc(article["title"])}</h1>'
        f'<p class="article-subtitle">{esc(article["subtitle"])}</p>'
        f'<div class="article-meta">'
        f'<time datetime="{esc(article["date"])}">{esc(fmt_date_cn(article["date"]))}</time>'
        f'<span>约 {esc(rtime)} 分钟阅读</span>'
        f'<span>{esc(article.get("zpd_level", "ZPD 推荐"))}</span>'
        f'<button type="button" class="print-btn" data-print-article>打印早报</button>'
        f"</div></header>"
        f"{cover_figure_html}"
        f'<section class="tldr-box" aria-labelledby="tldr-heading">'
        f'<h2 class="tldr-kicker" id="tldr-heading">30 秒核心结论</h2>'
        f'<ol class="tldr-list">{tldr_items}</ol>'
        f'<p class="glossary-hint">阅读提示：正文带 <span class="glossary-hint__sample">蓝色虚线下划线</span> 的概念词均可点击展开大白话释义。</p>'
        f"</section>"
        f'<div class="prose">{body_html}</div>'
        # Quiz FIRST while insights are fresh!
        f'<section class="article-module" id="sec-quiz" aria-labelledby="quiz-heading" data-quiz data-article-title="{esc(article["title"])}">'
        f'<p class="module-kicker">随堂三题</p>'
        f'<div class="quiz-header">'
        f'<h2 class="module-title" id="quiz-heading">检验直觉</h2>'
        f'<span class="quiz-status" data-quiz-status>已完成 0 / {len(article.get("quiz", []))}</span>'
        f"</div>"
        f'<p class="module-desc">趁热用 1 分钟答完三道具体情境题，选完即现原理解析，并支持一键复制学习反馈。</p>'
        f'{"".join(quiz_blocks)}'
        f'<div class="quiz-summary" data-quiz-summary hidden>'
        f'<p class="quiz-summary__score" data-quiz-score></p>'
        f'<p class="quiz-summary__text" data-quiz-summary-text></p>'
        f'<div class="quiz-feedback-box">'
        f'<p class="quiz-feedback-box__preview" data-quiz-feedback-preview></p>'
        f'<div class="quiz-summary__actions">'
        f'<button type="button" class="btn-apple quiz-copy-btn" data-copy-quiz-feedback>复制今日学习反馈</button>'
        f'<button type="button" class="quiz-reset-btn" data-quiz-reset>重新作答</button>'
        f"</div>"
        f'<p class="quiz-feedback-box__hint">粘贴发给你的本地 AI 助手，即可写入学习记录并动态校准明早难度。</p>'
        f"</div>"
        f"</div></section>"
        # Verified References & Further Reading AFTER Quiz
        f'<section class="article-module" id="sec-resources" aria-labelledby="resources-heading">'
        f'<p class="module-kicker">延伸与溯源</p>'
        f'<h2 class="module-title" id="resources-heading">全网精选资料与一手文献</h2>'
        f'<p class="module-desc">全部外部链接均经核实，按阅读门槛标注「入门 / 进阶 / 论文」，点击在新窗口查阅。</p>'
        f'<ul class="bib-list">{bib_items}</ul></section>'
        f"{pager_html}"
        f"</article>"
        f'<div class="visually-hidden" aria-live="polite" data-live-announcer></div>'
        f"</main>"
        f"{render_colophon(site, '../../', js_filename)}"
    )
    return minify_html(raw_html)


def render_404(site: Dict[str, Any], inline_css: str, js_filename: str) -> str:
    base_url = site["base_url"].rstrip("/")
    head = render_head(
        title=f"页面未找到 | {site['name']}",
        description="你访问的页面可能已经移动或不存在。",
        canonical_url=f"{base_url}/404.html",
        asset_prefix="/",
        inline_css=inline_css,
        site=site,
    )
    raw = (
        f"{head}<body>"
        f'<header class="gnav"><div class="wrap gnav__inner">'
        f'<a class="gnav__brand" href="/"><span class="gnav__dot" aria-hidden="true"></span><span>‹ {esc(site["short_name"])}</span></a>'
        f'<div class="gnav__actions">'
        f'<button type="button" class="theme-toggle" data-theme-toggle aria-label="切换深浅模式">{THEME_TOGGLE_LABELS}</button>'
        f"</div></div></header>"
        f'<main class="not-found-main"><p class="not-found-code">404</p>'
        f'<h1 class="not-found-title">这页超出了已知的认知边界</h1>'
        f'<p class="not-found-desc">你访问的链接可能拼写有误，或者该期文章尚未发布。回到首页看看最新一期吧。</p>'
        f'<a class="btn-apple" href="/">返回首页</a></main>'
        f"{render_colophon(site, '/', js_filename)}"
    )
    return minify_html(raw)


# ============================================================================
# Feeds, GEO, Sitemap & Robots
# ============================================================================
def build_llms_txt(site: Dict[str, Any], articles: List[Tuple[Dict[str, Any], Path]]) -> str:
    base_url = site["base_url"].rstrip("/")
    cats = " / ".join(dict.fromkeys(a["category"] for a, _ in articles))
    lines = [
        f"# {site['name']}",
        "",
        f"> {site['description']}",
        "",
        f"- **Site URL**: {base_url}/",
        f"- **Full Text Corpus**: {base_url}/llms-full.txt",
        f"- **JSON Index**: {base_url}/articles.json",
        f"- **RSS Feed**: {base_url}/rss.xml",
        f"- **Categories**: {cats}",
        "",
        "## Published Issues",
        "",
    ]
    for a, _ in articles:
        slug = a["slug"]
        terms = "、".join(a.get("glossary", {}).keys())
        lines.append(
            f"- **Issue #{int(a.get('issue', 1)):03d} ({a['date']} · {a['category']})** — "
            f"[{a['title']}]({base_url}/articles/{slug}/) "
            f"([Markdown]({base_url}/articles/{slug}/index.md)): "
            f"{a['hook']} 关键概念：{terms}。"
        )
    return "\n".join(lines) + "\n"


def build_llms_full_txt(
    site: Dict[str, Any],
    articles: List[Tuple[Dict[str, Any], Path]],
    markdown_docs: Dict[str, str],
) -> str:
    base_url = site["base_url"].rstrip("/")
    header = [
        f"# {site['name']} — Complete Full-Text Corpus",
        "",
        f"> {site['description']}",
        f"> Source: {base_url}/ | Index: {base_url}/llms.txt | Total Issues: {len(articles)}",
        "",
        "================================================================================",
        "",
    ]
    sections = [markdown_docs[a["slug"]].strip() for a, _ in articles]
    return (
        "\n".join(header)
        + "\n\n================================================================================\n\n".join(sections)
        + "\n"
    )


def build_articles_json(site: Dict[str, Any], articles: List[Tuple[Dict[str, Any], Path]]) -> str:
    base_url = site["base_url"].rstrip("/")
    items = []
    for a, adir in articles:
        body_md = (adir / "body.md").read_text(encoding="utf-8")
        items.append(
            {
                "issue": a.get("issue"),
                "slug": a["slug"],
                "title": a["title"],
                "subtitle": a["subtitle"],
                "date": a["date"],
                "category": a["category"],
                "tags": a.get("tags", []),
                "reading_time": resolve_reading_time(a, body_md),
                "zpd_level": a.get("zpd_level", ""),
                "hook": a["hook"],
                "url": f"{base_url}/articles/{a['slug']}/",
                "markdown_url": f"{base_url}/articles/{a['slug']}/index.md",
                "path": f"articles/{a['slug']}/",
                "cover": f"articles/{a['slug']}/{a['cover']['src']}" if has_valid_cover(a, adir) else "",
                "resource_urls": [r["url"] for r in a.get("resources", [])],
            }
        )
    payload = {
        "site": {
            "name": site["name"],
            "tagline": site["tagline"],
            "base_url": base_url,
            "llms_txt": f"{base_url}/llms.txt",
            "llms_full_txt": f"{base_url}/llms-full.txt",
            "updated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        "count": len(items),
        "articles": items,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def to_rfc2822(date_str: str) -> str:
    dt = datetime.datetime.strptime(date_str, "%Y-%m-%d").replace(
        hour=9, minute=0, second=0, tzinfo=datetime.timezone(datetime.timedelta(hours=8))
    )
    return email.utils.format_datetime(dt)


def build_rss(site: Dict[str, Any], articles: List[Tuple[Dict[str, Any], Path]]) -> str:
    base_url = site["base_url"].rstrip("/")
    items_xml: List[str] = []
    for a, _ in articles:
        link = f"{base_url}/articles/{a['slug']}/"
        tldr_summary = " ".join(a.get("tldr", [])[:2])
        desc = f"{a['subtitle']} — {a['hook']} {tldr_summary}".strip()
        cats = [a["category"]] + [t for t in a.get("tags", []) if t != a["category"]]
        cat_tags = "\n      ".join(f"<category>{esc(c)}</category>" for c in cats)
        items_xml.append(
            f"""    <item>
      <title>{esc(a['title'])}</title>
      <link>{esc(link)}</link>
      <guid isPermaLink="true">{esc(link)}</guid>
      <pubDate>{esc(to_rfc2822(a['date']))}</pubDate>
      {cat_tags}
      <description>{esc(desc)}</description>
    </item>"""
        )

    last_build = (
        to_rfc2822(articles[0][0]["date"])
        if articles
        else email.utils.format_datetime(datetime.datetime.now(datetime.timezone.utc))
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{esc(site['name'])}</title>
    <link>{esc(base_url)}/</link>
    <atom:link href="{esc(base_url)}/rss.xml" rel="self" type="application/rss+xml"/>
    <description>{esc(site['description'])}</description>
    <language>{esc(site.get('language', 'zh-CN'))}</language>
    <lastBuildDate>{esc(last_build)}</lastBuildDate>
{chr(10).join(items_xml)}
  </channel>
</rss>
"""


def build_sitemap(site: Dict[str, Any], articles: List[Tuple[Dict[str, Any], Path]]) -> str:
    base_url = site["base_url"].rstrip("/")
    latest_date = articles[0][0]["date"] if articles else datetime.date.today().isoformat()
    urls = [
        f"""  <url>
    <loc>{esc(base_url)}/</loc>
    <lastmod>{esc(latest_date)}</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>"""
    ]
    for a, _ in articles:
        urls.append(
            f"""  <url>
    <loc>{esc(base_url)}/articles/{esc(a['slug'])}/</loc>
    <lastmod>{esc(a['date'])}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.9</priority>
  </url>"""
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )


def build_robots(site: Dict[str, Any]) -> str:
    base_url = site["base_url"].rstrip("/")
    return (
        "User-agent: *\nAllow: /\n\n"
        f"Sitemap: {base_url}/sitemap.xml\n"
        f"# LLMs-Txt: {base_url}/llms.txt\n"
    )


def build_site(output_dir: Path = DIST_DIR, articles_dir: Path = CONTENT_DIR) -> Dict[str, Any]:
    site = load_site()
    articles = load_articles(articles_dir)

    raw_css = (TEMPLATES_DIR / "styles.css").read_text(encoding="utf-8")
    css_home = extract_page_css(raw_css, "home")
    css_article = extract_page_css(raw_css, "article")
    css_404 = extract_page_css(raw_css, "404")

    raw_js = (TEMPLATES_DIR / "app.js").read_text(encoding="utf-8")
    min_js = minify_js(raw_js)
    js_hash = hashlib.sha256(min_js.encode("utf-8")).hexdigest()[:8]
    js_filename = f"app.{js_hash}.js"

    if output_dir.exists():
        shutil.rmtree(output_dir)
    (output_dir / "assets").mkdir(parents=True, exist_ok=True)

    (output_dir / "assets" / js_filename).write_text(min_js, encoding="utf-8")
    (output_dir / "assets" / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")

    markdown_docs: Dict[str, str] = {}
    for idx, (meta, folder) in enumerate(articles):
        slug = meta["slug"]
        out_article_dir = output_dir / "articles" / slug
        out_article_dir.mkdir(parents=True, exist_ok=True)
        src_assets = folder / "assets"
        if src_assets.is_dir():
            out_assets = out_article_dir / "assets"
            out_assets.mkdir(parents=True, exist_ok=True)
            for asset in src_assets.iterdir():
                if not asset.is_file() or asset.name.startswith(".") or asset.suffix == ".b64":
                    continue
                if asset.suffix.lower() == ".svg":
                    (out_assets / asset.name).write_text(
                        namespace_and_minify_svg(asset.read_text(encoding="utf-8"), f"svg-{asset.stem}"),
                        encoding="utf-8",
                    )
                else:
                    shutil.copy2(asset, out_assets / asset.name)

        prev_art = articles[idx - 1][0] if idx > 0 else None
        next_art = articles[idx + 1][0] if idx + 1 < len(articles) else None
        html_doc = render_article(site, meta, folder, css_article, js_filename, prev_art, next_art)
        (out_article_dir / "index.html").write_text(html_doc, encoding="utf-8")

        md_doc = build_article_markdown_doc(site, meta, folder)
        markdown_docs[slug] = md_doc
        (out_article_dir / "index.md").write_text(md_doc, encoding="utf-8")

    (output_dir / "index.html").write_text(
        render_index(site, articles, css_home, js_filename), encoding="utf-8"
    )
    (output_dir / "404.html").write_text(
        render_404(site, css_404, js_filename), encoding="utf-8"
    )
    (output_dir / "articles.json").write_text(build_articles_json(site, articles), encoding="utf-8")
    (output_dir / "rss.xml").write_text(build_rss(site, articles), encoding="utf-8")
    (output_dir / "sitemap.xml").write_text(build_sitemap(site, articles), encoding="utf-8")
    (output_dir / "robots.txt").write_text(build_robots(site), encoding="utf-8")
    (output_dir / "llms.txt").write_text(build_llms_txt(site, articles), encoding="utf-8")
    (output_dir / "llms-full.txt").write_text(
        build_llms_full_txt(site, articles, markdown_docs), encoding="utf-8"
    )

    return {
        "articles": len(articles),
        "output_dir": str(output_dir),
        "css_home_bytes": len(css_home.encode("utf-8")),
        "css_article_bytes": len(css_article.encode("utf-8")),
        "js_file": js_filename,
        "js_bytes": len(min_js.encode("utf-8")),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Cognitive Horizon static reading site")
    parser.add_argument("--output-dir", default="", help="Optional custom output directory (default: ./dist)")
    parser.add_argument("--articles-dir", default="", help="Optional custom articles directory (default: ./content/articles)")
    args = parser.parse_args()
    out = Path(args.output_dir).resolve() if args.output_dir else DIST_DIR
    arts = Path(args.articles_dir).resolve() if args.articles_dir else CONTENT_DIR
    result = build_site(output_dir=out, articles_dir=arts)
    print(
        f"[build] Built {result['articles']} article(s) into {result['output_dir']} "
        f"(inline CSS home={result['css_home_bytes']}B, article={result['css_article_bytes']}B, "
        f"{result['js_file']}={result['js_bytes']}B)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
