# SatPlanFigure (v3)

**面向 Nature / Science 子刊、中科院一区 Top 期刊与顶会架构精选的卫星任务规划、星群组网及运筹优化科研图谱系统（3,000+ 幅高纯度架构与机理图库 + 28 套纯矢量 Python 模板 + 零视觉自适应布局引擎）**

- **在线交互检索画廊 (GitHub Pages)**：<https://jensen-yao.github.io/SatPlanFigure/>
- **核心定位**：为智能体（含**多模态 Agent** 与 **`deepseek-flash` 等纯文本代码大模型**）及科研人员提供**「3,000+ 幅经 OpenCV v3.0 几何美学门禁严选的纯架构与机理图谱 + 28 套领域专属确定性纯矢量 Python 模板 + `diagram_engine.py` 防碰撞自动换行排版引擎 + Critic PDF 几何碰撞文本硬质检」**四位一体底座。

---

## 一、专为纯文本大模型（如 Codex 中的 `deepseek-flash`）设计的「零视觉闭环绘图」

针对纯文本 API 模型无法直接“看图查重”的痛点，`SatPlanFigure v3` 构建了三层确定性护栏：

1. **文本化布局蓝图（`text_blueprint`）**：执行 `satplan-figure search "ALNS" --json` 时自动输出图件分栏语法、视觉编码规范及最匹配的内置 Python 模板（`recommended_templates`），无需多模态读图即可获取顶刊结构。
2. **防溢出声明式矢量引擎（`satplan_figure/templates/diagram_engine.py`）**：提供 `render_swimlane_architecture`、`draw_smart_box`（支持含 `$...$` LaTeX 公式的智能分词自动折行）与 `draw_ortho_arrow`（正交走廊走线），大模型仅需填入模块标题与公式字典，彻底消除手写 `(x, y)` 导致的文字出框与穿线重叠。
3. **PDF 矢量坐标级 Critic 反馈（`satplan-figure audit`）**：通过 PyMuPDF 直接提取 PDF Type-42 文字包围盒，将任意两段文字重叠（如 `'Label A' overlaps 'Label B'`）、印刷栏宽字号偏小与边缘裁切转化为**精确 JSON 文本报错**，充当纯文本大模型的“几何眼睛”。

---

## 二、v3.0 五重低质图清退硬门禁（`structural_gate.py`）

1. **权威来源与十大方向标题纯度门禁**：严控 *Nature/Science* 子刊、中科院一区 Top / 一区 / 专业二区与顶会架构白名单，强制标题级卫星规划与运筹词干匹配，清退跨学科同名碰撞噪声。
2. **架构与机理语义强制准入**：图注必须包含明确的架构、框架、机理、拓扑、网格剖分、条带、析取图或甘特图结构词汇；对 `Number of...`、`RMSE`、`Convergence`、`Runtime`、`Comparison of...` 等常规统计曲线一票否决。
3. **细分组柱状图几何连通域检测**：基于 HSV 彩色连通域底边/左边对齐度分析，精准识别并剔除单轴细分组柱状图与普通水平条形图（同时保留时间轴错落排布的真实调度甘特图）。
4. **刺眼纯原色 MATLAB/Excel 配色否决**：自动计算高饱和高明度（`S > 228, V > 215`，如 `#FF00FF` 洋红、`#00FFFF` 青色、`#FF0000` 纯红）像素占比，一票淘汰低美学粗糙配图。
5. **单轴空白框线图剔除与 64-bit `dHash` 全局去重**：识别并清退单一矩形坐标框（面积占比 `> 48%` 且内部无结构模块）的普通二维统计图，执行全局感知哈希去重。

---

## 三、28 套内置确定性纯矢量 Python 模板（100% 满分通过 Critic 质检）

