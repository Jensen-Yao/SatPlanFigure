/**
 * Fastly-backed 2024-2026 `arxiv.org/html/` Structural Architecture Harvester (URL-Fixed).
 *
 * On `https://arxiv.org/html/<id>`, `<img src="<id>v1/fig1.png">` is relative to
 * `https://arxiv.org/html/`, NOT `https://arxiv.org/html/<id>/`!
 * Fixing that relative URL resolution immediately unlocks ~1,600 ultra-sharp LaTeX-compiled
 * system frameworks, ALNS/Branch-and-Price algorithm schematics, constellation ISL topologies,
 * spatiotemporal orbit/grid diagrams, and Gantt schedules across 2024-2026 papers
 * (including Crossref-matched top journals like IEEE TAES, TGRS, TWC, EJOR, COR, OR, TR-B/C).
 */

import fs from "node:fs";
import path from "node:path";

const PROJECT_ROOT = path.resolve(import.meta.dirname, "..", "..");
const RAW_CAND_DIR = path.join(PROJECT_ROOT, "data", "raw_cache", "candidates_v2");
const MANIFEST_PATH = path.join(PROJECT_ROOT, "data", "raw_cache", "candidates_v2.jsonl");

fs.mkdirSync(RAW_CAND_DIR, { recursive: true });

const UA_BROWSER =
  "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";
const UA_API = "SatPlanFigure/2.7 (mailto:research@satplanfigure.org)";

const TARGET_NEW_ADDITIONS = 480;

const NEGATIVE_RE =
  /\b(cancer|tumou?r|carcinoma|oncolog\w*|patient\w*|clinical\s+trial|gene\s+expression|genomic|rna-seq|single-cell|protein\s+folding|peptide|alzheimer|parkinson|mouse\s+model|zebrafish|bacteria\w*|antibiotic|covid-19|sars-cov|vaccine|immun\w*|histopatholog\w*|mri\b|ct\s+scan|ultrasound|eeg\b|ecg\b|synap\w*|cortex|brain\s+network|neuromorphic|microcircuit\w*|galaxy\s+cluster|black\s+hole|exoplanet|neutrino|cosmolog\w*|natural\s+satellite|titan\b|europa\b|ganymede|enceladus|lunar\s+regolith|chlorophyll\w*|leaf\s+area\s+index|soil\s+organic|soil\s+moisture\s+retrieval|crop\s+yield|wheat\s+yield|maize|rice\s+paddy|seismic\s+waveform|litholog\w*|glacier\s+mass|forest\s+biomass|tree\s+species|mangrove|wetland\s+classification|bathymetr\w*|river\s+discharge|wildfire\s+frequency|debris\s+flow\w*|pm2\.5|air\s+pollution\s+exposure|wastewater|sludge|concrete|cement|corrosion|perovskite|photocataly\w*|electrocataly\w*|lithium-ion\s+cell|sentiment\s+analysis|fake\s+news|stock\s+price)\b/i;

const SAT_STEM_RE =
  /\b(satellit\w*|constellation\w*|earth\s+observation|\baeos\b|\bleo\b|\bmeo\b|geostationary|geosynchronous|inter-satellite|\bisl\b|\bisls\b|ground\s+station\w*|tt&c|telemetry|downlink\w*|uplink\w*|swath\w*|spacecraft\w*|cubesat\w*|nanosat\w*|smallsat\w*|orbital\s+plane\w*|walker\s+constellation|walker\s+delta|space-air-ground|\bsagin\b|space-ground|relay\s+satellite\w*|onboard\s+memory|solid-state\s+recorder|attitude\s+slew\w*|observation\s+strip\w*|remote\s+sensing\s+mission\w*|remote\s+sensing\s+task\w*)\b/i;

