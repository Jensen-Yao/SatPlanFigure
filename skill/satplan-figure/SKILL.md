---
name: satplan-figure
description: "Large-scale (3,000+ figures) ultra-clean structural scientific figure system (Nature/Science subjournals, CAS 1-Top/1/2: IEEE TAES, TGRS, EJOR, COR, Operations Research, Management Science, AST, Satellite Navigation, CCF-A Figure-1 architectures, and LaTeX vector architectures) for satellite mission planning, grid/heatmap-driven observation planning, mega-constellation ISL networking, satellite imaging & data downlink, TT&C & remote-sensing distribution, operations research (MILP/Branch-and-Price/Column Generation/Benders/Lagrangian), resource scheduling, heuristics, ALNS, VNS/Tabu, and DRL-OR/Memetic intelligent optimization. Provides 28 deterministic pure-vector Python templates, a collision-proof declarative diagram_engine.py for text-only LLMs (e.g. DeepSeek-Flash in Codex), and a hard PDF/raster QA critic gate."
---

# SatPlanFigure Skill (v3 — 3,000+ Pure Structural Corpus + 28 Vector Templates + Zero-Vision Engine)

Use this skill whenever the user asks to design, plot, redraw, benchmark, or audit scientific figures in **satellite mission planning, spatial grid/heatmap-driven tasking, constellation networking, satellite imaging & downlink, TT&C & remote-sensing data distribution, operations research, resource scheduling, heuristic/ALNS/VNS algorithms, or evolutionary/DRL-OR optimization**.

Project & CLI root: `E:\GoFigure\SatPlanFigure`
Online searchable gallery: `https://jensen-yao.github.io/SatPlanFigure/`

---

## Dual-Mode Agent Execution (Works for BOTH Multimodal Models & Text-Only Models like `deepseek-flash`!)

- **If you have Multimodal Vision (`read_file` on images)**: Run `satplan-figure search "<keywords>" --kind structural --limit 4`, inspect 2–3 returned `.webp` reference diagrams + `recommended_templates`, adapt one of `t01`–`t28` or `diagram_engine.py`, run `satplan-figure audit`, and visually verify the rendered PNG.
- **If you are a Text-Only Coding Model (`deepseek-flash` / `deepseek-chat` / `deepseek-reasoner` in Codex without image input)**:
  1. **Never write raw `(x, y)` Matplotlib coordinates from scratch!** Run `satplan-figure search "<keywords>" --json --limit 3` and read each item's **`text_blueprint`** (`layout_grammar` + `recommended_templates` + full `caption`).
  2. **Use `diagram_engine.py` or adapt one of the 28 built-in templates (`t01`–`t28`)**: `diagram_engine.render_swimlane_architecture` and `draw_smart_box` automatically wrap text (including `$...$` LaTeX math spans!) and route orthogonal connectors so boxes never overflow.
  3. **Use `satplan-figure audit` as your deterministic "eyes"**: `satplan-figure audit --png out.png --pdf out.pdf --profile nature-science` inspects the vector PDF via PyMuPDF and prints **exact text-overlap pairs (`'Label A' overlaps 'Label B'`) and small-font coordinates** in plain JSON so you can fix 100% of layout defects without vision!

---

## Core Workflow (4 Mandatory Steps)

### Step 1: Lock Publication Style Profile
Pick **one** target profile upfront:
- `nature-science`: *Nature*, *Science*, *Nat. Commun.*, *Commun. Eng.*, *Sci. Adv.* (`183 mm` / `89 mm`, Arial, `>= 5.5 pt`, lowercase `a, b, c`)
- `ieee-taes`: *IEEE TAES*, *IEEE TGRS*, *JSTARS*, *AST*, *Acta Astronautica* (`182 mm` / `88.9 mm`, `>= 6.0 pt`, `(a), (b), (c)`)
- `informs-ejor`: *Operations Research*, *Management Science*, *INFORMS JOC*, *EJOR*, *COR*, *Omega* (`176 mm` / `85 mm`, `>= 6.0 pt`, `(a), (b), (c)`)
- `cn-top`: 中文顶刊（《航空学报》《宇航学报》《自动化学报》《系统工程理论与实践》） (`170 mm` / `80 mm`, 中文坐标轴与图例)

### Step 2: Search Reference Blueprints & 28 Built-In Pure-Vector Templates
```powershell
satplan-figure search "ALNS destroy repair" --kind structural --limit 4
satplan-figure templates --topic operations-research
```

### Step 3: Pick From 28 Built-In Pure-Vector Templates (`satplan_figure/templates/`)

