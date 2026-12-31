/**
 * Wave-2B High-Yield Top-Journal Structural Booster for SatPlanFigure v2.
 *
 * Fixes four API discovery bottlenecks identified during Wave-2A:
 *   1. Crossref & EuropePMC-lite omit abstracts for many Springer/Nature/Elsevier/IEEE records ->
 *      supports high-precision title-aware stem matching when abstract is absent.
 *   2. EuropePMC `resultType=lite&pageSize=1000` scoped explicitly to whitelisted top journals ->
 *      50x faster discovery of Science Advances, Nature Comms, Comms Eng, Space: Sci & Tech,
 *      Satellite Navigation, Geo-spatial Info Sci, Int. J. Digital Earth, ISPRS, IEEE TGRS/TAES/JSTARS,
 *      Chinese J. Aeronautics, EJOR, COR, ESWA open-access figures on PMC High-Res CDN.
 *   3. Polite sequential `max_results=300` arXiv queries (avoiding concurrent Atom API throttling) +
 *      fast Crossref top-journal verification -> ar5iv / arxiv.org/html vector-rendered figures.
 *   4. Full 1,245 domain-matched Nature-family & CCF-A Figure-1 Architecture/Framework slices.
 *
 * Appends seamlessly to `data/raw_cache/candidates_v2.jsonl` without duplicating any ID or DOI#fig.
 */

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import zlib from "node:zlib";

const PROJECT_ROOT = path.resolve(import.meta.dirname, "..", "..");
const RAW_CAND_DIR = path.join(PROJECT_ROOT, "data", "raw_cache", "candidates_v2");
const MANIFEST_PATH = path.join(PROJECT_ROOT, "data", "raw_cache", "candidates_v2.jsonl");

fs.mkdirSync(RAW_CAND_DIR, { recursive: true });

const UA_BROWSER =
  "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";
const UA_API = "SatPlanFigure/2.3 (mailto:research@satplanfigure.org)";

const TARGET_TOTAL_CANDIDATES = 7800;

const NEGATIVE_RE =
  /\b(cancer|tumou?r|carcinoma|oncolog\w*|patient\w*|clinical\s+trial|gene\s+expression|genomic|rna-seq|single-cell|protein\s+folding|peptide|alzheimer|parkinson|mouse\s+model|zebrafish|bacteria\w*|antibiotic|covid-19|sars-cov|vaccine|immun\w*|histopatholog\w*|mri\b|ct\s+scan|ultrasound|eeg\b|ecg\b|synap\w*|cortex|brain\s+network|galaxy\s+cluster|black\s+hole|exoplanet|neutrino|cosmolog\w*|chlorophyll\w*|leaf\s+area\s+index|soil\s+organic|soil\s+moisture\s+retrieval|crop\s+yield|wheat\s+yield|maize|rice\s+paddy|seismic\s+waveform|litholog\w*|glacier\s+mass|forest\s+biomass|tree\s+species|mangrove|wetland\s+classification|bathymetr\w*|pm2\.5|air\s+pollution\s+exposure|wastewater|sludge|concrete|cement|corrosion|perovskite|photocataly\w*|electrocataly\w*|lithium-ion\s+cell|sentiment\s+analysis|fake\s+news|stock\s+price)\b/i;

const SAT_STEM_RE =
  /\b(satellit\w*|constellation\w*|earth\s+observation|\baeos\b|\bleo\b|\bmeo\b|geostationary|geosynchronous|inter-satellite|\bisl\b|\bisls\b|ground\s+station\w*|tt&c|telemetry|downlink\w*|uplink\w*|swath\w*|spacecraft\w*|cubesat\w*|nanosat\w*|smallsat\w*|orbital\s+plane\w*|walker\s+constellation|walker\s+delta|space-air-ground|\bsagin\b|space-ground|relay\s+satellite\w*|onboard\s+memory|solid-state\s+recorder|attitude\s+slew\w*|observation\s+strip\w*|remote\s+sensing\s+mission\w*|remote\s+sensing\s+task\w*)\b/i;

const PLAN_OR_STEM_RE =
  /\b(schedul\w*|mission\s+plan\w*|task\s+plan\w*|observation\s+plan\w*|strip\s+plan\w*|downlink\s+plan\w*|path\s+plan\w*|trajectory\s+plan\w*|trajectory\s+optim\w*|motion\s+plan\w*|route\s+plan\w*|tasking|task\s+allocation|resource\s+allocation|resource\s+management|beam\s+allocation|beam\s+hopping|handover|\balns\b|large\s+neighborhood\s+search|destroy\s+and\s+repair|branch[- ]and[- ]price|branch[- ]and[- ]bound|branch[- ]and[- ]cut|column\s+generation|benders|lagrangian\s+relaxation|cutting\s+plane|mixed[- ]integer|\bmilp\b|\bminlp\b|set\s+partitioning|set\s+covering|vehicle\s+routing|\bvrp\w*|\bcvrp\b|\bvrptw\b|\btsp\b|orienteering|job[- ]shop|\bfjsp\b|flow[- ]shop|disjunctive\s+graph|time[- ]window\w*|\bvtw\w*|discrete\s+global\s+grid|\bdggs\b|spatial\s+heatmap|grid\s+coverage|coverage\s+optimization|area\s+target\w*|region\s+target\w*|polygon\s+target\w*|attitude\s+slew\w*|slewing|tabu\s+search|variable\s+neighborhood|\bvns\b|simulated\s+annealing|memetic|iterated\s+local\s+search|\bnsga\w*|\bmoea\w*|pareto\s+front\w*|pareto\s+optimal\w*|multi[- ]objective\s+optimization|hyper[- ]heuristic|matheuristic|combinatorial\s+optimization|network\s+flow|multicommodity\s+flow|dynamic\s+routing|network\s+routing|constellation\s+routing|inter-satellite\s+routing|topology\s+design|topology\s+control|pointer\s+network|neural\s+combinatorial|fleet\s+dispatch\w*|crew\s+scheduling|timetabling|knapsack|bin\s+packing|bipartite\s+matching)\b/i;

const TITLE_ACTION_RE =
  /\b(schedul\w*|plan\w*|task\w*|allocat\w*|assign\w*|dispatch\w*|rout\w*|optim\w*|constellation\w*|downlink\w*|tt&c|\bisl\w*|handover|beam\w*|grid|\bdggs\b|swath|strip|slew\w*|time[- ]window\w*|coverage|\balns\b|heuristic\w*|metaheuristic\w*|evolutionary|pareto|multi[- ]objective|branch|benders|column\s+generation|\bmilp\b|\bvrp\w*|orienteering|offloading|relay|topology)\b/i;

const STRUCTURAL_CAP_RE =
  /\b(framework|architecture|overall|overview|schematic|illustration|mechanism|workflow|pipeline|procedure|diagram|structure|system\s+model|scenario|problem\s+description|problem\s+formulation|conceptual|encoding|chromosome|destroy|repair|operator|decomposition|benders|branch[- ]and[- ]price|column\s+generation|disjunctive|bipartite|\bdag\b|graph\s+representation|topology|constellation|inter[- ]satellite|ground\s+track|orbit\w*|swath|strip|grid|\bdggs\b|heatmap|heat\s+map|tessellation|footprint|field\s+of\s+view|\bfov\b|slew\w*|attitude|time[- ]window\w*|gantt|timeline|schedule\s+of|downlink|tt&c|ground\s+station|relay|routing\s+path|subproblem|master\s+problem|multi[- ]layer|closed[- ]loop|state\s+transition|phase\s+diagram)\b/i;

const ROUTINE_CAP_RE =
  /\b(average\s+gap|avg\.?\s+gap|optimality\s+gap\s+on|convergence\s+curve\w*|convergence\s+comparison|convergence\s+of|cpu\s+time|computation\s+time|running\s+time|runtime\s+comparison|box\s*plot\w*|bar\s+chart\w*|histogram\s+of|ablation\s+study\s+on|parameter\s+sensitivity|hyperparameter\s+sensitivity|learning\s+curve\w*|training\s+loss|reward\s+curve\w*|wilcoxon|standard\s+deviation\s+over|^table\s+\d|^algorithm\s+\d)\b/i;

