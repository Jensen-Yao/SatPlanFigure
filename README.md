# SatPlanFigure v5

面向卫星观测规划、网格覆盖、ALNS 与资源调度的论文参考图库和 Python 绘图工具。打开 [本地画廊](docs/index.html) 可以离线检索。先看 [卫星规划交互实测](docs/mission/index.html)，可试排六条观测带和比较旧版。另有 [首轮四幅模板示例](docs/trials/index.html)。

## 用一套数据画出观测规划机制

[交互案例](docs/mission/index.html) 可在本地直接打开，支持切换三张实测图、放大、导出、切换旧版和自行选取条带。主图从卫星视场和地面条带一直追踪到调度结果。第二张图展示每次插入的可选分支和边际收益，第三张图对比覆盖格数和需求权重。

案例使用合成的 8×8 需求矩阵、六个固定时间窗、1 分钟机动间隔和三次观测预算。初始 ACD 的独立收益之和为 250，扣去 48 的重复覆盖后为 202。移除 A、D 后仅剩 C，收益为 74。先插入 B，新增 97。此时 D 原值 89 中有 64 已经被覆盖，插入 D 只能新增 25。插入 E 可以新增 50，得到 BCE，净收益 221。枚举本算例的 12 组可行三元组后，BCE 收益最高。ADF 覆盖 46 格，BCE 覆盖 42 格，但前者少获得 1 单位需求。

这是一次指定破坏集合和贪心修复的可复核演示。它没有模拟完整轨道和传感器动力学，也不能说明一般 ALNS 搜索可以保证最优。原始单独的时间窗示例以固定单任务收益为目标，两例的收益不可直接比较。

```powershell
satplan-figure search --recent --journal-only --limit 6
satplan-figure search ALNS --alns-direct --journal-only --limit 5
satplan-figure params t36_satellite_strip_repair > mission.json
satplan-figure compose --spec examples/recorded/mission_planning.json --out outputs/replayed
satplan-figure compose "Compare the incumbent with the repaired plan and explain duplicate coverage" --data mission.json --reference paper_2206_10178_f2
python -m examples.design_mission
```

`compose` 无 `--live` 和 `--spec` 时仅展示提示词。添加 `--live` 后，模型接收任务描述、由本地程序算出的数值和指定参考图的公开信息。模型可以从九种子图中选择、组合和排序，指定重点条带、对比对象、标题和图注。Python 将相同的局部实例传给全部子图，拒绝非法编号和不适用的版式。所有测量值和决策路径都由本地计算生成。默认不更改原始输入。JSON 图注仍需作者核实，特别是数字和因果判断。修改输入后请重新编排，避免沿用旧数据的文字。

[实测编排记录](examples/recorded) 保存模型答复。[渲染程序](satplan_figure/mission_plate.py) 和 [算例](satplan_figure/templates/_mission_data.py) 可以独立修改。三套示例方案均经过 DeepSeek Harness 实际调用。首个请求曾超时。第三幅图首次返回了不适用的比较编号，明确参数类型并重试后才通过。

## 本次整理

当前版本含 1,761 幅论文参考图和 38 套可执行模板。论文图中 619 幅有期刊出版记录，1,142 幅归入预印本类别。期刊记录里也有使用授权作者稿作为图源的条目。同一篇论文可以贡献多幅图。期刊分层沿用项目选刊表，无法替代相应年份的中科院分区核查。

