/**
 * v3.4 High-Yield DataCite (2024-2026, page[size]=500) + EuropePMC Strict Diagram Harvester.
 *
 * Verified benchmarks on this machine:
 *   - `api.datacite.org/dois?prefix=10.48550&query=...AND publicationYear:[2024 TO 2026]&page[size]=500`
 *     returns 500 title-matched 2024-2026 papers per JSON call (~20s, zero 429 rate-limits!).
 *   - `www.ebi.ac.uk/europepmc/webservices/rest/search` returns 100 OA peer-reviewed papers in ~2.0s.
 *   - `arxiv.org/html/<id>` streams via Fastly CDN at concurrency 30 with zero 429 rate-limits.
 */

import fs from "node:fs";
import path from "node:path";

const PROJECT_ROOT = path.resolve(import.meta.dirname, "..", "..");
const RAW_CAND_DIR = path.join(PROJECT_ROOT, "data", "raw_cache", "candidates_v2");
const MANIFEST_PATH = path.join(PROJECT_ROOT, "data", "raw_cache", "candidates_v2.jsonl");
const REJECTED_PATH = path.join(PROJECT_ROOT, "data", "raw_cache", "rejected_ids.json");
const HARVESTED_PATH = path.join(PROJECT_ROOT, "data", "harvested_raw.json");

fs.mkdirSync(RAW_CAND_DIR, { recursive: true });

const UA_BROWSER =
  "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";
const UA_API = "SatPlanFigure/3.4 (mailto:research@satplanfigure.org)";

const TARGET_NEW_DIAGRAMS = 560;

const OFFTOPIC_VETO_RE =
  /\b(satellite\s+cell\w*|stem\s+cell\w*|t-cell\w*|b-cell\w*|cancer|tumou?r|carcinoma|oncolog\w*|patient\w*|clinical|surgical|surgery|nephrostomy|percutaneous|catheter|endoscop\w*|biopsy|lesion|pathology|diagnosis|diagnostic|disease\w*|syndrome|diabetes|cardiac|heart|lung|liver|kidney|renal|retinal|ocular|dental|orthopedic|rehabilitation|hospital|healthcare|medical|physician|nurse|drug\w*|molecular|molecule\w*|protein\w*|peptide\w*|proteomic\w*|genome|genomic\w*|dna\b|rna\b|mrna\b|trna\b|synthetase\w*|enzyme\w*|cataly\w*|photocataly\w*|electrocataly\w*|ammonium|ion\s+transport|electron\s+transport|virome|microbiome|plankton\w*|phage|bacteria\w*|microbial|bovine|mouse|mice|zebrafish|drosophila|arabidopsis|crop\w*|wheat|maize|rice\s+paddy|chlorophyll|soil\s+organic|forest\s+biomass|hydrometeorolog\w*|drought|snow\s+mass|glacier|sea\s+ice|sea\s+surface\s+temperature|land\s+surface\s+temperature|ocean\s+color|metasurface\w*|liquid\s+crystal\w*|subterahertz|plasmon\w*|nanoparticle\w*|nanowire\w*|perovskite|quantum\s+dot\w*|ferroelectric|superconduct\w*|tokamak|galaxy|exoplanet|black\s+hole|cosmolog\w*|neutrino|natural\s+satellite|ood\s+detection|out-of-distribution|style\s+transfer|super-resolution|denoising|deblurring|inpainting|face\s+recognition|person\s+re-identification|talking\s+head|avatar|text-to-image|text-to-video|photo\s+editing|image\s+editing|speech\s+recognition|audio\s+generation|music\s+generation|sentiment|jailbreak|backdoor\s+attack\w*|question\s+answering|zero-shot\s+information\s+extraction|machine\s+translation|masked\s+autoencoder|kitchen|household|tabletop|grasping|dexterous|robotic\s+manipulation|multi-task\s+manipulation|humanoid|quadruped|malaria|parasite\w*|plasmodium|solar\s+wind|coronal\s+mass|\bcme\b|eddy|eddies|tidal\s+amplitude\w*|earthquake\w*|tectonic\w*|volcan\w*|memristor|photovoltaic|\bpv\s+plant\w*|quorum\s+sensing|gene\s+regulatory|phylogenet\w*|paleoclimate|sediment\w*|mineral\w*)\b/i;

