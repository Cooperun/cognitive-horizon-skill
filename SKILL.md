---
name: cognitive-horizon
description: Privacy-first local & desktop AI cognitive expansion skill with zero-manual-JSON interactive onboarding and automatic session/memory scanning. Compatible with international and domestic mainstream AI agents including Claude Code, Codex, Cursor, Trae, WorkBuddy, 豆包工作, OpenClaw, Qoder, and Kimi. Automatically builds a sanitized cognitive profile in one conversational turn, incrementally tracks recent topics without leaving the user's machine, and generates a daily 70% focused depth + 30% cross-domain serendipity brief with verified sources, 1 interactive micro-lab, A4 print layout, and a 3-question feedback loop.
---

# Cognitive Horizon — Local Daily Cognitive Brief Skill

Turn your local AI agent into a **zero-config, privacy-first daily cognitive curator** that breaks through the *"don't know what you don't know"* blind spot — delivering one 8-minute illustrated local brief every morning tailored to your **Zone of Proximal Development (ZPD)**.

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
2. **Story-First Editorial Brief (~2,000–3,000 Chinese chars or ~1,200–1,800 English words)**:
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

## Local Reader UI & Inline Glossary Spec（基础清爽单篇阅读版式与术语划线交互规范）

When generating `index.html` for a local single-issue morning brief, follow these concrete rules so every issue looks clean, readable, and rock-solid out of the box:

### 1. Inline Underlined Glossary（术语划线解释交互）
- **Subtle Inline Marking**: Pick **5–8 core or unfamiliar terms** in the article body and render each as an accessible `<button type="button" class="glossary-term">` styled with a gentle dashed underline (`border-bottom: 1.5px dashed`) so it never competes visually with body copy.
- **Zero-Disruption Popover / Inline Card**: On click or keyboard activation (`Enter` / `Space`), smoothly expand a compact plain-language annotation card right below the paragraph (or floating popover) containing:
  1. Term name (plus optional English original);
  2. **1-sentence everyday analogy** (生活大白话类比);
  3. **1-sentence core principle** (核心原理直觉);
  4. Dismissible via close button, clicking outside, or pressing `Esc` — **never** navigate away and avoid jarring layout shifts.
- **Print Appendix**: Under `@media print`, automatically remove interactive chrome and consolidate all defined terms into a clean **"核心词条附注" (Key Terms Appendix)** section at the end of the article so the printed morning brief reads completely on paper.

### 2. Clean Minimal Single-Issue Reader（基础清爽单篇阅读版式）
- **Golden Single-Column Typography**:
  - Center prose inside `max-width: 680px` with generous horizontal padding and breathing whitespace;
  - Comfortable body size `16px–17px` and relaxed `line-height: 1.85`;
  - Zero external webfont requests — use the clean native system font stack: `-apple-system, BlinkMacSystemFont, "PingFang SC", "Noto Sans SC", sans-serif`.
- **Restrained Light / Dark Dual Theme**:
  - Drive every surface, text color, border, diagram, and micro-lab with semantic CSS custom properties:
    - **Light**: warm paper-clean canvas (`#FFFFFF` / `#F7F7F5`) + deep ink (`#1D1D1F`);
    - **Dark**: calm charcoal canvas (`#121214`) + soft ivory ink (`#E5E5EA`);
  - Provide a 1-click theme toggle persisted to `localStorage` and guarantee **WCAG AA** contrast across both modes.
- **Clean Component Hierarchy (Top to Bottom)**:
  1. Slim top reading progress bar;
  2. Minimal top-right controls: Light/Dark theme toggle + **"打印早报" (`window.print()`)** button;
  3. **30-second TL;DR summary card** right below the title/subtitle;
  4. Story prose with dual-theme adaptive **inline SVG diagrams + captions** and one clean, rounded **interactive micro-lab container**;
  5. **3-question self-check quiz + 1-click "Copy Today's Learning Feedback"** placed **before** the **"延伸阅读与参考来源" (Further Reading & Verified References)** section so readers test intuition while it is freshest.
- **Mobile & Standalone Baseline**:
  - **Zero horizontal overflow at `390px`** mobile width;
  - Interactive touch targets `>= 44px` height;
  - **Single self-contained HTML file** with inline CSS/JS/SVG and **zero external CDN dependencies**.

### 3. Scope Boundary（边界声明）
This spec focuses exclusively on delivering a clean, dependable, zero-dependency single-issue local reader — intentionally lightweight without complex multi-page site frameworks or heavy animation engines.

