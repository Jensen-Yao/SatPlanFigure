(function () {
  "use strict";

  const PAGE_SIZE = 36;

  const state = {
    catalog: null,
    figures: [],
    filtered: [],
    visibleCount: PAGE_SIZE,
    query: "",
    kind: "all",
    tier: "",
    topic: "",
    figType: "",
    sort: "struct_tier_quality",
    activeIndex: -1,
    lastFocusedEl: null,
    observer: null,
  };

  const TIER_RANK = {
    "template-verified": 0,
    "nature-science": 0,
    "cas-1-top": 1,
    "cas-1": 2,
    "ccf-a-arch": 2,
    "cas-2": 3,
    "arxiv-or-sat": 3,
  };

  const TYPE_PRIORITY = {
    "algorithm-framework": 0,
    "network-architecture": 0,
    "spatiotemporal-grid": 0,
    "schedule-gantt": 1,
    "benchmark-pareto": 2,
  };

  const els = {
    statTotal: document.getElementById("statTotal"),
    statStruct: document.getElementById("statStruct"),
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
    loadMoreBar: document.getElementById("loadMoreBar"),
    loadMoreBtn: document.getElementById("loadMoreBtn"),
    scrollSentinel: document.getElementById("scrollSentinel"),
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

  function normalizeFigure(raw, tax) {
    const source_kind = raw.sk || raw.source_kind || "";
    const title = raw.t || raw.title || "";
    const caption = raw.c || raw.caption || "";
    const authors = raw.a || raw.authors || "";
    const journal = raw.j || raw.journal || "";
    const journal_tier = raw.jt || raw.journal_tier || "cas-2";
    const year = Number(raw.y || raw.year || 2024);
    const paper_url = raw.u || raw.paper_url || "";
    const license = raw.lic || raw.license || "CC BY 4.0";
    const topics = raw.tp || raw.topics || [];
    const figure_type = raw.ft || raw.figure_type || "algorithm-framework";
    const image = raw.img || raw.image || "";
    const width = Number(raw.w || raw.width || 1100);
    const height = Number(raw.h || raw.height || 750);
    const quality_score = Number(raw.q || raw.quality_score || 82);
    const is_structural = figure_type !== "benchmark-pareto";

    const topicLabels = topics.map((tp) => ((tax.topics[tp] || {}).label || "") + " " + tp).join(" ");
    const typeLabel = (tax.figure_types[figure_type] || {}).label || figure_type;
    const _hay = `${raw.id} ${title} ${caption} ${journal} ${authors} ${topicLabels} ${typeLabel} ${year}`.toLowerCase();

    return {
      id: raw.id,
      source_kind,
      title,
      caption,
      authors,
      journal,
      journal_tier,
      year,
      paper_url,
      license,
      topics,
      figure_type,
      is_structural,
      image,
      width,
      height,
      quality_score,
      template_name: raw.tn || raw.template_name || "",
      template_code_url: raw.cu || raw.template_code_url || "",
      pdf_url: raw.pu || raw.pdf_url || "",
      svg_url: raw.su || raw.svg_url || "",
      code_preview: raw.cp || raw.code_preview || "",
      _hay,
    };
  }

  async function loadCatalog() {
    if (window.SATPLAN_CATALOG) {
      return window.SATPLAN_CATALOG;
    }
    const resp = await fetch("data/catalog.json");
    return await resp.json();
  }

  function matchesBaseWithout(fig, skipField, queryTerms) {
    if (skipField !== "kind") {
      if (state.kind === "structural" && !fig.is_structural) return false;
      if (state.kind === "real" && fig.source_kind === "builtin-template") return false;
      if (state.kind === "template" && fig.source_kind !== "builtin-template") return false;
    }
    if (skipField !== "tier" && state.tier && fig.journal_tier !== state.tier) return false;
    if (skipField !== "topic" && state.topic && !fig.topics.includes(state.topic)) return false;
    if (skipField !== "figType" && state.figType && fig.figure_type !== state.figType) return false;
    if (queryTerms.length > 0) {
      for (let i = 0; i < queryTerms.length; i++) {
        if (!fig._hay.includes(queryTerms[i])) return false;
      }
    }
    return true;
  }

  function renderChips(queryTerms) {
    const tax = state.catalog.taxonomy;
    const tierCounts = {};
    const topicCounts = {};
    const typeCounts = {};

    for (let i = 0; i < state.figures.length; i++) {
      const f = state.figures[i];
      if (matchesBaseWithout(f, "tier", queryTerms)) {
        tierCounts[f.journal_tier] = (tierCounts[f.journal_tier] || 0) + 1;
      }
      if (matchesBaseWithout(f, "topic", queryTerms)) {
        for (let j = 0; j < f.topics.length; j++) {
          const tp = f.topics[j];
          topicCounts[tp] = (topicCounts[tp] || 0) + 1;
        }
      }
      if (matchesBaseWithout(f, "figType", queryTerms)) {
        typeCounts[f.figure_type] = (typeCounts[f.figure_type] || 0) + 1;
      }
    }

    let tierHtml = `<button type="button" class="chip ${!state.tier ? "active" : ""}" data-tier="">全部层级</button>`;
    for (const [tid, meta] of Object.entries(tax.tiers)) {
      const c = tierCounts[tid] || 0;
      tierHtml += `<button type="button" class="chip ${state.tier === tid ? "active" : ""}" data-tier="${tid}">${escapeHtml(meta.badge)} <span class="count">${c}</span></button>`;
    }
    els.tierChips.innerHTML = tierHtml;

    let topicHtml = `<button type="button" class="chip ${!state.topic ? "active" : ""}" data-topic="">全部方向</button>`;
    for (const [tpid, meta] of Object.entries(tax.topics)) {
      const c = topicCounts[tpid] || 0;
      topicHtml += `<button type="button" class="chip ${state.topic === tpid ? "active" : ""}" data-topic="${tpid}">${escapeHtml(meta.label)} <span class="count">${c}</span></button>`;
    }
    els.topicChips.innerHTML = topicHtml;

    let typeHtml = `<button type="button" class="chip ${!state.figType ? "active" : ""}" data-type="">全部图型</button>`;
    for (const [ftid, meta] of Object.entries(tax.figure_types)) {
      const c = typeCounts[ftid] || 0;
      typeHtml += `<button type="button" class="chip ${state.figType === ftid ? "active" : ""}" data-type="${ftid}">${escapeHtml(meta.label)} <span class="count">${c}</span></button>`;
    }
    els.typeChips.innerHTML = typeHtml;
  }

  function applyFilters() {
    const queryTerms = state.query ? state.query.toLowerCase().split(/\s+/).filter(Boolean) : [];
    const list = state.figures.filter((f) => matchesBaseWithout(f, "", queryTerms));

    list.sort((a, b) => {
      if (state.sort === "struct_tier_quality") {
        const pa = TYPE_PRIORITY[a.figure_type] ?? 2;
        const pb = TYPE_PRIORITY[b.figure_type] ?? 2;
        if (pa !== pb) return pa - pb;
        const ra = TIER_RANK[a.journal_tier] ?? 9;
        const rb = TIER_RANK[b.journal_tier] ?? 9;
        if (ra !== rb) return ra - rb;
        return b.quality_score - a.quality_score;
      }
      if (state.sort === "quality_desc") {
        return b.quality_score - a.quality_score;
      }
      if (state.sort === "year_desc") {
        return b.year - a.year || b.quality_score - a.quality_score;
      }
      const ra = TIER_RANK[a.journal_tier] ?? 9;
      const rb = TIER_RANK[b.journal_tier] ?? 9;
      if (ra !== rb) return ra - rb;
      return b.quality_score - a.quality_score;
    });

    state.filtered = list;
    state.visibleCount = Math.min(PAGE_SIZE, list.length);

    const hasFilter = Boolean(state.query || state.kind !== "all" || state.tier || state.topic || state.figType);
    els.resetBtn.hidden = !hasFilter;

    renderChips(queryTerms);
    renderGrid(true);
  }

  function buildCardHtml(fig, idx, tax) {
    const tierMeta = tax.tiers[fig.journal_tier] || { badge: fig.journal_tier };
    const typeMeta = tax.figure_types[fig.figure_type] || { label: fig.figure_type };
    const topicTags = fig.topics
      .slice(0, 3)
      .map((tp) => `<span class="topic-tag">${escapeHtml((tax.topics[tp] || {}).label || tp)}</span>`)
      .join("");

    return `
      <article class="fig-card" tabindex="0" data-idx="${idx}" aria-label="${escapeHtml(fig.title)}">
        <div class="card-thumb-wrap">
          <img src="${escapeHtml(fig.image)}" alt="${escapeHtml(fig.title)}" loading="lazy" decoding="async">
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
  }

  function updateSummaryAndLoadMore() {
    const total = state.figures.length;
    const matched = state.filtered.length;
    const rendered = state.visibleCount;
    let structInMatched = 0;
    for (let i = 0; i < matched; i++) {
      if (state.filtered[i].is_structural) structInMatched++;
    }
    const structPct = matched > 0 ? Math.round((structInMatched * 1000) / matched) / 10 : 0;

    if (matched === total) {
      els.resultsSummary.textContent = `共 ${total} 幅图谱（架构与机理结构图占 ${structPct}%，当前已渲染前 ${rendered} 幅，向下滚动自动加载）`;
    } else {
      els.resultsSummary.textContent = `匹配 ${matched} / ${total} 幅图谱（架构与机理结构图 ${structInMatched} 幅，占 ${structPct}%；已渲染 ${rendered} 幅）`;
    }

    const remaining = matched - rendered;
    if (remaining > 0) {
      els.loadMoreBar.hidden = false;
      els.loadMoreBtn.textContent = `加载更多图谱（剩余 ${remaining} 幅）`;
    } else {
      els.loadMoreBar.hidden = true;
    }
  }

  function renderGrid(resetDom) {
    const tax = state.catalog.taxonomy;
    const matched = state.filtered.length;

    if (matched === 0) {
      els.galleryGrid.innerHTML = "";
      els.loadMoreBar.hidden = true;
      els.emptyState.hidden = false;
      els.resultsSummary.textContent = `匹配 0 / ${state.figures.length} 幅图谱`;
      const qHint = state.query || state.topic || "ALNS framework";
      els.harvestHintCmd.textContent = `satplan-figure search --query "${qHint}" --limit 10`;
      return;
    }

    els.emptyState.hidden = true;
    if (resetDom) {
      const slice = state.filtered.slice(0, state.visibleCount);
      els.galleryGrid.innerHTML = slice.map((fig, i) => buildCardHtml(fig, i, tax)).join("");
    }
    updateSummaryAndLoadMore();
  }

  function appendMoreCards() {
    const matched = state.filtered.length;
    if (state.visibleCount >= matched) return;
    const tax = state.catalog.taxonomy;
    const start = state.visibleCount;
    const end = Math.min(matched, start + PAGE_SIZE);
    const htmlChunk = [];
    for (let i = start; i < end; i++) {
      htmlChunk.push(buildCardHtml(state.filtered[i], i, tax));
    }
    els.galleryGrid.insertAdjacentHTML("beforeend", htmlChunk.join(""));
    state.visibleCount = end;
    updateSummaryAndLoadMore();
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
      <dt>来源刊物</dt><dd>${escapeHtml(fig.journal)} (${escapeHtml(fig.year)})</dd>
      <dt>图件编号</dt><dd><code>${escapeHtml(fig.id)}</code> · 分辨率 ${escapeHtml(fig.width)}×${escapeHtml(fig.height)}</dd>
      <dt>结构质检分</dt><dd>${escapeHtml(fig.quality_score)} / 100 · 许可 ${escapeHtml(fig.license || "CC BY 4.0")}</dd>
    `;
    els.modalCaption.textContent = fig.caption;

    els.modalTopics.innerHTML = fig.topics
      .map((tp) => `<span class="topic-tag">${escapeHtml((tax.topics[tp] || {}).label || tp)}</span>`)
      .join("");

    let linksHtml = "";
    if (fig.source_kind === "builtin-template") {
      linksHtml += `<a class="link-btn primary" href="${escapeHtml(fig.pdf_url)}" target="_blank" rel="noopener">下载矢量 PDF</a>`;
      linksHtml += `<a class="link-btn" href="${escapeHtml(fig.svg_url)}" target="_blank" rel="noopener">下载可编辑 SVG</a>`;
      linksHtml += `<a class="link-btn" href="${escapeHtml(fig.template_code_url)}" target="_blank" rel="noopener">Python 模板源码</a>`;
      els.agentPromptText.textContent =
        `请使用 satplan-figure 技能，调用内置纯矢量模板 ${fig.template_name}（docs/${fig.template_code_url}），替换为我的模型/实验数据，运行 satplan-figure audit 硬质检（0 文字碰撞）后导出矢量 PDF 与 300DPI PNG。`;
      els.modalCodeBlock.hidden = false;
      els.modalCodePreview.textContent = fig.code_preview || "";
      els.rawPyLink.href = fig.template_code_url;
    } else {
      if (fig.paper_url) {
        linksHtml += `<a class="link-btn primary" href="${escapeHtml(fig.paper_url)}" target="_blank" rel="noopener">查看原论文 (DOI / 原文)</a>`;
      }
      linksHtml += `<a class="link-btn" href="${escapeHtml(fig.image)}" target="_blank" rel="noopener">打开高清图件</a>`;
      els.agentPromptText.textContent =
        `请使用 satplan-figure 技能检索参考图 ${fig.id}（satplan-figure search --query "${fig.id}" --json，${fig.journal}, ${fig.year}，类型：${typeMeta.label}），依据其 text_blueprint 布局蓝图与推荐纯矢量模板（支持视觉时可同时读取 docs/${fig.image}），结合我的研究内容重新绘制纯矢量图并通过 satplan-figure audit 硬质检（0 文字碰撞）。`;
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

  function setupInfiniteScroll() {
    if (!("IntersectionObserver" in window)) return;
    state.observer = new IntersectionObserver(
      (entries) => {
        for (let i = 0; i < entries.length; i++) {
          if (entries[i].isIntersecting && !els.loadMoreBar.hidden) {
            appendMoreCards();
          }
        }
      },
      { rootMargin: "520px 0px" }
    );
    state.observer.observe(els.scrollSentinel);
  }

  function bindEvents() {
    let searchTimer = null;
    els.searchInput.addEventListener("input", (e) => {
      clearTimeout(searchTimer);
      const val = e.target.value.trim();
      searchTimer = setTimeout(() => {
        state.query = val;
        applyFilters();
      }, 80);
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

    els.loadMoreBtn.addEventListener("click", appendMoreCards);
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
    const rawFigs = catalog.figures || [];
    state.figures = rawFigs.map((f) => normalizeFigure(f, catalog.taxonomy));

    const st = catalog.stats || {};
    els.statTotal.textContent = st.total_figures ?? state.figures.length;
    const structCnt = st.structural_figures ?? state.figures.filter((x) => x.is_structural).length;
    const structPct = st.structural_percentage ?? Math.round((structCnt * 100) / Math.max(1, state.figures.length));
    els.statStruct.textContent = `${structCnt} (${structPct}%)`;
    els.statTpl.textContent = st.verified_templates ?? 28;
    els.statJournals.textContent = st.distinct_journals ?? "--";

    bindEvents();
    setupInfiniteScroll();
    applyFilters();
  }

  init().catch((err) => {
    els.resultsSummary.textContent = "加载图谱索引失败：" + err.message;
  });
})();