#### A. System & Algorithm Architecture Templates (14 Pure-Vector Schematics)
- `t09_grid_heatmap_system_architecture`: 4-layer space-ground grid-heatmap mission planning system framework.
- `t10_alns_destroy_repair_architecture`: ALNS dual-pool Destroy ($\Omega^-$) & Repair ($\Omega^+$), $O(1)$ feasibility filter, SA & credit update loop.
- `t11_branch_and_price_decomposition_flow`: Exact Branch-and-Price RMP LP relaxation <-> parallel ESPPRC label-setting pricing subproblems.
- `t12_rolling_horizon_dynamic_replanning_arch`: Event-triggered (cloud telemetry + emergency task) rolling-horizon dynamic replanning swimlanes.
- `t13_sagin_space_air_ground_layered_topology`: 4-tier GEO–LEO ISL–HAP/UAV–Ground TT&C SAGIN cooperative relay architecture.
- `t15_benders_decomposition_cut_loop`: Logic-Based Benders Decomposition master MILP <-> parallel conflict-core cut subproblems.
- `t16_drl_gnn_attention_combinatorial_arch`: Heterogeneous GNN encoder + kinematic-masked Pointer Attention + POMO DRL-OR architecture.
- `t17_memetic_nsga3_pareto_framework`: Multi-objective Memetic NSGA-III + disjunctive critical-path local search swimlanes.
- `t19_vns_tabu_neighborhood_shaking_flow`: Variable Neighborhood Search ($\mathcal{N}_1 \dots \mathcal{N}_4$ shaking) + Tabu tenure local descent loop.
- `t20_time_expanded_network_flow_dag`: Time-expanded store-carry-forward space-time network flow DAG ($t_1 \dots t_4$).
- `t23_onboard_edge_cloud_tile_filtering_flow`: Onboard edge AI cloud-tile filtering, ROI wavelet compression & priority SSR queue pipeline.
- `t25_chromosome_encoding_decoding_schematic`: Two-layer permutation + satellite-VTW chromosome genotype, POX crossover & active decoder.
- `t26_lagrangian_relaxation_subgradient_arch`: Lagrangian Relaxation coupling-constraint dualization, parallel DP & primal conflict repair.
- `t28_hyper_heuristic_llm_operator_evolution`: Bi-level hyper-heuristic controller across domain barrier + low-level heuristic pool.

#### B. Spatiotemporal Orbit/Grid, Constellation Topology & Coupled Gantt Templates (8 Templates)
- `t01_grid_heatmap_sat_planning`: Regional DGGS demand heatmap + ground tracks + roll-tilted swaths + marginal capture efficiency.
- `t02_aeos_imaging_downlink_gantt`: Multi-satellite candidate VTWs, agile imaging, slew transitions, TT&C/Ka dump + SSR sawtooth & battery SoC.
- `t03_constellation_isl_ttc_net`: Walker-Delta intra-/inter-plane laser ISL mesh + primary/backup flows + latency CDF & station load.
- `t06_slew_vtw_disjunctive_graph`: Attitude slew angular-velocity cone feasibility + disjunctive scheduling graph $G=(V, C \cup D)$.
- `t14_dggs_hexagonal_strip_decomposition`: 3-panel continuous polygon ROI -> hexagonal ISEA4H DGGS cloud-weighted heatmap -> strip pruning.
- `t18_ttc_multi_antenna_handover_gantt`: Multi-ground-station multi-antenna TT&C/Ka allocation Gantt + pass elevation & throughput envelopes.
- `t24_multi_satellite_cooperative_relay_timeline`: GEO early-warning -> SAR cloud-penetrating cue -> laser ISL -> agile optical Tip-and-Cue timeline.
- `t27_polar_azimuth_elevation_skyplot_visibility`: Ground-station polar azimuth-elevation skyplot passes + slant-range $C/N_0$ AMC tier switching.

#### C. High-Density OR & Multi-Objective Statistical Templates (6 Templates — Never Plot Plain Bar Charts!)
- `t04_alns_operator_evolution`: ALNS operator adaptive weight trajectories + SA incumbent jumps + Destroy × Repair attribution heatmap.
- `t05_or_dolan_more_benchmark`: Dolan–Moré performance profile $\rho_s(\tau)$ + BKS gap distribution + log-scale runtime scaling.
- `t07_multiobj_pareto_scheduling`: 3-objective Pareto front projection + Hypervolume confidence bands + knee parallel coordinates.
- `t08_mse_policy_phase_diagram`: Management Science 2D analytical optimal dispatching policy phase diagram + net utility slice.
- `t21_raincloud_ablation_statistical_panel`: Half-violin + IQR box + jittered instance Raincloud gap plot + progressive module ablation waterfall.
- `t22_parameter_sensitivity_contour_surface`: 2D joint hyperparameter ($q \times \rho$) & space-ground capacity ($N_{\text{sat}} \times N_{\text{GS}}$) contour surfaces.

### Step 4: Mandatory Deterministic QA Gate (`satplan-figure audit`)
```powershell
satplan-figure audit --png path/to/fig.png --pdf path/to/fig.pdf --profile nature-science --columns double
```
Fix every reported `TEXT_OVERLAP_COLLISION`, `FONT_TOO_SMALL_AT_PRINT_SIZE`, or `EDGE_CLIPPING_BLEED` until `passed: true` (`0` errors) before delivering!