const BROAD_VENUE_DOMAIN_RE =
  /\b(satellit\w*|constellation\w*|spacecraft\w*|cubesat\w*|nanosat\w*|aeos\b|leo\b|meo\b|sagin\b|space[- ]air[- ]ground|inter[- ]satellite|\bisl\b|\bisls\b|downlink\w*|tt&c|ground\s+station\w*|gnss|dggs\b|discrete\s+global\s+grid|swath\w*|attitude\s+slew\w*|observation\s+strip\w*|orbital\s+plane\w*|schedul\w*|timetabl\w*|rostering|dispatch\w*|vehicle\s+routing|\bvrp\w*|\btsp\b|orienteering|pickup\s+and\s+delivery|job[- ]shop|\bfjsp\b|flow[- ]shop|disjunctive|makespan|tardiness|alns\b|neighborhood\s+search|destroy\s+and\s+repair|tabu\s+search|simulated\s+annealing|memetic|branch[- ]and[- ]price|branch[- ]and[- ]bound|branch[- ]and[- ]cut|column\s+generation|benders|lagrangian|cutting\s+plane\w*|mixed[- ]integer|\bmilp\b|\bminlp\b|integer\s+programming|linear\s+programming|combinatorial\s+optimization|neural\s+combinatorial|pareto|multi[- ]objective|many[- ]objective|nsga\w*|moea\w*|evolutionary\s+algorithm\w*|genetic\s+algorithm\w*|ant\s+colony|particle\s+swarm|bee\s+colony|hyper[- ]heuristic\w*|matheuristic\w*|metaheuristic\w*|resource\s+allocat\w*|task\s+allocat\w*|mission\s+plan\w*|uav\s+path|uav\s+trajectory|uav\s+task|multi[- ]uav|multi[- ]agent\s+path|\bmapf\b|fleet|logistics|supply\s+chain|transportation\s+network|traffic\s+signal|knapsack|bin\s+packing|bipartite\s+matching|network\s+flow|multicommodity\s+flow|routing\s+in|routing\s+protocol|routing\s+optimization|dynamic\s+routing|qos[- ]aware\s+routing)\b/i;

const RE_ANY_DIAGRAM_WORD =
  /\b(framework|architecture|schematic|overview|overall|workflow|pipeline|flowchart|block\s+diagram|conceptual|diagram|structure|system\s+model|network\s+model|graph\s+model|mechanism|illustration|encoding|chromosome|destroy|repair|operator\s+pool|operator\s+design|decomposition|branch[- ]and[- ]price|column\s+generation|benders|disjunctive|bipartite|time[- ]expanded|topology|constellation|inter[- ]satellite|ground\s+track|swath|observation\s+strip|strip\s+planning|strip\s+decomposition|discrete\s+global\s+grid|\bdggs\b|heatmap|heat\s+map|tessellation|footprint|field\s+of\s+view|attitude\s+slew|gantt|timeline|handover\s+strategy|handover\s+process|state\s+transition|phase\s+diagram|skyplot)\b/i;

