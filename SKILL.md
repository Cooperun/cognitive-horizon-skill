---
name: cognitive-horizon
description: Privacy-first local AI cognitive expansion skill (compatible with Claude Code, Codex, Cursor, and Orca). Distills local whitelisted context into sanitized concepts, curates a daily 70% focused depth + 30% serendipitous cross-domain ZPD reading brief with verified sources, 1 interactive micro-lab, and a 3-question feedback loop into a standalone local Markdown and single-file HTML reader.
---

# Cognitive Horizon — Local Daily Cognitive Brief Skill

Turn your local AI agent into a **privacy-first daily cognitive curator** that helps you break through the *"don't know what you don't know"* blind spot — delivering one 8-minute illustrated brief every morning, tailored to your **Zone of Proximal Development (ZPD)**.

---

## 1. Local Context Radar & Strict Privacy Guardrails

Before choosing today's topic, read the user's `profile.json` (template: `profile.example.json`) and `learning-log.md` (create it on first run if missing).

### Whitelist-Only, Read-Only Scanning
- Only inspect paths explicitly listed in `local_radar.allowlist` when `local_radar.enabled === true`.
- Read **titles, top-level headings, tags, and high-level `README.md` summaries only**. Never ingest full source code implementations, private diaries, or raw chat transcripts.

### Absolute Denylist (Never Read)
- Never access `.env`, `.env.*`, `*.pem`, `*.key`, `*secret*`, `*token*`, `~/.ssh`, `~/.aws`, `~/.gnupg`, keychains, browser profiles, private finance/medical folders, or any path listed in `local_radar.denylist`.

### Privacy Stays Local (Mandatory Sanitization)
- Distill local signals strictly in-memory into **3–5 abstract, domain-level concepts** (e.g., *"non-transitive games"*, *"memory bandwidth wall"*, *"minimum description length"*, *"cash-flow intuition"*).
- **Never** include private project names, local file paths, company/client names, verbatim personal notes, or credentials in web search queries, generated articles, or output logs.

---

## 2. 70/30 ZPD Topic Curation & Anti-Duplication

Combine `profile.json` + `learning-log.md` (past issues and quiz feedback scores) to select **one** fresh topic:

- **70% Mainline Expansion**: Connect a sanitized local exploration concept (or the next milestone in `zero_foundation_tracks` for beginners starting a brand-new field from scratch) to a deeper first-principles model sitting just half a step above the reader's comfort zone.
- **30% Serendipitous Cross-Domain Discovery**: Intentionally introduce an unexpected, high-leverage mental model from an adjacent or distant discipline (biology, film editing, queueing theory, information theory, behavioral economics) to create a genuine *"aha"* encounter.
- **Zero Duplication**: Check `learning-log.md` and your output directory so you never repeat an already covered slug or core model.
- **Quiz Feedback Calibration**:
  - Previous self-check `0–1/3`: slow down slightly, use richer everyday analogies and gentler concept steps.
  - Previous self-check `2/3`: keep current ZPD stride.
  - Previous self-check `3/3`: step up cross-domain synthesis and primary literature depth.

---

## 3. Verified Research & Beginner-Friendly Editorial Standard

1. **Mandatory Live Source Verification**:
   - Search and verify every external reference (papers, DOIs, books, reputable explainers) before citing.
   - **Zero fabricated URLs, DOIs, or statistics.** Include 5–8 verified links tagged by difficulty (`Intro` / `Deep Dive` / `Paper`).
2. **Story-First Writing (~2,000–3,000 Chinese chars or ~1,200–1,800 English words)**:
   - Open with a vivid counter-intuitive everyday scene (not dry textbook definitions).
   - Start with a **30-second TL;DR** (3 crisp bullet points).
   - Include at least 1 comparison table, 5–8 clickable inline plain-language glossary terms, and 1–2 clean inline SVG diagrams (light/dark friendly, zero overlapping text).
3. **1 Interactive Micro-Lab (Zero External Libraries)**:
   - Embed one lightweight, self-contained HTML/CSS/JS interactive widget directly tied to the article's core intuition (e.g., slider demonstrating queueing congestion, overfitting vs. compression balance, or clone manipulation), working smoothly on desktop and 390px mobile.
4. **3-Question Self-Check + Copyable Feedback Loop**:
   - End with 3 concrete, non-open-ended multiple-choice questions with instant plain-language explanations.
   - Once all 3 are answered, display a **"Copy Today's Learning Feedback"** button that copies a concise 1-line summary (title + score + next-step hint) so the user can paste it straight back to their local AI agent to update `learning-log.md`.

---

## 4. Local Output & Learning Log Loop

Save each issue cleanly under `./issues/<YYYY-MM-DD-slug>/`:
1. `index.md` — clean Markdown edition with TL;DR, full text, glossary, and verified references.
2. `index.html` — self-contained single-file local HTML reader (light/dark toggle, inline SVG diagrams, interactive micro-lab, 3-question quiz with copyable feedback, and clean `@media print` A4 morning-brief layout; zero external CDN dependencies).
3. Append a sanitized summary row to `learning-log.md` (date, slug, track `70%` or `30%`, core concepts, and space for quiz score feedback).
4. Print the local file path (or `http://127.0.0.1` preview command) along with the title and a 1-sentence hook so the user can open and read in 8 minutes.
