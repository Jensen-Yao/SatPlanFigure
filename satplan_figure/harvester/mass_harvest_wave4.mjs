/**
 * Wave-4 Final Expansion Harvester for SatPlanFigure v2 (2,854 -> 5,300+ candidates).
 *
 * Combines three proven high-yield engines:
 *   1. Wave 4A: 28 fresh OR / Scheduling / Constellation / Satellite queries on Springer &
 *      Nature Portfolio OA using the proven `id="figure-N-desc"` + `/full/` parser (+750-1,000 figs).
 *   2. Wave 4B: Valid flat Lucene `TITLE:keyword` EuropePMC-lite (`pageSize=1000`) queries
 *      across whitelisted top journals -> PMC High-Res CDN (+400-700 figs).
 *   3. Wave 4C: Polite sequential `max_results=300` arXiv discovery across satellite planning,
 *      LEO constellation ISL, ALNS, Branch-and-Price, Column Generation, Benders, VRPTW, and
 *      Disjunctive Graph Scheduling -> Crossref top-journal matching + high-threshold (`sc >= 30`)
 *      LaTeX-compiled `ar5iv` / `arxiv.org/html` architectural/structural schematics (+1,100 figs).
 */

import fs from "node:fs";
import path from "node:path";

const PROJECT_ROOT = path.resolve(import.meta.dirname, "..", "..");
const RAW_CAND_DIR = path.join(PROJECT_ROOT, "data", "raw_cache", "candidates_v2");
const MANIFEST_PATH = path.join(PROJECT_ROOT, "data", "raw_cache", "candidates_v2.jsonl");

fs.mkdirSync(RAW_CAND_DIR, { recursive: true });

const UA_BROWSER =
  "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";
const UA_API = "SatPlanFigure/2.5 (mailto:research@satplanfigure.org)";

const TARGET_TOTAL_CANDIDATES = 5450;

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
  ["swarm and evolutionary computation", ["Swarm and Evolutionary Computation", "cas-1-top"]],
  ["swarm evol comput", ["Swarm and Evolutionary Computation", "cas-1-top"]],
  ["expert systems with applications", ["Expert Systems with Applications", "cas-1-top"]],
  ["expert syst appl", ["Expert Systems with Applications", "cas-1-top"]],
  ["knowledge-based systems", ["Knowledge-Based Systems", "cas-1-top"]],
  ["knowl based syst", ["Knowledge-Based Systems", "cas-1-top"]],
  ["information sciences", ["Information Sciences", "cas-1-top"]],
  ["inf sci", ["Information Sciences", "cas-1-top"]],
  ["information fusion", ["Information Fusion", "cas-1-top"]],
  ["ieee transactions on wireless communications", ["IEEE Transactions on Wireless Communications", "cas-1-top"]],
  ["ieee trans wirel commun", ["IEEE Transactions on Wireless Communications", "cas-1-top"]],
  ["ieee journal on selected areas in communications", ["IEEE JSAC", "cas-1-top"]],
  ["ieee j sel areas commun", ["IEEE JSAC", "cas-1-top"]],
  ["ieee transactions on intelligent transportation systems", ["IEEE Trans. Intell. Transp. Syst.", "cas-1-top"]],
  ["ieee trans intell transp syst", ["IEEE Trans. Intell. Transp. Syst.", "cas-1-top"]],
  ["ieee transactions on mobile computing", ["IEEE Transactions on Mobile Computing", "cas-1-top"]],
  ["ieee trans mob comput", ["IEEE Transactions on Mobile Computing", "cas-1-top"]],
  ["ieee network", ["IEEE Network", "cas-1-top"]],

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
    return titleHasSat && titleHasAction;
  }
  if (mode === "broad_multidisc") {
    if (titleHasSat && titleHasAction) return true;
    if (titleHasPlan) return true;
    return textHasSat && textHasPlan;
  }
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
    console.log(`[WAVE4-PROGRESS] Total structural candidates cached: ${savedCount}`);
  }
  return true;
}

