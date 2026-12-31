# SatPlanFigure (v2)

**面向 Nature / Science 子刊、中科院一区 Top 期刊与顶会架构精选的卫星任务规划、星群组网及运筹优化大规模科研图谱系统（3,000+ 幅架构与高信息密度图库）**

- **在线交互检索画廊 (GitHub Pages)**：<https://jensen-yao.github.io/SatPlanFigure/>
- **核心定位**：为智能体（Antigravity / Claude Code / Codex / ZCode / DSH）与科研人员提供**「3,000+ 幅经 OpenCV 结构门禁严选的高水平架构及机理真图 Visual RAG 检索 + 11 套领域专属确定性纯矢量 Python 模板 + Critic 几何/字号硬质检门禁」**三位一体底座。

---

## 一、覆盖十大核心研究方向

1. **网格热力驱动的卫星任务规划**（`grid-heatmap-planning`）：离散全球/区域网格剖分（DGGS）、需求密度空间热力场、敏捷侧摆条带拼接（Swath Mosaic）与边际覆盖收益优化
2. **卫星任务规划**（`sat-mission-planning`）：敏捷对地观测卫星（AEOS）多轨可见时间窗（VTW）、时间依赖姿态机动转换锥与多星协同任务排程
3. **星群组网**（`constellation-networking`）：Walker-Delta 巨型低轨星座、激光星间链路（ISL）动态拓扑、星地切换与低时延空间路由
4. **卫星成像数传**（`imaging-downlink`）：成像观测与地面站数传一体化调度、星上固存（SSR）锯齿充放与电池荷电状态（SoC）耦合约束
5. **卫星测控遥感分发**（`ttc-rs-distribution`）：地面测控站网（TT&C）多天线分配、天基中继转发与星上边缘-地面遥感数据低时延分发
6. **运筹学**（`operations-research`）：混合整数规划（MILP）、分支定价（Branch-and-Price）、列生成（Column Generation）、Benders 分解与精确/数学启发式算法
7. **资源调度**（`resource-scheduling`）：时间窗受限多资源耦合分配、析取图（Disjunctive Graph）冲突建模与多星/多机协同排程
8. **ALNS 算法**（`alns-algorithms`）：自适应大邻域搜索（Destroy & Repair 双算子池架构、增量可行性校验、轮盘赌自适应权重反馈与算子协同归因）
9. **启发式算法**（`heuristic-algorithms`）：构造启发式、禁忌搜索（Tabu）、变邻域搜索（VNS）与迭代局部搜索（ILS）
10. **智能优化算法**（`intelligent-optimization`）：高维多目标演化优化（NSGA-III / MOEA/D）、模因算法（Memetic）与深度强化学习组合优化（DRL-OR）

---

## 二、四重结构与质量硬门禁（彻底剔除普通单轴柱线图）

为解决传统学术图库「数量少、普通单轴柱状图/收敛折线图充数、缺乏系统框架与机理结构图」的痛点，`SatPlanFigure v2` 实施四重自动化门禁：

1. **权威来源分级白名单（Venue Whitelist）**：严格限定 **Nature / Science 及其研究子刊**（*Nat. Commun.*, *Sci. Adv.*, *Commun. Eng.*, *Nat. Mach. Intell.*, *Nat. Comput. Sci.* 等）、**中科院一区 Top**（*Operations Research*, *Management Science*, *INFORMS JOC*, *Transportation Science*, *EJOR*, *IEEE TAES*, *IEEE TGRS*, *AST*, *TR-B/C/E*, *Satellite Navigation*, *IEEE TEVC*, *IEEE TWC/JSAC* 等）、精选一区/口碑二区专业刊，以及组合优化与时空规划领域的 **CCF-A 顶会 Figure 1 主架构图**。
2. **卫星规划与运筹词干共现门禁（Domain Co-Occurrence Gate）**：强制校验「卫星/星座/轨道/测控数传 + 规划/调度/路由/网格/运筹算子」共现相关性，对临床医学、生化材料、纯作物遥感反演等跑题文献一票否决。
3. **OpenCV 几何结构密度门禁（`structural_gate.py`）**：在抑制浅灰背景网格线后提取 Canny 闭合连通组件框（`module_boxes`）、四象限墨迹均衡度与 HSV 12-bin 色相簇丰富度；**自动识别并剔除单基线普通柱状图、稀疏单轴折线图、黑白纯表格与低分辨率糊图**，优先收录系统总体架构、算法闭环机制图、三维/二维轨道网格热力示意图、星间链路拓扑与多资源耦合甘特图。
4. **64-bit `dHash` 感知哈希全局去重（`batch_ingest.py`）**：在多核并行质检后按期刊层级优先级执行全局汉明距离（`Hamming <= 4`）去重，确保数千幅入库图谱无重复冗余。

---