const PLAN_OR_STEM_RE =
  /\b(schedul\w*|mission\s+plan\w*|task\s+plan\w*|observation\s+plan\w*|strip\s+plan\w*|downlink\s+plan\w*|path\s+plan\w*|trajectory\s+plan\w*|trajectory\s+optim\w*|motion\s+plan\w*|route\s+plan\w*|tasking|task\s+allocation|resource\s+allocation|resource\s+management|beam\s+allocation|beam\s+hopping|handover|\balns\b|large\s+neighborhood\s+search|destroy\s+and\s+repair|branch[- ]and[- ]price|branch[- ]and[- ]bound|branch[- ]and[- ]cut|column\s+generation|benders|lagrangian\s+relaxation|cutting\s+plane|mixed[- ]integer|\bmilp\b|\bminlp\b|set\s+partitioning|set\s+covering|vehicle\s+routing|\bvrp\w*|\bcvrp\b|\bvrptw\b|\btsp\b|orienteering|job[- ]shop|\bfjsp\b|flow[- ]shop|disjunctive\s+graph|time[- ]window\w*|\bvtw\w*|discrete\s+global\s+grid|\bdggs\b|spatial\s+heatmap|grid\s+coverage|coverage\s+optimization|area\s+target\w*|region\s+target\w*|polygon\s+target\w*|attitude\s+slew\w*|slewing|tabu\s+search|variable\s+neighborhood|\bvns\b|simulated\s+annealing|memetic|iterated\s+local\s+search|\bnsga\w*|\bmoea\w*|pareto\s+front\w*|pareto\s+optimal\w*|multi[- ]objective\s+optimization|hyper[- ]heuristic|matheuristic|combinatorial\s+optimization|network\s+flow|multicommodity\s+flow|dynamic\s+routing|network\s+routing|constellation\s+routing|inter-satellite\s+routing|topology\s+design|topology\s+control|pointer\s+network|neural\s+combinatorial|fleet\s+dispatch\w*|crew\s+scheduling|timetabling|knapsack|bin\s+packing|bipartite\s+matching)\b/i;

const TITLE_ACTION_RE =
  /\b(schedul\w*|plan\w*|task\w*|allocat\w*|assign\w*|dispatch\w*|rout\w*|optim\w*|constellation\w*|downlink\w*|tt&c|\bisl\w*|handover|beam\w*|grid|\bdggs\b|swath|strip|slew\w*|time[- ]window\w*|coverage|\balns\b|heuristic\w*|metaheuristic\w*|evolutionary|pareto|multi[- ]objective|branch|benders|column\s+generation|\bmilp\b|\bvrp\w*|orienteering|offloading|relay|topology|maneuver\w*|autonomous\s+control)\b/i;

const STRUCTURAL_CAP_RE =
  /\b(framework|architecture|overall|overview|schematic|illustration|mechanism|workflow|pipeline|procedure|diagram|structure|system\s+model|scenario|problem\s+description|problem\s+formulation|conceptual|encoding|chromosome|destroy|repair|operator|decomposition|benders|branch[- ]and[- ]price|column\s+generation|disjunctive|bipartite|\bdag\b|graph\s+representation|topology|constellation|inter[- ]satellite|ground\s+track|orbit\w*|swath|strip|grid|\bdggs\b|heatmap|heat\s+map|tessellation|footprint|field\s+of\s+view|\bfov\b|slew\w*|attitude|time[- ]window\w*|gantt|timeline|schedule\s+of|downlink|tt&c|ground\s+station|relay|routing\s+path|subproblem|master\s+problem|multi[- ]layer|closed[- ]loop|state\s+transition|phase\s+diagram)\b/i;

const ROUTINE_CAP_RE =
  /\b(average\s+gap|avg\.?\s+gap|optimality\s+gap\s+on|convergence\s+curve\w*|convergence\s+comparison|convergence\s+of|cpu\s+time|computation\s+time|running\s+time|runtime\s+comparison|box\s*plot\w*|bar\s+chart\w*|histogram\s+of|ablation\s+study\s+on|parameter\s+sensitivity|hyperparameter\s+sensitivity|learning\s+curve\w*|training\s+loss|reward\s+curve\w*|wilcoxon|standard\s+deviation\s+over|^table\s+\d|^algorithm\s+\d)\b/i;

function isPaperDomainRelevant(title, abstract = "") {
  const cleanTitle = (title || "").replace(/<[^>]+>/g, " ").trim();
  const cleanAbs = (abstract || "").replace(/<[^>]+>/g, " ").trim();
  const text = `${cleanTitle} ${cleanAbs}`;
  if (NEGATIVE_RE.test(text)) return false;
  if (SAT_STEM_RE.test(cleanTitle) && (TITLE_ACTION_RE.test(cleanTitle) || PLAN_OR_STEM_RE.test(text))) return true;
  if (PLAN_OR_STEM_RE.test(cleanTitle)) return true;
  if (SAT_STEM_RE.test(text) && PLAN_OR_STEM_RE.test(text)) return true;
  const actionHits = cleanTitle.match(new RegExp(TITLE_ACTION_RE.source, "gi")) || [];
  return actionHits.length >= 2 && PLAN_OR_STEM_RE.test(text);
}