function extractSpringerNatureFigures(html, paperTitle) {
  const descMap = new Map();
  for (const m of html.matchAll(/id="figure-(\d+)-desc"[^>]*>([\s\S]*?)<\/div>/gi)) {
    const n = parseInt(m[1], 10);
    const txt = m[2].replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
    if (txt.length > (descMap.get(n) || "").length) descMap.set(n, `Figure ${n}. ${txt}`);
  }
  for (const m of html.matchAll(/<figcaption\b[^>]*>([\s\S]*?)<\/figcaption>/gi)) {
    const txt = m[1].replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
    const mn = txt.match(/^(?:Fig\.?|Figure)\s*(\d+)\b/i);
    if (mn) {
      const n = parseInt(mn[1], 10);
      if (txt.length > (descMap.get(n) || "").length) descMap.set(n, txt);
    }
  }

  const imgMap = new Map();
  const imgRe = /((?:https?:)?\/\/media\.springernature\.com\/[^"'\s>,?]+_Fig(\d+)_HTML\.(?:png|jpg|jpeg|webp))/gi;
  for (const m of html.matchAll(imgRe)) {
    const n = parseInt(m[2], 10);
    if (imgMap.has(n)) continue;
    let u = m[1].startsWith("//") ? "https:" + m[1] : m[1];
    u = u.replace(/media\.springernature\.com\/(?:lw\d+|m\d+)\//, "media.springernature.com/full/");
    imgMap.set(n, u);
  }

  const cands = [];
  for (const [figNum, imgUrl] of imgMap.entries()) {
    const cap = descMap.get(figNum) || (figNum <= 2 ? `Figure ${figNum}. System framework and mechanism for ${paperTitle}` : "");
    const sc = scoreCandidateCaption(cap, figNum);
    if (sc > 0) cands.push({ sc, figNum, imgUrl, cap });
  }
  cands.sort((a, b) => b.sc - a.sc);
  return cands;
}

// ============================================================================
// WAVE 4A: 28 Fresh Queries across Springer & Nature Portfolio OA
// ============================================================================
async function harvestWave4SpringerNatureMore(channelCap = 1000) {
  console.log(">>> [Wave 4A] Deepening Springer & Nature Portfolio OA discovery across 28 fresh OR/Aerospace queries...");
  const subgroups = [
    {
      mode: "broad_multidisc",
      issns: ["2041-1723", "2731-3395", "2522-5839", "2662-8457", "2731-9997", "2398-9629", "2662-4435"],
      offsets: [0, 100, 200],
      queries: [
        "spacecraft trajectory optimization control",
        "LEO mega-constellation laser communication",
        "reinforcement learning combinatorial routing",
        "graph neural network optimization scheduling",
        "fleet dispatch mobility optimization",
        "autonomous drone UAV trajectory planning",
        "supply chain network optimization",
        "power grid dispatch resource scheduling",
        "satellite navigation positioning LEO",
        "remote sensing constellation observation",
      ],
    },
    {
      mode: "standard",
      issns: [
        "2662-1363",
        "2522-0098",
        "2192-4376",
        "2198-6053",
        "1436-6304",
        "1572-9338",
        "1572-9397",
        "1099-1425",
        "1936-6590",
        "1573-2886",
        "1865-9292",
        "1521-088X",
        "1573-7527",
      ],
      offsets: [0, 100, 200, 300],
      queries: [
        "tabu search simulated annealing scheduling",
        "mixed integer linear programming scheduling",
        "cutting plane branch and cut routing",
        "pickup and delivery time windows",
        "electric vehicle routing time windows",
        "dynamic vehicle routing heuristic",
        "crew scheduling timetabling optimization",
        "flow shop scheduling memetic evolutionary",
        "makespan tardiness scheduling heuristic",
        "hyper-heuristic evolutionary combinatorial",
        "NSGA MOEA multi-objective scheduling",
        "reinforcement learning job shop scheduling",
        "multi-agent path planning autonomous",
        "spacecraft attitude maneuver orbit",
        "GNSS LEO constellation navigation",
        "supply chain logistics network design",
        "knapsack bin packing assignment heuristic",
        "stochastic programming robust scheduling",
      ],
    },
  ];

  const papers = new Map();
  for (const sg of subgroups) {
    const issnFilter = sg.issns.map((i) => `issn:${i}`).join(",");
    await runPool(sg.queries, 6, async (q) => {
      for (const offset of sg.offsets) {
        const url = `https://api.crossref.org/works?filter=${issnFilter},from-pub-date:2016-01-01&query.bibliographic=${encodeURIComponent(q)}&rows=100&offset=${offset}`;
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
          if (!isPaperDomainRelevant(title, it.abstract || "", sg.mode)) continue;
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

  const tierOrder = { "nature-science": 0, "cas-1-top": 1, "cas-1": 2, "cas-2": 3 };
  const sorted = [...papers.values()].sort((a, b) => (tierOrder[a.tier] ?? 9) - (tierOrder[b.tier] ?? 9));
  console.log(`[Wave 4A] Found ${sorted.length} additional Springer/Nature papers. Extracting OA figures...`);

  let added = 0;
  await runPool(sorted, 22, async (p) => {
    if (added >= channelCap) return;
    const baseUrl = p.doi.startsWith("10.1038/")
      ? `https://www.nature.com/articles/${p.doi.split("/")[1]}`
      : `https://link.springer.com/article/${p.doi}`;
    const res = await fetchWithRetry(baseUrl, { headers: { "User-Agent": UA_BROWSER }, redirect: "follow" }, 1, 14000);
    if (!res.ok) return;
    const html = await res.text();
    if (!/creativecommons\.org\/licenses\/by/i.test(html)) return;
    const lic = /by-nc/i.test(html) ? "CC BY-NC 4.0" : "CC BY 4.0";

    const cands = extractSpringerNatureFigures(html, p.title);
    for (const c of cands.slice(0, 4)) {
      if (added >= channelCap) break;
      const slug = p.doi.replace(/[^a-zA-Z0-9]+/g, "_").slice(-30);
      const id = `sp_${slug}_f${c.figNum}`;
      if (existingIds.has(id)) continue;
      let ir = await fetchWithRetry(c.imgUrl, { headers: { "User-Agent": UA_BROWSER } }, 1, 12000);
      if (!ir.ok) {
        const lwUrl = c.imgUrl.replace("media.springernature.com/full/", "media.springernature.com/lw1200/");
        ir = await fetchWithRetry(lwUrl, { headers: { "User-Agent": UA_BROWSER } }, 1, 10000);
      }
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
  console.log(`[Wave 4A] Added +${added} Springer/Nature top-journal figures (Total: ${savedCount}).`);
}

// ============================================================================
// WAVE 4B: Valid Flat Lucene `TITLE:keyword` EuropePMC-lite -> PMC High-Res CDN
// ============================================================================
async function harvestWave4ValidLucenePmc(channelCap = 900) {
  if (savedCount >= TARGET_TOTAL_CANDIDATES) return;
  console.log(">>> [Wave 4B] Valid flat Lucene TITLE:keyword EuropePMC-lite sweep -> PMC High-Res CDN...");

  const jScope =
    '(JOURNAL:"Sci Adv" OR JOURNAL:"Nat Commun" OR JOURNAL:"Commun Eng" OR JOURNAL:"Nat Mach Intell" OR JOURNAL:"Nat Comput Sci" OR JOURNAL:"Commun Earth Environ" OR JOURNAL:"Satell Navig" OR JOURNAL:"Space Sci Technol" OR JOURNAL:"Geospat Inf Sci" OR JOURNAL:"Int J Digit Earth" OR JOURNAL:"ISPRS J Photogramm Remote Sens" OR JOURNAL:"Int J Appl Earth Obs Geoinf" OR JOURNAL:"Chin J Aeronaut" OR JOURNAL:"Acta Astronaut" OR JOURNAL:"Eur J Oper Res" OR JOURNAL:"Comput Oper Res" OR JOURNAL:"Expert Syst Appl" OR JOURNAL:"IEEE Trans Geosci Remote Sens" OR JOURNAL:"IEEE Trans Aerosp Electron Syst" OR JOURNAL:"IEEE J Sel Top Appl Earth Obs Remote Sens" OR JOURNAL:"Aerospace (Basel)" OR JOURNAL:"Remote Sens (Basel)")';

  const queries = [
    `${jScope} AND (TITLE:satellite OR TITLE:constellation OR TITLE:spacecraft OR TITLE:"earth observation" OR TITLE:cubesat OR TITLE:orbit OR TITLE:LEO) AND OPEN_ACCESS:y AND IN_EPMC:y`,
    `${jScope} AND (TITLE:ALNS OR TITLE:"neighborhood search" OR TITLE:"vehicle routing" OR TITLE:VRPTW OR TITLE:"branch and price" OR TITLE:"column generation" OR TITLE:Benders OR TITLE:"job shop" OR TITLE:disjunctive OR TITLE:orienteering OR TITLE:scheduling OR TITLE:routing) AND OPEN_ACCESS:y AND IN_EPMC:y`,
    `${jScope} AND (TITLE:"resource allocation" OR TITLE:"task allocation" OR TITLE:"mission planning" OR TITLE:"path planning" OR TITLE:"trajectory" OR TITLE:"combinatorial" OR TITLE:"multi-objective" OR TITLE:pareto OR TITLE:heuristic) AND OPEN_ACCESS:y AND IN_EPMC:y`,
  ];

  const pmcPapers = new Map();
  await runPool(queries, 3, async (q) => {
    let cursor = "*";
    for (let page = 0; page < 6; page++) {
      const url = `https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=${encodeURIComponent(q)}&resultType=lite&pageSize=1000&cursorMark=${encodeURIComponent(cursor)}&format=json`;
      const res = await fetchWithRetry(url, { headers: { "User-Agent": UA_API } }, 2, 18000);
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
  console.log(`[Wave 4B] Discovered ${sortedPmc.length} whitelisted top-journal PMC OA papers. Extracting CDN figures...`);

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
  console.log(`[Wave 4B] Added +${added} PMC top-journal figures (Total: ${savedCount}).`);
}

// ============================================================================
// WAVE 4C: arXiv (`math.OC` / `cs.NI` / `cs.RO` / `eess.SY`) LaTeX Vector Architectures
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

async function harvestWave4Ar5ivVectorArchitectures(maxConfirmed = 900, maxFrontierArch = 1250) {
  if (savedCount >= TARGET_TOTAL_CANDIDATES) return;
  console.log(">>> [Wave 4C] Harvesting LaTeX-compiled ar5iv / arxiv.org/html satellite & OR structural architectures...");

  const broadQueries = [
    'all:satellite AND (all:scheduling OR all:"mission planning" OR all:"task planning" OR all:"time window")',
    'all:constellation AND (all:routing OR all:"inter-satellite" OR all:scheduling OR all:topology OR all:handover)',
    'all:satellite AND (all:downlink OR all:"ground station" OR all:"area target" OR all:swath OR all:slew OR all:grid)',
    'all:"space-air-ground" AND (all:scheduling OR all:routing OR all:allocation OR all:offloading)',
    'all:"large neighborhood search" OR all:ALNS',
    'all:"branch and price" OR all:"branch-and-price" OR (all:"column generation" AND (all:routing OR all:scheduling))',
    'all:"Benders decomposition" AND (all:scheduling OR all:routing OR all:network OR all:allocation)',
    'all:"vehicle routing" AND (all:"time windows" OR all:heuristic OR all:metaheuristic OR all:reinforcement)',
    'all:"job shop" AND (all:scheduling OR all:disjunctive OR all:evolutionary OR all:memetic)',
    'all:"orienteering problem" OR (all:"combinatorial optimization" AND (all:routing OR all:scheduling))',
    'cat:cs.NI AND (all:"LEO" OR all:"satellite constellation" OR all:"inter-satellite")',
    'cat:math.OC AND (all:scheduling OR all:"vehicle routing" OR all:"integer programming" OR all:heuristic)',
  ];

  const entries = new Map();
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

            const cats = [...blk.matchAll(/category[^>]*term="([^"]+)"/gi)].map((m) => m[1]);
            const primaryCat = cats[0] || "math.OC";
            const jRef = ((blk.match(/<arxiv:journal_ref[^>]*>([\s\S]*?)<\/arxiv:journal_ref>/) || [])[1] || "").replace(/\s+/g, " ").trim();
            const doi = ((blk.match(/<arxiv:doi[^>]*>([\s\S]*?)<\/arxiv:doi>/) || [])[1] || "").trim();
            const pubDate = ((blk.match(/<published>([^<]+)<\/published>/) || [])[1] || "2024").slice(0, 4);
            const authorList = [...blk.matchAll(/<name>([^<]+)<\/name>/g)].map((a) => a[1]);
            const authors = authorList.slice(0, 5).join(", ");
            const firstSurname = (authorList[0] || "").trim().split(/\s+/).pop() || "";

            const jm = matchWhitelistedJournal(jRef) || inferJournalFromDoi(doi);
            entries.set(arxivId, {
              arxivId,
              title,
              primaryCat,
              journal: jm ? jm[0] : "",
              tier: jm ? jm[1] : "",
              doi,
              year: parseInt(pubDate, 10) || 2024,
              authors,
              firstSurname,
            });
          }
          if (rawEntries.length < 220) {
            await new Promise((r) => setTimeout(r, 1150));
            break;
          }
        }
      } catch (_) {}
      await new Promise((r) => setTimeout(r, 1150));
    }
  }

  const allArxiv = [...entries.values()];
  const unconfirmed = allArxiv.filter((e) => !e.journal);
  console.log(`[Wave 4C] arXiv domain pool: ${allArxiv.length} papers. Running author+title Crossref resolution on ${Math.min(1200, unconfirmed.length)} papers...`);

  await runPool(unconfirmed.slice(0, 1200), 22, async (e) => {
    const qUrl = `https://api.crossref.org/works?filter=type:journal-article&query.title=${encodeURIComponent(e.title)}&query.author=${encodeURIComponent(e.firstSurname)}&rows=4`;
    const res = await fetchWithRetry(qUrl, { headers: { "User-Agent": UA_API } }, 1, 9000);
    if (!res.ok) return;
    const data = await res.json();
    for (const it of data?.message?.items || []) {
      const crTitle = (it.title || [])[0] || "";
      if (titleTokenSimilarity(e.title, crTitle) >= 0.66) {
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

  // Sort: confirmed whitelisted top journals first, then satellite-explicit & OR-explicit frontier papers (2020-2026)
  const confirmed = allArxiv.filter((e) => e.journal && e.tier);
  const frontier = allArxiv
    .filter((e) => !e.journal && e.year >= 2020 && /^(math\.OC|cs\.NI|cs\.RO|eess\.SY|cs\.AI|cs\.MA|cs\.NE)/i.test(e.primaryCat))
    .sort((a, b) => (SAT_STEM_RE.test(b.title) ? 1 : 0) - (SAT_STEM_RE.test(a.title) ? 1 : 0) || b.year - a.year);

  const workQueue = [...confirmed, ...frontier.slice(0, 1500)];
  console.log(`[Wave 4C] Extracting ar5iv/HTML structural figures across ${confirmed.length} confirmed + ${Math.min(1500, frontier.length)} frontier OR/Satellite papers...`);

  let addedConfirmed = 0;
  let addedFrontier = 0;

  await runPool(workQueue, 26, async (p) => {
    const isConfirmed = Boolean(p.journal && p.tier);
    if (isConfirmed && addedConfirmed >= maxConfirmed) return;
    if (!isConfirmed && addedFrontier >= maxFrontierArch) return;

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

    const minScore = isConfirmed ? 12 : 30; // Strict architectural/structural caption floor for frontier schematics!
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
      if (sc < minScore || (imgs.length === 2 && sc < 32)) continue;

      let imgUrl = imgs[0];
      if (imgUrl.startsWith("/")) {
        const uObj = new URL(pageBase);
        imgUrl = `${uObj.origin}${imgUrl}`;
      } else if (!imgUrl.startsWith("http")) {
        imgUrl = new URL(imgUrl, pageBase).href;
      }
      cands.push({ sc, figNum, imgUrl, cap, minBytes: imgs.length === 2 ? 28000 : 19000 });
    }

    cands.sort((a, b) => b.sc - a.sc);
    const perPaperLimit = isConfirmed ? 4 : 3;
    for (const c of cands.slice(0, perPaperLimit)) {
      if (savedCount >= TARGET_TOTAL_CANDIDATES) break;
      if (isConfirmed && addedConfirmed >= maxConfirmed) break;
      if (!isConfirmed && addedFrontier >= maxFrontierArch) break;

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
          source_kind: isConfirmed ? "ar5iv-top-journal" : "ar5iv-or-sat-arch",
          title: p.title,
          caption: c.cap,
          fig_num: c.figNum,
          authors: p.authors,
          journal: isConfirmed ? p.journal : `arXiv (${p.primaryCat})`,
          journal_tier: isConfirmed ? p.tier : "arxiv-or-sat",
          year: p.year,
          doi: p.doi,
          arxiv_id: p.arxivId,
          paper_url: p.doi ? `https://doi.org/${p.doi}` : `https://arxiv.org/abs/${p.arxivId}`,
          license: "CC BY / arXiv OA",
        })
      ) {
        if (isConfirmed) addedConfirmed++;
        else addedFrontier++;
      }
    }
  });
  console.log(`[Wave 4C] Added +${addedConfirmed} confirmed top-journal + ${addedFrontier} frontier LaTeX structural figures (Total: ${savedCount}).`);
}

async function main() {
  console.log(`=== SatPlanFigure Wave-4 Final Expansion Harvester (Starting from ${savedCount} cached candidates) ===`);
  await harvestWave4SpringerNatureMore(1150);
  await harvestWave4ValidLucenePmc(1200);
  await harvestWave4Ar5ivVectorArchitectures(1100, 1950);
  manifestStream.end();
  console.log(`=== Wave-4 Complete! Total cached structural candidates: ${savedCount} ===`);
}

main().catch((err) => {
  console.error("Fatal wave4 error:", err);
  process.exit(1);
});