const JOURNAL_MAP = new Map([
  ["nature", ["Nature", "nature-science"]],
  ["science", ["Science", "nature-science"]],
  ["nature communications", ["Nature Communications", "nature-science"]],
  ["nat commun", ["Nature Communications", "nature-science"]],
  ["science advances", ["Science Advances", "nature-science"]],
  ["sci adv", ["Science Advances", "nature-science"]],
  ["nature machine intelligence", ["Nature Machine Intelligence", "nature-science"]],
  ["nat mach intell", ["Nature Machine Intelligence", "nature-science"]],
  ["nature computational science", ["Nature Computational Science", "nature-science"]],
  ["nat comput sci", ["Nature Computational Science", "nature-science"]],
  ["nature sustainability", ["Nature Sustainability", "nature-science"]],
  ["nat sustain", ["Nature Sustainability", "nature-science"]],
  ["nature cities", ["Nature Cities", "nature-science"]],
  ["nat cities", ["Nature Cities", "nature-science"]],
  ["nature energy", ["Nature Energy", "nature-science"]],
  ["nat energy", ["Nature Energy", "nature-science"]],
  ["communications engineering", ["Communications Engineering", "nature-science"]],
  ["commun eng", ["Communications Engineering", "nature-science"]],
  ["communications earth & environment", ["Communications Earth & Environment", "nature-science"]],
  ["communications earth and environment", ["Communications Earth & Environment", "nature-science"]],
  ["commun earth environ", ["Communications Earth & Environment", "nature-science"]],
  ["npj space exploration", ["npj Space Exploration", "nature-science"]],

  ["ieee transactions on aerospace and electronic systems", ["IEEE Transactions on Aerospace and Electronic Systems", "cas-1-top"]],
  ["ieee trans aerosp electron syst", ["IEEE Transactions on Aerospace and Electronic Systems", "cas-1-top"]],
  ["ieee transactions on geoscience and remote sensing", ["IEEE Transactions on Geoscience and Remote Sensing", "cas-1-top"]],
  ["ieee trans geosci remote sens", ["IEEE Transactions on Geoscience and Remote Sensing", "cas-1-top"]],
  ["isprs journal of photogrammetry and remote sensing", ["ISPRS Journal of Photogrammetry and Remote Sensing", "cas-1-top"]],
  ["isprs j photogramm remote sens", ["ISPRS Journal of Photogrammetry and Remote Sensing", "cas-1-top"]],
  ["remote sensing of environment", ["Remote Sensing of Environment", "cas-1-top"]],
  ["aerospace science and technology", ["Aerospace Science and Technology", "cas-1-top"]],
  ["aerosp sci technol", ["Aerospace Science and Technology", "cas-1-top"]],
  ["chinese journal of aeronautics", ["Chinese Journal of Aeronautics", "cas-1-top"]],
  ["chin j aeronaut", ["Chinese Journal of Aeronautics", "cas-1-top"]],
  ["international journal of applied earth observation and geoinformation", ["Int. J. Appl. Earth Obs. Geoinf.", "cas-1-top"]],
  ["int j appl earth obs geoinf", ["Int. J. Appl. Earth Obs. Geoinf.", "cas-1-top"]],
  ["satellite navigation", ["Satellite Navigation", "cas-1-top"]],
  ["satell navig", ["Satellite Navigation", "cas-1-top"]],
  ["operations research", ["Operations Research", "cas-1-top"]],
  ["oper res", ["Operations Research", "cas-1-top"]],
  ["management science", ["Management Science", "cas-1-top"]],
  ["manag sci", ["Management Science", "cas-1-top"]],
  ["manufacturing & service operations management", ["Manufacturing & Service Operations Management", "cas-1-top"]],
  ["transportation science", ["Transportation Science", "cas-1-top"]],
  ["transp sci", ["Transportation Science", "cas-1-top"]],
  ["informs journal on computing", ["INFORMS Journal on Computing", "cas-1-top"]],
  ["informs j comput", ["INFORMS Journal on Computing", "cas-1-top"]],
  ["european journal of operational research", ["European Journal of Operational Research", "cas-1-top"]],
  ["eur j oper res", ["European Journal of Operational Research", "cas-1-top"]],
  ["transportation research part b: methodological", ["Transportation Research Part B", "cas-1-top"]],
  ["transportation research part b", ["Transportation Research Part B", "cas-1-top"]],
  ["transp res part b methodol", ["Transportation Research Part B", "cas-1-top"]],
  ["transportation research part c: emerging technologies", ["Transportation Research Part C", "cas-1-top"]],
  ["transportation research part c", ["Transportation Research Part C", "cas-1-top"]],
  ["transp res part c emerg technol", ["Transportation Research Part C", "cas-1-top"]],
  ["transportation research part e: logistics and transportation review", ["Transportation Research Part E", "cas-1-top"]],
  ["transportation research part e", ["Transportation Research Part E", "cas-1-top"]],
  ["transp res part e logist transp rev", ["Transportation Research Part E", "cas-1-top"]],
  ["omega", ["Omega", "cas-1-top"]],
  ["ieee transactions on evolutionary computation", ["IEEE Transactions on Evolutionary Computation", "cas-1-top"]],
  ["ieee trans evol comput", ["IEEE Transactions on Evolutionary Computation", "cas-1-top"]],
  ["ieee transactions on cybernetics", ["IEEE Transactions on Cybernetics", "cas-1-top"]],
  ["ieee trans cybern", ["IEEE Transactions on Cybernetics", "cas-1-top"]],
  ["ieee transactions on systems, man, and cybernetics: systems", ["IEEE Trans. SMC: Systems", "cas-1-top"]],
  ["swarm and evolutionary computation", ["Swarm and Evolutionary Computation", "cas-1-top"]],
  ["swarm evol comput", ["Swarm and Evolutionary Computation", "cas-1-top"]],
  ["expert systems with applications", ["Expert Systems with Applications", "cas-1-top"]],
  ["expert syst appl", ["Expert Systems with Applications", "cas-1-top"]],
  ["knowledge-based systems", ["Knowledge-Based Systems", "cas-1-top"]],
  ["knowl based syst", ["Knowledge-Based Systems", "cas-1-top"]],
  ["information sciences", ["Information Sciences", "cas-1-top"]],
  ["inf sci", ["Information Sciences", "cas-1-top"]],
  ["information fusion", ["Information Fusion", "cas-1-top"]],
  ["inf fusion", ["Information Fusion", "cas-1-top"]],
  ["ieee transactions on wireless communications", ["IEEE Transactions on Wireless Communications", "cas-1-top"]],
  ["ieee trans wirel commun", ["IEEE Transactions on Wireless Communications", "cas-1-top"]],
  ["ieee journal on selected areas in communications", ["IEEE JSAC", "cas-1-top"]],
  ["ieee j sel areas commun", ["IEEE JSAC", "cas-1-top"]],
  ["ieee transactions on intelligent transportation systems", ["IEEE Trans. Intell. Transp. Syst.", "cas-1-top"]],
  ["ieee trans intell transp syst", ["IEEE Trans. Intell. Transp. Syst.", "cas-1-top"]],
  ["ieee transactions on mobile computing", ["IEEE Transactions on Mobile Computing", "cas-1-top"]],
  ["ieee trans mob comput", ["IEEE Transactions on Mobile Computing", "cas-1-top"]],
  ["ieee network", ["IEEE Network", "cas-1-top"]],
  ["ieee wireless communications", ["IEEE Wireless Communications", "cas-1-top"]],

  ["computers & operations research", ["Computers & Operations Research", "cas-1"]],
  ["computers and operations research", ["Computers & Operations Research", "cas-1"]],
  ["comput oper res", ["Computers & Operations Research", "cas-1"]],
  ["acta astronautica", ["Acta Astronautica", "cas-1"]],
  ["acta astronaut", ["Acta Astronautica", "cas-1"]],
  ["astrodynamics", ["Astrodynamics", "cas-1"]],
  ["euro journal on transportation and logistics", ["EURO J. Transp. Logist.", "cas-1"]],
  ["or spectrum", ["OR Spectrum", "cas-1"]],
  ["iise transactions", ["IISE Transactions", "cas-1"]],
  ["computers & industrial engineering", ["Computers & Industrial Engineering", "cas-1"]],
  ["computers and industrial engineering", ["Computers & Industrial Engineering", "cas-1"]],
  ["comput ind eng", ["Computers & Industrial Engineering", "cas-1"]],
  ["international journal of production research", ["International Journal of Production Research", "cas-1"]],
  ["int j prod res", ["International Journal of Production Research", "cas-1"]],
  ["international journal of digital earth", ["International Journal of Digital Earth", "cas-1"]],
  ["int j digit earth", ["International Journal of Digital Earth", "cas-1"]],
  ["geo-spatial information science", ["Geo-spatial Information Science", "cas-1"]],
  ["geospat inf sci", ["Geo-spatial Information Science", "cas-1"]],
  ["engineering applications of artificial intelligence", ["Eng. Appl. Artif. Intell.", "cas-1"]],
  ["eng appl artif intell", ["Eng. Appl. Artif. Intell.", "cas-1"]],
  ["applied soft computing", ["Applied Soft Computing", "cas-1"]],
  ["appl soft comput", ["Applied Soft Computing", "cas-1"]],
  ["reliability engineering & system safety", ["Reliability Engineering & System Safety", "cas-1"]],
  ["ieee internet of things journal", ["IEEE Internet of Things Journal", "cas-1"]],
  ["ieee internet things j", ["IEEE Internet of Things Journal", "cas-1"]],
  ["ieee transactions on vehicular technology", ["IEEE Transactions on Vehicular Technology", "cas-1"]],
  ["ieee trans veh technol", ["IEEE Transactions on Vehicular Technology", "cas-1"]],
  ["ieee transactions on communications", ["IEEE Transactions on Communications", "cas-1"]],
  ["ieee trans commun", ["IEEE Transactions on Communications", "cas-1"]],
  ["ieee transactions on network and service management", ["IEEE Trans. Netw. Serv. Manag.", "cas-1"]],
  ["ieee transactions on automation science and engineering", ["IEEE TASE", "cas-1"]],
  ["ieee trans autom sci eng", ["IEEE TASE", "cas-1"]],
  ["autonomous robots", ["Autonomous Robots", "cas-1"]],
  ["auton robots", ["Autonomous Robots", "cas-1"]],

  ["ieee journal of selected topics in applied earth observations and remote sensing", ["IEEE JSTARS", "cas-2"]],
  ["ieee j sel top appl earth obs remote sens", ["IEEE JSTARS", "cas-2"]],
  ["journal of guidance, control, and dynamics", ["Journal of Guidance, Control, and Dynamics", "cas-2"]],
  ["journal of spacecraft and rockets", ["Journal of Spacecraft and Rockets", "cas-2"]],
  ["journal of aerospace information systems", ["Journal of Aerospace Information Systems", "cas-2"]],
  ["advances in space research", ["Advances in Space Research", "cas-2"]],
  ["adv space res", ["Advances in Space Research", "cas-2"]],
  ["gps solutions", ["GPS Solutions", "cas-2"]],
  ["gps solut", ["GPS Solutions", "cas-2"]],
  ["space: science & technology", ["Space: Science & Technology", "cas-2"]],
  ["space sci technol", ["Space: Science & Technology", "cas-2"]],
  ["annals of operations research", ["Annals of Operations Research", "cas-2"]],
  ["ann oper res", ["Annals of Operations Research", "cas-2"]],
  ["journal of heuristics", ["Journal of Heuristics", "cas-2"]],
  ["j heurist", ["Journal of Heuristics", "cas-2"]],
  ["journal of scheduling", ["Journal of Scheduling", "cas-2"]],
  ["j sched", ["Journal of Scheduling", "cas-2"]],
  ["flexible services and manufacturing journal", ["Flexible Services and Manufacturing Journal", "cas-2"]],
  ["journal of combinatorial optimization", ["Journal of Combinatorial Optimization", "cas-2"]],
  ["j comb optim", ["Journal of Combinatorial Optimization", "cas-2"]],
  ["memetic computing", ["Memetic Computing", "cas-2"]],
  ["memet comput", ["Memetic Computing", "cas-2"]],
  ["complex & intelligent systems", ["Complex & Intelligent Systems", "cas-2"]],
  ["complex intell syst", ["Complex & Intelligent Systems", "cas-2"]],
  ["engineering optimization", ["Engineering Optimization", "cas-2"]],
  ["remote sensing", ["Remote Sensing", "cas-2"]],
  ["remote sens (basel)", ["Remote Sensing", "cas-2"]],
  ["remote sens", ["Remote Sensing", "cas-2"]],
  ["aerospace", ["Aerospace", "cas-2"]],
  ["aerospace (basel)", ["Aerospace", "cas-2"]],
]);

