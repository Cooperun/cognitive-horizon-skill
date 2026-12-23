---
name: cognitive-horizon
description: Privacy-first local & desktop AI cognitive expansion skill with a zero-dependency Python 3 static reading site engine, zero-manual-JSON interactive onboarding, and automatic session/memory scanning. Compatible with international and domestic mainstream AI agents including Claude Code, Codex, Cursor, Trae, WorkBuddy, 豆包工作, OpenClaw, Qoder, and Kimi. Automatically builds a sanitized cognitive profile in one conversational turn, writes adaptive-depth illustrated issues into content/articles/, compiles a lightweight personal magazine homepage and flagship article reader with inline glossary annotations, interactive micro-labs, 3-question feedback quiz, and A4 print layout via pure Python 3 stdlib.
---

# Cognitive Horizon — Local Daily Cognitive Reading Site Skill

Turn your local AI agent into a **zero-config, privacy-first daily cognitive curator & personal magazine publisher** that breaks through the *"don't know what you don't know"* blind spot — delivering an illustrated, depth-adaptive personal reading site every morning tailored to your **Zone of Proximal Development (ZPD)**.

This repository ships with a **complete, zero-dependency Python 3 static site generator** (`scripts/build.py` + `scripts/new_article.py` + `templates/styles.css` + `templates/app.js`). `content/articles/` starts **100% empty** so the user's own Issue #001 is always the very first article on their site. A read-only format reference lives in `examples/sample-article/` — **NEVER copy or publish `examples/sample-article/` into `content/articles/`!** **Zero `npm`, zero `pip`, zero external CDN dependencies** — pure Python 3.9+ stdlib builds a lightweight Apple Newsroom personal homepage and flagship article reader in ~0.1 seconds.

---

## Phase 0: First-Run Interactive Onboarding (Zero Manual JSON)

When `profile.json` does **not** exist yet, **NEVER ask the user to manually copy, create, or edit any JSON file.**

Instead, initiate **at most 1 short, natural conversational turn** asking just three tiny things:

1. **Automatic Read-Only Scan Permission (自动扫描授权)**:
   - Ask whether the user allows read-only scanning of their recent AI session titles/topic summaries (across Claude Code, Codex, Cursor, Trae, WorkBuddy, OpenClaw, Qoder, etc.) plus optional workspace `README.md` or note headings.
   - **Memory-Native Agent Fallback**: For conversational agents built primarily around built-in memory without local folder scanning access (such as 豆包工作 or Kimi), Phase 0 seamlessly falls back to initializing from the agent's built-in memory + this single 1-turn Q&A — zero extra setup needed.
   - Proactively state the hard privacy denylist up front: **never** read `.env*`, API keys/tokens, `~/.ssh`, `~/.aws`, passwords, or any private folder the user excludes.
2. **Optional Zero-Foundation New Domain (零基础新领域，可选)**:
   - Ask if there is any brand-new field they have been wanting to learn *"from scratch without knowing where to start"* (completely optional — replying "none / you decide" is fine).
3. **Personal Site Name, Reading Style & Daily Time (站名与阅读偏好)**:
   - Confirm preferred daily time (default `09:00`), tone (relaxed beginner-friendly magazine storytelling vs. slightly deeper technical intuition), and optional personal site name (default `我的认知边界`).

### What Happens Immediately After the User's 1-Sentence Reply
Even if the user simply replies *"Sure, go ahead and scan"* (「可以，你帮我扫」):
1. Perform the authorized read-only scan of recent local AI session topics and optional workspace headings;
2. Distill findings strictly in memory into **3–5 completely sanitized, abstract disciplinary concepts**;
3. **Automatically generate and write `profile.json`**, update `site.json` fields `name`, `short_name`, and `tagline` (note: the schema key is `name`, **NOT** `title`), and initialize `learning-log.md` — zero manual editing required;
4. Show the user a concise **3-line human-readable summary** of the cognitive profile just created;
5. Immediately author their first bespoke issue under `content/articles/<YYYY-MM-DD-slug>/`, compile the full multi-issue site with `python3 scripts/new_article.py validate --build`, give them the 1-line local preview command (`python3 -m http.server -d dist 8787` → `http://127.0.0.1:8787/`), and offer to help set up a daily `09:00` local schedule if desired.

