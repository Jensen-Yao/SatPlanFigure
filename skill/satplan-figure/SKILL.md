---
name: satplan-figure
description: "Large-scale (3,000+ figures) top-journal & top-conference scientific figure system (Nature/Science subjournals, CAS 1-Top/1/2: IEEE TAES, TGRS, EJOR, COR, Operations Research, Management Science, AST, Satellite Navigation, plus CCF-A Figure-1 architectures) for satellite mission planning, grid/heatmap-driven observation planning, mega-constellation ISL networking, satellite imaging & data downlink, TT&C & remote-sensing distribution, operations research (MILP/Branch-and-Price/Column Generation/Benders), resource scheduling, heuristics, ALNS, and intelligent optimization. Enforces an OpenCV Structural Gate (rejecting plain bar/line plots), provides 11 deterministic pure-vector Python templates, and runs a hard PDF/raster QA critic gate."
---

# SatPlanFigure Skill (v2 — 3,000+ Structural & Top-Journal Corpus)

Use this skill whenever the user asks to design, plot, redraw, benchmark, or audit scientific figures in **satellite mission planning, spatial grid/heatmap-driven tasking, constellation networking, satellite imaging & downlink, TT&C & remote-sensing data distribution, operations research, resource scheduling, heuristic/ALNS algorithms, or evolutionary/DRL-OR optimization**.

Project & CLI root: `E:\GoFigure\SatPlanFigure`
Online searchable gallery: `https://jensen-yao.github.io/SatPlanFigure/`

---

## Core Workflow (4 Mandatory Steps)

### Step 1: Lock Publication Style Profile (Eliminate Rule Conflicts)
Before writing any plotting or diagram code, pick **one** target profile so font family, print column width, label language, and font-size floor never conflict with generic plotting skills:

| Profile ID | Target Venues | Double-Col / Single-Col | Typography & Floor |
|---|---|---|---|
| `nature-science` | *Nature*, *Science*, *Nat. Commun.*, *Commun. Eng.*, *Sci. Adv.* | `183 mm` / `89 mm` | Sans-serif (`Arial`/`Helvetica`), `>= 5.5 pt`, lowercase bold panel labels `a, b, c` |
| `ieee-taes` | *IEEE TAES*, *IEEE TGRS*, *JSTARS*, *AST*, *Acta Astronautica* | `182 mm` / `88.9 mm` | `Times New Roman` / `Arial`, `>= 6.0 pt`, parenthesized `(a), (b), (c)` |
| `informs-ejor` | *Operations Research*, *Management Science*, *INFORMS JOC*, *EJOR*, *COR*, *Omega* | `176 mm` / `85 mm` | Clean `Arial` / `Times`, `>= 6.0 pt`, `(a), (b), (c)` |
| `cn-top` | 中文顶刊（《航空学报》《宇航学报》《自动化学报》《系统工程理论与实践》） | `170 mm` / `80 mm` | `Microsoft YaHei` / `SimSun` + `Times New Roman`, `>= 6.5 pt`, 中文坐标轴与图例 |

> **Precedence rule**: Explicit user instruction > manuscript language/venue > `nature-science` default. When targeting an English venue (`nature-science`, `ieee-taes`, `informs-ejor`), keep all chart labels in English (override generic Chinese-label defaults).

---

### Step 2: Visual RAG — Search 3,000+ Structural & Top-Journal Reference Figures First
Never draft complex scientific architectures or multi-panel layouts blindly from memory. Query the local `SatPlanFigure` SQLite FTS5 index (`--kind structural` prioritizes system frameworks, algorithm architectures, spatiotemporal orbit/grid schematics, ISL topologies, and Gantt schedules):

```powershell
# Search frameworks, architectures, spatiotemporal grids, topologies, and Gantts
satplan-figure search "grid heatmap architecture" --kind structural --limit 5
satplan-figure search "ALNS destroy repair" --topic alns-algorithms --kind structural --limit 5
satplan-figure search "branch and price column generation" --topic operations-research --limit 5
satplan-figure search --topic imaging-downlink --type schedule-gantt --limit 5
satplan-figure templates
```