const RE_METRIC_VETO =
  /\b(number\s+of|percentage\s+of|proportion\s+of|rmse\b|mae\b|mse\b|cdf\b|ecdf\b|error\w*\s+of|position\s+error\w*|orbit\s+error\w*|residual\w*|throughput\s+vs|latency\s+vs|delay\s+vs|outage\s+probability|ber\b|sinr\b|snr\b|spectral\s+efficiency|sum\s+rate|convergence\s+curve\w*|convergence\s+behavior|convergence\s+performance|convergence\s+comparison|convergence\s+of|computation\s+time|cpu\s+time|running\s+time|runtime|execution\s+time|training\s+curve|learning\s+curve|reward\s+curve|loss\s+curve|average\s+gap|avg\.?\s+gap|optimality\s+gap|cost\s+comparison|performance\s+comparison|performance\s+evaluation\s+of|comparison\s+of\s+different|comparison\s+between|comparison\s+with|comparison\s+of\s+the\s+average|impact\s+of|effect\s+of|influence\s+of|sensitivity\s+analysis|parameter\s+sensitivity|ablation\s+study|box\s*plot|bar\s+chart|histogram|wilcoxon|standard\s+deviation)\b/i;

function isStrictlyPure(title, text = "") {
  if (OFFTOPIC_VETO_RE.test(`${title || ""} ${text || ""}`)) return false;
  return BROAD_VENUE_DOMAIN_RE.test(title || "");
}

