#!/usr/bin/env python3
"""Daily publishing helper for Cognitive Horizon Local Reader.

Subcommands:
  scaffold  Create a new article folder with validated unique slug and template files.
  validate  Check all (or one) article's required fields, links, assets, glossary, and optionally run build.py.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = ROOT / "content" / "articles"
SLUG_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*$")

BUILTIN_MICROLABS = {"clone-sim", "littles-law", "motion-rhythm", "roofline-sim", "mdl-sim"}
RASTER_COVER_EXTS = {".webp", ".avif", ".png", ".jpg", ".jpeg"}

SVG_BANNED_NAMED_COLORS = {
    "aqua", "black", "blue", "chartreuse", "coral", "cyan", "deeppink",
    "deepskyblue", "dodgerblue", "fuchsia", "gold", "gray", "green", "grey",
    "hotpink", "indigo", "lime", "magenta", "maroon", "navy", "olive",
    "orange", "pink", "purple", "red", "silver", "springgreen", "teal",
    "violet", "yellow",
}


def validate_diagram_svg(svg_path: Path, slug: str, fig_key: str) -> List[str]:
    """Enforce editorial dual-theme infographic standards on body diagram SVGs."""
    errs: List[str] = []
    label = f"{slug}: figure '{fig_key}' ({svg_path.name})"
    svg_text = svg_path.read_text(encoding="utf-8")

    try:
        root = ET.fromstring(svg_text)
    except ET.ParseError as exc:
        return [f"{label}: invalid SVG XML: {exc}"]

    if not root.tag.endswith("svg"):
        errs.append(f"{label}: root element must be <svg>")

    # 1. Require wide editorial viewBox (>= 640px wide)
    vb = (root.attrib.get("viewBox") or "").strip()
    vb_parts = re.split(r"[\s,]+", vb) if vb else []
    if len(vb_parts) != 4:
        errs.append(
            f"{label}: missing valid viewBox='minX minY width height' (recommended wide canvas e.g. '0 0 880 468')"
        )
    else:
        try:
            vb_w = float(vb_parts[2])
            vb_h = float(vb_parts[3])
            if vb_w < 640 or vb_h <= 0:
                errs.append(
                    f"{label}: viewBox width {vb_w:g} is too narrow (< 640); use a wide editorial canvas (recommended 840–920 x 380–540, e.g. '0 0 880 468')"
                )
        except ValueError:
            errs.append(f"{label}: non-numeric viewBox '{vb}'")

    # 2. Require dual-theme semantic CSS variables
    has_ink = "var(--ink" in svg_text
    has_surface = ("var(--surface" in svg_text) or ("var(--bg" in svg_text)
    if not (has_ink and has_surface):
        errs.append(
            f"{label}: must use dual-theme semantic variables (both var(--ink...) and var(--surface...)/var(--bg...)) so light & dark modes render cleanly"
        )

    # 3. Ban cyber glow / drop-shadow filters
    if re.search(r"<\s*filter\b|\bfeGaussianBlur\b|\bfeDropShadow\b", svg_text, re.IGNORECASE):
        errs.append(
            f"{label}: <filter>/feGaussianBlur/feDropShadow glow effects are forbidden in editorial infographics"
        )

    # 4. Ban bare non-white hardcoded colors (var(--token, #fallback) is allowed and stripped first)
    no_comments = re.sub(r"<!--[\s\S]*?-->", "", svg_text)
    stripped = re.sub(r"var\(\s*--[a-zA-Z0-9_-]+(?:\s*,\s*[^)]+)?\)", "__VAR__", no_comments)

    color_values: List[str] = []
    for m in re.finditer(r'\b(?:fill|stroke|stop-color|color)\s*=\s*["\']([^"\']+)["\']', stripped, re.IGNORECASE):
        color_values.append(m.group(1))
    for m in re.finditer(r"\b(?:fill|stroke|stop-color|color|background|background-color)\s*:\s*([^;}\"']+)", stripped, re.IGNORECASE):
        color_values.append(m.group(1))

    offending: List[str] = []
    for raw_val in color_values:
        val = raw_val.strip()
        low = val.lower()
        if not low or low in ("__var__", "none", "transparent", "currentcolor", "inherit", "initial", "unset", "#fff", "#ffffff", "white"):
            continue
        if low.startswith("url(#"):
            continue
        for hm in re.finditer(r"#[0-9a-f]{3,8}\b", low):
            hx = hm.group(0)
            if hx not in ("#fff", "#ffffff"):
                offending.append(hx)
        for fm in re.finditer(r"\b(?:rgba?|hsla?)\([^)]*\)", low):
            offending.append(fm.group(0))
        for tok in re.findall(r"[a-z]+", low):
            if tok in SVG_BANNED_NAMED_COLORS:
                offending.append(tok)

    if offending:
        uniq = ", ".join(dict.fromkeys(offending))
        errs.append(
            f"{label}: bare hardcoded color(s) [{uniq}] are forbidden; use semantic tokens like var(--surface), var(--surface-soft), var(--accent-soft), var(--indigo-soft), var(--sage-soft), var(--ochre-soft), var(--ink), or var(--accent) (only #FFFFFF is allowed for text inside solid nodes)"
        )

    return errs

REQUIRED_FIELDS = (
    "issue",
    "slug",
    "title",
    "subtitle",
    "date",
    "category",
    "hook",
    "tldr",
    "resources",
    "quiz",
)


def validate_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def validate_article_dir(folder: Path) -> List[str]:
    errors: List[str] = []
    meta_path = folder / "article.json"
    body_path = folder / "body.md"

    if not meta_path.is_file():
        return [f"{folder.name}: missing article.json"]
    if not body_path.is_file():
        return [f"{folder.name}: missing body.md"]

    try:
        meta: Dict[str, Any] = json.loads(meta_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"{folder.name}: invalid JSON in article.json: {exc}"]

    for field in REQUIRED_FIELDS:
        val = meta.get(field)
        if val is None or val == "" or val == []:
            errors.append(f"{folder.name}: missing or empty required field '{field}'")

    slug = meta.get("slug", "")
    if slug != folder.name:
        errors.append(
            f"{folder.name}: slug '{slug}' does not match directory name '{folder.name}'"
        )
    if not SLUG_RE.match(slug):
        errors.append(
            f"{folder.name}: slug '{slug}' must match YYYY-MM-DD-kebab-case"
        )

    # Validate date
    date_str = meta.get("date", "")
    try:
        datetime.date.fromisoformat(date_str)
    except ValueError:
        errors.append(f"{folder.name}: invalid ISO date '{date_str}'")

    # Validate optional cover asset (raster only; strictly reject hand-drawn .svg covers!)
    cover = meta.get("cover")
    if cover is not None and cover != {}:
        if not isinstance(cover, dict):
            errors.append(f"{folder.name}: cover must be an object or null")
        else:
            cover_src = str(cover.get("src") or "").strip()
            if cover_src:
                cpath = folder / cover_src
                if cpath.suffix.lower() == ".svg":
                    errors.append(
                        f"{folder.name}: SVG is not allowed for cover.src ('{cover_src}'); use a real raster image (.webp/.avif/.png/.jpg) or omit cover (cover: null) for pure-typography mode"
                    )
                elif cpath.suffix.lower() not in RASTER_COVER_EXTS:
                    errors.append(
                        f"{folder.name}: unsupported cover format '{cover_src}'; use .webp/.avif/.png/.jpg or omit cover"
                    )
                elif not cpath.is_file():
                    errors.append(f"{folder.name}: cover file not found ({cover_src})")
                elif cpath.stat().st_size == 0:
                    errors.append(f"{folder.name}: cover file is empty ({cover_src})")
            cover_small = str(cover.get("src_small") or "").strip()
            if cover_small:
                spath = folder / cover_small
                if spath.suffix.lower() == ".svg":
                    errors.append(
                        f"{folder.name}: SVG is not allowed for cover.src_small ('{cover_small}')"
                    )
                elif spath.suffix.lower() not in RASTER_COVER_EXTS:
                    errors.append(
                        f"{folder.name}: unsupported cover.src_small format '{cover_small}'; use .webp/.avif/.png/.jpg"
                    )
                elif not spath.is_file():
                    errors.append(f"{folder.name}: cover src_small file not found ({cover_small})")
                elif spath.stat().st_size == 0:
                    errors.append(f"{folder.name}: cover src_small file is empty ({cover_small})")

    # Validate figure assets & editorial SVG quality gate
    figures = meta.get("figures", {})
    if isinstance(figures, dict):
        for key, fig in figures.items():
            fsrc = fig.get("src", "")
            fpath = folder / fsrc
            if not fsrc or not fpath.is_file():
                errors.append(f"{folder.name}: figure '{key}' file not found ({fsrc})")
            elif fpath.suffix.lower() == ".svg":
                errors.extend(validate_diagram_svg(fpath, folder.name, key))

    # Validate resources & reference URLs
    resources = meta.get("resources", [])
    if not isinstance(resources, list) or len(resources) == 0:
        errors.append(f"{folder.name}: must include at least one reference resource")
    else:
        for idx, res in enumerate(resources, start=1):
            url = res.get("url", "")
            if not validate_url(url):
                errors.append(
                    f"{folder.name}: resource #{idx} has invalid URL '{url}'"
                )
            if not res.get("title") or not res.get("summary"):
                errors.append(
                    f"{folder.name}: resource #{idx} missing title or summary"
                )

    # Validate quiz
    quiz = meta.get("quiz", [])
    if not isinstance(quiz, list) or len(quiz) < 1:
        errors.append(f"{folder.name}: quiz must contain at least 1 question")
    else:
        for idx, q in enumerate(quiz, start=1):
            opts = q.get("options", [])
            ans = q.get("answer")
            if not isinstance(opts, list) or len(opts) < 2:
                errors.append(f"{folder.name}: quiz #{idx} needs at least 2 options")
            elif not isinstance(ans, int) or not (0 <= ans < len(opts)):
                errors.append(f"{folder.name}: quiz #{idx} answer index out of range")
            if not q.get("explanation"):
                errors.append(f"{folder.name}: quiz #{idx} missing explanation")

    # Validate body references (glossary, figures, microlabs)
    body = body_path.read_text(encoding="utf-8")
    glossary = meta.get("glossary", {})
    for match in re.finditer(r"\[\[([^\]]+)\]\]", body):
        raw = match.group(1).strip()
        key = raw.split("|", 1)[0].strip()
        if key not in glossary:
            errors.append(
                f"{folder.name}: body references glossary term '[[{raw}]]' not defined in article.json"
            )
    for match in re.finditer(r"::figure\[([^\]]+)\]", body):
        fkey = match.group(1).strip()
        if fkey not in figures:
            errors.append(
                f"{folder.name}: body references '::figure[{fkey}]' not defined in article.json"
            )
    custom_labs = meta.get("microlabs", {}) if isinstance(meta.get("microlabs"), dict) else {}
    for match in re.finditer(r"::microlab\[([^\]]+)\]", body):
        lkey = match.group(1).strip()
        if lkey not in BUILTIN_MICROLABS and lkey not in custom_labs:
            errors.append(
                f"{folder.name}: body references '::microlab[{lkey}]' not built-in or defined in article.json['microlabs']"
            )

    return errors


def next_issue_number(articles_dir: Path = CONTENT_DIR) -> int:
    highest = 0
    if articles_dir.is_dir():
        for folder in articles_dir.iterdir():
            meta_file = folder / "article.json"
            if meta_file.is_file():
                try:
                    data = json.loads(meta_file.read_text(encoding="utf-8"))
                    highest = max(highest, int(data.get("issue", 0)))
                except Exception:
                    pass
    return highest + 1


def cmd_scaffold(args: argparse.Namespace) -> int:
    articles_dir = Path(args.articles_dir).resolve() if args.articles_dir else CONTENT_DIR
    articles_dir.mkdir(parents=True, exist_ok=True)
    slug = args.slug.strip()
    if not SLUG_RE.match(slug):
        print(
            f"[error] Slug '{slug}' must follow YYYY-MM-DD-kebab-case (e.g. 2026-12-24-cognitive-bias).",
            file=sys.stderr,
        )
        return 1

    target = articles_dir / slug
    if target.exists():
        print(f"[error] Slug '{slug}' already exists at {target}", file=sys.stderr)
        return 1

    date_str = slug[:10]
    try:
        datetime.date.fromisoformat(date_str)
    except ValueError:
        print(f"[error] Slug prefix '{date_str}' is not a valid date.", file=sys.stderr)
        return 1

    issue_num = next_issue_number(articles_dir)
    (target / "assets").mkdir(parents=True, exist_ok=False)

    template_meta = {
        "issue": issue_num,
        "slug": slug,
        "title": args.title,
        "subtitle": args.subtitle or "一句副标题补充核心反直觉问题",
        "date": date_str,
        "category": args.category,
        "tags": ["认知扩展"],
        "reading_time": "auto",
        "zpd_level": "认知进阶 · ZPD Lv.2",
        "zpd_note": "按主题深度自然讲透的跨学科入门长文",
        "hook": "用一两句吊胃口的反直觉问题吸引读者点开。",
        "tldr": [
            "核心结论 1（大白话）",
            "核心结论 2（机制解释）",
            "核心结论 3（可带走的思维工具）",
        ],
        "cover": None,
        "figures": {},
        "microlabs": {},
        "glossary": {
            "示例概念": {
                "en": "Example Term",
                "short": "一句话大白话定义。",
                "detail": "用一个生活例子把概念讲透。",
            }
        },
        "faq": [
            {
                "question": "核心反直觉问题是什么？",
                "answer": "用两三句精准可引用的话直接作答。",
            }
        ],
        "resources": [
            {
                "tier": "原始论文",
                "title": "请替换为真实核实过的来源标题",
                "source": "期刊或媒体名",
                "year": int(date_str[:4]),
                "url": "https://example.org/replace-with-verified-url",
                "summary": "一句话说明为什么值得读。",
            }
        ],
        "quiz": [
            {
                "question": "第 1 题题干",
                "options": ["选项 A", "选项 B", "选项 C"],
                "answer": 0,
                "explanation": "通俗原理解析。",
            }
        ],
    }

    (target / "article.json").write_text(
        json.dumps(template_meta, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (target / "body.md").write_text(
        "从这里开始用生活故事开场，引用词条请使用 [[示例概念]]。\n\n## 一、核心反直觉\n\n正文内容……\n",
        encoding="utf-8",
    )
    print(f"[ok] Created Issue #{issue_num:03d} scaffold at {target}")
    print("Next steps:")
    print(f"  1. Optional cover: add a real raster image (.webp/.png/.jpg) or keep cover: null for pure-typography mode (never use .svg for cover)")
    print(f"  2. Add inline conceptual SVG diagrams to {target / 'assets'} and edit article.json & body.md")
    print(f"  3. Run: python3 scripts/new_article.py validate --slug {slug} --build")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    articles_dir = Path(args.articles_dir).resolve() if args.articles_dir else CONTENT_DIR
    if not articles_dir.is_dir():
        print(f"[error] articles directory not found: {articles_dir}", file=sys.stderr)
        return 1

    if args.slug:
        folders = [articles_dir / args.slug]
        if not folders[0].is_dir():
            print(f"[error] Article folder not found: {folders[0]}", file=sys.stderr)
            return 1
    else:
        folders = sorted(
            p for p in articles_dir.iterdir() if p.is_dir() and not p.name.startswith(".")
        )

    all_errors: List[str] = []
    seen_slugs = set()
    for folder in folders:
        errs = validate_article_dir(folder)
        all_errors.extend(errs)
        meta_path = folder / "article.json"
        if meta_path.is_file():
            try:
                slug = json.loads(meta_path.read_text(encoding="utf-8")).get("slug")
                if slug in seen_slugs:
                    all_errors.append(f"Duplicate slug detected: {slug}")
                seen_slugs.add(slug)
            except Exception:
                pass

    if all_errors:
        print("[fail] Validation failed:", file=sys.stderr)
        for err in all_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"[ok] Validated {len(folders)} article(s) with 0 errors.")

    if args.build:
        sys.path.insert(0, str(ROOT / "scripts"))
        import build as site_builder

        out_dir = Path(args.output_dir).resolve() if args.output_dir else site_builder.DIST_DIR
        result = site_builder.build_site(output_dir=out_dir, articles_dir=articles_dir)
        print(
            f"[ok] Built {result['articles']} article(s) into {result['output_dir']}"
        )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Daily article scaffold, validator, and build trigger for Cognitive Horizon Local Reader"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_scaffold = sub.add_parser("scaffold", help="Create a new daily article directory")
    p_scaffold.add_argument("--slug", required=True, help="YYYY-MM-DD-kebab-slug")
    p_scaffold.add_argument("--title", required=True, help="Article title")
    p_scaffold.add_argument("--subtitle", default="", help="Optional subtitle")
    p_scaffold.add_argument(
        "--category",
        default="博弈与决策",
        help="Article category (e.g. 博弈与决策 / AI 与系统 / 视觉与心理 / 跨界思维)",
    )
    p_scaffold.add_argument(
        "--articles-dir",
        default="",
        help="Optional custom articles directory (default: ./content/articles)",
    )
    p_scaffold.set_defaults(func=cmd_scaffold)

    p_val = sub.add_parser(
        "validate", help="Validate article metadata, links, assets, and optionally build"
    )
    p_val.add_argument("--slug", default="", help="Validate a single slug (default: all)")
    p_val.add_argument(
        "--build",
        action="store_true",
        help="Run scripts/build.py automatically after passing validation",
    )
    p_val.add_argument(
        "--output-dir",
        default="",
        help="Optional custom build output directory (default: ./dist)",
    )
    p_val.add_argument(
        "--articles-dir",
        default="",
        help="Optional custom articles directory (default: ./content/articles)",
    )
    p_val.set_defaults(func=cmd_validate)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