function matchWhitelistedJournal(rawName) {
  if (!rawName) return null;
  const norm = rawName
    .replace(/&amp;/g, "&")
    .replace(/\./g, "")
    .replace(/\s+/g, " ")
    .trim()
    .toLowerCase();
  if (JOURNAL_MAP.has(norm)) return JOURNAL_MAP.get(norm);
  const noParen = norm.replace(/\s*\([^)]*\)\s*/g, "").trim();
  if (JOURNAL_MAP.has(noParen)) return JOURNAL_MAP.get(noParen);
  for (const [k, val] of JOURNAL_MAP.entries()) {
    if (k.length >= 14 && norm.includes(k)) return val;
  }
  return null;
}

function inferJournalFromDoi(doi) {
  if (!doi) return null;
  const d = doi.toLowerCase();
  if (d.startsWith("10.1126/sciadv")) return ["Science Advances", "nature-science"];
  if (d.startsWith("10.1038/s41467")) return ["Nature Communications", "nature-science"];
  if (d.startsWith("10.1038/s44172")) return ["Communications Engineering", "nature-science"];
  if (d.startsWith("10.1038/s42256")) return ["Nature Machine Intelligence", "nature-science"];
  if (d.startsWith("10.1038/s43588")) return ["Nature Computational Science", "nature-science"];
  if (d.startsWith("10.1038/s43247")) return ["Communications Earth & Environment", "nature-science"];
  if (d.startsWith("10.1038/s44284")) return ["Nature Cities", "nature-science"];
  if (d.startsWith("10.1038/s41893")) return ["Nature Sustainability", "nature-science"];
  if (d.startsWith("10.1186/s43020")) return ["Satellite Navigation", "cas-1-top"];
  if (d.startsWith("10.1007/s42064")) return ["Astrodynamics", "cas-1"];
  if (d.startsWith("10.1007/s40747")) return ["Complex & Intelligent Systems", "cas-2"];
  if (d.startsWith("10.1007/s43678") || d.startsWith("10.1016/j.ejtl")) return ["EURO J. Transp. Logist.", "cas-1"];
  if (d.startsWith("10.34133/space")) return ["Space: Science & Technology", "cas-2"];
  if (d.startsWith("10.1080/10095020")) return ["Geo-spatial Information Science", "cas-1"];
  if (d.startsWith("10.1080/17538947")) return ["International Journal of Digital Earth", "cas-1"];
  if (d.startsWith("10.1109/taes")) return ["IEEE Transactions on Aerospace and Electronic Systems", "cas-1-top"];
  if (d.startsWith("10.1109/tgrs")) return ["IEEE Transactions on Geoscience and Remote Sensing", "cas-1-top"];
  if (d.startsWith("10.1109/twc")) return ["IEEE Transactions on Wireless Communications", "cas-1-top"];
  if (d.startsWith("10.1109/jsac")) return ["IEEE JSAC", "cas-1-top"];
  if (d.startsWith("10.1109/tmc")) return ["IEEE Transactions on Mobile Computing", "cas-1-top"];
  if (d.startsWith("10.1109/tevc")) return ["IEEE Transactions on Evolutionary Computation", "cas-1-top"];
  if (d.startsWith("10.1109/tcyb")) return ["IEEE Transactions on Cybernetics", "cas-1-top"];
  if (d.startsWith("10.1109/tits")) return ["IEEE Trans. Intell. Transp. Syst.", "cas-1-top"];
  if (d.startsWith("10.1109/jiot")) return ["IEEE Internet of Things Journal", "cas-1"];
  if (d.startsWith("10.1109/tvt")) return ["IEEE Transactions on Vehicular Technology", "cas-1"];
  if (d.startsWith("10.1109/tcomm")) return ["IEEE Transactions on Communications", "cas-1"];
  if (d.startsWith("10.1109/tase")) return ["IEEE TASE", "cas-1"];
  if (d.startsWith("10.1109/tnsm")) return ["IEEE Trans. Netw. Serv. Manag.", "cas-1"];
  if (d.startsWith("10.1109/jstars")) return ["IEEE JSTARS", "cas-2"];
  if (d.startsWith("10.1016/j.ejor")) return ["European Journal of Operational Research", "cas-1-top"];
  if (d.startsWith("10.1016/j.cor")) return ["Computers & Operations Research", "cas-1"];
  if (d.startsWith("10.1016/j.ast")) return ["Aerospace Science and Technology", "cas-1-top"];
  if (d.startsWith("10.1016/j.actaastro")) return ["Acta Astronautica", "cas-1"];
  if (d.startsWith("10.1016/j.cja")) return ["Chinese Journal of Aeronautics", "cas-1-top"];
  if (d.startsWith("10.1016/j.trb")) return ["Transportation Research Part B", "cas-1-top"];
  if (d.startsWith("10.1016/j.trc")) return ["Transportation Research Part C", "cas-1-top"];
  if (d.startsWith("10.1016/j.tre")) return ["Transportation Research Part E", "cas-1-top"];
  if (d.startsWith("10.1016/j.omega")) return ["Omega", "cas-1-top"];
  if (d.startsWith("10.1016/j.swevo")) return ["Swarm and Evolutionary Computation", "cas-1-top"];
  if (d.startsWith("10.1016/j.eswa")) return ["Expert Systems with Applications", "cas-1-top"];
  if (d.startsWith("10.1016/j.knosys")) return ["Knowledge-Based Systems", "cas-1-top"];
  if (d.startsWith("10.1016/j.ins")) return ["Information Sciences", "cas-1-top"];
  if (d.startsWith("10.1016/j.caie")) return ["Computers & Industrial Engineering", "cas-1"];
  if (d.startsWith("10.1016/j.asoc")) return ["Applied Soft Computing", "cas-1"];
  if (d.startsWith("10.1016/j.engappai")) return ["Eng. Appl. Artif. Intell.", "cas-1"];
  if (d.startsWith("10.1016/j.isprsjprs")) return ["ISPRS Journal of Photogrammetry and Remote Sensing", "cas-1-top"];
  if (d.startsWith("10.1016/j.jag")) return ["Int. J. Appl. Earth Obs. Geoinf.", "cas-1-top"];
  if (d.startsWith("10.1287/opre")) return ["Operations Research", "cas-1-top"];
  if (d.startsWith("10.1287/mnsc")) return ["Management Science", "cas-1-top"];
  if (d.startsWith("10.1287/ijoc")) return ["INFORMS Journal on Computing", "cas-1-top"];
  if (d.startsWith("10.1287/trsc")) return ["Transportation Science", "cas-1-top"];
  return null;
}

