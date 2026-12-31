---
name: satplan-figure
description: "Top-journal scientific figure system (Nature/Science subjournals, CAS 1-Top/1/2: IEEE TAES, TGRS, EJOR, COR, Operations Research, AST, Satellite Navigation) for satellite mission planning, grid/heatmap-driven observation planning, mega-constellation ISL networking, satellite imaging & data downlink, TT&C & remote-sensing distribution, operations research (MILP/Branch-and-Price/Benders), resource scheduling, heuristics, ALNS, and intelligent optimization. Provides Visual RAG search over curated top-journal figures, 8 deterministic Python vector templates, and a hard PDF/raster QA critic gate."
---

# SatPlanFigure Skill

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

### Step 2: Visual RAG — Search Real Top-Journal Reference Figures First
Never draft complex scientific layouts blindly from memory. Query the local `SatPlanFigure` SQLite FTS5 index first to inspect 2–3 real top-journal figures or verified templates:

```powershell
# Search by keyword, research topic, figure function, or journal tier
python -m satplan_figure search "grid heatmap swath" --limit 4
python -m satplan_figure search "ALNS operator" --topic alns-algorithms --limit 4
python -m satplan_figure search --topic imaging-downlink --type schedule-gantt --limit 4
python -m satplan_figure templates
```

*(Run from `E:\GoFigure\SatPlanFigure` or set `PYTHONPATH=E:\GoFigure\SatPlanFigure`.)*

Read the returned `local_image_path` files with your multimodal image reader (`read_file`) to study:
- Panel decomposition and visual hierarchy (e.g., spatial grid map paired with marginal efficiency curve);
- Visual encoding of time windows (hollow dashed candidate VTW vs. solid scheduled execution bar + attitude slew hatch);
- Color restraint and direct annotations.
- **Strict boundary**: Borrow layout grammar only. Never copy numbers, text, or crops from reference papers, and never fabricate experimental data.

---

### Step 3: Route by Figure Species (Quantitative Data vs. Conceptual Architecture)

#### Route A — Quantitative, Spatiotemporal, Gantt & OR Benchmark Figures (Code-First Deterministic)
Never use generative bitmap AI models for quantitative charts, Gantt schedules, Pareto fronts, or spatial coverage maps. Adapt one of the 8 built-in deterministic templates in `E:\GoFigure\SatPlanFigure\satplan_figure\templates\`:

1. `t01_grid_heatmap_sat_planning`: Discrete regional grid demand heatmap + multi-pass ground tracks + roll-tilted observation strips + marginal heat capture & priority tier bars.
2. `t02_aeos_imaging_downlink_gantt`: Multi-satellite candidate VTWs, agile imaging bars (with roll angle), slew transitions, TT&C/downlink contacts + coupled SSR memory sawtooth & battery SoC curves.
3. `t03_constellation_isl_ttc_net`: Walker-Delta intra-/inter-plane laser ISL mesh + optimal/backup space-ground delivery flows + latency CDF & ground-station load balancing.
4. `t04_alns_operator_evolution`: ALNS Destroy/Repair adaptive weight trajectories + SA incumbent jump trace + pairwise Destroy × Repair gain attribution matrix.
5. `t05_or_dolan_more_benchmark`: Dolan–Moré performance profile $\rho_s(\tau)$ + optimality gap-to-BKS boxplot with jittered instances + log-scale runtime scalability.
6. `t06_slew_vtw_disjunctive_graph`: Time-dependent attitude slew rate cone feasibility + disjunctive scheduling graph $G=(V, C \cup D)$.
7. `t07_multiobj_pareto_scheduling`: 3-objective Pareto front projection + Hypervolume (HV) confidence bands + knee-point parallel coordinates.
8. `t08_mse_policy_phase_diagram`: Management Science 2D analytical optimal dispatching policy region phase diagram + expected net utility slice.

 Always set `pdf.fonttype = 42`, `ps.fonttype = 42`, and `svg.fonttype = "none"` (handled automatically by `satplan_figure.templates.style_kit.apply_publication_style`).

#### Route B — Conceptual System & Algorithm Framework Diagrams (Editable Vector First)
For pure block-arrow system architectures, Benders / Branch-and-Price master–subproblem loops, or ALNS destroy–repair workflow schematics:
1. Search 2–3 `algorithm-framework` or `network-architecture` references from `satplan_figure search`;
2. Deliver **editable vector sources** using local `visiomaster` (`.vsdx` + `.svg` + `.png`) or `drawio-skill` (`.drawio` + `.svg` + `.pdf`), or clean standalone LaTeX `TikZ`. Avoid shipping uneditable flat raster bitmaps as final architecture figures unless explicitly requested as a rough brainstorm sketch.

---

### Step 4: Mandatory Deterministic QA Gate (`satplan-figure audit`)
Every generated figure MUST pass the deterministic Critic gate before delivery:

```powershell
python -m satplan_figure audit --png path/to/fig.png --pdf path/to/fig.pdf --profile nature-science --columns double
```

The audit gate checks:
- **Editable vector text**: Rejects Type-3 bitmap fonts or 0-span outlined PDFs;
- **Print-size font floor**: Verifies effective `pt` size when scaled to target single/double column width (`89 mm` / `183 mm`);
- **Geometric text collision**: Pairwise bounding-box intersection check across all PDF text spans;
- **Edge clipping & print DPI**: Verifies `>= 300 DPI` at target column width, whitespace balance, border bleed, and grayscale contrast.

**If `passed` is `false` (exit code `1`), fix every reported collision, small font, or clipping defect and re-run `audit` before showing the final deliverable.** Finally, visually inspect the rendered PNG yourself to confirm scientific accuracy and visual polish.

---

## Expanding the Library On Demand
When exploring a new sub-topic, harvest fresh open-access / arXiv vector top-journal figures (automatically filtered through the 3-tier journal whitelist, domain relevance, and visual sharpness gate) and rebuild the gallery index:

```powershell
python -m satplan_figure harvest --query "satellite constellation ALNS downlink" --limit 12
python -m satplan_figure build-gallery
```
