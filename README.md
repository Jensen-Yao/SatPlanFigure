# SatPlanFigure

**面向 Nature / Science 子刊与中科院一区 Top 期刊的卫星任务规划、星群组网与运筹优化科研配图系统**

- **在线交互检索画廊 (GitHub Pages)**：<https://jensen-yao.github.io/SatPlanFigure/>
- **核心定位**：为智能体（Agent）与科研人员提供**「高质量顶刊真图 Visual RAG 检索 + 8 套领域专属确定性 Python 矢量绘图模板 + Critic 几何/字体硬质检门禁」**三位一体底座。

---

## 一、覆盖十大核心研究方向

1. **网格热力驱动的卫星任务规划**（`grid-heatmap-planning`）：离散全球/区域网格剖分、需求密度空间热力场、敏捷侧摆条带拼接（Swath Mosaic）与边际覆盖收益优化
2. **卫星任务规划**（`sat-mission-planning`）：敏捷对地观测卫星（AEOS）多轨可见时间窗（VTW）、时间依赖姿态机动转换与多星协同观测
3. **星群组网**（`constellation-networking`）：Walker-Delta 巨型低轨星座、激光星间链路（ISL）动态拓扑与低时延路由
4. **卫星成像数传**（`imaging-downlink`）：成像观测与地面站数传一体化调度、星上固存（SSR）锯齿充放与电池荷电状态（SoC）耦合约束
5. **卫星测控遥感分发**（`ttc-rs-distribution`）：地面测控站网（TT&C）天线分配、中继卫星转发与星上边缘-地面遥感数据分发
6. **运筹学**（`operations-research`）：混合整数规划（MILP）、分支定价（Branch-and-Price）、列生成（Column Generation）、Benders 分解与精确/数学启发式算法
7. **资源调度**（`resource-scheduling`）：时间窗受限多资源分配、析取图（Disjunctive Graph）冲突建模与多机/多星耦合排程
8. **ALNS 算法**（`alns-algorithms`）：自适应大邻域搜索（Destroy & Repair 毁坏-修复算子设计、轮盘赌自适应权重演化、算子协同归因）
9. **启发式算法**（`heuristic-algorithms`）：构造启发式、禁忌搜索（Tabu）、变邻域搜索（VNS）与迭代局部搜索（ILS）
10. **智能优化算法**（`intelligent-optimization`）：高维多目标演化优化（NSGA-III / MOEA/D）、群体智能与深度强化学习驱动组合优化（DRL-OR）

---

## 二、三重内容质量硬门禁（`satplan_figure.harvester`）

为杜绝低质水刊图、无关遥感反演图、纯文字表格与模糊截图混入参考库，采集管线内置三重硬门禁：

1. **期刊分级白名单门禁（Journal Whitelist）**：仅准入 **Nature / Science 及其研究子刊**（*Nat. Commun.*, *Commun. Eng.*, *Sci. Adv.*, *Nat. Mach. Intell.*, *npj Space Explor.* 等）、**中科院一区 Top**（*Operations Research*, *Management Science*, *INFORMS JOC*, *EJOR*, *IEEE TAES*, *IEEE TGRS*, *Aerospace Science and Technology*, *Transportation Research Part B/C/E*, *Satellite Navigation*, *Swarm Evol. Comput.* 等）及精选一区/二区权威专业刊。非白名单期刊一票否决。
2. **双锚点领域语义门禁（Domain Relevance Gate）**：强制校验「卫星/星座/测控数传 + 规划/调度/路由/网格覆盖」或深度运筹调度术语，并对临床医学、纯作物生化反演、天体宇宙学等跑题文献一票否决；图注必须具备清晰的视觉结构描述。
3. **像素与矢量清晰度门禁（Visual Quality Gate）**：优先从 arXiv `e-print` LaTeX 源码包提取**作者原始矢量 PDF** 无损光栅化，或拉取出版社官方开放获取原图；自动检验分辨率、长宽比、留白比例、色彩丰富度与拉普拉斯锐度，淘汰纯黑白表格与低清糊图。