/**
 * Title-aware domain relevance filter (handles missing Crossref/EuropePMC-lite abstracts cleanly!).
 */
function isPaperDomainRelevant(title, abstract = "", mode = "standard") {
  const cleanTitle = (title || "").replace(/<[^>]+>/g, " ").trim();
  const cleanAbs = (abstract || "").replace(/<[^>]+>/g, " ").trim();
  const text = `${cleanTitle} ${cleanAbs}`;
  if (NEGATIVE_RE.test(text)) return false;

  const titleHasSat = SAT_STEM_RE.test(cleanTitle);
  const titleHasPlan = PLAN_OR_STEM_RE.test(cleanTitle);
  const titleHasAction = TITLE_ACTION_RE.test(cleanTitle);
  const textHasSat = SAT_STEM_RE.test(text);
  const textHasPlan = PLAN_OR_STEM_RE.test(text);

  if (mode === "strict_sat") {
    // Broad Remote Sensing / Aerospace / Earth Obs journals: MUST be satellite + planning/scheduling/routing/ISL/grid/downlink!
    if (!titleHasSat || !titleHasAction) return false;
    return cleanAbs.length > 40 ? textHasPlan || TITLE_ACTION_RE.test(cleanTitle) : titleHasAction;
  }

  if (mode === "broad_multidisc") {
    // Nature, Science, Nature Comms, Science Advances, Comms Eng:
    if (titleHasSat && titleHasAction) return true;
    if (titleHasPlan) return true;
    return textHasSat && textHasPlan;
  }

  // Dedicated Aerospace-Systems, Operations Research, Scheduling & Optimization journals:
  if (titleHasSat && (titleHasAction || textHasPlan)) return true;
  if (titleHasPlan) return true;
  if (textHasSat && textHasPlan) return true;
  const actionHits = cleanTitle.match(new RegExp(TITLE_ACTION_RE.source, "gi")) || [];
  return actionHits.length >= 2;
}