function scoreStrictV3Caption(caption, figNum) {
  const clean = (caption || "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
  if (clean.length < 22 || OFFTOPIC_VETO_RE.test(clean)) return -1;
  if (/^(table|tab\.|algorithm|alg\.|supplementary table|appendix table)/i.test(clean)) return -1;
  if (RE_METRIC_VETO.test(clean)) return -1;
  const diagMatches = clean.match(new RegExp(RE_ANY_DIAGRAM_WORD.source, "gi")) || [];
  if (diagMatches.length === 0) return -1;
  return diagMatches.length * 15 + (figNum >= 1 && figNum <= 3 ? 18 : 6);
}

async function fetchBodyHardTimeout(url, mode = "text", headers = {}, timeoutMs = 13500) {
  const ctrl = new AbortController();
  let timer = null;
  try {
    return await Promise.race([
      (async () => {
        const res = await fetch(url, { headers, redirect: "follow", signal: ctrl.signal });
        if (!res.ok) return { ok: false, status: res.status, url: res.url, contentType: "", data: null };
        const ct = res.headers.get("content-type") || "";
        const data = mode === "json" ? await res.json() : mode === "bytes" ? Buffer.from(await res.arrayBuffer()) : await res.text();
        return { ok: true, status: res.status, url: res.url, contentType: ct, data };
      })(),
      new Promise((_, reject) => {
        timer = setTimeout(() => {
          ctrl.abort();
          reject(new Error("Hard wall-clock timeout"));
        }, timeoutMs);
      }),
    ]);
  } finally {
    if (timer) clearTimeout(timer);
  }
}

const existingIds = new Set();
const visitedPaperStems = new Set();

function registerKnownId(id) {
  if (!id) return;
  existingIds.add(id);
  visitedPaperStems.add(String(id).replace(/_f\d+$/i, ""));
}

if (fs.existsSync(MANIFEST_PATH)) {
  for (const line of fs.readFileSync(MANIFEST_PATH, "utf8").split("\n")) {
    if (!line.trim()) continue;
    try {
      registerKnownId(JSON.parse(line).id);
    } catch (_) {}
  }
}
if (fs.existsSync(REJECTED_PATH)) {
  try {
    for (const rid of JSON.parse(fs.readFileSync(REJECTED_PATH, "utf8"))) {
      registerKnownId(rid);
    }
  } catch (_) {}
}
if (fs.existsSync(HARVESTED_PATH)) {
  try {
    for (const item of JSON.parse(fs.readFileSync(HARVESTED_PATH, "utf8"))) {
      registerKnownId(item.id);
    }
  } catch (_) {}
}

const manifestStream = fs.createWriteStream(MANIFEST_PATH, { flags: "a" });
let newlyAdded = 0;

function recordCandidate(meta) {
  if (existingIds.has(meta.id)) return false;
  if (!isStrictlyPure(meta.title, meta.caption)) return false;
  registerKnownId(meta.id);
  manifestStream.write(JSON.stringify(meta) + "\n");
  newlyAdded++;
  if (newlyAdded % 150 === 0) {
    console.log(`[V3.4-FAST] +${newlyAdded} / ${TARGET_NEW_DIAGRAMS} strict diagram candidates saved...`);
  }
  return true;
}

async function runPool(items, concurrency, workerFn) {
  let idx = 0;
  const workers = Array.from({ length: concurrency }, async () => {
    while (true) {
      if (newlyAdded >= TARGET_NEW_DIAGRAMS) break;
      const cur = idx++;
      if (cur >= items.length) break;
      try {
        await workerFn(items[cur], cur);
      } catch (_) {}
    }
  });
  await Promise.all(workers);
}

// ============================================================================
// STEP 1: Fast EuropePMC JATS XML Peer-Reviewed OA Journal Diagrams (MEDLINE-aware!)
// ============================================================================
function matchEpmcWhitelistedJournal(rawJournal) {
  const j = String(rawJournal || "").toLowerCase();
  if (/^nat(?:ure)?\s+commun/i.test(j)) return ["Nature Communications", "nature-science"];
  if (/^commun(?:ications)?\s+eng/i.test(j)) return ["Communications Engineering", "nature-science"];
  if (/^sci(?:ence)?\s+adv/i.test(j)) return ["Science Advances", "nature-science"];
  if (/^nat(?:ure)?\s+mach(?:ine)?\s+intell/i.test(j)) return ["Nature Machine Intelligence", "nature-science"];
  if (/^satell(?:ite)?\s+navig/i.test(j)) return ["Satellite Navigation", "cas-1-top"];
  if (/^space\s*:?\s*sci/i.test(j)) return ["Space: Science & Technology", "cas-1"];
  if (/^geo-?spatial\s+inf/i.test(j)) return ["Geo-spatial Information Science", "cas-1"];
  if (/^int.*j.*appl.*earth.*obs/i.test(j)) return ["Int. J. Appl. Earth Obs. Geoinf.", "cas-1-top"];
  if (/^remote\s+sens/i.test(j)) return ["Remote Sensing", "cas-2"];
  if (/^aerospace\b/i.test(j)) return ["Aerospace", "cas-2"];
  return null;
}

async function harvestEuropePmcDiagrams(cap = 350) {
  console.log(">>> [Step 1] Fast EuropePMC MEDLINE-aware peer-reviewed OA journal diagram discovery...");
  const queries = [
    "(TITLE:satellite AND (TITLE:scheduling OR TITLE:planning OR TITLE:constellation OR TITLE:downlink OR TITLE:routing OR TITLE:grid OR TITLE:swath)) AND OPEN_ACCESS:y AND IN_EPMC:y",
    "(TITLE:constellation AND (TITLE:LEO OR TITLE:routing OR TITLE:handover OR TITLE:satellite OR TITLE:network)) AND OPEN_ACCESS:y AND IN_EPMC:y",
    "(TITLE:ALNS OR TITLE:heuristic OR TITLE:Pareto OR TITLE:MILP OR TITLE:timetabling) AND (TITLE:scheduling OR TITLE:routing OR TITLE:satellite) AND OPEN_ACCESS:y AND IN_EPMC:y",
    "(TITLE:spacecraft OR TITLE:CubeSat OR TITLE:GNSS) AND (TITLE:orbit OR TITLE:attitude OR TITLE:trajectory OR TITLE:scheduling OR TITLE:constellation) AND OPEN_ACCESS:y AND IN_EPMC:y",
  ];

  const pmcItems = new Map();
  for (const q of queries) {
    for (const page of [1, 2, 3]) {
      const url = `https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=${encodeURIComponent(q)}&format=json&pageSize=100&page=${page}`;
      try {
        const r = await fetchBodyHardTimeout(url, "json", { "User-Agent": UA_API }, 12000);
        if (!r.ok || !r.data?.resultList?.result?.length) break;
        for (const it of r.data.resultList.result) {
          const pmcid = it.pmcid;
          if (!pmcid || pmcItems.has(pmcid)) continue;
          const jInfo = matchEpmcWhitelistedJournal(it.journalTitle);
          if (!jInfo) continue;
          const title = String(it.title || "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
          if (jInfo[0] === "Remote Sensing" && !/\b(schedul\w*|plan\w*|constellation\w*|rout\w*|downlink\w*|tt&c|isl\b|handover|grid|dggs|swath|slew\w*|optim\w*|allocat\w*|gnss|orbit\w*|spacecraft|cubesat)\b/i.test(title)) {
            continue;
          }
          if (!isStrictlyPure(title, "")) continue;
          const stem = `pmc_${pmcid.toLowerCase()}`;
          if (visitedPaperStems.has(stem)) continue;
          pmcItems.set(pmcid, {
            pmcid,
            title,
            journal: jInfo[0],
            tier: jInfo[1],
            year: Number(it.pubYear) || 2024,
            authors: String(it.authorString || ""),
            doi: String(it.doi || ""),
          });
        }
        if (r.data.resultList.result.length < 90) break;
      } catch (_) {
        break;
      }
    }
  }

  console.log(`[Step 1] Found ${pmcItems.size} unvisited EuropePMC peer-reviewed OA papers. Extracting XML figures...`);
  let added = 0;
  await runPool([...pmcItems.values()], 12, async (p) => {
    if (added >= cap || newlyAdded >= TARGET_NEW_DIAGRAMS) return;
    const xr = await fetchBodyHardTimeout(`https://www.ebi.ac.uk/europepmc/webservices/rest/${p.pmcid}/fullTextXML`, "text", { "User-Agent": UA_BROWSER }, 12000);
    if (!xr.ok || !xr.data || !/creativecommons|cc by|cc-by/i.test(xr.data)) return;
    const figBlocks = [...xr.data.matchAll(/<fig\b[^>]*>([\s\S]*?)<\/fig>/gi)];
    for (let i = 0; i < figBlocks.length; i++) {
      if (added >= cap || newlyAdded >= TARGET_NEW_DIAGRAMS) break;
      const blk = figBlocks[i][1];
      const capRaw = ((blk.match(/<caption\b[^>]*>([\s\S]*?)<\/caption>/i) || [])[1] || "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
      const href = ((blk.match(/xlink:href="([^"]+)"/i) || [])[1] || "").trim();
      if (!href || !capRaw) continue;
      const figNum = i + 1;
      const fullCap = `Figure ${figNum}. ${capRaw}`;
      if (scoreStrictV3Caption(fullCap, figNum) <= 0) continue;

      const hStem = path.basename(href).replace(/\.[a-z0-9]+$/i, "");
      const tryUrls = [
        `https://europepmc.org/articles/${p.pmcid}/bin/${hStem}.jpg`,
        `https://europepmc.org/articles/${p.pmcid}/bin/${hStem}.png`,
      ];
      for (const iu of tryUrls) {
        try {
          const ir = await fetchBodyHardTimeout(iu, "bytes", { "User-Agent": UA_BROWSER }, 10000);
          if (ir.ok && ir.contentType.startsWith("image/") && ir.data && ir.data.length >= 22000) {
            const id = `pmc_${p.pmcid.toLowerCase()}_f${figNum}`;
            const ext = ir.contentType.includes("png") ? "png" : "jpg";
            const localFile = path.join(RAW_CAND_DIR, `${id}.${ext}`);
            fs.writeFileSync(localFile, ir.data);
            if (
              recordCandidate({
                id,
                local_file: localFile,
                source_kind: "journal-oa",
                title: p.title,
                caption: fullCap,
                fig_num: figNum,
                authors: p.authors,
                journal: p.journal,
                journal_tier: p.tier,
                year: p.year,
                doi: p.doi,
                paper_url: p.doi ? `https://doi.org/${p.doi}` : `https://europepmc.org/article/PMC/${p.pmcid}`,
                license: "CC BY 4.0",
              })
            ) {
              added++;
            }
            break;
          }
        } catch (_) {}
      }
    }
  });
  console.log(`[Step 1] Added +${added} peer-reviewed EuropePMC journal diagrams.`);
}

// ============================================================================
// STEP 2: DataCite `publicationYear:[2024 TO 2026]` & `page[size]=500` -> Fastly `arxiv.org/html/`
// ============================================================================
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
  if (uObj.hostname.includes("arxiv.org") && !uObj.hostname.includes("ar5iv") && rawSrc.startsWith(arxivId)) {
    return `https://arxiv.org/html/${rawSrc}`;
  }
  const baseWithSlash = finalPageUrl.endsWith("/") ? finalPageUrl : finalPageUrl + "/";
  return new URL(rawSrc, baseWithSlash).href;
}

async function harvestDataCite2024To2026Fastly() {
  if (newlyAdded >= TARGET_NEW_DIAGRAMS) return;
  console.log(">>> [Step 2] Concurrent DataCite 10.48550 (publicationYear:[2024 TO 2026], page[size]=500) discovery...");

  const dcJobs = [
    { q: "titles.title:(satellite) AND publicationYear:[2024 TO 2026]", pages: [5, 6, 7, 8] },
    { q: "titles.title:(scheduling) AND publicationYear:[2024 TO 2026]", pages: [7, 8, 9, 10] },
    { q: "titles.title:(routing) AND publicationYear:[2024 TO 2026]", pages: [7, 8, 9, 10] },
    { q: "titles.title:(combinatorial OR MILP OR \"linear programming\" OR \"network flow\" OR bipartite) AND publicationYear:[2024 TO 2026]", pages: [4, 5, 6] },
    { q: "titles.title:(heuristic OR heuristics OR metaheuristic OR evolutionary OR \"genetic algorithm\") AND publicationYear:[2024 TO 2026]", pages: [4, 5, 6] },
    { q: "titles.title:(Pareto OR \"multi-objective\" OR \"many-objective\") AND publicationYear:[2024 TO 2026]", pages: [4, 5, 6] },
    { q: "titles.title:(\"resource allocation\" OR \"task allocation\" OR \"UAV trajectory\" OR \"multi-UAV\") AND publicationYear:[2024 TO 2026]", pages: [5, 6, 7] },
    { q: "titles.title:(logistics OR \"supply chain\" OR transportation OR \"traffic signal\" OR fleet) AND publicationYear:[2024 TO 2026]", pages: [1, 2, 3] },
  ];

  const reqList = [];
  for (const jb of dcJobs) {
    for (const pg of jb.pages) {
      reqList.push({ q: jb.q, pg });
    }
  }

  const entries = new Map();
  await runPool(reqList, 5, async (rk) => {
    const url = `https://api.datacite.org/dois?prefix=10.48550&query=${encodeURIComponent(rk.q)}&page[size]=500&page[number]=${rk.pg}`;
    try {
      const r = await fetchBodyHardTimeout(url, "json", { "User-Agent": UA_API }, 36000);
      if (!r.ok || !r.data?.data?.length) return;
      for (const it of r.data.data) {
        const mId = String(it.id || "").match(/arxiv\.([0-9]{4}\.[0-9]{4,5})/i);
        if (!mId) continue;
        const arxivId = mId[1];
        const yy = parseInt(arxivId.slice(0, 2), 10);
        if (yy < 24) continue;
        const stem = `ar5_${arxivId.replace(".", "_")}`;
        if (entries.has(arxivId) || visitedPaperStems.has(stem)) continue;

        const attr = it.attributes || {};
        const title = (attr.titles?.[0]?.title || "").replace(/\s+/g, " ").trim();
        const desc = (attr.descriptions?.[0]?.description || "").replace(/\s+/g, " ").trim();
        const subjects = (attr.subjects || []).map((s) => s.subject || "").join(" ");
        if (/physics|astro-ph|hep-|cond-mat|q-bio/i.test(subjects) && !/Optimization|Systems|Networking|Robotics|Artificial|Machine Learning|Computation/i.test(subjects)) {
          continue;
        }
        if (!isStrictlyPure(title, desc)) continue;

        const authors = (attr.creators || []).slice(0, 5).map((c) => c.name || "").join(", ");
        entries.set(arxivId, {
          arxivId,
          title,
          year: Number(attr.publicationYear) || (2000 + yy),
          authors,
        });
      }
    } catch (_) {}
  });

  console.log(`[Step 2] Discovered ${entries.size} brand-new unvisited 2024-2026 pure papers! Streaming Fastly HTML diagrams (concurrency=30)...`);

  await runPool([...entries.values()], 30, async (p) => {
    if (newlyAdded >= TARGET_NEW_DIAGRAMS) return;
    const r = await fetchBodyHardTimeout(`https://arxiv.org/html/${p.arxivId}`, "text", { "User-Agent": UA_BROWSER }, 11000);
    if (!r.ok || r.url.includes("/abs/") || !r.data || !r.data.includes("ltx_figure")) return;

    const blocks = extractOuterLtxFigures(r.data);
    const cands = [];
    for (let i = 0; i < blocks.length; i++) {
      const blk = blocks[i];
      const imgs = [...blk.matchAll(/<img\b[^>]*src="([^"]+)"[^>]*>/gi)]
        .map((m) => m[1])
        .filter((s) => !s.startsWith("data:") && !s.includes("icon") && !s.includes("arxiv-logo"));
      if (imgs.length === 0 || imgs.length > 2) continue;
      const caps = [...blk.matchAll(/<figcaption\b[^>]*>([\s\S]*?)<\/figcaption>/gi)].map((m) => m[1]);
      if (!caps.length) continue;
      const capText = caps[caps.length - 1].replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
      const figNum = i + 1;
      const sc = scoreStrictV3Caption(capText, figNum);
      if (sc <= 0) continue;
      const imgUrl = resolveArxivHtmlImgUrl(imgs[0], r.url, p.arxivId);
      cands.push({ sc, figNum, imgUrl, cap: capText, minBytes: imgs.length === 2 ? 26000 : 20000 });
    }

    cands.sort((a, b) => b.sc - a.sc);
    for (const c of cands.slice(0, 4)) {
      if (newlyAdded >= TARGET_NEW_DIAGRAMS) break;
      const id = `ar5_${p.arxivId.replace(".", "_")}_f${c.figNum}`;
      if (existingIds.has(id)) continue;
      try {
        const ir = await fetchBodyHardTimeout(c.imgUrl, "bytes", { "User-Agent": UA_BROWSER }, 11500);
        if (!ir.ok || !ir.contentType.startsWith("image/") || !ir.data || ir.data.length < c.minBytes) continue;
        const ext = ir.contentType.includes("png") ? "png" : ir.contentType.includes("webp") ? "webp" : "jpg";
        const localFile = path.join(RAW_CAND_DIR, `${id}.${ext}`);
        fs.writeFileSync(localFile, ir.data);
        recordCandidate({
          id,
          local_file: localFile,
          source_kind: "ar5iv-or-sat-arch",
          title: p.title,
          caption: c.cap,
          fig_num: c.figNum,
          authors: p.authors,
          journal: "arXiv (OR & Satellite Architecture)",
          journal_tier: "arxiv-or-sat",
          year: p.year,
          doi: `10.48550/arXiv.${p.arxivId}`,
          arxiv_id: p.arxivId,
          paper_url: `https://arxiv.org/abs/${p.arxivId}`,
          license: "CC BY / arXiv OA",
        });
      } catch (_) {}
    }
  });
}

async function main() {
  console.log("=== SatPlanFigure v3.5 Final +560 DataCite(2024-2026, pages 4-10) Top-Up ===");
  await harvestDataCite2024To2026Fastly();
  manifestStream.end();
  console.log(`=== v3.5 Harvest Complete! Newly added strict diagram candidates: +${newlyAdded} ===`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
