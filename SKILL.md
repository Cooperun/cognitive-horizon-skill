---
name: cognitive-horizon
description: Privacy-first local & desktop AI cognitive expansion skill with zero-manual-JSON interactive onboarding and automatic session/memory scanning. Compatible with international and domestic mainstream AI agents including Claude Code, Codex, Cursor, Trae, WorkBuddy, 豆包工作, OpenClaw, Qoder, and Kimi. Automatically builds a sanitized cognitive profile in one conversational turn, incrementally tracks recent topics without leaving the user's machine, and generates a daily 70% focused depth + 30% cross-domain serendipity brief with verified sources, 1 interactive micro-lab, A4 print layout, and a 3-question feedback loop.
---

# Cognitive Horizon — Local Daily Cognitive Brief Skill

Turn your local AI agent into a **zero-config, privacy-first daily cognitive curator** that breaks through the *"don't know what you don't know"* blind spot — delivering one illustrated, depth-adaptive local brief every morning tailored to your **Zone of Proximal Development (ZPD)**.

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
3. **Reading Style & Daily Time (阅读与推送偏好)**:
   - Confirm preferred daily time (default `09:00`) and tone (relaxed beginner-friendly magazine storytelling vs. slightly deeper technical intuition).

### What Happens Immediately After the User's 1-Sentence Reply
Even if the user simply replies *"Sure, go ahead and scan"* (「可以，你帮我扫」):
1. Perform the authorized read-only scan of recent local AI session topics and optional workspace headings;
2. Distill findings strictly in memory into **3–5 completely sanitized, abstract disciplinary concepts**;
3. **Automatically generate and write `profile.json`** (and initialize `learning-log.md`) — zero manual editing required;
4. Show the user a concise **3-line human-readable summary** of the cognitive profile just created;
5. Immediately generate **Issue #001** (Markdown + standalone single-file HTML reader with 1 interactive micro-lab + 3-question quiz + A4 print mode), and offer to help set up a daily `09:00` local schedule if desired.

---

## Phase 1: Daily Incremental Local Session Scanning & Privacy Redlines

Treat `profile.json` as the **agent's own persistent local memory**, never as a static file the user has to maintain by hand.

### Automatic Incremental Session Radar
On every subsequent daily run:
1. Check `local_radar.session_radar.last_scanned_at` in `profile.json`;
2. Automatically perform a read-only incremental scan of **new local AI session titles/summaries** and authorized `README.md`/note headings created since the last issue;
3. Refresh the agent's local concept focus in `profile.json` and update `last_scanned_at`;
4. Combine refreshed signals with `learning-log.md` and any pasted quiz feedback from the previous issue.

### Hard Privacy Guardrails (Privacy Stays Local)
- **Read-Only High-Level Signals Only**: Scan only session titles/topic summaries, `README.md` overviews, and note headings within authorized scope. Never ingest full private source implementations, diaries, or raw chat transcripts.
- **Absolute Denylist (Never Read)**: `.env`, `.env.*`, `*.pem`, `*.key`, `*secret*`, `*token*`, `~/.ssh`, `~/.aws`, `~/.gnupg`, keychains, browser profiles, private finance/medical folders, and any user-excluded paths in `local_radar.denylist`.
- **Mandatory In-Memory Sanitization**: Before issuing any web search query or writing a single line of an article, compress local clues into **3–5 abstract domain concepts** (e.g., *"non-transitive games"*, *"memory bandwidth wall"*, *"minimum description length"*). **Zero** private project names, local file paths, client/company names, verbatim personal notes, or credentials may ever leak into search queries, `index.md`, `index.html`, or logs.

---

## Phase 2: 70/30 ZPD Topic Curation & Anti-Duplication

Select **one** fresh topic per issue:

