# 计算机组成原理（CS2202） · 第 2 组 · 项目 3 · 任务清单

勾选项记录团队已经产出的成果。以下核验工作拟由三位成员分别完成，按真实提交、复核记录和答辩准备核对最终贡献。

## 模拟器与正确性

- [x] 实现单级 LRU、写分配。在 WSL2 上，`make test` 通过 15 组回归（含 5 个单级样例）。[课程对照](tests/README.md#课程驱动与参考对照)中 `test-csim` 得到 27/27，另有 5 个 trace × 4 种配置的标准输出和结果文件与 `csim-ref` 全部一致。
- [x] 实现两级访问和统计。对齐探针的 L1/D1、L2/LL 数据未命中分别为 5、3；跨行、修改指令、共享 LL 的差异均可用 `make test-cachegrind` 复现。
- [x] 实现逐级 3C。手算用例覆盖首次访问、容量及冲突，三个计数之和等于各级需求未命中数。

## 工作负载与设计空间

- [x] 选至少四个 PolyBench 程序并采集内核 trace（三个 SMALL，mvt 为 MEDIUM）。验收：记录 dataset、编译参数和采集命令；每个程序的各候选配置重放同一份 trace。
- [x] 取得 32 nm CACTI 基线预算和两套 64 B 几何的 0/8/16 项 victim 对照，保留 [标定输出](experiments/cacti-output/) 和 [24 组计数](experiments/results.csv)。
- [x] 用 CACTI 验证基线面积并扫描容量、块大小、相联度。验收：保留参数、面积、各级 hit time、主存延迟来源和逐程序 AMAT；写明跨程序排序口径并呈现逐程序结果。
- [x] [单变量对照](experiments/DESIGN.md#容量与相联度的单变量对照)固定 L2、行大小和延迟，解释 mvt 的未命中和 AMAT 变化。两批[重采排名](experiments/recaptures/stability.csv)均核对 276 个候选和六个情景，另试算交点附近的反例。
- [x] 在同一预算下实现并评估一项增强。验收：有开关增强的同 trace 对照、额外面积、按程序的解释；改变主存延迟后复查选型。
- [x] 整理 `experiments/run.sh` 和 `results.csv`。验收：新环境按 README 准备依赖后，一条命令可复现主实验，保留参数和原始结果。

## 报告与展示

- [ ] 持续更新 [过程记录与路线图](PROCESS.md)，记录实际日期、主责、预测、失败尝试和 AI 验证过程。三人分工、贡献预案和答辩材料见 [报告草稿](REPORT-DRAFT.md)。
- [x] 已按 handout 生成仓库根目录的 report.pdf 与 slides.pdf，归档实际 AI 对话与三人限时讲解分配。
- [x] 第 2 组已填写课程与项目编号，按讲解顺序安排三人分工。公开材料保留姓名，学号和签字仅在课程提交副本填写。
- [ ] 在课程版补齐学号，按证据修订实际贡献、比例和每章主笔。由全组签字或确认。
- [x] 将两次重采、victim 容量诊断、评分复算和程序权重对照同步到 [12 页报告](report.pdf)、[9 页放映稿](slides.pdf)、[离线讲稿](submission/slides.html)和[三人排练手册](rehearsal/guide.pdf)。
- [ ] 三人真人合练，记录 2:30、5:00 两次实际交接和最终结束时间。目标 7:45 收尾，8:00 停表，另准备约 2 分钟无 AI 问答。

## 三人复核分工

| 拟复核人 | 可独立完成的工作 | 可留存的证据 |
|---|---|---|
| [叶赵承](rehearsal/叶赵承.md) | 运行 `make test`、`make test-cachelab` 和 `make test-cachegrind`，手算跨行和共享末级。 | 说明修改指令 2 对 1 的计数口径及两组未命中差异，附手算和输出。 |
| [葛逸众](rehearsal/葛逸众.md) | 核对 12 月 16 日的两次重采和 17–18 日的扫描输入，运行 `make && python3 -B experiments/victim_window.py`。 | 写出 5 / 24 与 9 / 24 的来源。用 161、162 项的命中数验算门槛，解释多出的 21 次主存请求。 |
| [杨雨轩](rehearsal/杨雨轩.md) | 复算一行 AMAT，运行 `python3 -B experiments/check_amat.py` 和 `python3 -B experiments/sensitivity.py`。 | 说明单变量对照和 0.1442 ns 反例，解释去掉 gemm 及 10% 和 11% 两种权重的结果。 |

本次迁移的验证见[迁移记录](CHANGELOG.md)。后续独立核验时，各自用本人账号提交实际新增的记录或修改，在 PR 中列出命令、结果、纠错和证据。复核人按实际阅读和复算情况留下意见。贡献声明引用本人工作及复核记录。
