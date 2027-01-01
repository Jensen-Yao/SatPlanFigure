"""Registry of deterministic publication-grade vector templates."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Dict, List

from . import (
    t01_grid_heatmap_sat_planning,
    t02_aeos_imaging_downlink_gantt,
    t03_constellation_isl_ttc_net,
    t04_alns_operator_evolution,
    t05_or_dolan_more_benchmark,
    t06_slew_vtw_disjunctive_graph,
    t07_multiobj_pareto_scheduling,
    t08_mse_policy_phase_diagram,
    t09_grid_heatmap_system_architecture,
    t10_alns_destroy_repair_architecture,
    t11_branch_and_price_decomposition_flow,
    t12_rolling_horizon_dynamic_replanning_arch,
    t13_sagin_space_air_ground_layered_topology,
    t14_dggs_hexagonal_strip_decomposition,
    t15_benders_decomposition_cut_loop,
    t16_drl_gnn_attention_combinatorial_arch,
    t17_memetic_nsga3_pareto_framework,
    t18_ttc_multi_antenna_handover_gantt,
    t19_vns_tabu_neighborhood_shaking_flow,
    t20_time_expanded_network_flow_dag,
    t21_raincloud_ablation_statistical_panel,
    t22_parameter_sensitivity_contour_surface,
    t23_onboard_edge_cloud_tile_filtering_flow,
    t24_multi_satellite_cooperative_relay_timeline,
    t25_chromosome_encoding_decoding_schematic,
    t26_lagrangian_relaxation_subgradient_arch,
    t27_polar_azimuth_elevation_skyplot_visibility,
    t28_hyper_heuristic_llm_operator_evolution,
    t29_satellite_window_assignment,
    t30_stereo_pass_geometry,
    t31_alns_destroy_repair_routes,
    t32_alns_operator_credit,
    t33_grid_heat_swath_gain,
    t34_grid_priority_refinement,
    t35_planning_feedback_architecture,
    t36_satellite_strip_repair,
    t37_alns_marginal_choice,
    t38_swath_coverage_tradeoff,
)

# Ordered with pure-vector system/algorithm architectures & spatiotemporal schematics first
_MODULES = [
    t36_satellite_strip_repair,
    t37_alns_marginal_choice,
    t38_swath_coverage_tradeoff,
    t35_planning_feedback_architecture,
    t29_satellite_window_assignment,
    t30_stereo_pass_geometry,
    t31_alns_destroy_repair_routes,
    t32_alns_operator_credit,
    t33_grid_heat_swath_gain,
    t34_grid_priority_refinement,
    t09_grid_heatmap_system_architecture,
    t10_alns_destroy_repair_architecture,
    t11_branch_and_price_decomposition_flow,
    t12_rolling_horizon_dynamic_replanning_arch,
    t13_sagin_space_air_ground_layered_topology,
    t14_dggs_hexagonal_strip_decomposition,
    t15_benders_decomposition_cut_loop,
    t16_drl_gnn_attention_combinatorial_arch,
    t17_memetic_nsga3_pareto_framework,
    t18_ttc_multi_antenna_handover_gantt,
    t19_vns_tabu_neighborhood_shaking_flow,
    t20_time_expanded_network_flow_dag,
    t23_onboard_edge_cloud_tile_filtering_flow,
    t24_multi_satellite_cooperative_relay_timeline,
    t25_chromosome_encoding_decoding_schematic,
    t26_lagrangian_relaxation_subgradient_arch,
    t27_polar_azimuth_elevation_skyplot_visibility,
    t28_hyper_heuristic_llm_operator_evolution,
    t01_grid_heatmap_sat_planning,
    t02_aeos_imaging_downlink_gantt,
    t03_constellation_isl_ttc_net,
    t06_slew_vtw_disjunctive_graph,
    t04_alns_operator_evolution,
    t21_raincloud_ablation_statistical_panel,
    t22_parameter_sensitivity_contour_surface,
    t05_or_dolan_more_benchmark,
    t07_multiobj_pareto_scheduling,
    t08_mse_policy_phase_diagram,
]

TEMPLATE_REGISTRY: Dict[str, object] = {m.TEMPLATE_META["id"]: m for m in _MODULES}
TEMPLATE_BY_NAME: Dict[str, object] = {m.TEMPLATE_META["name"]: m for m in _MODULES}


def list_templates(query: str = "", topic: str = "") -> List[Dict[str, object]]:
    out = []
    q = query.strip().lower()
    t = topic.strip().lower()
    for m in _MODULES:
        meta = dict(m.TEMPLATE_META)
        if t and t not in meta["topics"]:
            continue
        if q and q not in f"{meta['name']} {meta['title']} {meta['caption']} {' '.join(meta['topics'])}".lower():
            continue
        out.append(meta)
    return out


def _resolve(template_key: str):
    mod = TEMPLATE_REGISTRY.get(template_key) or TEMPLATE_BY_NAME.get(template_key)
    if mod is None:
        raise KeyError(f"Unknown template: {template_key}")
    return mod


def get_template_parameters(template_key: str) -> dict:
    """Return a JSON-compatible example and per-field constraints, or empty maps."""
    mod = _resolve(template_key)
    return {
        "defaults": deepcopy(getattr(mod, "DEFAULT_PARAMS", {})),
        "guide": dict(getattr(mod, "PARAM_GUIDE", {})),
    }


def render_template(
    template_key: str, out_stem: Path, profile_id: str = "", *, params: dict | None = None
) -> Dict[str, Path]:
    mod = _resolve(template_key)
    prof = profile_id or mod.TEMPLATE_META.get("profile", "nature-science")
    if params is not None and not isinstance(params, dict):
        raise ValueError("params must be a JSON object")
    if params:
        if not hasattr(mod, "DEFAULT_PARAMS"):
            raise ValueError(f"{template_key} does not support parameter overrides")
        return mod.render(out_stem, profile_id=prof, params=params)
    return mod.render(out_stem, profile_id=prof)