---

## Phase 1: Daily Incremental Local Session Scanning & Privacy Redlines

Treat `profile.json` as the **agent's own persistent local memory**, never as a static file the user has to maintain by hand.

### Automatic Incremental Session Radar
On every subsequent daily run:
1. Check `local_radar.session_radar.last_scanned_at` in `profile.json`;
2. Automatically perform a read-only incremental scan of **new local AI session titles/summaries** and authorized `README.md`/note headings created since the last issue;
3. Refresh the agent's local concept focus in `profile.json` and update `last_scanned_at`;
4. Combine refreshed signals with `learning-log.md`, existing folders under `content/articles/`, and any pasted quiz feedback from the previous issue.

### Hard Privacy Guardrails (Privacy Stays Local)
- **Read-Only High-Level Signals Only**: Scan only session titles/topic summaries, `README.md` overviews, and note headings within authorized scope. Never ingest full private source implementations, diaries, or raw chat transcripts.
- **Absolute Denylist (Never Read)**: `.env`, `.env.*`, `*.pem`, `*.key`, `*secret*`, `*token*`, `~/.ssh`, `~/.aws`, `~/.gnupg`, keychains, browser profiles, private finance/medical folders, and any user-excluded paths in `local_radar.denylist`.
- **Mandatory In-Memory Sanitization**: Before issuing any web search query or writing a single line of an article, compress local clues into **3–5 abstract domain concepts** (e.g., *"non-transitive games"*, *"memory bandwidth wall"*, *"minimum description length"*). **Zero** private project names, local file paths, client/company names, verbatim personal notes, or credentials may ever leak into search queries, `article.json`, `body.md`, `dist/`, or logs.

---

## Phase 2: 70/30 ZPD Topic Curation & Anti-Duplication

Select **one** fresh topic per issue:

- **70% Mainline Expansion**: Connect a freshly distilled local session concept — or the next step in `zero_foundation_tracks` for beginners learning a brand-new field (Week 1 everyday analogies → Week 2 visual structure → Week 3–4 real cases) — to a deeper first-principles model sitting just half a step above current familiarity.
- **30% Serendipitous Cross-Domain Discovery**: Deliberately introduce an unexpected, high-leverage mental model from a distant field (evolutionary biology, film editing, queueing theory, information theory, behavioral economics) to create a genuine *"aha"* encounter.
- **Zero Duplication**: Cross-check `learning-log.md` and `content/articles/` so no slug or core mental model is repeated.
- **Quiz Feedback Calibration**:
  - Previous self-check `0–1/3`: slow down slightly, increase everyday metaphors and inline glossary scaffolding;
  - Previous self-check `2/3`: maintain current ZPD stride;
  - Previous self-check `3/3`: elevate cross-domain transfer and primary literature depth.

---

## Phase 3: Verified Research, Article Authoring & Zero-Dependency Build

**MANDATORY RULE — NEVER hand-write ad-hoc HTML pages, custom CSS layouts, or rewrite quiz/glossary JS from scratch!** Always author structured content into `content/articles/<YYYY-MM-DD-slug>/` and let `scripts/new_article.py validate --build` compile the full site using the built-in `templates/styles.css` and `templates/app.js` engine. (Only cloud-only conversational agents without local file/Python execution may fall back to clean Markdown output.)

### 1. Mandatory Live Source Verification
- Verify every cited paper, DOI, book, and explainer online before citing (**zero fabricated URLs/DOIs**).
- Include **5–8 verified links** in `article.json["resources"]`, tiered as `小白入门` / `进阶深挖` / `原始论文` (or `Intro` / `Deep Dive` / `Paper`).

### 2. Scaffold & Author into `content/articles/<YYYY-MM-DD-slug>/`
> **Strict Isolation Rule**: `examples/sample-article/` is a **read-only schema & craft reference** so you can inspect how `article.json`, `body.md`, inline SVGs, and interactive micro-labs are structured. **NEVER copy, move, or publish `examples/sample-article/` into `content/articles/`** — `content/articles/` belongs exclusively to the user's own issues starting cleanly from `Issue #001`.

Initialize the new issue folder (auto-increments `issue` number starting from `#001` and checks slug uniqueness):