| 类别 | 模板编号与模块名 | 图件核心结构 |
|---|---|---|
| **系统与算法总体架构（14 套）** | `t09_grid_heatmap_system_architecture` | 四层空间网格热力驱动星地协同规划总体框架 |
| | `t10_alns_destroy_repair_architecture` | ALNS 双算子池（$\Omega^- / \Omega^+$）、$O(1)$ 可行性校验与自适应权重反馈闭环 |
| | `t11_branch_and_price_decomposition_flow` | 分支定价（Branch-and-Price）主问题 RMP 与并行 ESPPRC 定价子问题交互 |
| | `t12_rolling_horizon_dynamic_replanning_arch` | 云量遥测与应急任务事件触发滚动时域（Rolling-Horizon）动态重规划架构 |
| | `t13_sagin_space_air_ground_layered_topology` | GEO 中继–LEO 激光星群–临近空间 UAV–地面测控站四层天地一体化（SAGIN）架构 |
| | `t15_benders_decomposition_cut_loop` | 逻辑 Benders 分解（LBBD）主问题整数分配与并行冲突核割平面生成闭环 |
| | `t16_drl_gnn_attention_combinatorial_arch` | 异构图神经网络（HetGNN）+ 运动学可行域掩码 Pointer Attention + POMO 架构 |
| | `t17_memetic_nsga3_pareto_framework` | 参考点引导多目标模因算法（NSGA-III + 析取图关键路径局部搜索）架构 |
| | `t19_vns_tabu_neighborhood_shaking_flow` | 变邻域搜索（$\mathcal{N}_1 \dots \mathcal{N}_4$ 扰动）与禁忌搜索局部下降闭环机制 |
| | `t20_time_expanded_network_flow_dag` | 时间扩展（Time-Expanded）存储-携带-转发星间流网络有向无环图（TEG） |
| | `t23_onboard_edge_cloud_tile_filtering_flow` | 星上边缘 AI 云块剔除、ROI 小波压缩与固存多优先级下传流水线 |
| | `t25_chromosome_encoding_decoding_schematic` | 任务排列 + 卫星时间窗双层染色体编码、POX 交叉与最早可行窗主动解码器 |
| | `t26_lagrangian_relaxation_subgradient_arch` | 拉格朗日松弛耦合约束对偶化、并行时间索引 DP 与原问题冲突修复框架 |
| | `t28_hyper_heuristic_llm_operator_evolution` | 跨领域屏障（Domain Barrier）双层超启发式算子选择与协同演化架构 |
| **时空网格、星座与耦合甘特（8 套）** | `t01_grid_heatmap_sat_planning` | 区域离散网格热力场 + 多轨星下点与侧摆条带覆盖 + 边际热力捕获效率 |
| | `t02_aeos_imaging_downlink_gantt` | 候选可见窗 + 敏捷成像条 + 机动过渡带 + TT&C/Ka 数传 + SSR/SoC 锯齿联动 |
| | `t03_constellation_isl_ttc_net` | Walker 星座轨内/轨间激光 ISL 网格 + 主备多跳空间流 + 时延 CDF 与天线负载 |
| | `t06_slew_vtw_disjunctive_graph` | 时间依赖姿态机动角速度锥可行域 + 工序与冲突析取图 $G=(V, C \cup D)$ |
| | `t14_dggs_hexagonal_strip_decomposition` | 不规则多边形 ROI → 六边形 ISEA4H 网格云量加权热力 → 敏捷条带覆盖与冗余剪枝 |
| | `t18_ttc_multi_antenna_handover_gantt` | 多地面站多天线 TT&C/Ka 切换排程甘特图（含保护间隔）+ 过境仰角与吞吐包络 |
| | `t24_multi_satellite_cooperative_relay_timeline` | GEO 预警触发 → SAR 穿云定位 → 激光 ISL 引导 → 高分光学敏捷侧摆协同序列 |
| | `t27_polar_azimuth_elevation_skyplot_visibility` | 地面站极坐标方位-仰角可见性天顶图（Skyplot）+ 斜距 $C/N_0$ 自适应编码切换 |
| **高信息密度运筹统计（6 套）** | `t04_alns_operator_evolution` | ALNS 算子自适应权重轨迹 + SA 接受态阶跃跳变 + Destroy × Repair 归因矩阵 |
| | `t05_or_dolan_more_benchmark` | Dolan–Moré 性能剖面 $\rho_s(\tau)$ + BKS 最优间隙分布 + 对数坐标扩展性 |
| | `t07_multiobj_pareto_scheduling` | 三目标帕累托前沿投影（含 Knee 解）+ 超体积（HV）置信带 + 平行坐标图 |
| | `t08_mse_policy_phase_diagram` | 管理科学二维解析最优分发策略占优相图 + 期望净效用切面包络 |
| | `t21_raincloud_ablation_statistical_panel` | 半小提琴+箱线+散点雨云图（Raincloud）+ 模块渐进消融增益瀑布图（替代普通柱状图） |
| | `t22_parameter_sensitivity_contour_surface` | 二维联合超参数鲁棒盆地与星地容量扩展等高响应曲面（替代单线灵敏度图） |

---

## 四、快速上手

```powershell
cd E:\GoFigure\SatPlanFigure
pip install -e .

# 1. 检索结构参考图并同时输出给 DeepSeek/Codex 使用的文本布局蓝图与推荐模板
satplan-figure search "ALNS destroy repair" --kind structural --limit 4
satplan-figure templates

# 2. 渲染任意内置纯矢量模板并自动执行 Critic 几何质检
satplan-figure render t12_rolling_horizon_dynamic_replanning_arch --out outputs/fig_replan --profile ieee-taes
satplan-figure audit --png outputs/fig_replan.png --pdf outputs/fig_replan.pdf --profile ieee-taes
```
