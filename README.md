# 计算机组成原理 · 第 2 组 · 设计存储层次

CS2202 · Project 3 · Designing a Memory Hierarchy

在固定的缓存面积预算下，如何为四个 PolyBench 内核选择 L1、L2 和 victim cache，使平均访存时间（AMAT）尽可能低？

**[13 页报告](report.pdf) · [9 页主讲与 2 页备查](slides.pdf) · [组内排练](#组内排练) · [Pre 熟悉与答辩指引](docs/Pre排练与答辩指引.md) · [选型与数据](experiments/DESIGN.md)**

[课程要求](REQUIREMENTS.md) · [课程资料](docs/) · [模拟器与边界测试](tests/README.md) · [迁移与验证记录](CHANGELOG.md)

## 选型结论

在 32 nm 下，基线面积预算为 1.226686 mm²。固定每次主存请求的延迟为 80 ns 时，四程序等权相对 AMAT 最低的配置为 **8 KiB 直接映射 L1、128 KiB 两路 L2、128 B 行，关闭 victim cache**。它的面积为 0.287733 mm²，综合相对 AMAT 为 0.34456。

- 主存延迟取 40、80、120、160 ns，首选保持相同。约 47.21 ns 处发生变化的是第三、四名。
- 固定主存 80 ns，主存端每多传 64 B 加 4 ns。片上回填每多 64 B 加到约 0.144246 ns 时，前两名互换。加到 1 ns 时首选是 16 KiB 两路 L1，原首选降至第 70。附加代价均为试算假设。
- 固定 80 ns、不另计长行代价，去掉 gemm 时原首选降至第 8，去掉 mvt 时降至第 2。正式评分保持四个程序各 25%。[选型与敏感性](experiments/DESIGN.md)
- 仅将 L1 容量翻倍或改为两路，mvt 的未命中次数都减少了，但 L1 访问变慢，平均访存时间反而增加。[单变量对照](experiments/DESIGN.md#容量与相联度的单变量对照)
- 两批重采都保留了六个情景各自的首选。另取主存 80 ns、主存端每多传 64 B 加 4 ns、片上每多回填 64 B 加 0.1442 ns 时，重采后的第一名从 8 KiB 直接映射改为 16 KiB 两路。[重采与选型稳定性](experiments/DESIGN.md#重采后首选和名次怎样变化)

## 组内排练

[全组手册](rehearsal/guide.pdf)按讲解顺序排成六页。每人第一页是逐页口播、指图和超时删减提示，第二页是五个答辩问题及复核命令。也可以直接打开下表的个人稿。

| 个人讲稿 | 讲解与复核重点 | 放映页与时间 | 报告依据 |
|---|---|---|---|
| [叶赵承](rehearsal/叶赵承.md) · [PDF](rehearsal/叶赵承.pdf) | victim 交换、test-csim 从 0 到 27 分、20 组对照、跨行计数与弃用的探针 | 1–3 页 · 0:00–2:30 | 第 3、5、7 页 |
| [葛逸众](rehearsal/葛逸众.md) · [PDF](rehearsal/葛逸众.pdf) | 四份轨迹、开关计数与重采排名、mvt 的 162 项门槛、small 的开关收益 | 4–6 页 · 2:30–5:00 | 第 6–7、10、13 页 |
| [杨雨轩](rehearsal/杨雨轩.md) · [PDF](rehearsal/杨雨轩.pdf) | 候选筛选与逐程序 AMAT、mvt 耗时分解、回填交点 | 7–9 页 · 5:00–7:45 | 第 8–9、11–13 页 |

**合练目标为 7:45，预留 15 秒，8:00 必须停表。** 2:30 和 5:00 换人，6:50 进入结论页。问答约 2 分钟，期间不能使用 AI。

下载[离线放映网页](submission/slides.html)后用方向键翻页。点“讲稿”查看指图、口播和报告页码，再展开讲者的“控时与 5 题自测”。按 Esc 收起讲稿。第 9 页是主讲结尾，点“备查”可查阅附页，按 End 回到结论。[放映 PDF](slides.pdf) 的第 10、11 页是相同的两张备查页。

- **备查 A · AI 使用**　[报告](report.pdf)第 1 页列分工与协助范围，第 3–4 页为五道模拟讨论题，按项目情境编写。
- **备查 B · 选型数据**　[388 组候选](experiments/configs.csv)中有 276 组入围。四个程序共 [1,104 组计数](experiments/scan-counts.csv)，六种情景共 [6,624 个 AMAT](experiments/amat.csv)，合并四个程序后共 [1,656 条排名](experiments/rankings.csv)。

成员姓名表示分工。原始开发保留在[来源仓库](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/commits/eb66971b0e601762316c5048945048671b3d10f1/)，本仓库从[已有课程骨架](https://github.com/doflake/CS2202_Project_2/commit/44ca2727c955e498b5058c93ab824030255f3f0a)分阶段迁移。[迁移记录](CHANGELOG.md)列出各阶段的来源与验证结果。

[初始计划](PLAN.md) · [实际路线图](PROCESS.md) · [个人复核任务](TASKS.md#三人复核分工) · [答辩与个人复核](REPORT-DRAFT.md) · [报告源文件](submission/report.html)

## 运行模拟器

在 x86-64 Ubuntu 或 WSL2 Ubuntu 安装 Make、Bash 和支持 C11 的 GCC。以下命令均从仓库根目录执行。

```bash
make test
./build/csim -s 1 -E 1 -b 2 -t tests/direct.trace
./build/csim -s 1 -E 1 -b 2 --l2 1,2,2 -t tests/edge-split.trace
```

单级样例输出 `hits:3 misses:4 evictions:2`，并在当前目录写入 `.csim_results`，内容为 `3 4 2`。有课程包时运行 `make test-cachelab CACHELAB_ARCHIVE=/path/to/cachelab-handout.tar`，可复跑[原版驱动与 20 组参考对照](tests/README.md#课程驱动与参考对照)。

两级样例发出 2 次原始需求，跨行后的 L1 和 L2 分别查询 3 次和 2 次。安装 Valgrind 后运行 `make test-cachegrind`，对照[四项探针](experiments/README.md#cachegrind-对照)。

## 重放四个内核

安装 Python 3.8 或更高版本，在仓库根目录运行 `bash experiments/run.sh`。入口读取归档输入并校验行数和 SHA-256，重建 [24 组开关对照](experiments/results.csv)，筛选 [388 个候选](experiments/configs.csv)，并为其中 276 个合规配置计算[逐程序 AMAT](experiments/amat.csv) 和[六种情景的排名](experiments/rankings.csv)。无需重新采集或安装 CACTI。

[四份轨迹清单](experiments/recorded/manifest.csv) · [3C 和 victim 收益复核](experiments/README.md#四程序独立复现)

**重采与排错**　[安全重采并逐行比较](experiments/README.md#从课程包重新采集) · [victim 容量诊断](experiments/README.md#多大的-victim-才能拦下一半重复未命中)。在仓库根目录执行 `make && python3 -B tests/test_workloads.py` 可运行六项快速检查，无需课程包。

**选型与复算**　[逐项核对 AMAT 和排名](experiments/DESIGN.md#复算分数交点和权重) · [去掉一个程序后谁会胜出](experiments/DESIGN.md#每次少算一个程序首选会变吗)。无需重采，运行 `python3 -B experiments/check_amat.py` 和 `python3 -B experiments/sensitivity.py` 即可检查评分与权重边界。运行 `make && python3 -B -m unittest discover -s tests` 可一次执行两组实验测试。

**复核重采排名**　在基础重放环境上安装 `zstd`，运行 `bash experiments/check-stability.sh`。脚本在临时目录恢复两批实测输入，重新扫描并比对[排名摘要](experiments/recaptures/stability.csv)，同时打印两处交点附近的对照结果。[输入与校验方法](experiments/README.md#从重采输入复核排名)

在干净的 Git 副本中执行以下命令即可逐字节比较五张生成表。重新标定 CACTI 和重画图表的依赖与命令见[实验说明](experiments/README.md)。

```bash
bash experiments/run.sh
git diff --exit-code -- experiments/results.csv experiments/configs.csv experiments/scan-counts.csv experiments/amat.csv experiments/rankings.csv
```

三位成员均已确认[报告首页的贡献声明](report.pdf)，叶赵承（`Hide-Ye`）34%、葛逸众（`doflake`）33%、杨雨轩（`YangYuxuan32`）33%，合计 100%。[账号与提交记录](REPORT-DRAFT.md#贡献声明与项目记录)列出九笔代表性改动和授权代办情况。[章节主笔与阶段负责人](PROCESS.md#章节主笔与阶段负责人)按组内分工列出。个人复核事项见[复核表](REPORT-DRAFT.md#个人复核)。