```bash
python3 scripts/new_article.py scaffold \
  --slug 2026-12-24-your-topic \
  --title "吸引普通人读下去的主标题" \
  --subtitle "一句反直觉副标题" \
  --category "博弈与决策"
```

Fill three clean artifacts inside `content/articles/<YYYY-MM-DD-slug>/`:

1. **`article.json`**:
   - Metadata: `issue`, `slug`, `title`, `subtitle`, `date`, `category`, `tags`, `reading_time` (set to `"auto"` so `build.py` dynamically estimates reading minutes from the finished word count!), `zpd_level`, `zpd_note`, `hook`, `tldr` (3 crisp 30-second bullets), optional `cover`, `figures`, `microlabs`, `glossary` (**5–8 plain-language terms**), `faq` (3–5 Q&As), `resources` (5–8 verified URLs), and `quiz` (**3 concrete, non-open-ended multiple-choice questions** with plain-language explanations).
2. **`body.md` — Editorial Writing & Depth Spec（杂志级深度写作规范 · Adaptive-to-Topic Depth Principle，不限字数但必须讲透）**:
   - **Read Reference Specimen First (Mandatory)**: Before writing a single paragraph, read `examples/sample-article/body.md` to calibrate narrative rhythm, storytelling warmth, and analytical depth (*The New Yorker* / *Quanta Magazine* / *Wait But Why* editorial magazine tone). **NEVER produce an encyclopedia entry, a bare reading outline, or a thin 500-word fast-food summary.**
   - **Clarify "No Hard Word-Count Cap ≠ Shorter Is Better"**: Do **not** impose any hard word-count or reading-minute floor or ceiling (never pad with fluff, and never truncate crucial reasoning). Length emerges naturally from the **True-Understanding Standard** — judge whether an issue is complete not by counting words, but by asking: *After closing this page, could a complete beginner retell to a friend over coffee in their own words: (1) why everyday intuition fails → (2) how the underlying mechanism actually works → (3) how it transfers across distant domains?* `build.py` dynamically estimates reading time from finished length (~400 Chinese chars/min or ~220 English words/min).
   - **Standard Five-Act Magazine Narrative Architecture（五幕杂志叙事骨架，靠结构保深度）**:
     1. **Act I · Counter-Intuitive Everyday Hook（反直觉生活切口）**: Open directly inside a concrete scene, everyday puzzle, or startling experiment the reader recognizes immediately. **NEVER** open with textbook/AI-cliché throats-clearing like *"In today's rapidly developing era..."* or *"Concept X is very important..."*.
     2. **Act II · Uncover Hidden Assumptions & Walk Through Concrete Intuition（掀开隐藏前提 + 手算/直觉推导）**: Expose the silent premise baked into naive intuition, then step through a concrete numerical example or mental walkthrough simple enough for a middle-schooler to verify by hand — **never drop conclusions without walking the causal chain**.
     3. **Act III · Weave Diagrams & Micro-Lab into the Prose（图解与微实验自然织入正文）**: Place `::figure[key]` and `::microlab[key]` right where visual or hands-on intuition clicks, and actively guide the reader before and after ("notice how the waist widens...", "drag the slider and watch what happens...") — never drop bare unintroduced placeholders.
     4. **Act IV · 2–3 Cross-Domain Real-World Transfers（跨学科 2～3 个真实世界映射）**: Never stop at one single domain! Transfer the exact same underlying model naturally across **2–3 seemingly unrelated real-world domains** (e.g., strategy games × evolutionary biology × human aesthetic voting), paired with at least **1 Markdown structured comparison table** so the reader experiences the *"one master key unlocks different worlds"* click.
     5. **Act V · Boundaries, Counter-Examples & Takeaway Lens（反例、边界与可带走的认知滤镜）**: State where the model breaks down or gets misused, weave in **1–2 Socratic reflection questions** that make the reader pause for 5 seconds, highlight the core shift inside a `:::callout 标题` box, and close with 2–3 concrete observation lenses usable tomorrow (never generic motivational platitudes).
   - **Anti-Laziness Prose Guardrails（写作形态红线，零硬性字数限制）**:
     - Every `##` main section must unfold through **full, cohesive prose paragraphs + concrete cases + causal reasoning** — **NEVER** phone it in with a 1-sentence stub plus 3 sparse bullet points;
     - Naturally weave **5–8 inline `[[术语]]` or `[[术语|显示词]]` glossary markers** (rendered as `1.5px dashed` clickable plain-language cards with zero layout shift) specifically on terms where a curious layperson might stumble;
     - Zero filler transitions, zero repetitive restatements, and zero artificial padding.
