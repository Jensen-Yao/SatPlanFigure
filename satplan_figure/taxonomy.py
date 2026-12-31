"""Domain taxonomy covering the 10 core research topics, 5 visual figure types, and journal tiers."""

from __future__ import annotations

from typing import Dict, List

JOURNAL_TIERS: Dict[str, Dict[str, str]] = {
    "nature-science": {
        "id": "nature-science",
        "label": "Nature / Science 及子刊",
        "badge": "Nature/Science 系",
        "rank": "S",
        "description": "Nature, Science 及其旗下高影响力研究子刊与 Communications 系列",
    },
    "cas-1-top": {
        "id": "cas-1-top",
        "label": "中科院一区 Top",
        "badge": "中科院 1 区 Top",
        "rank": "A+",
        "description": "航天遥感、运筹管理与演化智能领域中科院一区 Top 旗舰期刊",
    },
    "cas-1": {
        "id": "cas-1",
        "label": "中科院一区",
        "badge": "中科院 1 区",
        "rank": "A",
        "description": "中科院分区一区权威期刊",
    },
    "cas-2": {
        "id": "cas-2",
        "label": "中科院二区精选",
        "badge": "中科院 2 区",
        "rank": "B",
        "description": "卫星任务规划、空间信息与运筹优化领域口碑中科院二区期刊（高相关度严选）",
    },
    "template-verified": {
        "id": "template-verified",
        "label": "内置可复现标准模板",
        "badge": "可复现 Python 模板",
        "rank": "T",
        "description": "SatPlanFigure 自研出版级确定性 Python 源码模板（通过 Critic 硬质检，300 DPI + 矢量 PDF）",
    },
}

TOPICS: Dict[str, Dict[str, object]] = {
    "grid-heatmap-planning": {
        "id": "grid-heatmap-planning",
        "label": "网格热力驱动卫星规划",
        "en": "Grid & Spatial Heatmap-Driven Satellite Planning",
        "keywords": [
            "grid", "discrete global grid", "dggs", "spatial heatmap", "demand density",
            "area target", "region target", "large region", "polygon decomposition", "strip planning",
            "observation strips", "swath", "coverage optimization",
            "mosaic", "hotspot", "heat map", "grid-based", "tessellation", "regional observation",
        ],
    },
    "sat-mission-planning": {
        "id": "sat-mission-planning",
        "label": "卫星任务规划",
        "en": "Satellite Mission Planning & AEOS Scheduling",
        "keywords": [
            "agile earth observation", "aeos", "earth observation satellite", "mission planning",
            "observation scheduling", "satellite scheduling", "attitude slew", "time window",
            "visible time window", "vtw", "tasking", "multi-satellite", "autonomous planning",
        ],
    },
    "constellation-networking": {
        "id": "constellation-networking",
        "label": "星群组网",
        "en": "Constellation Networking & Inter-Satellite Links",
        "keywords": [
            "constellation", "mega-constellation", "inter-satellite link", "isl", "leo network",
            "satellite network", "walker", "orbital plane", "space-air-ground", "sagin",
            "topology control", "routing", "handover",
        ],
    },
    "imaging-downlink": {
        "id": "imaging-downlink",
        "label": "卫星成像数传",
        "en": "Integrated Satellite Imaging & Data Downlink",
        "keywords": [
            "data downlink", "downlink scheduling", "imaging and downlink", "solid-state recorder",
            "onboard memory", "onboard storage", "data transmission", "ground station contact",
            "integrated scheduling", "energy constraint", "battery",
        ],
    },
    "ttc-rs-distribution": {
        "id": "ttc-rs-distribution",
        "label": "卫星测控遥感分发",
        "en": "TT&C Scheduling & Remote Sensing Data Distribution",
        "keywords": [
            "tt&c", "telemetry", "tracking and command", "ground station network", "antenna scheduling",
            "remote sensing data", "data distribution", "data delivery", "edge computing",
            "onboard processing", "relay satellite", "tdrss", "ground segment",
        ],
    },
    "operations-research": {
        "id": "operations-research",
        "label": "运筹学",
        "en": "Operations Research & Mathematical Programming",
        "keywords": [
            "milp", "mixed-integer", "integer linear programming", "branch-and-price", "branch and price",
            "column generation", "benders decomposition", "lagrangian relaxation", "cutting plane",
            "mathematical programming", "exact algorithm", "set partitioning", "set covering",
            "dynamic programming", "vehicle routing", "vrp", "team orienteering",
        ],
    },
    "resource-scheduling": {
        "id": "resource-scheduling",
        "label": "资源调度",
        "en": "Resource Allocation & Coupled Task Scheduling",
        "keywords": [
            "resource scheduling", "resource allocation", "job shop", "flexible job-shop",
            "disjunctive graph", "time-window", "makespan", "tardiness", "capacity constraint",
            "multi-resource", "parallel machine", "timetabling", "dispatching",
        ],
    },
    "alns-algorithms": {
        "id": "alns-algorithms",
        "label": "ALNS 算法",
        "en": "Adaptive Large Neighborhood Search (ALNS)",
        "keywords": [
            "alns", "adaptive large neighborhood search", "large neighborhood search",
            "destroy and repair", "destroy operator", "repair operator", "shaw removal",
            "regret insertion", "adaptive weight", "roulette wheel",
        ],
    },
    "heuristic-algorithms": {
        "id": "heuristic-algorithms",
        "label": "启发式算法",
        "en": "Constructive & Local-Search Heuristics",
        "keywords": [
            "heuristic", "metaheuristic", "tabu search", "variable neighborhood search", "vns",
            "simulated annealing", "iterated local search", "greedy", "constructive heuristic",
            "neighborhood structure", "local search",
        ],
    },
    "intelligent-optimization": {
        "id": "intelligent-optimization",
        "label": "智能优化算法",
        "en": "Evolutionary, Swarm & DRL-OR Intelligent Optimization",
        "keywords": [
            "evolutionary algorithm", "genetic algorithm", "memetic", "nsga-ii", "nsga-iii",
            "moea/d", "pareto", "multi-objective optimization", "ant colony", "particle swarm",
            "hyper-heuristic", "reinforcement learning", "pointer network", "attention model",
            "drl", "neural combinatorial",
        ],
    },
}