| 重点 | 论文图 | 其中期刊图 | 可核对的示例 |
|---|---:|---:|---|
| 卫星任务规划 | 207 | 195 | [大区域调度与重采样，IEEE TAES](https://doi.org/10.1109/taes.2022.3205565) · [移动目标调度，AST](https://doi.org/10.1016/j.ast.2026.113899) |
| ALNS | 74 | 72 | [Q-learning 与 ALNS，EJOR](https://doi.org/10.1016/j.ejor.2025.12.036) · [调度机制，COR](https://doi.org/10.1016/j.cor.2023.106351) |
| 网格剖分、条带覆盖与空间权重 | 37 | 37 | [区域目标离散与联合覆盖](https://doi.org/10.3390/rs16010194) · [UVEX 加权覆盖](https://doi.org/10.1088/1538-3873/adcfc6) |

主题之间有重叠。网格专题中，UVEX 的图 3、图 5 体现天空定位概率与加权覆盖，适合借鉴空间权重到观测选择的表达方法。其观测对象是天文事件。其余条目提供网格几何、条带覆盖等环节的参考，不能从图中推断地面需求权重。地球观测示例中的热力值须由研究者提供。

第二轮从 469 幅候选中再次排除 70 幅，5 幅升级来源信息，新增 394 幅期刊图。它们来自 198 篇论文，其中 174 篇此前未收录。按项目分级，新增的 2 幅来自 Communications Physics，31 幅属于一区 Top 组，17 幅属于一区组，182 幅属于二区组，162 幅来自其他期刊。图源包括出版商版本和公开授权的作者稿，不能将整批图片都当作顶刊图。见 [新增与来源升级清单](data/curation_v5.json)。

新图中有 118 幅标记卫星任务规划、62 幅关联 ALNS、16 幅标记网格与条带覆盖。ALNS 关联图中有 13 幅在图注中明确提及该方法。点击“图注明示 ALNS”可查全库直接证据，点击“本轮新增”可单看第二轮结果。其他新增覆盖任务编排、遥感成像、组网、星间路由与运筹优化等相邻主题。

首轮以提交 `b15e11d` 的 3,102 幅论文图为基线，移出 1,825 幅，另从 43 篇论文增加 90 幅，并恢复 7 幅旧图的有效图注。新增中有 11 幅归入本项目的一区 Top 组，5 幅归入一区组，69 幅归入二区组，5 幅为其他期刊。详见 [逐项清单](data/curation_v4.json) 和 [参考图元数据](data/harvested_raw.json)。

| 移出原因 | 数量 |
|---|---:|
| 缩略图复核未通过，例如普通统计图、残缺图、近重复和缺少结构信息的图片 | 600 |
| 缺乏可信原图注，包括用标题拼接的图注 | 431 |
| 与研究方向不符 | 427 |
| 无法可靠确定领域 | 253 |
| 缺乏结构或机理证据 | 94 |
| 柱形几何或统计图注检查未通过 | 20 |

筛选会有误判。较早条目的筛选分数仅供排序。新增人工筛选条目不赋予虚构的质量分数。图像与论文权利由各作者及出版方保留。请核对作者、图号、出版版本与原始许可，尤其注意 NC、ND、SA 和未指定再使用条款的作者稿。本项目的 MIT 许可只覆盖自有代码。引用参考图时保留来源，用自己的数据和研究过程重绘。

## 安装与检索

在包含 `data/` 与 `docs/` 的仓库根目录使用 Python 3.11 或更新版本，以可编辑模式安装。网页也可直接打开，无需运行服务器。

```powershell
python -m pip install -e .
satplan-figure search ALNS --journal-only --limit 4
satplan-figure search --topic grid-heatmap-planning --journal-only --limit 5
satplan-figure search --id paper_2412_09090_f2 --json
satplan-figure templates --topic sat-mission-planning
```

`text_blueprint.measured_layout` 从每张预览图估算前景范围、空白分隔、分区、局部矩形和配色。坐标从左上角起算，以图宽和图高归一化。它不能读取箭头语义或恢复论文数据。结合原文图注、`layout_notes` 与实际方法验证设计。

## 38 套 Python 模板

前 28 套覆盖卫星成像与数传、星群拓扑、滚动重排、ALNS、分解算法和多目标评估。可从 [模板目录](satplan_figure/templates) 复制脚本并调整。新增的十套均支持 JSON 参数。

| 名称 | 输入与适用范围 |
|---|---|
| `t29_satellite_window_assignment` | 4–8 个固定成像区间，固定机动间隔，枚举无冲突的最大收益组合 |
| `t30_stereo_pass_geometry` | 高度、两个离轴角和时间差，局地平面几何示意 |
| `t31_alns_destroy_repair_routes` | 平面节点、待移除节点下标，逐步演示路线破坏与修复 |
| `t32_alns_operator_credit` | 四个算子的权重、调用次数、得分、平滑系数，未调用者保留原权重 |
| `t33_grid_heat_swath_gain` | 8×8 非负需求矩阵，离散斜向条带，最多三次贪心选择，覆盖重叠只计一次 |
| `t34_grid_priority_refinement` | 8×8 热力与云概率矩阵，按阈值细分区域 |
| `t35_planning_feedback_architecture` | 四个阶段、各三步、一个反馈回路。标题、步骤和反馈为可打印英文，长度上限依次为 20、24、45 |
| `t36_satellite_strip_repair` | 视场投影、时间轴与四次覆盖状态 |
| `t37_alns_marginal_choice` | 候选分支图、重叠扣减及累计收益 |
| `t38_swath_coverage_tradeoff` | 六条轨迹及所有可行的三窗组合 |

```powershell
satplan-figure params t33_grid_heat_swath_gain --guide
satplan-figure params t33_grid_heat_swath_gain > grid.json
satplan-figure render t33_grid_heat_swath_gain --params grid.json --out outputs/grid
satplan-figure audit --png outputs/grid.png --pdf outputs/grid.pdf --profile nature-science
```

模板默认参数均为示例。按实际问题编辑 JSON 后再用于论文。可选印刷规范包括 `nature-science`、`ieee-taes`、`informs-ejor`、`cn-top`。排版检查包括可选文本、字号、文字碰撞、页边、分辨率和潜在线条穿字。通过检查后，仍需核查连线语义、单位、公式、模型假设和真实数据。

## 单模板 DeepSeek Harness 工作流

`design` 默认仅打印提示词。传入 `--live` 后，本地已配置的 `dsh headless` 会收到任务、可选数据、模板约束及指定参考图的图注与布局。不要将密钥放入命令、JSON 或项目。仅向服务提交允许外传的内容。定量模板需提供完整字段，返回数据有变化时会拒绝。程序只接受白名单模板名和 JSON 参数，不运行模型生成的代码。验证失败最多补充一次纠错请求。

```powershell
satplan-figure design "Plan cloud-discounted demand, feasible strips, ALNS repair, downlink and residual feedback" --reference paper_2206_10178_f5 --live --out outputs/framework
satplan-figure design "Show marginal demand captured by successive swaths" --data grid.json --live --out outputs/coverage
python -m examples.verify_trials
```

最后一条命令在本机重放 [四次实测的模型答复](examples/recorded)，独立核对收益、网格余量、算子概率与关键步骤，结果在 `outputs/replay`。运行 `python -m examples.deepseek_trials` 会对尚无输出的案例发起新的收费请求，输入均为演示数据。单张图的已验证方案和可重绘参数分别保存在 `.plan.json` 和 `.params.json`。

## 维护

```powershell
python -m satplan_figure build-gallery
python -m unittest discover -s tests -v
```

构建从 `data/harvested_raw.json` 读取记录，校验排除清单、图注、文件校验值和模板质检，再同步离线网页和 SQLite 全文索引。修改模板后可加 `--rerender` 重新渲染全部模板。历史批量采集脚本的结果只是候选项，入库需核对实际图像、原始图注、版本与许可。技能入口在 [SKILL.md](skill/satplan-figure/SKILL.md)。