3. **`assets/` Visuals, Cover Priority Iron Rule & Custom Interactive Micro-Lab**:
   - **Cover Visual Iron Rule — NEVER hand-code `.svg` as a cover image (`cover.src`)!** Hand-coded SVGs are strictly reserved for inline conceptual/structural diagrams (`assets/diagram-*.svg`) inside `body.md`; `new_article.py validate` will reject any `.svg` in `cover.src`. Follow this strict 3-tier priority:
     1. **Priority A (Image Generation Tool)**: If your current environment has an image generation tool/MCP, generate a warm editorial magazine-style concept cover (`.png`/`.jpg`/`.webp`, clean composition with zero text) and save it under `assets/`;
     2. **Priority B (Verified Real Photo)**: If no image generation tool is available, search **Wikimedia Commons** or **Unsplash** for a high-resolution CC / free-to-use photograph or scientific illustration, download it locally into `assets/`, and credit the source in `cover.caption`;
     3. **Priority C (Graceful No-Cover Pure Typography — Better None Than Ugly!)**: If neither is available, **omit `cover` (`"cover": null` or `{}`)**! `build.py` automatically switches the homepage card to a clean editorial pure-typography card (zero grey placeholder box!) and omits the article cover figure cleanly.
   - **1–2 Inline Dual-Theme Editorial SVG Infographics (`assets/diagram-*.svg`) — Form Follows Insight & Craft Spec (Enforced by `new_article.py validate`)**:
     1. **Calibrate Craft — Never Copy a Rigid Layout**: Before authoring any SVG, inspect `examples/sample-article/assets/diagram-spinning-top.svg` and `examples/sample-article/assets/diagram-rps-triad.svg` strictly to calibrate **publication-grade craft, typography hierarchy, breathing room, and color restraint** (*Quanta Magazine* / *The Economist* polish) — **NOT** as a rule that every issue must reuse the same 2-column or 3-column box layout.
     2. **Form Follows Insight（形态服务于表达，拒绝固定板式与偷懒流程图）**: The sole purpose of an infographic is to **enrich expression and turn an abstract mechanism into an instant visual intuition** — never force a fixed template or default to generic box-and-arrow flowcharts. Before drawing, ask: *"What is the true shape of this idea?"* Depending on the topic, freely choose the most expressive visual composition — a trend/inflection/trade-off curve, proportion or distribution graphic, cycle or feedback topology, spatial/physical analogy model, multi-axis coordinate map, mechanism contrast, or timeline evolution — keeping a clear hierarchy (title, focal graphic, one-line takeaway) and generous breathing room on a wide canvas (`width >= 640`, recommended `840–920px`, aspect ratio free to fit the graphic).
     3. **Complete Dual-Theme Semantic CSS Variable Palette (Always Pair Soft Fills!)**:
        - Paper & hairlines: `var(--surface)` (inner card/panel), `var(--surface-soft)` (outer canvas mat & subtle callout/takeaway fills), `var(--border)` (`1–1.5px` dividers), `var(--border-strong)` (axis ticks & callout leaders);
        - Typography: `var(--ink)` (headings & primary labels), `var(--ink-secondary)` (subtitles & captions); `#FFFFFF` is **only** permitted for short reverse text inside solid colored nodes/badges;
        - Four restrained accent + soft-tint pairs:
          - Coral: `var(--accent)` / `var(--accent-ink)` / `var(--accent-soft)`
          - Editorial Blue: `var(--indigo)` / `var(--indigo-soft)`
          - Sage Green: `var(--sage)` / `var(--sage-soft)`
          - Warm Ochre: `var(--ochre)` / `var(--ochre-soft)`
     4. **85/15 Color Restraint & Typography Craft**: Keep **≥85%** of the canvas in neutral paper/card surfaces (`var(--surface-soft)` + `var(--surface)` + `var(--border)`) and ink text. Reserve accent colors strictly for focal curves, key nodes, arrows, and compact pills; **any label box or badge background must use `var(--*-soft)` tinted fill with a thin border — NEVER flood large areas with high-saturation primary colors.** Use a clear 6-tier system sans-serif `<style>` scale (`.t-head` `18px`, `.t-sub` `12.5px`, `.t-label` `13.5px`, `.t-small` `12px`, `.t-node` `14px` `#FFFFFF`, `.t-foot` `12.5px`) with zero overlapping text. `build.py` automatically namespaces all internal SVG IDs and inlines them with 0 extra HTTP requests.
     5. **Hard Craft Bans (Rejected by `new_article.py validate`)**:
        - **FORBIDDEN**: Bare hardcoded non-white `#hex` / `rgb()` / `hsl()` or named neon colors (`cyan`, `lime`, `magenta`, etc.) outside `var(--token, #fallback)` fallbacks;
        - **FORBIDDEN**: Dark cyberpunk backgrounds or `<filter>` / `feGaussianBlur` / `feDropShadow` glow filters;
        - **FORBIDDEN**: Omitting `var(--surface)` / `var(--ink)` semantic variables or using narrow canvases (`width < 640`).
   - **1 Zero-Dependency Interactive Micro-Lab (`::microlab[key]`) — Live Visual Feedback Principle**:
     - **Expressive Interaction Over Static Numbers**: A micro-lab exists so readers can **tweak a key variable by hand and immediately watch the visual shape or system structure respond in real time**. Always include a live-updating visual expression stage tailored freely to the topic — such as an animated/dynamic SVG curve or geometry, moving operating point, proportional bars, rhythm motion stage, or interactive state topology — instead of stacking static read-only number cards alone.
     - Declare bespoke micro-labs directly in `article.json["microlabs"][key]` with `title`, `lead`, `html`, `script`, and `print_note` (reusing `.microlab__controls`, `input[type="range"].ml-range` with `window.CH.syncRange(el, text)`, `.ml-seg` / `.ml-seg__btn` where active state uses `aria-pressed="true"` and also supports `.is-active`, `.ml-split`, `.ml-box`, `.ml-bar-row`, `.ml-svg-wrap`, `.ml-kpis` / `.ml-kpi` where `strong` supports semantic classes `.is-accent`, `.is-sage`, `.is-coral`, `.is-ochre` / `.is-gold`), or reference any built-in demo lab (`clone-sim`, `littles-law`, `motion-rhythm`, `roofline-sim`, `mdl-sim`).