---

## 三、八套内置可复现 Python 出版级模板（100% 通过 Critic 硬质检）

| 模板名称 | 覆盖主题 | 图件结构亮点 |
|---|---|---|
| `t01_grid_heatmap_sat_planning` | 网格热力驱动卫星规划 / ALNS | 区域离散网格需求热力场 + 多轨星下点与侧摆条带覆盖 + 边际热力捕获效率曲线 + 优先级覆盖柱状图 |
| `t02_aeos_imaging_downlink_gantt` | 成像数传 / 测控 / 资源调度 | 候选可见窗虚线框 + 敏捷侧摆成像条 + 姿态机动过渡带 + TT&C/Ka 数传窗 + SSR 固存锯齿与电池 SoC 阴影联动 |
| `t03_constellation_isl_ttc_net` | 星群组网 / 测控遥感分发 | Walker 星座轨内/轨间 ISL 网格 + 主备多跳空间分发流 + 端到端时延 CDF + 测控站天线负载均衡 |
| `t04_alns_operator_evolution` | ALNS 算法 / 启发式算法 | Destroy 算子自适应权重轨迹 + 模拟退火接受态与历史最优阶跃跳变 + Destroy × Repair 贡献归因热力矩阵 |
| `t05_or_dolan_more_benchmark` | 运筹学 / 资源调度 | Dolan–Moré 性能剖面 $\rho_s(\tau)$ + BKS 最优间隙（Gap）箱线散点分布 + 对数坐标求解时间扩展性 |
| `t06_slew_vtw_disjunctive_graph` | 卫星任务规划 / 运筹图模型 | 时间依赖姿态机动角速度锥可行域示意 + 工序优先弧与姿态/天线冲突析取图 $G=(V, C \cup D)$ |
| `t07_multiobj_pareto_scheduling` | 智能优化 / 星群成像数传 | 三目标帕累托前沿投影（含 Knee 解标注）+ 超体积（HV）收敛置信带 + 决策权衡平行坐标图 |
| `t08_mse_policy_phase_diagram` | 管理科学 / 遥感分发策略 | 二维解析最优分发策略占优相图（阈值边界曲线 $\gamma_1^*(\lambda), \gamma_2^*(\lambda)$）+ 期望净效用切面包络 |

---

## 四、快速上手（CLI 与智能体调用）

```powershell
cd E:\GoFigure\SatPlanFigure
pip install -e .

# 1. 全文 + 领域方向检索顶刊参考图与模板（支持 --json 供 Agent 读取本地路径）
python -m satplan_figure search "grid heatmap swath" --limit 5
python -m satplan_figure search --topic alns-algorithms --json

# 2. 按目标期刊风格包（nature-science / ieee-taes / informs-ejor / cn-top）一键渲染模板
python -m satplan_figure render t01_grid_heatmap_sat_planning --out outputs/fig1_grid --profile nature-science

# 3. 对任意生成的科研图运行确定性 Critic 硬质检门禁（检查 PDF Type-42 可编辑文字、印刷栏宽字号下限、文字包围盒重叠碰撞、DPI 与裁切）
python -m satplan_figure audit --png outputs/fig1_grid.png --pdf outputs/fig1_grid.pdf --profile nature-science --columns double

# 4. 按新关键词定向扩充开放获取顶刊真图并重建静态画廊索引
python -m satplan_figure harvest --query "agile earth observation satellite ALNS" --limit 12
python -m satplan_figure build-gallery
```

---

## 五、版权与合规说明

- 本项目代码、CLI 质检器与 8 套确定性 Python 模板采用 **MIT License** 开源。
- 画廊收录的学术论文真图全部来自明确标记开放获取许可（如 `CC BY 4.0` / `CC0`）的期刊论文或 arXiv 开放许可源码包，每幅图在 `data/catalog.json` 与网页详情卡中均完整保留原作者、发表期刊、DOI 与许可证信息，仅用作学术版式研究与 Agent 视觉布局参考。