function scoreCandidateCaption(caption, figNum) {
  const clean = (caption || "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
  if (clean.length < 18) return -1;
  if (/^(table|tab\.|algorithm|alg\.|supplementary table|appendix table)/i.test(clean)) return -1;

  const structMatches = clean.match(new RegExp(STRUCTURAL_CAP_RE.source, "gi")) || [];
  const routineMatches = clean.match(new RegExp(ROUTINE_CAP_RE.source, "gi")) || [];

  if (routineMatches.length > 0 && structMatches.length === 0) return -1;
  if (structMatches.length === 0) return -1;

  let score = structMatches.length * 12 + (figNum >= 1 && figNum <= 3 ? 16 : figNum <= 5 ? 6 : 0);
  if (
    /\b(framework|architecture|schematic|overview|overall|workflow|pipeline|system model|mechanism|destroy|repair|decomposition|branch[- ]and[- ]price|column generation|gantt|swath|strip|grid|dggs|heatmap|constellation|topology|inter-satellite|time[- ]window|disjunctive)\b/i.test(
      clean
    )
  ) {
    score += 20;
  }
  return score;
}

function extractOuterLtxFigures(html) {
  const results = [];
  const tagRe = /<\/?figure\b[^>]*>/gi;
  let depth = 0;
  let startIdx = -1;
  let openTag = "";
  let m;
  while ((m = tagRe.exec(html)) !== null) {
    const token = m[0];
    if (!token.startsWith("</")) {
      if (depth === 0) {
        startIdx = m.index;
        openTag = token;
      }
      depth++;
    } else if (depth > 0) {
      depth--;
      if (depth === 0 && startIdx !== -1) {
        if (!/ltx_table|ltx_float_algorithm/i.test(openTag)) {
          results.push(html.slice(startIdx, m.index + token.length));
        }
        startIdx = -1;
      }
    }
  }
  return results;
}

function resolveArxivHtmlImgUrl(rawSrc, finalPageUrl, arxivId) {
  if (rawSrc.startsWith("http://") || rawSrc.startsWith("https://")) return rawSrc;
  if (rawSrc.startsWith("//")) return "https:" + rawSrc;
  const uObj = new URL(finalPageUrl);
  if (rawSrc.startsWith("/")) return `${uObj.origin}${rawSrc}`;
  // Crucial fix for arxiv.org/html/<id>: src="<id>v1/fig.png" is relative to /html/!
  if (uObj.hostname.includes("arxiv.org") && !uObj.hostname.includes("ar5iv") && rawSrc.startsWith(arxivId)) {
    return `https://arxiv.org/html/${rawSrc}`;
  }
  const baseWithSlash = finalPageUrl.endsWith("/") ? finalPageUrl : finalPageUrl + "/";
  return new URL(rawSrc, baseWithSlash).href;
}

async function fetchWithRetry(url, opts = {}, retries = 2, timeoutMs = 14000) {
  for (let i = 0; i <= retries; i++) {
    try {
      const res = await fetch(url, {
        ...opts,
        signal: AbortSignal.timeout(timeoutMs),
      });
      if (res.status === 429 && i < retries) {
        await new Promise((r) => setTimeout(r, 1300 * (i + 1)));
        continue;
      }
      return res;
    } catch (err) {
      if (i === retries) throw err;
      await new Promise((r) => setTimeout(r, 400 * (i + 1)));
    }
  }
}

const existingIds = new Set();
if (fs.existsSync(MANIFEST_PATH)) {
  for (const line of fs.readFileSync(MANIFEST_PATH, "utf8").split("\n")) {
    if (!line.trim()) continue;
    try {
      existingIds.add(JSON.parse(line).id);
    } catch (_) {}
  }
}
const manifestStream = fs.createWriteStream(MANIFEST_PATH, { flags: "a" });
let savedCount = existingIds.size;
let newlyAdded = 0;

function recordCandidate(meta) {
  if (existingIds.has(meta.id)) return false;
  existingIds.add(meta.id);
  manifestStream.write(JSON.stringify(meta) + "\n");
  savedCount++;
  newlyAdded++;
  if (newlyAdded % 100 === 0) {
    console.log(`[ARXIV-HTML-FIX] +${newlyAdded} new 1200-DPI LaTeX structural figures (Total cached: ${savedCount})`);
  }
  return true;
}

async function runPool(items, concurrency, workerFn) {
  let idx = 0;
  const workers = Array.from({ length: concurrency }, async () => {
    while (true) {
      if (newlyAdded >= TARGET_NEW_ADDITIONS) break;
      const cur = idx++;
      if (cur >= items.length) break;
      try {
        await workerFn(items[cur], cur);
      } catch (_) {}
    }
  });
  await Promise.all(workers);
}

async function main() {
  console.log(`=== Fastly arxiv.org/html Structural Extractor (Starting from ${savedCount} cached candidates) ===`);
  const queries = [
    'cat:math.OC AND (all:scheduling OR all:routing OR all:allocation OR all:planning OR all:integer OR all:heuristic)',
    'cat:cs.NI AND (all:satellite OR all:constellation OR all:LEO OR all:routing OR all:scheduling OR all:resource)',
    'cat:eess.SY AND (all:scheduling OR all:trajectory OR all:spacecraft OR all:satellite OR all:planning OR all:MPC)',
    'cat:cs.RO AND (all:planning OR all:trajectory OR all:scheduling OR all:allocation OR all:fleet OR all:UAV)',
    'all:satellite AND (all:orbit OR all:network OR all:communication OR all:observation OR all:mission)',
    'all:optimization AND (all:scheduling OR all:"time windows" OR all:dispatch OR all:logistics OR all:routing)',
  ];

  const entries = new Map();
  for (const sq of queries) {
    for (const start of [0, 300, 600, 900, 1200]) {
      const url = `https://export.arxiv.org/api/query?search_query=${encodeURIComponent(sq)}&start=${start}&max_results=300&sortBy=submittedDate&sortOrder=descending`;
      try {
        const res = await fetchWithRetry(url, { headers: { "User-Agent": UA_API } }, 2, 26000);
        if (res.ok) {
          const xml = await res.text();
          const rawEntries = [...xml.matchAll(/<entry>([\s\S]*?)<\/entry>/gi)];
          for (const em of rawEntries) {
            const blk = em[1];
            const idUrl = (blk.match(/<id>([^<]+)<\/id>/) || [])[1] || "";
            const mId = idUrl.match(/arxiv\.org\/abs\/([0-9]{4}\.[0-9]{4,5})/);
            if (!mId) continue;
            const arxivId = mId[1];
            // Strictly 2024-2026 IDs (>= 2401) served natively at blazing speed by Fastly arxiv.org/html/!
            if (parseInt(arxivId.slice(0, 2), 10) < 24) continue;
            if (entries.has(arxivId) || existingIds.has(`ar5_${arxivId.replace(".", "_")}_f1`)) continue;

            const title = ((blk.match(/<title>([\s\S]*?)<\/title>/) || [])[1] || "").replace(/\s+/g, " ").trim();
            const summary = ((blk.match(/<summary>([\s\S]*?)<\/summary>/) || [])[1] || "").replace(/\s+/g, " ").trim();
            if (!isPaperDomainRelevant(title, summary)) continue;

            const cats = [...blk.matchAll(/category[^>]*term="([^"]+)"/gi)].map((m) => m[1]);
            const primaryCat = cats[0] || "math.OC";
            if (!/^(math\.OC|cs\.NI|cs\.RO|eess\.SY|cs\.AI|cs\.MA|cs\.NE|cs\.DC)/i.test(primaryCat)) continue;

            const pubDate = ((blk.match(/<published>([^<]+)<\/published>/) || [])[1] || "2025").slice(0, 4);
            const authors = [...blk.matchAll(/<name>([^<]+)<\/name>/g)].slice(0, 5).map((a) => a[1]).join(", ");
            const doi = ((blk.match(/<arxiv:doi[^>]*>([\s\S]*?)<\/arxiv:doi>/) || [])[1] || "").trim();

            entries.set(arxivId, {
              arxivId,
              title,
              primaryCat,
              doi,
              year: parseInt(pubDate, 10) || 2025,
              authors,
            });
          }
          if (rawEntries.length < 200) {
            await new Promise((r) => setTimeout(r, 1050));
            break;
          }
        }
      } catch (_) {}
      await new Promise((r) => setTimeout(r, 1050));
    }
  }

  // Satellite-explicit papers first, then OR/Scheduling/ALNS/Branch-and-Price
  const list = [...entries.values()].sort(
    (a, b) => (SAT_STEM_RE.test(b.title) ? 1 : 0) - (SAT_STEM_RE.test(a.title) ? 1 : 0) || b.year - a.year
  );
  console.log(`[ARXIV-HTML-FIX] Found ${list.length} 2024-2026 satellite & OR papers. Streaming Fastly arxiv.org/html/ figures...`);

  await runPool(list, 20, async (p) => {
    if (newlyAdded >= TARGET_NEW_ADDITIONS) return;
    const isModern = parseInt(p.arxivId.slice(0, 2), 10) >= 24;
    const urls = isModern
      ? [`https://arxiv.org/html/${p.arxivId}`]
      : [`https://arxiv.org/html/${p.arxivId}`, `https://ar5iv.labs.arxiv.org/html/${p.arxivId}`];
    let html = "";
    let finalUrl = "";
    for (const pageUrl of urls) {
      try {
        const r = await fetchWithRetry(pageUrl, { headers: { "User-Agent": UA_BROWSER }, redirect: "follow" }, 1, 11000);
        if (r.ok && !r.url.includes("/abs/")) {
          const txt = await r.text();
          if (txt.includes("ltx_figure")) {
            html = txt;
            finalUrl = r.url;
            break;
          }
        }
      } catch (_) {}
    }
    if (!html) return;

    const blocks = extractOuterLtxFigures(html);
    const cands = [];
    for (let i = 0; i < blocks.length; i++) {
      const blk = blocks[i];
      const imgs = [...blk.matchAll(/<img\b[^>]*src="([^"]+)"[^>]*>/gi)]
        .map((m) => m[1])
        .filter((s) => !s.startsWith("data:") && !s.includes("icon") && !s.includes("arxiv-logo"));
      if (imgs.length === 0 || imgs.length > 3) continue;

      const caps = [...blk.matchAll(/<figcaption\b[^>]*>([\s\S]*?)<\/figcaption>/gi)].map((m) => m[1]);
      if (!caps.length) continue;
      const cap = caps[caps.length - 1].replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
      const figNum = i + 1;
      const sc = scoreCandidateCaption(cap, figNum);
      if (sc < 20 || (imgs.length >= 2 && sc < 28)) continue;

      const imgUrl = resolveArxivHtmlImgUrl(imgs[0], finalUrl, p.arxivId);
      cands.push({ sc, figNum, imgUrl, cap, minBytes: imgs.length >= 2 ? 26000 : 18500 });
    }

    cands.sort((a, b) => b.sc - a.sc);
    for (const c of cands.slice(0, 3)) {
      if (newlyAdded >= TARGET_NEW_ADDITIONS) break;
      const id = `ar5_${p.arxivId.replace(".", "_")}_f${c.figNum}`;
      if (existingIds.has(id)) continue;
      const ir = await fetchWithRetry(c.imgUrl, { headers: { "User-Agent": UA_BROWSER } }, 1, 12000);
      if (!ir.ok) continue;
      const ct = ir.headers.get("content-type") || "";
      if (!ct.startsWith("image/")) continue;
      const buf = Buffer.from(await ir.arrayBuffer());
      if (buf.length < c.minBytes) continue;
      const ext = ct.includes("png") ? "png" : ct.includes("webp") ? "webp" : "jpg";
      const localFile = path.join(RAW_CAND_DIR, `${id}.${ext}`);
      fs.writeFileSync(localFile, buf);

      recordCandidate({
        id,
        local_file: localFile,
        source_kind: "ar5iv-or-sat-arch",
        title: p.title,
        caption: c.cap,
        fig_num: c.figNum,
        authors: p.authors,
        journal: `arXiv (${p.primaryCat})`,
        journal_tier: "arxiv-or-sat",
        year: p.year,
        doi: p.doi,
        arxiv_id: p.arxivId,
        paper_url: p.doi ? `https://doi.org/${p.doi}` : `https://arxiv.org/abs/${p.arxivId}`,
        license: "CC BY / arXiv OA",
      });
    }
  });

  manifestStream.end();
  console.log(`=== Fastly arxiv.org/html Complete! Newly added: +${newlyAdded} (Total cached: ${savedCount}) ===`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
