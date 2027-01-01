---
name: satplan-figure
description: "Retrieve and draw scientific figures about satellite observation scheduling, ALNS, demand grids, coverage, imaging and downlink, and operations research. Includes reference search, 38 Python templates, per-image layout measurements, parameter validation, and local vector PDF and PNG checks. Optional opt-in DeepSeek Harness workflow."
---

# SatPlanFigure v5

Project root on this machine is `E:\GoFigure\SatPlanFigure`. Run the CLI from that checkout, or use its editable installation. The gallery opens from `docs/index.html`. Read the local catalog for availability.

## Start with the mechanism

For coupled satellite scheduling and ALNS figures, inspect `docs/mission/index.html` and prefer t36, t37 or t38. Connect observation geometry, feasibility, repair and measured reward. Show alternatives, the conflicting pair or lost gain from overlap. A four-column prose summary is unsuitable for a quantitative mechanism. Compare proposals with the same input instance.

- t36_satellite_strip_repair shows geometry, timing and coverage during one repair step.
- t37_alns_marginal_choice shows the branching alternatives, contested cells and cumulative demand.
- t38_swath_coverage_tradeoff compares weighted demand with area from all feasible triples.
- `satplan-figure search ALNS --alns-direct --journal-only` requires direct evidence in the caption. Other ALNS references can be about the problem setting. `--recent` narrows to the latest batch.
- `satplan-figure compose --spec examples/recorded/mission_planning.json --out outputs/plate` replays the reference layout without network access. The synthetic example uses six fixed windows, three passes and an 8 by 8 grid. Adapt the solver and renderer to different data dimensions. Do not reuse results or caption claims from a previous instance.
- `compose "Explain one insertion" --data mission.json` previews a constrained multi-panel design prompt. With authorization add `--live --out outputs/plate` to send the task, computed mission facts and optional reference descriptions via DeepSeek Harness. Use `params t36_satellite_strip_repair` to get the input schema. Check the generated caption against the exported calculations.

## Work from the research question

Identify what the figure must demonstrate, its inputs, constraints, units, publication width and language. Use actual data for experiments. Mark sample inputs as illustrations. Keep the paper's topology, algorithm order and quantities verifiable. Use cited references for visual structure, respecting the original terms and attribution. Never copy result values or silently invent an empirical data series.

1. Search by subject and prefer published references. Try `satplan-figure search ALNS --journal-only --limit 3 --json`, `satplan-figure search --topic sat-mission-planning --journal-only --limit 4`, or `satplan-figure search --topic grid-heatmap-planning --journal-only --limit 4`. Use `--id paper_2412_09090_f2` for an exact match. Include preprints only when useful and identify their source. Verify venue and year before claiming a quartile.
2. Inspect the caption, paper, layout_notes and text_blueprint.measured_layout of each candidate. Coordinates are fractions from top left. Pixel regions and colors are estimates. They cannot prove arrow direction, a dependency or a scientific result. Grid geometry alone supplies no probability or demand weights. The UVEX probability example concerns astronomy.
3. Choose a template with `satplan-figure templates`. Run `satplan-figure params t33_grid_heat_swath_gain --guide` to see bounds. Drop `--guide` for the editable JSON input. Templates t29 through t38 take `--params`. For t01 through t28 adapt a copy of the source script, or use the existing Python API. Never alter the library defaults to represent a study.
4. Render locally and inspect the result. Treat missing files, collisions, clipped text and invalid data as failures. Inspect warnings on potential line crossings, printing scale, colors, legends and edge clearance. Examine formulas, arrows and evidence visually when a viewer is available. A numerical score cannot establish scientific correctness. Deliver PDF, SVG, PNG and parameters or Python source.

## Choose by mechanism

| Goal | Template names or identifiers |
|---|---|
| Observe feasible windows, scheduling and attitude | t29_satellite_window_assignment, t30_stereo_pass_geometry, t02, t06 |
| ALNS operator cycle, repair or reward | t10, t31_alns_destroy_repair_routes, t32_alns_operator_credit, t04 |
| Marginal heat capture or cloud-aware subdivision | t33_grid_heat_swath_gain, t34_grid_priority_refinement, t01, t09, t14 |
| An original method with four stages and feedback | t35_planning_feedback_architecture |
| Replanning, TT&C, inter-satellite routing | t12, t13, t18, t20, t24, t27 |

Use the full template name or ID printed by `templates`. Profiles are `nature-science`, `ieee-taes`, `informs-ejor`, and `cn-top`. Templates default to their own profile and double-column width. t35 expects four ASCII English titles (up to 20 characters), three actions per stage (24 each), one feedback phrase (45). Implement a custom template for different topology, language or input shape. Do not truncate or aggregate measurements silently.

```powershell
satplan-figure params t33_grid_heat_swath_gain > grid.json
satplan-figure render t33_grid_heat_swath_gain --params grid.json --out outputs/grid
satplan-figure audit --png outputs/grid.png --pdf outputs/grid.pdf --profile nature-science
```

## DeepSeek and text-only agents

Use local parameters and the measured reference layout directly when possible. The optional `design` command previews a prompt offline. With specific permission to send the task and data through the configured DeepSeek Harness, add `--live`. The harness is invoked in read-only mode with no approvals. Do not include keys, private paths or confidential inputs. The model returns JSON only. Numerical inputs must match exactly and rendering runs locally. The CLI requests one correction when validation or rendering fails.

```powershell
satplan-figure design "Explain discounted cloud demand, slew-feasible strips, ALNS repair, then execution and residual feedback" --reference paper_2206_10178_f5 --out outputs/method
python -m examples.verify_trials
```

For data views provide all required fields with `--data input.json`. For a qualitative method use t35. Offline replay uses saved model answers, incurs no API charges and writes to `outputs/replay`. Live examples use synthetic data and the locally configured account. Never print credentials or raw harness logs.