### 3. Validate, Build & Local Preview (Zero `npm` / Zero `pip`)
Run validation + pure Python 3 compilation:

```bash
python3 scripts/new_article.py validate --build
```

This outputs a complete static multi-issue reading site into `./dist/` containing:
- **Lightweight Personal Magazine Homepage (`dist/index.html`)**: Compact frosted-glass nav, restrained personal masthead (`已收录 N 期 · 覆盖 M 个领域`), sliding segmented category filter, and `1 Large Lead + 2×2` Apple Newsroom gallery cards (articles visible immediately above the fold, Light/Dark dual theme persisted in `localStorage`).
- **Flagship Article Reader (`dist/articles/<slug>/index.html`)**: Sticky reading progress bar, wide-screen (`>= 1260px`) quiet sticky mini TOC with Scroll Spy, `680px` editorial typography (`line-height: 1.9`), dashed inline glossary cards (click outside or `Esc` to dismiss), inline dual-theme SVGs, interactive micro-lab, 3-question self-check + 1-click **"复制今日学习反馈"** placed before verified references, prev/next issue pager, and A4 `@media print` morning newspaper layout (`390px` zero horizontal overflow, `>= 44px` primary CTA & quiz buttons / `>= 40px` mobile pills, WCAG AA contrast, zero external CDNs).
- **Clean Markdown & Feeds**: `dist/articles/<slug>/index.md`, `dist/rss.xml`, `dist/articles.json`, `dist/llms.txt`, and `dist/llms-full.txt`.

Start or share the local preview command so the user can open their personal reading site right away:

```bash
python3 -m http.server -d dist 8787
# Open http://127.0.0.1:8787/ in your browser
```

Finally, append a sanitized row to `learning-log.md` and send the user the title, 1-sentence hook, dynamic reading time, and local URL.