FIGURE_TYPES: Dict[str, Dict[str, object]] = {
    "spatiotemporal-grid": {
        "id": "spatiotemporal-grid",
        "label": "时空轨道与网格热力图",
        "description": "星下点轨迹、网格剖分热力图、条带覆盖视场（Swath/FOV）、姿态侧摆几何与时空冲突示意",
        "caption_cues": [
            "ground track", "swath", "grid", "heatmap", "heat map", "coverage", "footprint",
            "orbit", "field of view", "fov", "slew", "spatial", "region", "attitude", "strip",
        ],
    },
    "network-architecture": {
        "id": "network-architecture",
        "label": "星群组网与测控分发图",
        "description": "星间链路（ISL）星座拓扑、星地测控（TT&C）站点连接、遥感数据中继与分发架构",
        "caption_cues": [
            "topology", "constellation", "inter-satellite", "isl", "network", "ground station",
            "relay", "routing", "architecture", "system model", "scenario", "distribution",
        ],
    },
    "algorithm-framework": {
        "id": "algorithm-framework",
        "label": "运筹与 ALNS 算法框架图",
        "description": "ALNS 毁坏-修复算子闭环、列生成/Benders 主子问题交互、启发式邻域搜索与智能优化流程图",
        "caption_cues": [
            "framework", "flowchart", "procedure", "workflow", "alns", "destroy", "repair",
            "operator", "encoding", "chromosome", "branch", "decomposition", "overview of the proposed",
            "pipeline", "mechanism", "illustration of",
        ],
    },
    "schedule-gantt": {
        "id": "schedule-gantt",
        "label": "调度甘特与星上资源图",
        "description": "多星成像/数传/测控时间窗甘特图、星上固存（SSR）锯齿曲线、电池荷电状态（SoC）与析取图",
        "caption_cues": [
            "gantt", "schedule", "time window", "timeline", "memory", "storage", "battery",
            "energy", "soc", "downlink window", "disjunctive", "task execution", "utilization",
        ],
    },
    "benchmark-pareto": {
        "id": "benchmark-pareto",
        "label": "运筹实验对比与帕累托图",
        "description": "Dolan-Moré 性能剖面、最优间隙（Gap）雨云/箱线分布、帕累托前沿、算子权重演化与灵敏度相图",
        "caption_cues": [
            "pareto", "convergence", "comparison", "gap", "hypervolume", "runtime", "cpu time",
            "sensitivity", "ablation", "box plot", "distribution", "performance", "profit",
            "objective", "weight", "phase", "region",
        ],
    },
}


def classify_topics(text: str) -> List[str]:
    """Return all matched topic IDs ordered by match strength."""
    low = text.lower()
    scores = []
    for tid, meta in TOPICS.items():
        hits = sum(1 for kw in meta["keywords"] if kw in low)
        if hits > 0:
            scores.append((hits, tid))
    scores.sort(reverse=True)
    return [tid for _, tid in scores]


def classify_figure_type(caption: str, title: str = "") -> str:
    """Classify a figure into one of the 5 visual figure types from its caption and paper title."""
    low_cap = caption.lower()
    low_all = f"{caption} {title}".lower()
    best_type = "algorithm-framework"
    best_score = -1
    for fid, meta in FIGURE_TYPES.items():
        score = sum(3 for cue in meta["caption_cues"] if cue in low_cap) + sum(
            1 for cue in meta["caption_cues"] if cue in low_all
        )
        if score > best_score:
            best_score = score
            best_type = fid
    return best_type