- **70% Mainline Expansion**: Connect a freshly distilled local session concept — or the next step in `zero_foundation_tracks` for beginners learning a brand-new field (Week 1 everyday analogies → Week 2 visual structure → Week 3–4 real cases) — to a deeper first-principles model sitting just half a step above current familiarity.
- **30% Serendipitous Cross-Domain Discovery**: Deliberately introduce an unexpected, high-leverage mental model from a distant field (evolutionary biology, film editing, queueing theory, information theory, behavioral economics) to create a genuine *"aha"* encounter.
- **Zero Duplication**: Cross-check `learning-log.md` and `./issues/` so no slug or core mental model is repeated.
- **Quiz Feedback Calibration**:
  - Previous self-check `0–1/3`: slow down slightly, increase everyday metaphors and inline glossary scaffolding;
  - Previous self-check `2/3`: maintain current ZPD stride;
  - Previous self-check `3/3`: elevate cross-domain transfer and primary literature depth.

---

## Phase 3: Verified Research, Interactive Micro-Lab & Local Output

1. **Mandatory Live Source Verification**: Verify every cited paper, DOI, book, and explainer online before citing (**zero fabricated URLs/DOIs**). Include 5–8 verified links tagged `Intro` / `Deep Dive` / `Paper`.
2. **Story-First Editorial Brief (Adaptive Length — Depth Over Arbitrary Limits)**:
   - **Adaptive-to-Topic Depth Principle**: Do **not** impose a hard word-count or minute cap. Keep light, self-contained concepts crisp and punchy (never pad with filler just to hit a quota), and expand deep, multi-layered principles thoroughly (never truncate key reasoning just to squeeze under a ceiling). Dynamically estimate `{{READING_TIME}}` from the finished brief's actual length (~400 Chinese chars/min or ~220 English words/min);
   - Open with a vivid counter-intuitive everyday scene + a **30-second TL;DR** (3 crisp bullets);
   - Include at least 1 comparison table, 5–8 clickable inline plain-language glossary terms, and 1–2 crisp inline SVG diagrams (light/dark friendly, zero overlapping text).
3. **1 Zero-Dependency Interactive Micro-Lab**: Embed one self-contained HTML/CSS/JS/SVG experiment directly demonstrating the article's core intuition (sliders/toggles, touch-friendly on 390px mobile, static conclusion note in `@media print`).
4. **3-Question Self-Check + Copyable Feedback Loop**:
   - End with 3 concrete, non-open-ended multiple-choice questions with instant plain-language explanations;
   - Upon completing all 3, reveal a **"Copy Today's Learning Feedback"** button copying a concise 1-line summary (title + score + next-step hint) that the user can paste right back to the agent to update `learning-log.md` and tune tomorrow's difficulty.
5. **Local Output (`./issues/<YYYY-MM-DD-slug>/`)**:
   - `index.md` — clean Markdown brief with TL;DR, glossary, and verified sources;
   - `index.html` — standalone single-file local HTML reader built strictly to the **Local Reader UI & Inline Glossary Spec** below (zero external CDN dependencies);
   - Append a sanitized row to `learning-log.md` and share the local path, title, and 1-sentence hook with the user.

---

## Local Reader UI & Inline Glossary Spec（强制使用内嵌高颜值模板）

**MANDATORY RULE — NEVER hand-write ad-hoc page CSS, glossary popover JS, or quiz JS from scratch!**

When generating `index.html` for a local single-issue morning brief, **read `./templates/article.template.html`** from this skill directory and fill its exact placeholder slots below. Only when a cloud-only conversational agent cannot read local template files may it fall back to outputting clean structured Markdown / minimal single-file HTML following the same typography and palette rules.

