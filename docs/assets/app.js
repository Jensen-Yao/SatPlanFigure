(function () {
  "use strict";

  const PAGE_SIZE = 36;

  const state = {
    catalog: null,
    figures: [],
    filtered: [],
    visibleCount: PAGE_SIZE,
    query: "",
    exactMatch: null,
    kind: "all",
    tier: "",
    focus: "",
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
    "journal-other": 4,
    "arxiv-or-sat": 5,
  };

  const JOURNAL_TIERS = new Set(["nature-science", "cas-1-top", "cas-1", "cas-2", "journal-other"]);
  const FOCUS_LABELS = {
    "sat-mission-planning": "卫星任务规划",
    "alns-algorithms": "ALNS",
    "grid-heatmap-planning": "网格热力驱动规划",
  };
  const FOCUS_ALIASES = {
    "sat-mission-planning": ["satellite mission planning", "satellite task scheduling", "observation planning", "卫星调度"],
    "alns-algorithms": ["adaptive large neighborhood search", "adaptive large neighbourhood search", "自适应大邻域搜索"],
    "grid-heatmap-planning": ["grid heatmap driven planning", "grid heatmap planning", "grid heat map", "网格热力规划"],
  };
  const EXACT_TOPICS = new Map(Object.keys(FOCUS_LABELS).flatMap(id =>
    [FOCUS_LABELS[id], ...FOCUS_ALIASES[id]].map(label => [label.toLowerCase(), id])
  ));
  const GRID_EVIDENCE = {
    "grid-or-coverage": "网格或覆盖机理",
    "heat-weighted": "热力或概率权重",
  };
  const COVERAGE_ROLES = {
    "probability-weighted observing plan": "按天区定位概率安排观测，比较累计探测概率与覆盖面积。",
    "maximum weighted coverage": "以天区网格的后验概率为权重，重叠视场内的同一网格只计一次。",
    "field-of-view pixelization": "按网格中心是否落入视场，确定每次观测所覆盖的天区网格。",
  };
  const VERSION_LABELS = {
    "ar5iv-or-sat-arch": "arXiv 版本",
    "ar5iv-top-journal": "arXiv 版本",
    "arxiv-eprint-vector": "arXiv 版本",
    "journal-author-version": "作者稿",
    "journal-author-manuscript": "作者稿",
    "nature-springer-oa": "期刊开放获取",
    "journal-oa": "期刊开放获取",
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
    statReal: document.getElementById("statReal"),
    statTpl: document.getElementById("statTpl"),
    statJournals: document.getElementById("statJournals"),
    searchInput: document.getElementById("searchInput"),
    resetBtn: document.getElementById("resetBtn"),
    emptyResetBtn: document.getElementById("emptyResetBtn"),
    tierChips: document.getElementById("tierChips"),
    focusChips: document.getElementById("focusChips"),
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
    copyCliBtn: document.getElementById("copyCliBtn"),
    cliText: document.getElementById("cliText"),
    modalCodeBlock: document.getElementById("modalCodeBlock"),
    modalCodePreview: document.getElementById("modalCodePreview"),
    rawPyLink: document.getElementById("rawPyLink"),
  };

  function escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function sourceLink(url, label, primary = false) {
    if (!url) return "";
    try {
      const target = new URL(url);
      if (!["https:", "http:"].includes(target.protocol)) return "";
      return `<a class="link-btn${primary ? " primary" : ""}" href="${escapeHtml(target.href)}" target="_blank" rel="noopener noreferrer">${escapeHtml(label)}</a>`;
    } catch {
      return "";
    }
  }

  function normalizeFigure(raw, tax) {
    const source_kind = raw.sk || raw.source_kind || "";
    const title = raw.t || raw.title || "";
    const caption = raw.c || raw.caption || "";
    const authors = raw.a || raw.authors || "";
    const journal = raw.j || raw.journal || "";
    const journal_tier = raw.jt || raw.journal_tier || "unknown";
    const year = Number(raw.y || raw.year) || null;
    const paper_url = raw.u || raw.paper_url || "";
    const doi = raw.doi || (paper_url.match(/^https?:\/\/(?:dx\.)?doi\.org\/(10\..+)$/i) || [])[1] || "";
    const journal_citation = raw.journal_citation || "";
    const version = raw.source_version
      ? raw.source_version.replace("Author manuscript, published article linked by DOI", "作者稿，DOI 指向正式刊载版本")
        .replace(/^Author manuscript /, "作者稿 ")
      : VERSION_LABELS[source_kind] || "";
    const license = raw.lic || raw.license || "请查阅原文";
    const notes = String(raw.notes || "").trim();
    const figure_label = String(raw.figure_label || "").trim();
    const grid_evidence = GRID_EVIDENCE[raw.grid_evidence] || "";
    const uvex = /\bUVEX\b/i.test(raw.domain || title);
    const domain = uvex ? "空间天文观测 · UVEX 引力波后随观测" : raw.domain || "";
    const coverage_role = COVERAGE_ROLES[raw.coverage_role] || raw.coverage_role || "";
    const focus = raw.focus || raw.fc || [];
    const topics = [...new Set([...focus, ...(raw.tp || raw.topics || [])])];
    const figure_type = raw.ft || raw.figure_type || "unknown";
    const image = raw.img || raw.image || "";
    const width = Number(raw.w || raw.width) || null;
    const height = Number(raw.h || raw.height) || null;
    const quality_score = raw.q ?? raw.quality_score ?? null;
    const is_structural = (TYPE_PRIORITY[figure_type] ?? 2) < 2;
    const template_name = raw.tn || raw.template_name || "";
    const is_template = source_kind === "builtin-template";
    const supports_params = /^t(29|3[0-8])_/.test(template_name);
    const alns_evidence = ({caption:"图注明确提及 ALNS", title:"论文题名涉及 ALNS，图件为相关机制", paper:"论文采用 ALNS，具体图件请以图注为准"})[raw.alns_evidence] || "";
    const shortName = template_name.split("_")[0];
    const exact = [raw.id, template_name, shortName].filter(Boolean).map(k => k.toLowerCase());
    const templateType = shortName === "t35" ? "四阶段反馈框架 · JSON 参数绘图"
      : supports_params ? "JSON 参数绘图" : "Python 源码模板";
    const source = is_template
      ? [shortName.toUpperCase(), templateType].join(" · ")
      : [journal || "来源待核实", year].filter(Boolean).join(" · ");

    const topicLabels = topics.map((tp) => ((tax.topics[tp] || {}).label || "") + " " + tp).join(" ");
    // A broad type label can mention ALNS even when a paper is about another algorithm.
    const focusNames = focus.map(tp => [FOCUS_LABELS[tp] || tp, ...(FOCUS_ALIASES[tp] || [])].join(" ")).join(" ");
    const _hay = [raw.id, template_name, title, caption, journal, authors, paper_url,
      topicLabels, figure_type, focusNames, source, year, grid_evidence, figure_label, notes,
      doi, journal_citation, domain, coverage_role, alns_evidence]
      .join(" ").toLowerCase();

    return {
      id: raw.id,
      newReference: raw.new_reference === true,
      alns_evidence,
      directALNS: raw.alns_evidence === "caption",
      source_kind,
      title,
      caption,
      authors,
      journal,
      journal_tier,
      year,
      paper_url,
      doi,
      journal_citation,
      version,
      domain,
      coverage_role,
      license,
      license_url: raw.license_url,
      source_image_url: raw.source_image_url,
      notes,
      figure_label,
      grid_evidence,
      focus,
      exact,
      source,
      is_template,
      is_journal: !is_template && JOURNAL_TIERS.has(journal_tier),
      supports_params,
      topics,
      figure_type,
      is_structural,
      image,
      width,
      height,
      quality_score,
      template_name,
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
    if (state.exactMatch && fig !== state.exactMatch) return false;
    if (skipField !== "kind") {
      if (state.kind === "structural" && !fig.is_structural) return false;
      if (state.kind === "real" && fig.source_kind === "builtin-template") return false;
      if (state.kind === "journal" && !fig.is_journal) return false;
      if (state.kind === "recent" && !fig.newReference) return false;
      if (state.kind === "alns-caption" && !fig.directALNS) return false;
      if (state.kind === "template" && fig.source_kind !== "builtin-template") return false;
    }
    if (skipField !== "tier" && state.tier && fig.journal_tier !== state.tier) return false;
    if (skipField !== "focus" && state.focus && !fig.focus.includes(state.focus)) return false;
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
    const focusCounts = {};
    const topicCounts = {};
    const typeCounts = {};

    for (let i = 0; i < state.figures.length; i++) {
      const f = state.figures[i];
      if (matchesBaseWithout(f, "tier", queryTerms)) {
        tierCounts[f.journal_tier] = (tierCounts[f.journal_tier] || 0) + 1;
      }
      if (matchesBaseWithout(f, "focus", queryTerms)) {
        for (const key of f.focus) focusCounts[key] = (focusCounts[key] || 0) + 1;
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
      if (!state.figures.some(f => f.journal_tier === tid)) continue;
      const c = tierCounts[tid] || 0;
      tierHtml += `<button type="button" class="chip ${state.tier === tid ? "active" : ""}" data-tier="${tid}">${escapeHtml(meta.badge)} <span class="count">${c}</span></button>`;
    }
    els.tierChips.innerHTML = tierHtml;
    els.focusChips.innerHTML = [`<button type="button" class="chip ${state.focus ? "" : "active"}" aria-pressed="${!state.focus}" data-focus="">全部专题</button>`,
      ...Object.entries(FOCUS_LABELS).map(([key, name]) => (
        `<button type="button" class="chip ${state.focus === key ? "active" : ""}" aria-pressed="${state.focus === key}" data-focus="${key}">${name} <span class="count">${focusCounts[key] || 0}</span></button>`
      ))].join("");

    let topicHtml = `<button type="button" class="chip ${!state.topic ? "active" : ""}" data-topic="">全部方向</button>`;
    for (const [tpid, meta] of Object.entries(tax.topics)) {
      if (!els.focusChips.parentElement.hidden && FOCUS_LABELS[tpid]) continue;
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
    const query = state.query.toLowerCase();
    const canonical = EXACT_TOPICS.get(query.replace(/[-\s]+/g, " "));
    state.exactMatch = query && state.figures.find(f => f.exact.includes(query));
    const queryTerms = canonical ? [canonical] : query.split(/\s+/).filter(Boolean);
    const list = state.figures.filter((f) => matchesBaseWithout(f, "", queryTerms));
    const relevance = (fig) => {
      const focusHit = fig.focus.some(id => id === state.topic || id === query || id === canonical ||
        (query && queryTerms.every(word =>
          [FOCUS_LABELS[id], FOCUS_ALIASES[id]].join(" ").toLowerCase().includes(word))));
      const title = fig.title.toLowerCase();
      const direct = query && (title.includes(query) || fig.topics.includes(query));
      const alns = query === "alns" || state.focus === "alns-algorithms" || state.topic === "alns-algorithms";
      return (focusHit ? 10 : 0) + (direct ? 4 : 0) + (fig.focus.length ? 1 : 0)
        + (alns && fig.directALNS ? 6 : 0) + (/^t3[6-8]_/.test(fig.template_name) && !query ? 1 : 0);
    };

    list.sort((a, b) => {
      if (state.sort === "struct_tier_quality") {
        const delta = relevance(b) - relevance(a);
        if (delta) return delta;
        if (state.kind === "template" && a.supports_params !== b.supports_params) return a.supports_params ? -1 : 1;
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

    const hasFilter = Boolean(state.query || state.kind !== "all" || state.tier || state.focus || state.topic || state.figType);
    els.resetBtn.hidden = !hasFilter;

    renderChips(queryTerms);
    renderGrid(true);
  }

  function buildCardHtml(fig, idx, tax) {
    const tierMeta = tax.tiers[fig.journal_tier] || { badge: fig.journal_tier };
    const typeMeta = tax.figure_types[fig.figure_type] || { label: fig.figure_type };
    const topicTags = fig.topics
      .slice(0, 3)
      .map((tp) => `<span class="topic-tag">${escapeHtml(tp === "grid-heatmap-planning" && fig.grid_evidence
        ? fig.grid_evidence : (tax.topics[tp] || {}).label || tp)}</span>`)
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
          <div class="card-journal">${escapeHtml(fig.source)}</div>
          ${fig.domain ? `<div class="card-journal">${escapeHtml(fig.domain)}</div>` : ""}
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
    const journals = state.filtered.filter(f => f.is_journal).length;
    const templates = state.filtered.filter(f => f.is_template).length;
    els.resultsSummary.textContent =
      `匹配 ${matched} / ${total} · 期刊图 ${journals} · 其他论文图 ${matched - journals - templates} · 模板 ${templates} · 已展示 ${rendered}`;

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
      const qHint = state.query.replace(/[^\p{L}\p{N} _-]/gu, " ").trim().replace(/^-+/, "") || "ALNS";
      els.harvestHintCmd.textContent = `satplan-figure search '${qHint}' --limit 10 --json`;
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
    els.prevFigBtn.disabled = idx === 0;
    els.nextFigBtn.disabled = idx + 1 === state.filtered.length;
    els.modalImage.src = fig.image;
    els.modalImage.alt = fig.title;

    els.modalBadges.innerHTML = `
      <span class="tier-badge tier-${escapeHtml(fig.journal_tier)}">${escapeHtml(tierMeta.badge)}</span>
      <span class="type-pill">${escapeHtml(typeMeta.label)}</span>
    `;
    els.modalTitle.textContent = fig.is_template ? `${fig.source} — ${fig.title}` : fig.title;
    els.modalAuthors.textContent = fig.authors || "";
    const dimensions = fig.width && fig.height ? ` · ${fig.width}×${fig.height}` : "";

    const extra = (label, value) => value ? `<dt>${label}</dt><dd>${escapeHtml(value)}</dd>` : "";
    els.modalKv.innerHTML = `
      ${fig.is_template ? "" : extra("图件来源", [fig.journal_citation || fig.source, fig.version].filter(Boolean).join(" · "))}
      ${extra("DOI", fig.doi)}
      ${extra(fig.is_template ? "模板名称" : "原文图号", fig.is_template ? fig.template_name : fig.figure_label)}
      <dt>图件编号</dt><dd><code>${escapeHtml(fig.id)}</code>${dimensions}</dd>
      ${extra("研究场景", fig.domain)}
      ${extra("网格证据", fig.grid_evidence)}
      ${extra("ALNS 依据", fig.alns_evidence)}
      ${extra("覆盖规划", fig.coverage_role)}
      ${extra("参考说明", fig.notes)}
      <dt>筛选评分</dt><dd>${fig.quality_score == null ? "未评分" : escapeHtml(fig.quality_score) + " / 100"}</dd>
      <dt>许可</dt><dd>${escapeHtml(fig.license)}</dd>
    `;
    els.modalCaption.textContent = fig.caption;

    els.modalTopics.innerHTML = fig.topics
      .map((tp) => `<span class="topic-tag">${escapeHtml((tax.topics[tp] || {}).label || tp)}</span>`)
      .join("");

    let linksHtml = "";
    const lookup = `satplan-figure search --id '${fig.id.replace(/'/g, "''")}' --json`;
    let commands = [lookup];
    let instruction;
    if (fig.source_kind === "builtin-template") {
      linksHtml += `<a class="link-btn primary" href="${escapeHtml(fig.pdf_url)}" target="_blank" rel="noopener">下载矢量 PDF</a>`;
      linksHtml += `<a class="link-btn" href="${escapeHtml(fig.svg_url)}" target="_blank" rel="noopener">下载可编辑 SVG</a>`;
      linksHtml += `<a class="link-btn" href="${escapeHtml(fig.template_code_url)}" target="_blank" rel="noopener">Python 模板源码</a>`;
      const name = fig.template_name;
      if (/^t3[6-8]_/.test(name)) {
        linksHtml += '<a class="link-btn" href="mission/index.html">交互验证与 DeepSeek 排版</a>';
      }
      if (fig.supports_params) {
        commands.push(`satplan-figure params ${name}`,
          "# 按上述参数格式将真实输入写入 data.json，核对单位后执行下一行",
          `satplan-figure render ${name} --params data.json --out outputs/fig`);
        instruction = "请用 satplan-figure 检查模板参数，按我的研究数据填写 data.json。缺少输入时列出缺失项，保留单位与约束，勿用演示数据替代。";
        if (name.startsWith("t35_")) {
          instruction += "将方法整理为四个阶段，每阶段填写一个英文标题和三条英文步骤，另写一条反馈说明。按 params 输出核对字符限制。";
        }
      } else {
        commands.push(`satplan-figure render ${name} --out outputs/fig`);
        instruction = `请用 satplan-figure 渲染示例确认布局，再复制模板 ${name} 的源码，用我的数据和方法修改绘图逻辑并重新导出。该模板需修改 Python 源码。`;
      }
      els.modalCodeBlock.hidden = false;
      els.modalCodePreview.textContent = fig.code_preview || "";
      els.rawPyLink.href = fig.template_code_url;
    } else {
      linksHtml += sourceLink(fig.paper_url, "查看论文", true);
      linksHtml += sourceLink(fig.source_image_url, "查看原稿图件");
      linksHtml += sourceLink(fig.license_url, "查看许可条款");
      linksHtml += `<a class="link-btn" href="${escapeHtml(fig.image)}" target="_blank" rel="noopener">打开参考图</a>`;
      instruction = "请用 satplan-figure 查询此图。依据图注和 text_blueprint 的实测区域、留白、色板及置信度选取模板。仅借鉴构图，使用我提供的方法与数据重绘。算法步骤和箭头关系以研究说明为准。";
      if (fig.grid_evidence === GRID_EVIDENCE["grid-or-coverage"]) {
        instruction += "该图只提供网格或覆盖机理的参考。请按本研究的输入确定权重，勿从参考图推断权重。";
      }
      if (fig.domain) instruction += `参考场景为${fig.domain}。${fig.coverage_role}`;
      if (fig.domain.includes("UVEX")) instruction += "用于地球遥感时须另行提供地面网格、权重和观测约束。";
      els.modalCodeBlock.hidden = true;
    }
    const direct = fig.is_template ? `?template=${encodeURIComponent(fig.template_name)}` : `?id=${encodeURIComponent(fig.id)}`;
    els.modalLinks.innerHTML = linksHtml + `<a class="link-btn" href="${direct}" target="_blank" rel="noopener">此图直达链接</a>`;
    els.cliText.textContent = commands.join("\n");
    els.agentPromptText.textContent = [instruction, ...commands,
      "导出 PDF 和 PNG，核对科学含义、单位、连线与印刷字号，检查并修正 audit 报告中的问题。"].join("\n");
    els.modal.querySelector(".modal-meta").scrollTop = 0;

    els.modal.hidden = false;
    document.body.style.overflow = "hidden";
    els.closeModalBtn.focus();
  }

  function closeModal() {
    els.modal.hidden = true;
    state.activeIndex = -1;
    if (window.location.search) {
      const current = new URL(window.location);
      if (current.searchParams.has("template") || current.searchParams.has("id")) {
        current.searchParams.delete("template");
        current.searchParams.delete("id");
        history.replaceState(null, "", current.href);
      }
    }
    document.body.style.overflow = "";
    if (state.lastFocusedEl) {
      state.lastFocusedEl.focus();
    }
  }

  function resetAllFilters() {
    state.query = "";
    state.kind = "all";
    state.tier = "";
    state.focus = "";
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
      searchTimer = setTimeout(() => {
        state.query = els.searchInput.value.trim();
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

    els.focusChips.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-focus]");
      if (!btn) return;
      state.focus = btn.dataset.focus === state.focus ? "" : btn.dataset.focus;
      applyFilters();
      els.focusChips.querySelector(".active").focus({preventScroll: true});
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

    for (const [button, target] of [[els.copyPromptBtn, els.agentPromptText], [els.copyCliBtn, els.cliText]]) {
      const initial = button.textContent;
      button.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(target.textContent);
          button.textContent = "已复制";
        } catch {
          window.getSelection().selectAllChildren(target);
          button.textContent = "已选中，请手动复制";
        }
        setTimeout(() => { button.textContent = initial; }, 2200);
      });
    }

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
    els.statReal.textContent = st.real_figures ?? state.figures.filter(f => !f.is_template).length;
    els.statTpl.textContent = st.verified_templates ?? state.figures.filter(f => f.is_template).length;
    els.statJournals.textContent = st.journal_figures ?? state.figures.filter(f => f.is_journal).length;
    els.focusChips.parentElement.hidden = !state.figures.some(f => f.focus.length);
    if (!els.focusChips.parentElement.hidden) document.getElementById("topicLabel").textContent = "其他方向";

    bindEvents();
    setupInfiniteScroll();
    applyFilters();
    const params = new URLSearchParams(window.location.search);
    const target = (params.get("id") || params.get("template") || "").toLowerCase();
    if (target) {
      const fig = state.figures.find(f => f.exact.includes(target));
      state.query = els.searchInput.value = fig ? fig.id : target;
      applyFilters();
      if (fig) openModal(0);
    }
  }

  init().catch((err) => {
    els.resultsSummary.textContent = "加载图谱索引失败：" + err.message;
  });
})();