## 三、十一套内置可复现纯矢量 Python 模板（100% 满分通过 Critic 几何质检）

| 模板名称 | 类别 | 图件结构亮点 |
|---|---|---|
| `t09_grid_heatmap_system_architecture` | **系统总体框架（纯矢量）** | 四层空间网格热力驱动星地协同规划架构（DGGS 热力剖分 → 轨道条带与机动 DAG → MILP/ALNS 耦合求解 → 测控上注与滚动反馈闭环） |
| `t10_alns_destroy_repair_architecture` | **算法架构机理（纯矢量）** | ALNS 双算子池（$\Omega^-$ 毁坏池 / $\Omega^+$ 修复池）+ $O(1)$ 时间窗/侧摆/固存增量可行性校验 + SA 接受准则与分段自适应权重更新闭环 |
| `t11_branch_and_price_decomposition_flow` | **精确运筹分解（纯矢量）** | 分支定价（Branch-and-Price）主问题 RMP 线性松弛对偶乘子 $(\pi,\eta,\mu)$ 与并行卫星 ESPPRC 资源受限最短路定价子问题闭环 |
| `t01_grid_heatmap_sat_planning` | 时空轨道与网格热力 | 区域离散网格需求热力场 + 多轨星下点与侧摆条带覆盖 + 边际热力捕获效率曲线 + 优先级覆盖分布 |
| `t02_aeos_imaging_downlink_gantt` | 调度甘特与星上资源 | 候选可见窗虚线框 + 敏捷侧摆成像条 + 姿态机动过渡带 + TT&C/Ka 数传窗 + SSR 固存锯齿与电池 SoC 耦合联动 |
| `t03_constellation_isl_ttc_net` | 星群组网与测控分发 | Walker 星座轨内/轨间激光 ISL 拓扑 + 主备多跳空间分发流 + 端到端时延 CDF + 测控站天线负载均衡 |
| `t06_slew_vtw_disjunctive_graph` | 机动几何与运筹析取图 | 时间依赖姿态机动角速度锥可行域 + 工序优先弧与姿态/天线冲突析取图 $G=(V, C \cup D)$ |
| `t04_alns_operator_evolution` | 算子演化与协同归因 | Destroy 算子自适应权重演化轨迹 + 模拟退火接受态与全局最优阶跃轨迹 + Destroy × Repair 贡献热力矩阵 |
| `t05_or_dolan_more_benchmark` | 运筹性能基准 | Dolan–Moré 性能剖面 $\rho_s(\tau)$ + BKS 最优间隙（Gap）分布 + 对数坐标求解时间扩展性 |
| `t07_multiobj_pareto_scheduling` | 多目标帕累托决策 | 三目标帕累托前沿投影（含 Knee 解标注）+ 超体积（HV）收敛置信带 + 决策权衡平行坐标图 |
| `t08_mse_policy_phase_diagram` | 管理科学策略相图 | 二维解析最优遥感分发策略占优相图（阈值边界曲线 $\gamma_1^*(\lambda), \gamma_2^*(\lambda)$）+ 期望净效用包络 |

---

## 四、快速上手（CLI 与智能体调用）

```powershell
cd E:\GoFigure\SatPlanFigure
pip install -e .

# 1. 全文检索 3,000+ 幅架构与顶刊参考图（--kind structural 仅检索框架、拓扑、时空机理与甘特图）
satplan-figure search "grid heatmap architecture" --kind structural --limit 5
satplan-figure search "ALNS destroy repair" --topic alns-algorithms --json

# 2. 按目标期刊风格包（nature-science / ieee-taes / informs-ejor / cn-top）一键渲染纯矢量模板
satplan-figure render t09_grid_heatmap_system_architecture --out outputs/fig1_arch --profile nature-science
satplan-figure render t10_alns_destroy_repair_architecture --out outputs/fig2_alns --profile informs-ejor

# 3. 对任意生成的科研图运行确定性 Critic 硬质检门禁（校验 PDF Type-42 可编辑字体、栏宽字号下限、0 文字包围盒碰撞、DPI 与边缘防裁切）
satplan-figure audit --png outputs/fig1_arch.png --pdf outputs/fig1_arch.pdf --profile nature-science --columns double

# 4. 运行多核 OpenCV 结构门禁入库与画廊索引构建
python -m satplan_figure.harvester.batch_ingest
satplan-figure build-gallery
```

---

## 五、版权与合规说明

- 本项目源码、OpenCV 结构质检管线、Critic 审计器与 11 套纯矢量 Python 模板采用 **MIT License** 开源。
- 画廊收录的论文图谱源自开放获取（`CC BY 4.0` / `arXiv OA`）出版物或学术架构索引，每幅图在 `data/catalog.json` 与网页详情卡中均完整保留原作者、来源刊物、年份与原文链接，仅作学术版式研究与 Agent 视觉结构编码参考。