### 1. Required Template Slots (`templates/article.template.html`)
Fill every `{{PLACEHOLDER}}` cleanly (zero unreplaced `{{...}}` tokens in the final output):
- Header & meta: `{{EDITION_NAME}}`, `{{ISSUE_BADGE}}` (e.g. `ISSUE #001`), `{{CATEGORY}}`, `{{DATE}}`, `{{READING_TIME}}` (dynamically estimated from actual finished length), `{{TITLE}}`, `{{SUBTITLE}}`
- 30-second summary: `{{TLDR_ITEMS}}` (3 crisp `<li>...</li>` bullets)
- Main 680px prose: `{{BODY_HTML}}` (clean semantic `<h2>`, `<h3>`, `<p>`, `<blockquote>`, `.ch-callout`, `.ch-table-wrap > table`, inline `.ch-term` buttons, and `.ch-diagram` SVGs)
- Interactive micro-lab: `{{MICROLAB_HTML}}` + concise business logic `{{MICROLAB_JS}}`
- 3-question quiz: `{{QUIZ_JSON}}` (pure JSON array inside `<script type="application/json" id="ch-quiz-data">`)
- Verified references: `{{REFERENCES_HTML}}` (`<li><a class="ch-ref" ...>...</a></li>` items with `.ch-tier`, `.ch-tier--deep`, or `.ch-tier--paper` badges)

### 2. Inline Underlined Glossary（术语划线批注写法）
Pick **5–8 core or unfamiliar terms** in `{{BODY_HTML}}` and wrap each using the template's pre-wired button markup (styled with `border-bottom: 1.5px dashed`):

```html
<button type="button" class="ch-term" data-term="词条名" data-metaphor="一句生活大白话类比" data-def="一句核心原理定义">词条名</button>
```

The template's built-in JS automatically opens a viewport-clamped floating popover on click/keyboard activation (zero layout shift, `Esc` & outside-click dismiss) and builds a clean **"核心词条附注"** appendix at the end when printed under `@media print`.

### 3. Dual-Theme Inline SVG Diagrams（`.ch-diagram`）
Wrap each hand-crafted inline SVG inside `.ch-diagram` and reference the template's semantic CSS variables (`var(--svg-bg)`, `var(--svg-surface)`, `var(--svg-ink)`, `var(--svg-muted)`, `var(--svg-grid)`, `var(--svg-accent)`, `var(--svg-warm)`, `var(--svg-green)`, `var(--svg-red)`) so every diagram renders crisply in both Light (`#FBFBFD` / `#1D1D1F`) and Dark (`#0B0C10` / `#F5F5F7`) modes without hardcoded dark-only or light-only colors.

### 4. Pre-Styled Micro-Lab Shell（`.ch-lab`）
Build `{{MICROLAB_HTML}}` with `<section class="ch-lab">` reusing the template's ready-made controls: `input[type="range"].ch-range` (call `window.CH.syncRange(el, text)` on input), `.ch-seg` / `.ch-seg__btn`, `.ch-lab__stage`, `.ch-bar-row`, `.ch-metrics` / `.ch-metric`, and a `.ch-lab-print-note` static takeaway for A4 paper printing.

### 5. JSON-Driven 3-Question Quiz（`#ch-quiz-data`）
Never rewrite quiz HTML or scoring JS! Populate `{{QUIZ_JSON}}` with a valid JSON array of 3 objects:

```json
[
  {
    "question": "具体情境选择题题干",
    "options": ["选项 A", "选项 B", "选项 C", "选项 D"],
    "answerIndex": 1,
    "explanation": "选完即现的通俗原理解析"
  }
]
```

The template automatically renders all 3 cards (`>= 44px` touch targets, `390px` zero horizontal overflow), highlights right/wrong answers, and unlocks the 1-click **"复制今日学习反馈"** button upon completing all 3 questions.

### 6. Built-In Design Baseline & Scope Boundary
- Golden single-column `max-width: 680px`, `line-height: 1.85`–`1.88`, `16px–17px` native system font stack, semantic Light/Dark toggle persisted to `localStorage` with **WCAG AA** contrast, `390px` zero overflow, `>= 44px` controls, A4 `@media print` newspaper layout, and **zero external CDN dependencies**.
- Scope boundary: this template is dedicated exclusively to crisp, zero-dependency single-issue local morning briefs without heavy multi-page frameworks.