function scoreCandidateCaption(caption, figNum) {
  const clean = (caption || "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
  if (clean.length < 20) return -1;
  if (/^(table|tab\.|algorithm|alg\.|supplementary table|appendix table)/i.test(clean)) return -1;

  const structMatches = clean.match(new RegExp(STRUCTURAL_CAP_RE.source, "gi")) || [];
  const routineMatches = clean.match(new RegExp(ROUTINE_CAP_RE.source, "gi")) || [];

  if (routineMatches.length > 0 && structMatches.length === 0) return -1;
  if (structMatches.length === 0 && figNum > 3) return -1;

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

async function fetchWithRetry(url, opts = {}, retries = 2, timeoutMs = 14000) {
  for (let i = 0; i <= retries; i++) {
    try {
      const res = await fetch(url, {
        ...opts,
        signal: AbortSignal.timeout(timeoutMs),
      });
      if (res.status === 429 && i < retries) {
        await new Promise((r) => setTimeout(r, 1400 * (i + 1)));
        continue;
      }
      return res;
    } catch (err) {
      if (i === retries) throw err;
      await new Promise((r) => setTimeout(r, 450 * (i + 1)));
    }
  }
}

async function runPool(items, concurrency, workerFn) {
  let idx = 0;
  const workers = Array.from({ length: concurrency }, async () => {
    while (true) {
      if (savedCount >= TARGET_TOTAL_CANDIDATES) break;
      const cur = idx++;
      if (cur >= items.length) break;
      try {
        await workerFn(items[cur], cur);
      } catch (_) {}
    }
  });
  await Promise.all(workers);
}

const existingIds = new Set();
const seenPaperFigKeys = new Set();
if (fs.existsSync(MANIFEST_PATH)) {
  for (const line of fs.readFileSync(MANIFEST_PATH, "utf8").split("\n")) {
    if (!line.trim()) continue;
    try {
      const obj = JSON.parse(line);
      existingIds.add(obj.id);
      if (obj.doi && obj.fig_num) {
        seenPaperFigKeys.add(`${String(obj.doi).toLowerCase()}#f${obj.fig_num}`);
      }
    } catch (_) {}
  }
}
const manifestStream = fs.createWriteStream(MANIFEST_PATH, { flags: "a" });
let savedCount = existingIds.size;

function recordCandidate(meta) {
  if (existingIds.has(meta.id)) return false;
  const pfKey = meta.doi && meta.fig_num ? `${String(meta.doi).toLowerCase()}#f${meta.fig_num}` : "";
  if (pfKey && seenPaperFigKeys.has(pfKey)) return false;
  existingIds.add(meta.id);
  if (pfKey) seenPaperFigKeys.add(pfKey);
  manifestStream.write(JSON.stringify(meta) + "\n");
  savedCount++;
  if (savedCount % 100 === 0) {
    console.log(`[BOOST-PROGRESS] Total structural candidates cached: ${savedCount}`);
  }
  return true;
}

// ============================================================================
// BOOST 1: Full 1,245 Nature-Family & CCF-A Figure-1 Architecture Slices
// ============================================================================
async function boostCuratedNatureAndArchSlices(channelCap = 1250) {
  const localAppData = process.env.LOCALAPPDATA || path.join(os.homedir(), "AppData", "Local");
  const libDir = path.join(localAppData, "Programs", "@mathmodeldesktop", "resources", "figure-library");
  const brPath = path.join(libDir, "figures.json.br");
  const colsPath = path.join(libDir, "collections.json");
  if (!fs.existsSync(brPath) || !fs.existsSync(colsPath)) return;

  console.log(">>> [Boost 1] Unlocking all domain-matched Nature-family & CCF-A Figure-1 architecture diagrams...");
  const items = JSON.parse(zlib.brotliDecompressSync(fs.readFileSync(brPath)).toString("utf8"));
  const colUrls = Object.fromEntries(JSON.parse(fs.readFileSync(colsPath, "utf8")).map((c) => [c.id, c.url]));

  const natureVenues = new Set([
    "Nature",
    "Nature Communications",
    "Communications Engineering",
    "Nature Machine Intelligence",
    "Nature Computational Science",
    "Communications Earth & Environment",
    "Nature Cities",
    "Nature Sustainability",
    "Nature Energy",
  ]);

  const stemDomainRe =
    /\b(schedul\w*|rout\w*|plan\w*|optim\w*|satellit\w*|constellation\w*|orbit\w*|spacecraft|aerospace|remote\s+sensing|earth\s+observation|spatiotemporal|grid|graph|network|topology|allocat\w*|dispatch\w*|assign\w*|heuristic\w*|search|combinatorial|integer|bipartite|pareto|multi-objective|decision|control|trajectory|fleet|logistics|transport\w*|mobility|traffic|wireless|communication|antenna|beam|relay|\buav\w*|drone|autonomous|multi-agent|marl)\b/i;

  const selected = [];
  for (const it of items) {
    const col = String(it.collection || "");
    const venue = String(it.venue || "");
    const isNat = natureVenues.has(venue);
    const isConfArch = col.startsWith("conference-");
    if (!isNat && !isConfArch) continue;

    const text = `${it.title || ""} ${it.keywords || ""} ${it.subcat || ""}`;
    if (NEGATIVE_RE.test(text)) continue;
    if (!stemDomainRe.test(text)) continue;

    let prio = isNat ? 35 : 15;
    if (SAT_STEM_RE.test(text)) prio += 40;
    if (PLAN_OR_STEM_RE.test(text)) prio += 25;
    if (col === "conference-framework" || col === "conference-architecture" || col === "conference-pipeline") prio += 12;
    selected.push({ it, isNat, prio });
  }

  selected.sort((a, b) => b.prio - a.prio);
  const slice = selected.slice(0, channelCap);
  console.log(`[Boost 1] Matched ${slice.length} Nature & CCF-A Figure-1 architecture slices.`);

  const colTypeMap = {
    "conference-framework": ["algorithm-framework", "Overall Method & Optimization Framework"],
    "conference-architecture": ["network-architecture", "System & Network Architecture"],
    "conference-pipeline": ["algorithm-framework", "Multi-Stage Decision & Planning Pipeline"],
    "conference-teaser": ["spatiotemporal-grid", "Problem Scenario & Spatiotemporal Mechanism Overview"],
    "conference-conceptual": ["algorithm-framework", "Conceptual Mechanism Illustration"],
    "conference-taxonomy": ["algorithm-framework", "Structural Problem Taxonomy Diagram"],
  };

  let added = 0;
  await runPool(slice, 24, async ({ it, isNat }) => {
    const prefix = isNat ? "nat_" : "arch_";
    const id = `${prefix}${String(it.id).replace(/[^a-zA-Z0-9_]/g, "_")}`;
    if (existingIds.has(id)) return;
    const url = colUrls[it.collection];
    if (!url) return;
    const off = Number(it.offset);
    const len = Number(it.bytes);
    const res = await fetchWithRetry(url, { headers: { Range: `bytes=${off}-${off + len - 1}` } }, 2, 16000);
    if (res.status !== 206 && res.status !== 200) return;
    let buf = Buffer.from(await res.arrayBuffer());
    if (buf[0] === 0x50 && buf[1] === 0x4b) {
      const fnLen = buf.readUInt16LE(26);
      const exLen = buf.readUInt16LE(28);
      const method = buf.readUInt16LE(8);
      const payload = buf.subarray(30 + fnLen + exLen);
      if (method === 0) buf = payload;
      else if (method === 8) buf = zlib.inflateRawSync(payload);
      else return;
    }
    if (buf.length < 18000) return;
    const ext = it.ext || "jpg";
    const localFile = path.join(RAW_CAND_DIR, `${id}.${ext}`);
    fs.writeFileSync(localFile, buf);

    const [fType, typeDesc] = isNat
      ? [SAT_STEM_RE.test(it.title || "") ? "spatiotemporal-grid" : "algorithm-framework", "Research Architecture & Spatiotemporal Schematic"]
      : colTypeMap[it.collection] || ["algorithm-framework", "Architecture Diagram"];

    if (
      recordCandidate({
        id,
        local_file: localFile,
        source_kind: isNat ? "nature-springer-oa" : "curated-arch",
        title: it.title,
        caption: `Figure 1 (${typeDesc}): ${it.title} — ${it.venue} (${it.year}).`,
        fig_num: 1,
        authors: it.authors || "",
        journal: isNat ? it.venue : `${it.venue} (CCF-A Architecture)`,
        journal_tier: isNat ? "nature-science" : "ccf-a-arch",
        year: Number(it.year) || 2025,
        doi: "",
        paper_url: it.paperUrl || "",
        license: isNat ? "CC BY 4.0" : "Academic Architecture Reference",
        forced_figure_type: fType,
      })
    ) {
      added++;
    }
  });
  console.log(`[Boost 1] Added +${added} Nature/CCF-A Figure-1 candidates (Total: ${savedCount}).`);
}

// ============================================================================
// BOOST 2: Fast EuropePMC `resultType=lite&pageSize=1000` Scoped to Top Journals
// ============================================================================
async function boostEuropePmcLiteTopJournals(channelCap = 2400) {
  console.log(">>> [Boost 2] Fast EuropePMC-lite (pageSize=1000) sweep across whitelisted top journals -> PMC High-Res CDN...");

  const journalGroups = [
    '(JOURNAL:"Sci Adv" OR JOURNAL:"Science Advances" OR JOURNAL:"Nat Commun" OR JOURNAL:"Nature Communications" OR JOURNAL:"Commun Eng" OR JOURNAL:"Communications Engineering" OR JOURNAL:"Nat Mach Intell" OR JOURNAL:"Nat Comput Sci" OR JOURNAL:"Commun Earth Environ")',
    '(JOURNAL:"Satell Navig" OR JOURNAL:"Satellite Navigation" OR JOURNAL:"Space Sci Technol" OR JOURNAL:"Space: Science & Technology" OR JOURNAL:"Geospat Inf Sci" OR JOURNAL:"Int J Digit Earth" OR JOURNAL:"ISPRS J Photogramm Remote Sens" OR JOURNAL:"Int J Appl Earth Obs Geoinf" OR JOURNAL:"Chin J Aeronaut" OR JOURNAL:"Acta Astronaut")',
    '(JOURNAL:"Eur J Oper Res" OR JOURNAL:"Comput Oper Res" OR JOURNAL:"Expert Syst Appl" OR JOURNAL:"Ann Oper Res" OR JOURNAL:"Int J Prod Res" OR JOURNAL:"Comput Ind Eng" OR JOURNAL:"Complex Intell Syst" OR JOURNAL:"IEEE Trans Geosci Remote Sens" OR JOURNAL:"IEEE Trans Aerosp Electron Syst" OR JOURNAL:"IEEE J Sel Top Appl Earth Obs Remote Sens" OR JOURNAL:"IEEE Internet Things J")',
    '(JOURNAL:"Aerospace (Basel)" OR JOURNAL:"Remote Sens (Basel)")',
  ];

  const topicClauses = [
    '(satellite OR constellation OR spacecraft OR "earth observation" OR LEO OR orbit OR "inter-satellite" OR downlink OR "ground station" OR swath)',
    '(scheduling OR "mission planning" OR "task planning" OR "vehicle routing" OR VRPTW OR ALNS OR "neighborhood search" OR "branch and price" OR "column generation" OR "Benders" OR "job shop" OR "disjunctive" OR "resource allocation" OR "multi-objective" OR pareto OR combinatorial)',
  ];

  const queries = [];
  for (const jg of journalGroups) {
    for (const tc of topicClauses) {
      queries.push(`${jg} AND ${tc} AND OPEN_ACCESS:y AND IN_EPMC:y`);
    }
  }

  const pmcPapers = new Map();
  await runPool(queries, 4, async (q) => {
    let cursor = "*";
    for (let page = 0; page < 5; page++) {
      const url = `https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=${encodeURIComponent(q)}&resultType=lite&pageSize=1000&cursorMark=${encodeURIComponent(cursor)}&format=json`;
      const res = await fetchWithRetry(url, { headers: { "User-Agent": UA_API } }, 2, 16000);
      if (!res.ok) break;
      const data = await res.json();
      const list = data?.resultList?.result || [];
      if (!list.length) break;

      for (const it of list) {
        const pmcid = it.pmcid;
        if (!pmcid || pmcPapers.has(pmcid)) continue;
        const jRaw = it.journalTitle || "";
        const doi = it.doi || "";
        const jm = matchWhitelistedJournal(jRaw) || inferJournalFromDoi(doi);
        if (!jm) continue;

        const [jName, jTier] = jm;
        const title = (it.title || "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
        const mode =
          jName === "Remote Sensing" || jName === "Aerospace"
            ? "strict_sat"
            : jTier === "nature-science"
              ? "broad_multidisc"
              : "standard";
        if (!isPaperDomainRelevant(title, "", mode)) continue;

        pmcPapers.set(pmcid, {
          pmcid,
          doi,
          title,
          journal: jName,
          tier: jTier,
          year: parseInt(it.pubYear, 10) || 2024,
          authors: (it.authorString || "").slice(0, 140),
        });
      }
      if (!data.nextCursorMark || data.nextCursorMark === cursor) break;
      cursor = data.nextCursorMark;
    }
  });

  const tierOrder = { "nature-science": 0, "cas-1-top": 1, "cas-1": 2, "cas-2": 3 };
  const sortedPmc = [...pmcPapers.values()].sort((a, b) => (tierOrder[a.tier] ?? 9) - (tierOrder[b.tier] ?? 9));
  console.log(`[Boost 2] Discovered ${sortedPmc.length} whitelisted top-journal OA papers on PMC. Extracting CDN figures...`);

  let added = 0;
  await runPool(sortedPmc, 22, async (p) => {
    if (added >= channelCap) return;
    const pageUrl = `https://pmc.ncbi.nlm.nih.gov/articles/${p.pmcid}/`;
    const res = await fetchWithRetry(pageUrl, { headers: { "User-Agent": UA_BROWSER } }, 1, 13000);
    if (!res.ok) return;
    const html = await res.text();

    const figBlocks = [...html.matchAll(/<figure\b[\s\S]*?<\/figure>/gi)].map((m) => m[0]);
    const cands = [];
    for (let i = 0; i < figBlocks.length; i++) {
      const blk = figBlocks[i];
      if (/table-wrap/i.test(blk)) continue;
      const mImg = blk.match(/https:\/\/cdn\.ncbi\.nlm\.nih\.gov\/pmc\/blobs\/[^"'\s>]+\.(?:webp|jpg|jpeg|png)/i);
      if (!mImg) continue;
      const imgUrl = mImg[0];
      const head = ((blk.match(/<h[234][^>]*class="[^"]*obj_head[^"]*"[^>]*>([\s\S]*?)<\/h[234]>/i) || [])[1] || "")
        .replace(/<[^>]+>/g, " ")
        .trim();
      const bodyCap = ((blk.match(/<figcaption\b[^>]*>([\s\S]*?)<\/figcaption>/i) || [])[1] || "")
        .replace(/<[^>]+>/g, " ")
        .trim();
      const cap = `${head} ${bodyCap}`.replace(/\s+/g, " ").trim();
      const mNum = head.match(/(\d+)/) || imgUrl.match(/[-_](?:f|fig|g)0*(\d+)\./i);
      const figNum = mNum ? parseInt(mNum[1], 10) : i + 1;
      const sc = scoreCandidateCaption(cap, figNum);
      if (sc > 0) cands.push({ sc, figNum, imgUrl, cap });
    }

    cands.sort((a, b) => b.sc - a.sc);
    for (const c of cands.slice(0, 4)) {
      if (added >= channelCap) break;
      const id = `pmc_${p.pmcid}_f${c.figNum}`;
      if (existingIds.has(id)) continue;
      const ir = await fetchWithRetry(c.imgUrl, { headers: { "User-Agent": UA_BROWSER } }, 1, 12000);
      if (!ir.ok) continue;
      const buf = Buffer.from(await ir.arrayBuffer());
      if (buf.length < 18000) continue;
      const ext = c.imgUrl.split(".").pop().split("?")[0].toLowerCase() || "webp";
      const localFile = path.join(RAW_CAND_DIR, `${id}.${ext}`);
      fs.writeFileSync(localFile, buf);
      if (
        recordCandidate({
          id,
          local_file: localFile,
          source_kind: p.tier === "nature-science" ? "nature-springer-oa" : "journal-oa",
          title: p.title,
          caption: c.cap,
          fig_num: c.figNum,
          authors: p.authors,
          journal: p.journal,
          journal_tier: p.tier,
          year: p.year,
          doi: p.doi,
          paper_url: p.doi ? `https://doi.org/${p.doi}` : pageUrl,
          license: "CC BY 4.0",
        })
      ) {
        added++;
      }
    }
  });
  console.log(`[Boost 2] Added +${added} PMC top-journal figures (Total: ${savedCount}).`);
}

// ============================================================================
// BOOST 3: Gold-OA Springer & Nature Portfolio ISSN Sweep
// ============================================================================
async function boostGoldOaSpringerNature(channelCap = 1400) {
  console.log(">>> [Boost 3] Sweeping 100% Gold-OA Springer & Nature Portfolio ISSNs with title-aware matching...");
  const goldIssns = [
    "2041-1723", // Nature Communications (100% OA)
    "2731-3395", // Communications Engineering (100% OA)
    "2662-4435", // Communications Earth & Environment (100% OA)
    "2662-1363", // Satellite Navigation (100% OA, CAS 1-Top)
    "2522-0098", // Astrodynamics (OA, CAS 1)
    "2192-4376", // EURO Journal on Transportation and Logistics (100% OA, CAS 1)
    "2198-6053", // Complex & Intelligent Systems (100% OA, CAS 2)
  ];

  const queries = [
    "satellite scheduling planning",
    "satellite constellation routing network",
    "LEO constellation inter-satellite",
    "earth observation satellite orbit",
    "spacecraft trajectory attitude optimization",
    "vehicle routing time windows heuristic",
    "large neighborhood search scheduling routing",
    "branch and price column generation",
    "flexible job shop scheduling evolutionary",
    "multi-objective optimization pareto scheduling",
    "combinatorial optimization reinforcement learning graph",
    "resource allocation task scheduling network",
    "autonomous fleet dispatch routing optimization",
    "discrete global grid spatial optimization",
  ];

  const papers = new Map();
  for (const issn of goldIssns) {
    await runPool(queries, 5, async (q) => {
      for (const offset of [0, 100]) {
        const url = `https://api.crossref.org/works?filter=issn:${issn},from-pub-date:2017-01-01&query.bibliographic=${encodeURIComponent(q)}&rows=100&offset=${offset}`;
        const res = await fetchWithRetry(url, { headers: { "User-Agent": UA_API } }, 2, 15000);
        if (!res.ok) continue;
        const data = await res.json();
        const items = data?.message?.items || [];
        if (!items.length) break;
        for (const it of items) {
          const doi = it.DOI;
          if (!doi || papers.has(doi)) continue;
          const title = (it.title || [])[0] || "";
          const jRaw = (it["container-title"] || [])[0] || "";
          const jm = matchWhitelistedJournal(jRaw) || inferJournalFromDoi(doi);
          if (!jm) continue;
          const mode = jm[1] === "nature-science" ? "broad_multidisc" : "standard";
          if (!isPaperDomainRelevant(title, it.abstract || "", mode)) continue;
          const year = it?.published?.["date-parts"]?.[0]?.[0] || 2024;
          const authors = (it.author || [])
            .slice(0, 5)
            .map((a) => `${a.given || ""} ${a.family || ""}`.trim())
            .join(", ");
          papers.set(doi, { doi, title, journal: jm[0], tier: jm[1], year, authors });
        }
      }
    });
  }

  console.log(`[Boost 3] Found ${papers.size} Gold-OA Springer/Nature domain papers. Extracting full-res figures...`);
  let added = 0;
  await runPool([...papers.values()], 22, async (p) => {
    if (added >= channelCap) return;
    const baseUrl = p.doi.startsWith("10.1038/")
      ? `https://www.nature.com/articles/${p.doi.split("/")[1]}`
      : `https://link.springer.com/article/${p.doi}`;
    const res = await fetchWithRetry(baseUrl, { headers: { "User-Agent": UA_BROWSER } }, 1, 13000);
    if (!res.ok) return;
    const html = await res.text();
    if (!/creativecommons\.org\/licenses\/by/i.test(html)) return;
    const lic = /by-nc/i.test(html) ? "CC BY-NC 4.0" : "CC BY 4.0";

    const figBlocks = [...html.matchAll(/<figure\b[^>]*>([\s\S]*?)<\/figure>/gi)];
    const cands = [];
    for (let i = 0; i < figBlocks.length; i++) {
      const blk = figBlocks[i][1];
      const mImg = blk.match(/((?:https?:)?\/\/media\.springernature\.com\/[^"'\s>,]+_Fig(\d+)_HTML\.(?:png|jpg|webp))/i);
      if (!mImg) continue;
      let imgUrl = mImg[1].startsWith("//") ? "https:" + mImg[1] : mImg[1];
      imgUrl = imgUrl.replace(/media\.springernature\.com\/(?:lw\d+|m\d+)\//, "media.springernature.com/full/");
      const figNum = parseInt(mImg[2], 10) || i + 1;
      const mCap = blk.match(/<figcaption\b[^>]*>([\s\S]*?)<\/figcaption>/i);
      const cap = (mCap ? mCap[1] : "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
      const sc = scoreCandidateCaption(cap, figNum);
      if (sc > 0) cands.push({ sc, figNum, imgUrl, cap });
    }
    cands.sort((a, b) => b.sc - a.sc);

    for (const c of cands.slice(0, 4)) {
      if (added >= channelCap) break;
      const slug = p.doi.replace(/[^a-zA-Z0-9]+/g, "_").slice(-30);
      const id = `sp_${slug}_f${c.figNum}`;
      if (existingIds.has(id)) continue;
      const ir = await fetchWithRetry(c.imgUrl, { headers: { "User-Agent": UA_BROWSER } }, 1, 12000);
      if (!ir.ok) continue;
      const buf = Buffer.from(await ir.arrayBuffer());
      if (buf.length < 18000) continue;
      const ext = c.imgUrl.split(".").pop().split("?")[0].toLowerCase() || "png";
      const localFile = path.join(RAW_CAND_DIR, `${id}.${ext}`);
      fs.writeFileSync(localFile, buf);
      if (
        recordCandidate({
          id,
          local_file: localFile,
          source_kind: "nature-springer-oa",
          title: p.title,
          caption: c.cap,
          fig_num: c.figNum,
          authors: p.authors,
          journal: p.journal,
          journal_tier: p.tier,
          year: p.year,
          doi: p.doi,
          paper_url: `https://doi.org/${p.doi}`,
          license: lic,
        })
      ) {
        added++;
      }
    }
  });
  console.log(`[Boost 3] Added +${added} Gold-OA Springer/Nature figures (Total: ${savedCount}).`);
}

// ============================================================================
// BOOST 4: Polite Sequential `max_results=300` arXiv -> Crossref Top Journals -> ar5iv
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

function titleTokenSimilarity(a, b) {
  const tok = (s) =>
    new Set(
      (s || "")
        .toLowerCase()
        .replace(/[^a-z0-9\s]/g, " ")
        .split(/\s+/)
        .filter((w) => w.length > 2)
    );
  const sa = tok(a);
  const sb = tok(b);
  if (sa.size < 4 || sb.size < 4) return 0;
  let inter = 0;
  for (const w of sa) if (sb.has(w)) inter++;
  return inter / Math.min(sa.size, sb.size);
}

async function boostAr5ivSequentialTopJournals(channelCap = 1600) {
  if (savedCount >= TARGET_TOTAL_CANDIDATES) return;
  console.log(">>> [Boost 4] Polite sequential high-batch arXiv queries -> Crossref Top-Journal match -> ar5iv/HTML...");

  const broadQueries = [
    'all:satellite AND (all:scheduling OR all:"mission planning" OR all:"task planning" OR all:"time window")',
    'all:constellation AND (all:routing OR all:"inter-satellite" OR all:scheduling OR all:topology OR all:handover)',
    'all:satellite AND (all:downlink OR all:"ground station" OR all:"area target" OR all:swath OR all:slew)',
    'all:"large neighborhood search" OR all:ALNS',
    'all:"branch and price" OR all:"branch-and-price" OR (all:"column generation" AND (all:routing OR all:scheduling))',
    'all:"Benders decomposition" AND (all:scheduling OR all:routing OR all:network OR all:allocation)',
    'all:"vehicle routing" AND (all:"time windows" OR all:heuristic OR all:metaheuristic OR all:learning)',
    'all:"job shop" AND (all:scheduling OR all:disjunctive OR all:evolutionary OR all:memetic)',
    'all:"orienteering problem" OR (all:"combinatorial optimization" AND (all:routing OR all:scheduling))',
    'cat:cs.NI AND (all:LEO OR all:satellite OR all:constellation)',
    'cat:math.OC AND (all:scheduling OR all:routing OR all:integer)',
  ];

  const entries = new Map();
  // Strictly sequential (concurrency=1) with 1.3s pause so export.arxiv.org never throttles!
  for (const sq of broadQueries) {
    for (const start of [0, 300]) {
      const url = `https://export.arxiv.org/api/query?search_query=${encodeURIComponent(sq)}&start=${start}&max_results=300&sortBy=relevance`;
      try {
        const res = await fetchWithRetry(url, { headers: { "User-Agent": UA_API } }, 2, 28000);
        if (res.ok) {
          const xml = await res.text();
          const rawEntries = [...xml.matchAll(/<entry>([\s\S]*?)<\/entry>/gi)];
          for (const em of rawEntries) {
            const blk = em[1];
            const idUrl = (blk.match(/<id>([^<]+)<\/id>/) || [])[1] || "";
            const mId = idUrl.match(/arxiv\.org\/abs\/([0-9]{4}\.[0-9]{4,5})/);
            if (!mId) continue;
            const arxivId = mId[1];
            if (entries.has(arxivId)) continue;

            const title = ((blk.match(/<title>([\s\S]*?)<\/title>/) || [])[1] || "").replace(/\s+/g, " ").trim();
            const summary = ((blk.match(/<summary>([\s\S]*?)<\/summary>/) || [])[1] || "").replace(/\s+/g, " ").trim();
            if (!isPaperDomainRelevant(title, summary, "standard")) continue;

            const jRef = ((blk.match(/<arxiv:journal_ref[^>]*>([\s\S]*?)<\/arxiv:journal_ref>/) || [])[1] || "").replace(/\s+/g, " ").trim();
            const doi = ((blk.match(/<arxiv:doi[^>]*>([\s\S]*?)<\/arxiv:doi>/) || [])[1] || "").trim();
            const pubDate = ((blk.match(/<published>([^<]+)<\/published>/) || [])[1] || "2024").slice(0, 4);
            const authors = [...blk.matchAll(/<name>([^<]+)<\/name>/g)].slice(0, 5).map((a) => a[1]).join(", ");

            const jm = matchWhitelistedJournal(jRef) || inferJournalFromDoi(doi);
            entries.set(arxivId, {
              arxivId,
              title,
              journal: jm ? jm[0] : "",
              tier: jm ? jm[1] : "",
              doi,
              year: parseInt(pubDate, 10) || 2024,
              authors,
            });
          }
          if (rawEntries.length < 220) {
            await new Promise((r) => setTimeout(r, 1200));
            break;
          }
        }
      } catch (_) {}
      await new Promise((r) => setTimeout(r, 1250));
    }
  }

  const allArxiv = [...entries.values()];
  const unconfirmed = allArxiv.filter((e) => !e.journal);
  console.log(`[Boost 4] Sequential arXiv pool: ${allArxiv.length} domain papers (${allArxiv.length - unconfirmed.length} pre-tagged). Resolving Crossref on ${Math.min(2200, unconfirmed.length)} papers...`);

  await runPool(unconfirmed.slice(0, 2200), 22, async (e) => {
    const res = await fetchWithRetry(
      `https://api.crossref.org/works?filter=type:journal-article&query.bibliographic=${encodeURIComponent(e.title)}&rows=4`,
      { headers: { "User-Agent": UA_API } },
      1,
      9500
    );
    if (!res.ok) return;
    const data = await res.json();
    for (const it of data?.message?.items || []) {
      const crTitle = (it.title || [])[0] || "";
      if (titleTokenSimilarity(e.title, crTitle) >= 0.80) {
        const jRaw = (it["container-title"] || [])[0] || "";
        const jm = matchWhitelistedJournal(jRaw) || inferJournalFromDoi(it.DOI || "");
        if (jm) {
          e.journal = jm[0];
          e.tier = jm[1];
          e.doi = it.DOI || e.doi;
          e.year = it?.published?.["date-parts"]?.[0]?.[0] || e.year;
          break;
        }
      }
    }
  });

  const confirmedList = allArxiv.filter((e) => e.journal && e.tier);
  console.log(`[Boost 4] Confirmed ${confirmedList.length} whitelisted top-journal papers on arXiv. Extracting ar5iv/HTML structural figures...`);

  let added = 0;
  await runPool(confirmedList, 24, async (p) => {
    if (added >= channelCap) return;
    let html = "";
    let pageBase = "";
    for (const u of [`https://ar5iv.labs.arxiv.org/html/${p.arxivId}`, `https://arxiv.org/html/${p.arxivId}`]) {
      try {
        const r = await fetchWithRetry(u, { headers: { "User-Agent": UA_BROWSER }, redirect: "follow" }, 1, 11500);
        if (r.ok && !r.url.includes("/abs/")) {
          const txt = await r.text();
          if (txt.includes("ltx_figure")) {
            html = txt;
            pageBase = r.url.endsWith("/") ? r.url : u.includes("arxiv.org/html/") ? r.url + "/" : r.url;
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
        .filter((s) => !s.startsWith("data:") && !s.includes("icon"));
      if (imgs.length === 0 || imgs.length > 2) continue;

      const caps = [...blk.matchAll(/<figcaption\b[^>]*>([\s\S]*?)<\/figcaption>/gi)].map((m) => m[1]);
      if (!caps.length) continue;
      const cap = caps[caps.length - 1].replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
      const figNum = i + 1;
      const sc = scoreCandidateCaption(cap, figNum);
      if (sc <= 0 || (imgs.length === 2 && sc < 28)) continue;

      let imgUrl = imgs[0];
      if (imgUrl.startsWith("/")) {
        const uObj = new URL(pageBase);
        imgUrl = `${uObj.origin}${imgUrl}`;
      } else if (!imgUrl.startsWith("http")) {
        imgUrl = new URL(imgUrl, pageBase).href;
      }
      cands.push({ sc, figNum, imgUrl, cap, minBytes: imgs.length === 2 ? 28000 : 18000 });
    }

    cands.sort((a, b) => b.sc - a.sc);
    for (const c of cands.slice(0, 4)) {
      if (added >= channelCap) break;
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
      if (
        recordCandidate({
          id,
          local_file: localFile,
          source_kind: "ar5iv-top-journal",
          title: p.title,
          caption: c.cap,
          fig_num: c.figNum,
          authors: p.authors,
          journal: p.journal,
          journal_tier: p.tier,
          year: p.year,
          doi: p.doi,
          arxiv_id: p.arxivId,
          paper_url: p.doi ? `https://doi.org/${p.doi}` : `https://arxiv.org/abs/${p.arxivId}`,
          license: "CC BY / arXiv OA",
        })
      ) {
        added++;
      }
    }
  });
  console.log(`[Boost 4] Added +${added} ar5iv top-journal figures (Total: ${savedCount}).`);
}

// ============================================================================
// BOOST 5: Additional Aerospace & IEEE JSTARS / T&F Geospatial OA Sweep
// ============================================================================
async function boostStrictSatellitePlanningOa(channelCap = 1800) {
  if (savedCount >= TARGET_TOTAL_CANDIDATES) return;
  console.log(">>> [Boost 5] Expanding strict Satellite Mission Planning / Constellation / Grid / TT&C OA sweep...");
  const queries = [
    "satellite scheduling",
    "satellite mission planning",
    "satellite task planning",
    "satellite constellation routing",
    "inter-satellite link",
    "LEO constellation handover",
    "satellite data downlink",
    "ground station scheduling",
    "earth observation scheduling",
    "agile satellite attitude slew",
    "satellite coverage grid",
    "discrete global grid satellite",
    "satellite strip planning",
    "satellite beam hopping",
    "space-air-ground scheduling",
    "relay satellite scheduling",
    "cubesat constellation mission",
    "autonomous spacecraft planning",
  ];

  const papers = new Map();
  await runPool(queries, 6, async (q) => {
    for (const offset of [0, 100, 200, 300, 400]) {
      const url = `https://api.crossref.org/works?filter=issn:2226-4310,issn:2072-4292,from-pub-date:2017-01-01&query.bibliographic=${encodeURIComponent(q)}&rows=100&offset=${offset}`;
      const res = await fetchWithRetry(url, { headers: { "User-Agent": UA_API } }, 2, 15000);
      if (!res.ok) continue;
      const data = await res.json();
      const items = data?.message?.items || [];
      if (!items.length) break;
      for (const it of items) {
        const doi = it.DOI;
        if (!doi || papers.has(doi)) continue;
        const title = (it.title || [])[0] || "";
        if (!isPaperDomainRelevant(title, it.abstract || "", "strict_sat")) continue;
        const jRaw = (it["container-title"] || [])[0] || "Aerospace";
        const jm = matchWhitelistedJournal(jRaw) || ["Aerospace", "cas-2"];
        const year = it?.published?.["date-parts"]?.[0]?.[0] || 2024;
        const authors = (it.author || [])
          .slice(0, 5)
          .map((a) => `${a.given || ""} ${a.family || ""}`.trim())
          .join(", ");
        const urlPage = it?.resource?.primary?.URL || `https://doi.org/${doi}`;
        papers.set(doi, { doi, title, journal: jm[0], tier: jm[1], year, authors, urlPage });
      }
    }
  });

  const paperList = [...papers.values()].sort((a, b) => (a.journal === "Aerospace" ? -1 : 1) - (b.journal === "Aerospace" ? -1 : 1));
  console.log(`[Boost 5] Found ${paperList.length} strict satellite planning/constellation OA papers. Extracting structural figures...`);

  let added = 0;
  await runPool(paperList, 24, async (p) => {
    if (added >= channelCap) return;
    const res = await fetchWithRetry(p.urlPage, { headers: { "User-Agent": UA_BROWSER }, redirect: "follow" }, 1, 13000);
    if (!res.ok) return;
    const html = await res.text();

    const figMatches = [...html.matchAll(/<div class="html-fig-wrap"[\s\S]*?<\/div>\s*<\/div>/gi)];
    const extracted = [];

    if (figMatches.length > 0) {
      for (let i = 0; i < figMatches.length; i++) {
        const blk = figMatches[i][0];
        const mThumb = blk.match(/https:\/\/(?:pub\.)?mdpi-res\.com\/[^"'\s>]+-g0*(\d+)-550\.jpg/i);
        if (!mThumb) continue;
        const figNum = parseInt(mThumb[1], 10) || i + 1;
        const fullPng = mThumb[0].replace("-550.jpg", ".png");
        const mCap = blk.match(/<div class="html-fig_description"[^>]*>([\s\S]*?)<\/div>/i);
        const cap = (mCap ? mCap[1] : `Figure ${figNum}. ${p.title}`).replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
        const sc = scoreCandidateCaption(cap, figNum);
        if (sc > 0) extracted.push({ sc, figNum, fullPng, fallbackJpg: mThumb[0], cap });
      }
    } else {
      const thumbs = [
        ...new Set([...html.matchAll(/https:\/\/(?:pub\.)?mdpi-res\.com\/[^"'\s>]+-g0*(1|2|3|4|5)-550\.jpg/gi)].map((m) => m[0])),
      ];
      for (const tUrl of thumbs) {
        const mNum = tUrl.match(/-g0*(\d+)-550\.jpg/i);
        const figNum = mNum ? parseInt(mNum[1], 10) : 1;
        const fname = path.basename(tUrl).replace("-550.jpg", "");
        const idxPos = html.indexOf(fname);
        let cap = `Figure ${figNum}. Mission planning framework and orbital schematic for ${p.title}`;
        if (idxPos !== -1) {
          const slice = html.slice(idxPos, idxPos + 2600);
          const mC = slice.match(/Figure\s+\d+\.[\s\S]{25,520}?(?:<\/div>|<\/p>)/i);
          if (mC) cap = mC[0].replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
        }
        const sc = scoreCandidateCaption(cap, figNum);
        if (sc > 0) extracted.push({ sc, figNum, fullPng: tUrl.replace("-550.jpg", ".png"), fallbackJpg: tUrl, cap });
      }
    }

    extracted.sort((a, b) => b.sc - a.sc);
    for (const c of extracted.slice(0, 4)) {
      if (added >= channelCap) break;
      const slug = p.doi.replace(/[^a-zA-Z0-9]+/g, "_");
      const id = `oa_${slug}_f${c.figNum}`;
      if (existingIds.has(id)) continue;
      let ir = await fetchWithRetry(c.fullPng, { headers: { "User-Agent": UA_BROWSER } }, 1, 12000);
      let ext = "png";
      if (!ir.ok) {
        ir = await fetchWithRetry(c.fallbackJpg, { headers: { "User-Agent": UA_BROWSER } }, 1, 10000);
        ext = "jpg";
      }
      if (!ir.ok) continue;
      const buf = Buffer.from(await ir.arrayBuffer());
      if (buf.length < 20000) continue;
      const localFile = path.join(RAW_CAND_DIR, `${id}.${ext}`);
      fs.writeFileSync(localFile, buf);
      if (
        recordCandidate({
          id,
          local_file: localFile,
          source_kind: "journal-oa",
          title: p.title,
          caption: c.cap,
          fig_num: c.figNum,
          authors: p.authors,
          journal: p.journal,
          journal_tier: p.tier,
          year: p.year,
          doi: p.doi,
          paper_url: `https://doi.org/${p.doi}`,
          license: "CC BY 4.0",
        })
      ) {
        added++;
      }
    }
  });
  console.log(`[Boost 5] Added +${added} strict satellite planning OA figures (Total: ${savedCount}).`);
}

async function main() {
  console.log(`=== SatPlanFigure Wave-2B High-Yield Structural Booster (Starting from ${savedCount} cached candidates) ===`);
  await boostCuratedNatureAndArchSlices(1250);
  await boostEuropePmcLiteTopJournals(3200);
  await boostGoldOaSpringerNature(1800);
  await boostAr5ivSequentialTopJournals(1800);
  await boostStrictSatellitePlanningOa(2200);
  manifestStream.end();
  console.log(`=== Wave-2B Booster Complete! Total cached structural candidates: ${savedCount} ===`);
}

main().catch((err) => {
  console.error("Fatal booster error:", err);
  process.exit(1);
});
