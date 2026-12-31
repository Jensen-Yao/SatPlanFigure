(function () {
  "use strict";

  const state = {
    catalog: null,
    figures: [],
    filtered: [],
    query: "",
    kind: "all",
    tier: "",
    topic: "",
    figType: "",
    sort: "tier_quality",
    activeIndex: -1,
    lastFocusedEl: null,
  };

  const TIER_RANK = {
    "nature-science": 0,
    "cas-1-top": 1,
    "cas-1": 2,
    "cas-2": 3,
    "template-verified": 4,
  };

  const els = {
    statTotal: document.getElementById("statTotal"),
    statReal: document.getElementById("statReal"),
    statTpl: document.getElementById("statTpl"),
    statJournals: document.getElementById("statJournals"),
    searchInput: document.getElementById("searchInput"),
    resetBtn: document.getElementById("resetBtn"),
    emptyResetBtn: document.getElementById("emptyResetBtn"),
    tierChips: document.getElementById("tierChips"),
    topicChips: document.getElementById("topicChips"),
    typeChips: document.getElementById("typeChips"),
    resultsSummary: document.getElementById("resultsSummary"),
    sortSelect: document.getElementById("sortSelect"),
    galleryGrid: document.getElementById("galleryGrid"),
    emptyState: document.getElementById("emptyState"),
    harvestHintCmd: document.getElementById("harvestHintCmd"),
    modal: document.getElementById("lightboxModal"),
    modalCounter: document.getElementById("modalCounter"),
    modalImage: document.getElementById("modalImage"),
    stageCanvas: document.getElementById("stageCanvas"),
    zoomToggleBtn: document.getElementById("zoomToggleBtn"),
    prevFigBtn: document.getElementById("prevFigBtn"),
    nextFigBtn: document.getElementById("nextFigBtn"),
    closeModalBtn: document.getElementById("closeModalBtn"),
    modalBadges: document.getElementById("modalBadges"),
    modalTitle: document.getElementById("modalTitle"),
    modalAuthors: document.getElementById("modalAuthors"),
    modalKv: document.getElementById("modalKv"),
    modalCaption: document.getElementById("modalCaption"),
    modalTopics: document.getElementById("modalTopics"),
    modalLinks: document.getElementById("modalLinks"),
    agentPromptText: document.getElementById("agentPromptText"),
    copyPromptBtn: document.getElementById("copyPromptBtn"),
    modalCodeBlock: document.getElementById("modalCodeBlock"),
    modalCodePreview: document.getElementById("modalCodePreview"),
    rawPyLink: document.getElementById("rawPyLink"),
  };

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  async function loadCatalog() {
    if (window.SATPLAN_CATALOG) {
      return window.SATPLAN_CATALOG;
    }
    const resp = await fetch("data/catalog.json");
    return await resp.json();
  }

  function matchesBaseWithout(fig, skipField) {
    if (skipField !== "kind") {
      if (state.kind === "real" && fig.source_kind === "builtin-template") return false;
      if (state.kind === "template" && fig.source_kind !== "builtin-template") return false;
    }
    if (skipField !== "tier" && state.tier && fig.journal_tier !== state.tier) return false;
    if (skipField !== "topic" && state.topic && !(fig.topics || []).includes(state.topic)) return false;
    if (skipField !== "figType" && state.figType && fig.figure_type !== state.figType) return false;
    if (state.query) {
      const hay = `${fig.id} ${fig.title} ${fig.caption} ${fig.journal} ${(fig.topics || []).join(" ")} ${fig.figure_type}`.toLowerCase();
      const terms = state.query.toLowerCase().split(/\s+/).filter(Boolean);
      for (const t of terms) {
        if (!hay.includes(t)) return false;
      }
    }
    return true;
  }

  function renderChips() {
    const tax = state.catalog.taxonomy;

    // Tiers
    const tierCounts = {};
    for (const f of state.figures) {
      if (matchesBaseWithout(f, "tier")) {
        tierCounts[f.journal_tier] = (tierCounts[f.journal_tier] || 0) + 1;
      }
    }
    let tierHtml = `<button type="button" class="chip ${!state.tier ? "active" : ""}" data-tier="">全部层级</button>`;
    for (const [tid, meta] of Object.entries(tax.tiers)) {
      const c = tierCounts[tid] || 0;
      tierHtml += `<button type="button" class="chip ${state.tier === tid ? "active" : ""}" data-tier="${tid}">${escapeHtml(meta.badge)} <span class="count">${c}</span></button>`;
    }
    els.tierChips.innerHTML = tierHtml;

    // Topics
    const topicCounts = {};
    for (const f of state.figures) {
      if (matchesBaseWithout(f, "topic")) {
        for (const tp of f.topics || []) {
          topicCounts[tp] = (topicCounts[tp] || 0) + 1;
        }
      }
    }
    let topicHtml = `<button type="button" class="chip ${!state.topic ? "active" : ""}" data-topic="">全部方向</button>`;
    for (const [tpid, meta] of Object.entries(tax.topics)) {
      const c = topicCounts[tpid] || 0;
      topicHtml += `<button type="button" class="chip ${state.topic === tpid ? "active" : ""}" data-topic="${tpid}">${escapeHtml(meta.label)} <span class="count">${c}</span></button>`;
    }
    els.topicChips.innerHTML = topicHtml;

    // Figure Types
    const typeCounts = {};
    for (const f of state.figures) {
      if (matchesBaseWithout(f, "figType")) {
        typeCounts[f.figure_type] = (typeCounts[f.figure_type] || 0) + 1;
      }
    }
    let typeHtml = `<button type="button" class="chip ${!state.figType ? "active" : ""}" data-type="">全部图型</button>`;
    for (const [ftid, meta] of Object.entries(tax.figure_types)) {
      const c = typeCounts[ftid] || 0;
      typeHtml += `<button type="button" class="chip ${state.figType === ftid ? "active" : ""}" data-type="${ftid}">${escapeHtml(meta.label)} <span class="count">${c}</span></button>`;
    }
    els.typeChips.innerHTML = typeHtml;
  }

  function applyFilters() {
    const list = state.figures.filter((f) => matchesBaseWithout(f, ""));

    list.sort((a, b) => {
      if (state.sort === "quality_desc") {
        return (b.quality_score || 0) - (a.quality_score || 0);
      }
      if (state.sort === "year_desc") {
        return (b.year || 0) - (a.year || 0) || (b.quality_score || 0) - (a.quality_score || 0);
      }
      const ra = TIER_RANK[a.journal_tier] ?? 9;
      const rb = TIER_RANK[b.journal_tier] ?? 9;
      if (ra !== rb) return ra - rb;
      return (b.quality_score || 0) - (a.quality_score || 0);
    });

    state.filtered = list;
    const hasFilter = Boolean(state.query || state.kind !== "all" || state.tier || state.topic || state.figType);
    els.resetBtn.hidden = !hasFilter;

    renderChips();
    renderGrid();
  }

  function renderGrid() {
    const tax = state.catalog.taxonomy;
    const total = state.figures.length;
    const shown = state.filtered.length;

    els.resultsSummary.textContent =
      shown === total
        ? `当前展示全部 ${total} 幅高质量科研图谱（点击任意卡片查看高清原图、完整图注与 Agent 调用指令）`
        : `筛选出 ${shown} / ${total} 幅匹配科研图谱`;

    if (shown === 0) {
      els.galleryGrid.innerHTML = "";
      els.emptyState.hidden = false;
      const qHint = state.query || state.topic || "satellite scheduling ALNS";
      els.harvestHintCmd.textContent = `python -m satplan_figure harvest --query "${qHint}" --limit 10`;
      return;
    }

    els.emptyState.hidden = true;
    els.galleryGrid.innerHTML = state.filtered
      .map((fig, idx) => {
        const tierMeta = tax.tiers[fig.journal_tier] || { badge: fig.journal_tier };
        const typeMeta = tax.figure_types[fig.figure_type] || { label: fig.figure_type };
        const topicTags = (fig.topics || [])
          .slice(0, 3)
          .map((tp) => `<span class="topic-tag">${escapeHtml((tax.topics[tp] || {}).label || tp)}</span>`)
          .join("");

        return `
          <article class="fig-card" tabindex="0" data-idx="${idx}" aria-label="${escapeHtml(fig.title)}">
            <div class="card-thumb-wrap">
              <img src="${escapeHtml(fig.image)}" alt="${escapeHtml(fig.title)}" loading="lazy">
            </div>
            <div class="card-body">
              <div class="card-meta-top">
                <span class="tier-badge tier-${escapeHtml(fig.journal_tier)}">${escapeHtml(tierMeta.badge)}</span>
                <span class="type-pill">${escapeHtml(typeMeta.label)}</span>
              </div>
              <div class="card-journal">${escapeHtml(fig.journal)} · ${escapeHtml(fig.year)}</div>
              <h2 class="card-title">${escapeHtml(fig.title)}</h2>
              <p class="card-caption">${escapeHtml(fig.caption)}</p>
              <div class="card-topics">${topicTags}</div>
            </div>
          </article>
        `;
      })
      .join("");
  }

  function openModal(idx) {
    if (idx < 0 || idx >= state.filtered.length) return;
    state.activeIndex = idx;
    const fig = state.filtered[idx];
    const tax = state.catalog.taxonomy;
    const tierMeta = tax.tiers[fig.journal_tier] || { badge: fig.journal_tier };
    const typeMeta = tax.figure_types[fig.figure_type] || { label: fig.figure_type };

    els.stageCanvas.classList.remove("zoomed");
    els.zoomToggleBtn.textContent = "放大细节";
    els.modalCounter.textContent = `${idx + 1} / ${state.filtered.length}`;
    els.modalImage.src = fig.image;
    els.modalImage.alt = fig.title;

    els.modalBadges.innerHTML = `
      <span class="tier-badge tier-${escapeHtml(fig.journal_tier)}">${escapeHtml(tierMeta.badge)}</span>
      <span class="type-pill">${escapeHtml(typeMeta.label)}</span>
    `;
    els.modalTitle.textContent = fig.title;
    els.modalAuthors.textContent = fig.authors || "";

    els.modalKv.innerHTML = `
      <dt>来源期刊</dt><dd>${escapeHtml(fig.journal)} (${escapeHtml(fig.year)})</dd>
      <dt>图件编号</dt><dd><code>${escapeHtml(fig.id)}</code> · 分辨率 ${escapeHtml(fig.width)}×${escapeHtml(fig.height)}</dd>
      <dt>质检评分</dt><dd>${escapeHtml(fig.quality_score)} / 100 · 许可 ${escapeHtml(fig.license || "CC BY")}</dd>
    `;
    els.modalCaption.textContent = fig.caption;

    els.modalTopics.innerHTML = (fig.topics || [])
      .map((tp) => `<span class="topic-tag">${escapeHtml((tax.topics[tp] || {}).label || tp)}</span>`)
      .join("");

    let linksHtml = "";
    if (fig.source_kind === "builtin-template") {
      linksHtml += `<a class="link-btn primary" href="${escapeHtml(fig.pdf_url)}" target="_blank" rel="noopener">下载矢量 PDF</a>`;
      linksHtml += `<a class="link-btn" href="${escapeHtml(fig.svg_url)}" target="_blank" rel="noopener">下载可编辑 SVG</a>`;
      linksHtml += `<a class="link-btn" href="${escapeHtml(fig.template_code_url)}" target="_blank" rel="noopener">Python 模板源码</a>`;
      els.agentPromptText.textContent =
        `请使用 satplan-figure 技能，调用内置模板 ${fig.template_name}（E:\\GoFigure\\SatPlanFigure\\docs\\${fig.template_code_url}），替换为我的实验数据并运行 satplan-figure audit 质检后导出矢量 PDF 与 300DPI PNG。`;
      els.modalCodeBlock.hidden = false;
      els.modalCodePreview.textContent = fig.code_preview || "";
      els.rawPyLink.href = fig.template_code_url;
    } else {
      linksHtml += `<a class="link-btn primary" href="${escapeHtml(fig.paper_url)}" target="_blank" rel="noopener">查看原论文 (DOI / 原文)</a>`;
      linksHtml += `<a class="link-btn" href="${escapeHtml(fig.image)}" target="_blank" rel="noopener">打开高清原图</a>`;
      els.agentPromptText.textContent =
        `请使用 satplan-figure 技能读取本地参考图 E:\\GoFigure\\SatPlanFigure\\docs\\${fig.image.replace(/\//g, "\\")}（${fig.journal}, ${fig.year}），仅借鉴其分栏版式与视觉编码层次，结合我的真实数据重绘并通过 satplan-figure audit 硬质检。`;
      els.modalCodeBlock.hidden = true;
    }
    els.modalLinks.innerHTML = linksHtml;

    els.modal.hidden = false;
    document.body.style.overflow = "hidden";
    els.closeModalBtn.focus();
  }

  function closeModal() {
    els.modal.hidden = true;
    document.body.style.overflow = "";
    if (state.lastFocusedEl) {
      state.lastFocusedEl.focus();
    }
  }

  function resetAllFilters() {
    state.query = "";
    state.kind = "all";
    state.tier = "";
    state.topic = "";
    state.figType = "";
    els.searchInput.value = "";
    document.querySelectorAll(".seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.kind === "all");
    });
    applyFilters();
  }

  function bindEvents() {
    els.searchInput.addEventListener("input", (e) => {
      state.query = e.target.value.trim();
      applyFilters();
    });

    document.querySelectorAll(".seg-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.kind = btn.dataset.kind;
        document.querySelectorAll(".seg-btn").forEach((b) => b.classList.toggle("active", b === btn));
        applyFilters();
      });
    });

    els.tierChips.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-tier]");
      if (!btn) return;
      state.tier = btn.dataset.tier;
      applyFilters();
    });

    els.topicChips.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-topic]");
      if (!btn) return;
      state.topic = btn.dataset.topic;
      applyFilters();
    });

    els.typeChips.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-type]");
      if (!btn) return;
      state.figType = btn.dataset.type;
      applyFilters();
    });

    els.sortSelect.addEventListener("change", (e) => {
      state.sort = e.target.value;
      applyFilters();
    });

    els.resetBtn.addEventListener("click", resetAllFilters);
    els.emptyResetBtn.addEventListener("click", resetAllFilters);

    els.galleryGrid.addEventListener("click", (e) => {
      const card = e.target.closest(".fig-card");
      if (!card) return;
      state.lastFocusedEl = card;
      openModal(Number(card.dataset.idx));
    });

    els.galleryGrid.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        const card = e.target.closest(".fig-card");
        if (!card) return;
        e.preventDefault();
        state.lastFocusedEl = card;
        openModal(Number(card.dataset.idx));
      }
    });

    els.closeModalBtn.addEventListener("click", closeModal);
    els.modal.addEventListener("click", (e) => {
      if (e.target === els.modal) closeModal();
    });

    els.zoomToggleBtn.addEventListener("click", () => {
      const zoomed = els.stageCanvas.classList.toggle("zoomed");
      els.zoomToggleBtn.textContent = zoomed ? "适应窗口" : "放大细节";
    });

    els.prevFigBtn.addEventListener("click", () => {
      if (state.activeIndex > 0) openModal(state.activeIndex - 1);
    });
    els.nextFigBtn.addEventListener("click", () => {
      if (state.activeIndex + 1 < state.filtered.length) openModal(state.activeIndex + 1);
    });

    els.copyPromptBtn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(els.agentPromptText.textContent);
        els.copyPromptBtn.textContent = "已复制";
        setTimeout(() => {
          els.copyPromptBtn.textContent = "复制指令";
        }, 1600);
      } catch (_) {}
    });

    document.addEventListener("keydown", (e) => {
      if (!els.modal.hidden) {
        if (e.key === "Escape") closeModal();
        if (e.key === "ArrowLeft" && state.activeIndex > 0) openModal(state.activeIndex - 1);
        if (e.key === "ArrowRight" && state.activeIndex + 1 < state.filtered.length) openModal(state.activeIndex + 1);
        return;
      }
      if (e.key === "/" && document.activeElement !== els.searchInput) {
        e.preventDefault();
        els.searchInput.focus();
      }
    });
  }

  async function init() {
    const catalog = await loadCatalog();
    state.catalog = catalog;
    state.figures = catalog.figures || [];

    els.statTotal.textContent = catalog.stats.total_figures;
    els.statReal.textContent = catalog.stats.real_top_journal_figures;
    els.statTpl.textContent = catalog.stats.verified_templates;
    els.statJournals.textContent = catalog.stats.distinct_journals;

    bindEvents();
    applyFilters();
  }

  init().catch((err) => {
    els.resultsSummary.textContent = "加载图库索引失败：" + err.message;
  });
})();
