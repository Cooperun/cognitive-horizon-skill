(() => {
  "use strict";

  const STORAGE_KEY = "color-scheme";
  const rootEl = document.documentElement;
  const metaScheme = document.querySelector('meta[name="color-scheme"]');
  const motionOk = window.matchMedia("(prefers-reduced-motion: no-preference)").matches;

  function readStoredTheme() {
    try {
      const v = localStorage.getItem(STORAGE_KEY);
      return v === "light" || v === "dark" ? v : null;
    } catch { return null; }
  }

  function currentTheme() {
    return rootEl.dataset.theme === "dark" ? "dark" : "light";
  }

  function applyTheme(mode) {
    rootEl.dataset.theme = mode;
    if (metaScheme) metaScheme.content = mode;
  }

  function toggleTheme() {
    const next = currentTheme() === "dark" ? "light" : "dark";
    try { localStorage.setItem(STORAGE_KEY, next); } catch {}
    applyTheme(next);
  }

  const initStored = readStoredTheme();
  if (initStored) applyTheme(initStored);
  else if (!rootEl.dataset.theme) {
    applyTheme(window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  }

  document.querySelectorAll("[data-theme-toggle]").forEach((btn) => btn.addEventListener("click", toggleTheme));
  window.addEventListener("storage", (e) => {
    if (e.key === STORAGE_KEY) {
      const v = readStoredTheme();
      if (v) applyTheme(v);
    }
  });

  /* Mark LQIP frames loaded cleanly */
  document.querySelectorAll(".lqip-img").forEach((img) => {
    const frame = img.closest(".lqip-frame");
    if (!frame) return;
    if (img.complete && img.naturalWidth > 0) frame.classList.add("is-loaded");
    else img.addEventListener("load", () => frame.classList.add("is-loaded"), { once: true });
  });

  /* Article Reading Progress Fallback */
  const progressBar = document.querySelector(".reading-progress");
  if (progressBar && (!window.CSS || !CSS.supports("animation-timeline", "scroll()"))) {
    const updateProgress = () => {
      const scrollable = document.documentElement.scrollHeight - window.innerHeight;
      progressBar.style.transform = `scaleX(${scrollable > 0 ? Math.min(1, Math.max(0, window.scrollY / scrollable)) : 0})`;
    };
    window.addEventListener("scroll", updateProgress, { passive: true });
    window.addEventListener("resize", updateProgress, { passive: true });
    updateProgress();
  }

  /* Prefetch Fallback */
  const supportsSpeculation =
    typeof HTMLScriptElement !== "undefined" &&
    typeof HTMLScriptElement.supports === "function" &&
    HTMLScriptElement.supports("speculationrules");
  if (!supportsSpeculation) {
    const prefetched = new Set();
    const prefetchLink = (ev) => {
      const a = ev.target && ev.target.closest ? ev.target.closest("a[href]") : null;
      if (!a || a.origin !== location.origin || (a.hash && a.pathname === location.pathname)) return;
      if (/\.(xml|json|md|txt|svg)$/i.test(a.pathname) || prefetched.has(a.href)) return;
      prefetched.add(a.href);
      const l = document.createElement("link");
      l.rel = "prefetch"; l.href = a.href;
      document.head.appendChild(l);
    };
    document.addEventListener("pointerenter", prefetchLink, { capture: true, passive: true });
    document.addEventListener("touchstart", prefetchLink, { capture: true, passive: true });
  }

  /* Sliding Segmented Control + Gallery Category Filter */
  const segWrap = document.querySelector("[data-segmented]");
  const segSlider = segWrap ? segWrap.querySelector(".seg-slider") : null;
  const filterBtns = Array.from(document.querySelectorAll("[data-filter-category]"));
  const archiveRows = Array.from(document.querySelectorAll("[data-article-category]"));
  const emptyNotice = document.querySelector("[data-filter-empty]");

  function syncSlider(activeBtn) {
    if (!segSlider || !activeBtn) return;
    segSlider.style.width = `${activeBtn.offsetWidth}px`;
    segSlider.style.transform = `translateX(${activeBtn.offsetLeft}px)`;
  }
  if (filterBtns.length && archiveRows.length) {
    const applyFilter = (btn) => {
      const chosen = btn.getAttribute("data-filter-category");
      filterBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      syncSlider(btn);
      let vis = 0;
      archiveRows.forEach((row) => {
        const show = chosen === "全部" || row.getAttribute("data-article-category") === chosen;
        row.hidden = !show;
        row.classList.toggle("is-lead", show && vis === 0);
        if (show) vis += 1;
      });
      if (emptyNotice) emptyNotice.hidden = vis > 0;
    };
    filterBtns.forEach((btn) => btn.addEventListener("click", () => applyFilter(btn)));
    syncSlider(filterBtns[0]);
    window.addEventListener("resize", () => syncSlider(filterBtns.find((b) => b.getAttribute("aria-pressed") === "true") || filterBtns[0]), { passive: true });
  }

  const liveRegion = document.querySelector("[data-live-announcer]");
  function announce(msg) {
    if (!liveRegion) return;
    liveRegion.textContent = "";
    requestAnimationFrame(() => { liveRegion.textContent = msg; });
  }

  /* Inline Glossary Annotations */
  let activeCard = null;
  let activeTrigger = null;
  function closeGlossary() {
    if (activeCard) { activeCard.remove(); activeCard = null; }
    if (activeTrigger) { activeTrigger.setAttribute("aria-expanded", "false"); activeTrigger = null; }
  }

  function openGlossary(trigger, silent = false) {
    if (activeTrigger === trigger) { closeGlossary(); return; }
    closeGlossary();
    const term = trigger.getAttribute("data-term") || trigger.textContent.trim();
    const en = trigger.getAttribute("data-en") || "";
    const shortDef = trigger.getAttribute("data-short") || "";
    const detail = trigger.getAttribute("data-def") || "";

    const card = document.createElement("aside");
    card.className = "glossary-card";
    card.setAttribute("aria-label", `词条释义：${term}`);
    const top = document.createElement("div");
    top.className = "glossary-card__top";
    const tw = document.createElement("div");
    const k = document.createElement("span"); k.className = "glossary-card__kicker"; k.textContent = "词条"; tw.appendChild(k);
    const t = document.createElement("span"); t.className = "glossary-card__term"; t.textContent = term; tw.appendChild(t);
    if (en) { const e = document.createElement("span"); e.className = "glossary-card__en"; e.textContent = en; tw.appendChild(e); }
    const cb = document.createElement("button");
    cb.type = "button"; cb.className = "glossary-card__close"; cb.setAttribute("aria-label", `关闭 ${term} 释义`); cb.textContent = "×";
    cb.addEventListener("click", () => { const prev = activeTrigger; closeGlossary(); if (prev) prev.focus(); });
    top.appendChild(tw); top.appendChild(cb); card.appendChild(top);
    if (shortDef) { const p = document.createElement("p"); p.className = "glossary-card__short"; p.textContent = shortDef; card.appendChild(p); }
    if (detail) { const p = document.createElement("p"); p.className = "glossary-card__detail"; p.textContent = detail; card.appendChild(p); }

    const host = trigger.closest("p, li, blockquote, td") || trigger.parentElement;
    host.insertAdjacentElement("afterend", card);
    trigger.setAttribute("aria-expanded", "true");
    activeCard = card;
    activeTrigger = trigger;
    if (!silent) announce(`已展开词条 ${term}：${shortDef}`);
  }

  document.querySelectorAll(".glossary-term").forEach((trigger) => {
    trigger.addEventListener("click", () => openGlossary(trigger, false));
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && activeCard) {
      const prev = activeTrigger;
      closeGlossary();
      if (prev) prev.focus();
    }
  });

  document.addEventListener("click", (event) => {
    if (!activeCard) return;
    const target = event.target;
    if (activeCard.contains(target)) return;
    if (target && target.closest && target.closest(".glossary-term")) return;
    closeGlossary();
  });

  /* Print Morning Newspaper Button */
  document.querySelectorAll("[data-print-article]").forEach((btn) => {
    btn.addEventListener("click", () => window.print());
  });

  /* Article Sticky Mini TOC Scroll Spy */
  function bindScrollSpy(links, activeClass) {
    if (!links.length) return;
    const pairs = links
      .map((a) => {
        const id = (a.getAttribute("href") || "").replace(/^#/, "");
        const sec = id ? document.getElementById(id) : null;
        return sec ? { a, sec } : null;
      })
      .filter(Boolean);
    if (!pairs.length) return;
    let ticking = false;
    const update = () => {
      ticking = false;
      const pivot = Math.min(220, window.innerHeight * 0.28);
      let current = pairs[0];
      for (const p of pairs) {
        if (p.sec.getBoundingClientRect().top <= pivot) current = p;
      }
      pairs.forEach((p) => {
        const on = p === current;
        p.a.classList.toggle(activeClass, on);
        if (on) p.a.setAttribute("aria-current", "location");
        else p.a.removeAttribute("aria-current");
      });
    };
    window.addEventListener("scroll", () => {
      if (!ticking) { ticking = true; requestAnimationFrame(update); }
    }, { passive: true });
    update();
  }
  bindScrollSpy(Array.from(document.querySelectorAll("[data-article-toc] [data-toc-link]")), "is-active");

  /* Helper: Sync Native Range Slider CSS progress tokens & aria-valuetext (also exposed on window.CH for custom article micro-labs) */
  function syncRange(input, valueText) {
    input.style.setProperty("--attr-min", input.min || "0");
    input.style.setProperty("--attr-max", input.max || "100");
    input.style.setProperty("--control-value", input.value);
    if (valueText) input.setAttribute("aria-valuetext", valueText);
  }
  window.CH = Object.freeze({ syncRange });

  /* Interactive Micro-Lab 1: Clone Manipulation Simulator */
  const cloneLab = document.querySelector('[data-microlab="clone-sim"]');
  if (cloneLab) {
    const slider = cloneLab.querySelector("[data-clone-slider]");
    const valEl = cloneLab.querySelector("[data-clone-val]");
    const tradNote = cloneLab.querySelector("[data-clone-trad-note]");
    const nashNote = cloneLab.querySelector("[data-clone-nash-note]");
    const updateClone = () => {
      const k = Number(slider.value);
      const total = k + 3;
      const opp = k + 2;
      const rock = ((k + 1) / opp) * 100;
      const scis = ((1 + 0.5 * k) / opp) * 100;
      const paper = (1 / opp) * 100;
      const txt = `${k} 个克隆体（池内共 ${total} 选手）`;
      syncRange(slider, txt);
      if (valEl) valEl.textContent = txt;
      const setBar = (name, pct) => {
        const b = cloneLab.querySelector(`[data-bar-trad="${name}"]`);
        const p = cloneLab.querySelector(`[data-pct-trad="${name}"]`);
        if (b) b.style.width = `${pct.toFixed(1)}%`;
        if (p) p.textContent = `${pct.toFixed(1)}%`;
      };
      setBar("rock", rock); setBar("scissors", scis); setBar("paper", paper);
      if (tradNote) {
        tradNote.textContent = k === 0
          ? "零克隆体时三方完全对称，各 50.0% 胜率。"
          : `石头靠狂刷 ${k + 1} 个剪刀胜率飙升至 ${rock.toFixed(1)}%，布被压至 ${paper.toFixed(1)}%。`;
      }
      if (nashNote) {
        const w = (100 / (3 * (k + 1))).toFixed(1);
        nashNote.textContent = `每个剪刀克隆体权重被自动摊薄为 ${w}%，三方净分始终锁定 0.00。`;
      }
    };
    if (slider) { slider.addEventListener("input", updateClone); updateClone(); }
  }

  /* Interactive Micro-Lab 2: Little's Law Queue Congestion Simulator */
  const littleLab = document.querySelector('[data-microlab="littles-law"]');
  if (littleLab) {
    const wipIn = littleLab.querySelector("[data-little-wip]");
    const gateIn = littleLab.querySelector("[data-little-gates]");
    const wipVal = littleLab.querySelector("[data-little-wip-val]");
    const gateVal = littleLab.querySelector("[data-little-gate-val]");
    const thPath = littleLab.querySelector("[data-little-th-path]");
    const ltPath = littleLab.querySelector("[data-little-lt-path]");
    const thDot = littleLab.querySelector("[data-little-th-dot]");
    const ltDot = littleLab.querySelector("[data-little-lt-dot]");
    const kpiTh = littleLab.querySelector("[data-little-kpi-th]");
    const kpiLt = littleLab.querySelector("[data-little-kpi-lt]");
    const kpiSt = littleLab.querySelector("[data-little-kpi-state]");

    const calcLittle = (wip, gates) => {
      const cap = 6.2 / (1 + 0.24 * (gates - 1));
      const sat = wip / (wip + 2.6);
      const drag = Math.max(0.55, 1 - 0.018 * Math.max(0, wip - 8));
      const th = cap * sat * drag;
      const ltDays = (wip / th) * 5 + (gates - 1) * 1.4;
      return { th, ltDays };
    };

    const updateLittle = () => {
      const wip = Number(wipIn.value);
      const gates = Number(gateIn.value);
      syncRange(wipIn, `${wip} 个任务`);
      syncRange(gateIn, `${gates} 道关卡`);
      if (wipVal) wipVal.textContent = `${wip} 个任务`;
      if (gateVal) gateVal.textContent = `${gates} 道关卡`;

      const xFor = (w) => 56 + ((w - 2) / 22) * 468;
      const yTh = (t) => 172 - Math.min(1, t / 6.5) * 130;
      const yLt = (d) => 172 - Math.min(1, d / 75) * 136;

      const thPts = []; const ltPts = [];
      for (let w = 2; w <= 24; w++) {
        const r = calcLittle(w, gates);
        thPts.push(`${xFor(w).toFixed(1)},${yTh(r.th).toFixed(1)}`);
        ltPts.push(`${xFor(w).toFixed(1)},${yLt(r.ltDays).toFixed(1)}`);
      }
      if (thPath) thPath.setAttribute("d", `M ${thPts.join(" L ")}`);
      if (ltPath) ltPath.setAttribute("d", `M ${ltPts.join(" L ")}`);
      const cur = calcLittle(wip, gates);
      if (thDot) { thDot.setAttribute("cx", xFor(wip).toFixed(1)); thDot.setAttribute("cy", yTh(cur.th).toFixed(1)); }
      if (ltDot) { ltDot.setAttribute("cx", xFor(wip).toFixed(1)); ltDot.setAttribute("cy", yLt(cur.ltDays).toFixed(1)); }
      if (kpiTh) kpiTh.textContent = `${cur.th.toFixed(1)} 个/周`;
      if (kpiLt) kpiLt.textContent = `${cur.ltDays.toFixed(1)} 天`;
      if (kpiSt) {
        kpiSt.className = cur.ltDays < 10 ? "is-sage" : cur.ltDays < 22 ? "is-accent" : "is-coral";
        kpiSt.textContent = cur.ltDays < 10 ? "流动畅通（健康带）" : cur.ltDays < 22 ? "开始排队（效率衰减）" : "全线堵死（审核+并发过载）";
      }
    };
    if (wipIn && gateIn) {
      wipIn.addEventListener("input", updateLittle);
      gateIn.addEventListener("input", updateLittle);
      updateLittle();
    }
  }

  /* Interactive Micro-Lab 3: Linear PPT vs Predictive-Violation Rhythm */
  const motionLab = document.querySelector('[data-microlab="motion-rhythm"]');
  if (motionLab) {
    const modeBtns = Array.from(motionLab.querySelectorAll("[data-motion-mode]"));
    const replayBtn = motionLab.querySelector("[data-motion-replay]");
    const pauseIn = motionLab.querySelector("[data-motion-pause]");
    const pauseVal = motionLab.querySelector("[data-motion-pause-val]");
    const orb = motionLab.querySelector("[data-motion-orb]");
    const phaseEl = motionLab.querySelector("[data-motion-phase]");
    const scoreEl = motionLab.querySelector("[data-motion-score]");
    const wavePath = motionLab.querySelector("[data-motion-wave]");
    const waveLabel = motionLab.querySelector("[data-motion-wave-label]");
    let mMode = "rhythm";
    let animId = 0;

    const drawWave = () => {
      const pMs = Number(pauseIn.value);
      const txt = pMs === 0 ? "0 ms（无停顿）" : pMs <= 180 ? `${pMs} ms（黄金悬念窗）` : `${pMs} ms（长戏剧留白）`;
      syncRange(pauseIn, txt);
      if (pauseVal) pauseVal.textContent = txt;
      if (!wavePath) return;
      if (mMode === "linear") {
        wavePath.setAttribute("d", "M 24 96 L 68 82 L 120 94 L 536 96");
        wavePath.setAttribute("stroke", "var(--ink-muted)");
        if (waveLabel) waveLabel.textContent = "大脑预测误差曲线：0.2 秒即被猜透，全程进入省电走神模式";
        if (scoreEl) scoreEl.textContent = "大脑注意力峰值：极低（PPT 感）";
      } else {
        const amp = Math.min(64, 24 + (pMs / 260) * 44);
        const holdX = 180 + (pMs / 260) * 110;
        const peakY = (94 - amp).toFixed(1);
        wavePath.setAttribute("d", `M 24 96 L 90 96 L 132 70 L 164 90 L ${holdX.toFixed(1)} 90 L ${(holdX + 46).toFixed(1)} ${peakY} L ${(holdX + 94).toFixed(1)} 78 L 536 96`);
        wavePath.setAttribute("stroke", "var(--accent)");
        if (waveLabel) waveLabel.textContent = `大脑预测误差曲线：蓄力 + ${pMs}ms 停顿触发清晰预期违背波峰`;
        if (scoreEl) scoreEl.textContent = pMs < 40 ? "大脑注意力峰值：中（停顿偏短）" : "大脑注意力峰值：高（电影节奏感）";
      }
    };

    const runOrb = () => {
      cancelAnimationFrame(animId);
      if (!orb) return;
      const track = orb.parentElement;
      const travel = Math.max(80, track.clientWidth - 44);
      const pMs = Number(pauseIn.value);
      if (!motionOk) {
        orb.style.transform = `translateX(${travel}px)`;
        if (phaseEl) phaseEl.textContent = mMode === "linear" ? "已启用减弱动画：线性位移示意" : `已启用减弱动画：蓄力 + ${pMs}ms 停顿节奏示意`;
        return;
      }
      const t0 = performance.now();
      const totalMs = mMode === "linear" ? 1100 : 300 + pMs + 580;
      const step = (now) => {
        const dt = now - t0;
        if (mMode === "linear") {
          const k = Math.min(1, dt / totalMs);
          orb.style.transform = `translateX(${(k * travel).toFixed(1)}px)`;
          if (phaseEl) phaseEl.textContent = k < 1 ? "机械匀速滑动中（无蓄力、无停顿）…" : "线性到达终点（0.2 秒后即无悬念）";
        } else {
          let x = 0;
          if (dt < 240) {
            const k = dt / 240;
            x = -6 * Math.sin(k * Math.PI * 0.5);
            if (phaseEl) phaseEl.textContent = "阶段 1：蓄力微回撤（制造预期）";
          } else if (dt < 240 + pMs) {
            x = -6;
            if (phaseEl) phaseEl.textContent = `阶段 2：悬念停顿留白 ${pMs}ms…`;
          } else {
            const k = Math.min(1, (dt - 240 - pMs) / 560);
            const easeOutBack = 1 + 1.45 * Math.pow(k - 1, 3) + 0.45 * Math.pow(k - 1, 2);
            x = -6 + (travel + 6) * easeOutBack;
            if (phaseEl) phaseEl.textContent = k < 1 ? "阶段 3：爆发加速 + 过冲回弹！" : `已清脆落定（蓄力 → ${pMs}ms 留白 → 过冲到位）`;
          }
          orb.style.transform = `translateX(${Math.max(0, Math.min(travel + 6, x)).toFixed(1)}px)`;
        }
        if (dt < totalMs) animId = requestAnimationFrame(step);
      };
      animId = requestAnimationFrame(step);
    };

    modeBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        mMode = btn.getAttribute("data-motion-mode");
        modeBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
        drawWave(); runOrb();
      });
    });
    if (pauseIn) pauseIn.addEventListener("input", () => { drawWave(); runOrb(); });
    if (replayBtn) replayBtn.addEventListener("click", runOrb);
    drawWave();
    if (orb) orb.style.transform = "translateX(0px)";
  }

  /* Interactive Micro-Lab 4: Roofline Compute vs Memory Bandwidth Slider */
  const roofLab = document.querySelector('[data-microlab="roofline-sim"]');
  if (roofLab) {
    const modeBtns = Array.from(roofLab.querySelectorAll("[data-roof-mode]"));
    const batchIn = roofLab.querySelector("[data-roof-batch]");
    const batchVal = roofLab.querySelector("[data-roof-batch-val]");
    const dot = roofLab.querySelector("[data-roof-dot]");
    const halo = roofLab.querySelector("[data-roof-halo]");
    const aiEl = roofLab.querySelector("[data-roof-ai]");
    const utilEl = roofLab.querySelector("[data-roof-util]");
    const zoneEl = roofLab.querySelector("[data-roof-zone]");
    let rMode = "decode";

    const updateRoof = () => {
      const batch = Number(batchIn.value);
      const label = batch <= 4 ? `Batch = ${batch}（单人/小并发）` : batch <= 48 ? `Batch = ${batch}（中等拼单）` : `Batch = ${batch}（大规模连续批处理）`;
      syncRange(batchIn, label);
      if (batchVal) batchVal.textContent = label;
      const ridgeAI = 156;
      const ai = rMode === "prefill" ? Math.min(900, 140 + batch * 12) : Math.max(1.8, batch * 1.95);
      const util = Math.min(100, (ai / ridgeAI) * 100);
      const isCompute = ai >= ridgeAI;

      const logMin = Math.log10(1.6), logRidge = Math.log10(ridgeAI), logMax = Math.log10(950);
      const logAI = Math.log10(Math.max(1.6, ai));
      let x, y;
      if (!isCompute) {
        const t = Math.max(0, Math.min(1, (logAI - logMin) / (logRidge - logMin)));
        x = 68 + t * (318 - 68);
        y = 176 - t * (176 - 48);
      } else {
        const t = Math.max(0, Math.min(1, (logAI - logRidge) / (logMax - logRidge)));
        x = 318 + t * (522 - 318);
        y = 48;
      }
      const col = isCompute ? "var(--accent)" : "var(--coral)";

      if (dot) { dot.setAttribute("cx", x.toFixed(1)); dot.setAttribute("cy", y.toFixed(1)); dot.setAttribute("fill", col); }
      if (halo) { halo.setAttribute("cx", x.toFixed(1)); halo.setAttribute("cy", y.toFixed(1)); halo.setAttribute("fill", col); }
      if (aiEl) aiEl.textContent = `${ai.toFixed(1)} FLOPs/B`;
      if (utilEl) {
        utilEl.textContent = `${util.toFixed(1)}%`;
        utilEl.className = isCompute ? "is-accent" : "is-coral";
      }
      if (zoneEl) {
        zoneEl.className = isCompute ? "is-accent" : "is-coral";
        zoneEl.textContent = isCompute ? "算力屋顶 · 火力全开" : "显存带宽受限 · 算力发呆";
      }
    };
    modeBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        rMode = btn.getAttribute("data-roof-mode");
        modeBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
        updateRoof();
      });
    });
    if (batchIn) { batchIn.addEventListener("input", updateRoof); updateRoof(); }
  }

  /* Interactive Micro-Lab 5: Occam's Razor / MDL Overfitting Balance */
  const mdlLab = document.querySelector('[data-microlab="mdl-sim"]');
  if (mdlLab) {
    const degIn = mdlLab.querySelector("[data-mdl-deg]");
    const degVal = mdlLab.querySelector("[data-mdl-deg-val]");
    const curveEl = mdlLab.querySelector("[data-mdl-curve]");
    const ptsGroup = mdlLab.querySelector("[data-mdl-pts]");
    const barM = mdlLab.querySelector("[data-mdl-bar-m]");
    const barE = mdlLab.querySelector("[data-mdl-bar-e]");
    const lhEl = mdlLab.querySelector("[data-mdl-lh]");
    const ldEl = mdlLab.querySelector("[data-mdl-ld]");
    const totEl = mdlLab.querySelector("[data-mdl-total]");

    const obs = [
      [0.05, 0.24], [0.15, 0.48], [0.25, 0.72], [0.36, 0.68], [0.47, 0.56],
      [0.58, 0.40], [0.69, 0.35], [0.79, 0.50], [0.89, 0.76], [0.96, 0.88]
    ];
    if (ptsGroup) {
      ptsGroup.innerHTML = obs.map(([px, py]) =>
        `<circle cx="${(44 + px * 480).toFixed(1)}" cy="${(156 - py * 126).toFixed(1)}" r="4.5" fill="var(--gold)" stroke="var(--surface)" stroke-width="1.6"/>`
      ).join("");
    }
    const evalFit = (deg, x) => {
      if (deg === 1) return 0.35 + 0.42 * x;
      if (deg === 2) return 0.56 - 0.52 * x + 0.76 * x * x;
      const base = 0.22 + 2.65 * x - 5.95 * x * x + 4.0 * x * x * x;
      if (deg === 3) return base;
      const wiggle = (deg - 3) * 0.032 * Math.sin(x * Math.PI * (deg + 1.4));
      return Math.max(0.06, Math.min(0.96, base + wiggle));
    };
    const mdlStats = {
      1: [10, 74, "欠拟合（误差过大）"],
      2: [16, 48, "仍偏简陋（漏掉波峰）"],
      3: [24, 18, "全局最优谷底（泛化最强）"],
      4: [32, 16, "接近最优（略增参数）"],
      5: [42, 14, "开始过拟合（追逐噪点）"],
      6: [54, 12, "明显过拟合（模型臃肿）"],
      7: [68, 10, "严重过拟合（死记硬背）"],
      8: [84, 8, "严重过拟合（剧烈震荡）"],
      9: [102, 6, "极端过拟合（穿点但崩溃）"]
    };

    const updateMdl = () => {
      const deg = Number(degIn.value);
      const [lh, ld, tag] = mdlStats[deg];
      const total = lh + ld;
      syncRange(degIn, `${deg} 阶 · ${tag}`);
      if (degVal) degVal.textContent = `${deg} 阶 · ${tag}`;
      const pts = [];
      for (let i = 0; i <= 60; i++) {
        const x = 0.03 + (i / 60) * 0.94;
        const y = evalFit(deg, x);
        pts.push(`${(44 + x * 480).toFixed(1)},${(156 - y * 126).toFixed(1)}`);
      }
      if (curveEl) {
        curveEl.setAttribute("d", `M ${pts.join(" L ")}`);
        curveEl.setAttribute("stroke", deg === 3 ? "var(--sage)" : deg <= 2 ? "var(--gold)" : "var(--coral)");
      }
      if (barM) barM.style.width = `${Math.min(72, (lh / 120) * 100).toFixed(1)}%`;
      if (barE) barE.style.width = `${Math.min(72, (ld / 120) * 100).toFixed(1)}%`;
      if (lhEl) lhEl.textContent = `${lh} bits`;
      if (ldEl) ldEl.textContent = `${ld} bits`;
      if (totEl) {
        totEl.textContent = `${total} bits${deg === 3 ? "（最低）" : ""}`;
        totEl.className = deg === 3 ? "is-sage" : deg <= 4 ? "is-accent" : "is-coral";
      }
    };
    if (degIn) { degIn.addEventListener("input", updateMdl); updateMdl(); }
  }

  /* Article 3-Question Self-Check + Structured Feedback Copy Loop */
  const quizRoot = document.querySelector("[data-quiz]");
  if (quizRoot) {
    const questions = Array.from(quizRoot.querySelectorAll("[data-quiz-question]"));
    const statusEl = quizRoot.querySelector("[data-quiz-status]");
    const summaryEl = quizRoot.querySelector("[data-quiz-summary]");
    const scoreEl = quizRoot.querySelector("[data-quiz-score]");
    const summaryTextEl = quizRoot.querySelector("[data-quiz-summary-text]");
    const fbPreviewEl = quizRoot.querySelector("[data-quiz-feedback-preview]");
    const copyFbBtn = quizRoot.querySelector("[data-copy-quiz-feedback]");
    const resetBtn = quizRoot.querySelector("[data-quiz-reset]");
    const artTitle = quizRoot.getAttribute("data-article-title") || document.title;
    let answered = 0, correct = 0, latestFeedback = "", fbTimer = 0;

    function buildFeedbackLine() {
      if (correct === questions.length) {
        return `【认知边界学习反馈】《${artTitle}》随堂自测 ${correct}/${questions.length}，已掌握核心原理；明早可继续升阶或拓展跨学科方向。`;
      }
      if (correct >= questions.length - 1) {
        return `【认知边界学习反馈】《${artTitle}》随堂自测 ${correct}/${questions.length}，核心直觉已通；明早可保持当前最近发展区节奏继续延伸。`;
      }
      return `【认知边界学习反馈】《${artTitle}》随堂自测 ${correct}/${questions.length}，部分反直觉机制还需消化；建议明早放慢步幅并增加生活类比。`;
    }

    function updateStatus() {
      if (statusEl) statusEl.textContent = `已完成 ${answered} / ${questions.length}`;
      if (answered === questions.length && summaryEl) {
        summaryEl.hidden = false;
        const unlocks = [
          "反直觉恰恰是新认知落脚的地方。不妨回看上方两张图解，核心直觉很快就能串起来。",
          "已经摸到门道了，你避开了大多数读者最容易踩中的直觉误区。",
          "判断非常敏锐，对这套底层模型的直觉已经很扎实。",
          "全部答对。今天这半步认知边界已经稳稳收进你的思维工具箱。"
        ];
        if (scoreEl) scoreEl.textContent = `自测完成 · 答对 ${correct} / ${questions.length} 题`;
        if (summaryTextEl) summaryTextEl.textContent = unlocks[Math.min(correct, unlocks.length - 1)];
        latestFeedback = buildFeedbackLine();
        if (fbPreviewEl) fbPreviewEl.textContent = latestFeedback;
        announce(`自测完成，共答对 ${correct} 题，满分 ${questions.length} 题。`);
      }
    }

    if (copyFbBtn) {
      copyFbBtn.addEventListener("click", async () => {
        const text = latestFeedback || buildFeedbackLine();
        let copied = false;
        if (navigator.clipboard && navigator.clipboard.writeText) {
          try { await navigator.clipboard.writeText(text); copied = true; } catch {}
        }
        if (!copied) {
          const ta = document.createElement("textarea");
          ta.value = text; ta.setAttribute("readonly", "");
          ta.style.cssText = "position:fixed;opacity:0;pointer-events:none";
          document.body.appendChild(ta); ta.select();
          try { copied = document.execCommand("copy"); } catch {}
          ta.remove();
        }
        copyFbBtn.textContent = copied ? "已复制反馈 ✓" : "已选中反馈";
        if (copied) copyFbBtn.classList.add("is-copied");
        else if (fbPreviewEl && window.getSelection && document.createRange) {
          const range = document.createRange(); range.selectNodeContents(fbPreviewEl);
          const sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(range);
        }
        announce(copied ? "已复制今日学习反馈" : "已选中学习反馈文本");
        clearTimeout(fbTimer);
        fbTimer = window.setTimeout(() => {
          copyFbBtn.textContent = "复制今日学习反馈";
          copyFbBtn.classList.remove("is-copied");
        }, 2400);
      });
    }

    questions.forEach((qEl) => {
      const answerIdx = Number(qEl.getAttribute("data-answer"));
      const options = Array.from(qEl.querySelectorAll(".quiz-opt"));
      const explainEl = qEl.querySelector("[data-quiz-explain]");
      options.forEach((optBtn, idx) => {
        optBtn.addEventListener("click", () => {
          if (qEl.dataset.locked === "true") return;
          qEl.dataset.locked = "true";
          answered += 1;
          const isCorrect = idx === answerIdx;
          if (isCorrect) correct += 1;
          options.forEach((btn, i) => {
            btn.setAttribute("aria-disabled", "true");
            if (i === answerIdx) btn.classList.add("is-correct");
            else if (i === idx && !isCorrect) btn.classList.add("is-wrong");
            else btn.classList.add("is-dimmed");
          });
          if (explainEl) {
            explainEl.hidden = false;
            explainEl.classList.toggle("is-wrong-explain", !isCorrect);
            const prefixEl = explainEl.querySelector("[data-explain-prefix]");
            if (prefixEl) prefixEl.textContent = isCorrect ? "回答正确 — " : "参考解析（正解已标绿） — ";
          }
          announce(isCorrect ? "回答正确" : "已显示参考解析");
          updateStatus();
        });
      });
    });

    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        answered = 0; correct = 0;
        questions.forEach((qEl) => {
          delete qEl.dataset.locked;
          qEl.querySelectorAll(".quiz-opt").forEach((btn) => { btn.removeAttribute("aria-disabled"); btn.classList.remove("is-correct", "is-wrong", "is-dimmed"); });
          const explainEl = qEl.querySelector("[data-quiz-explain]");
          if (explainEl) { explainEl.hidden = true; explainEl.classList.remove("is-wrong-explain"); }
        });
        if (summaryEl) summaryEl.hidden = true;
        updateStatus();
        announce("已重置随堂自测");
      });
    }
    updateStatus();
  }
})();