Read 2–3 returned `local_image_path` files with `read_file` to study:
- Layered module grouping, closed-loop feedback routing, and orthogonal connectors in Figure-1 system/algorithm architectures;
- Spatiotemporal encoding of orbit ground tracks, discrete grid demand heatmaps, roll-slewed observation strips, and candidate vs. scheduled VTWs;
- Color restraint and typography hierarchy.
- **Strict boundary**: Borrow layout grammar and visual encoding only. Never copy numbers, text, or crops from reference papers, and never fabricate experimental data.

---

### Step 3: Route by Figure Species (11 Built-In Pure-Vector Templates + Editable Architecture Tools)

#### Route A — Pure-Vector System & Algorithm Architecture Templates (`t09`–`t11`) + Visio / Draw.io
For Figure-1 overall system frameworks, ALNS destroy–repair closed loops, and Branch-and-Price / Column Generation / Benders decomposition diagrams, either adapt our 3 pure-vector architecture templates (`pdf.fonttype = 42`, `svg.fonttype = "none"`) or deliver editable `.vsdx` (`visiomaster`) / `.drawio` (`drawio-skill`):

- `t09_grid_heatmap_system_architecture`: 4-layer space-ground mission planning architecture (Spatial Demand & DGGS Heatmap -> Orbit/Swath Kinematics & Slew DAG -> Coupled MILP/ALNS Solver -> TT&C Uplink & Rolling-Horizon Feedback).
- `t10_alns_destroy_repair_architecture`: ALNS dual-pool Destroy ($\Omega^-$) & Repair ($\Omega^+$) operator mechanism, $O(1)$ kinematic/SSR feasibility check, SA acceptance, and segment credit assignment feedback loop.
- `t11_branch_and_price_decomposition_flow`: Exact Branch-and-Price master–subproblem decomposition (Restricted Master Problem LP -> dual multipliers $(\pi, \eta, \mu)$ -> parallel satellite ESPPRC label-setting pricing on DAG -> cutting planes & B&B tree).

#### Route B — Multi-Panel Spatiotemporal, Gantt, Constellation & OR Benchmark Templates (`t01`–`t08`)
Never plot ordinary single-axis bar charts when a multi-dimensional publication layout communicates richer scientific evidence. Adapt one of `t01`–`t08` in `E:\GoFigure\SatPlanFigure\satplan_figure\templates\`:

- `t01_grid_heatmap_sat_planning`: Regional DGGS demand heatmap + multi-pass ground tracks + roll-tilted observation strips + marginal heat capture & priority coverage.
- `t02_aeos_imaging_downlink_gantt`: Candidate VTWs, agile imaging bars, slew transitions, TT&C/Ka downlink contacts + coupled onboard SSR sawtooth & battery SoC curves.
- `t03_constellation_isl_ttc_net`: Walker-Delta intra-/inter-plane laser ISL mesh + primary/backup space-ground flows + latency CDF & TT&C antenna load.
- `t04_alns_operator_evolution`: ALNS adaptive operator weight trajectories + SA incumbent jump trace + Destroy × Repair contribution matrix.
- `t05_or_dolan_more_benchmark`: Dolan–Moré performance profile $\rho_s(\tau)$ + gap-to-BKS distribution + log-scale runtime scalability.
- `t06_slew_vtw_disjunctive_graph`: Time-dependent attitude slew cone feasibility + disjunctive scheduling graph $G=(V, C \cup D)$.
- `t07_multiobj_pareto_scheduling`: 3-objective Pareto front projection + Hypervolume (HV) confidence bands + knee-point parallel coordinates.
- `t08_mse_policy_phase_diagram`: Analytical 2D optimal remote-sensing dispatching policy phase diagram + expected net utility envelope.

---

### Step 4: Mandatory Deterministic QA Gate (`satplan-figure audit`)
Every generated figure MUST pass the deterministic Critic gate (`0` text collisions, editable Type-42 vector text, print-column font floor, `>= 300 DPI`) before delivery:

```powershell
satplan-figure audit --png path/to/fig.png --pdf path/to/fig.pdf --profile nature-science --columns double
```

If `passed` is `false`, fix every reported collision, small font, or clipping issue and re-run `audit`, then visually inspect the rendered PNG before presenting to the user.
