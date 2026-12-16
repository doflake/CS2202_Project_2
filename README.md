# 计算机组成原理 · 第 2 组 · 设计存储层次

CS2202 · Project 3 · Designing a Memory Hierarchy

在固定的缓存面积预算下，如何为四个 PolyBench 内核选择 L1、L2 和 victim cache，使平均访存时间（AMAT）尽可能低？

**[报告 PDF](report.pdf) · [9 页放映稿](slides.pdf) · [组内排练](#组内排练) · [选型与数据](experiments/DESIGN.md)**

[课程要求](REQUIREMENTS.md) · [课程资料](docs/) · [模拟器与边界测试](tests/README.md) · [迁移与验证记录](CHANGELOG.md)

## 选型结论

在 32 nm 下，基线面积预算为 1.226686 mm²。固定每次主存请求的延迟为 80 ns 时，四程序等权相对 AMAT 最低的配置为 **8 KiB 直接映射 L1、128 KiB 两路 L2、128 B 行，关闭 victim cache**。它的面积为 0.287733 mm²，综合相对 AMAT 为 0.34456。

- 主存延迟取 40、80、120、160 ns，首选保持相同。约 47.21 ns 处发生变化的是第三、四名。
- 假设每多传 64 B，主存端加 4 ns、片上回填再加 1 ns，首选改为 16 KiB 两路 L1。两项额外成本是敏感性分析的假设。

## 组内排练

先看[全组手册](rehearsal/guide.pdf)，再按姓名打开两页个人稿。合练时 8 分钟停表，另留约 2 分钟无 AI 问答。下载[离线放映网页](submission/slides.html)后在浏览器打开，可用方向键翻页、点“讲稿”排练。投屏前关闭讲稿。

| 个人讲稿 | 负责复核的内容 | 课堂展示 |
|---|---|---|
| [叶赵承](rehearsal/叶赵承.md) · [PDF](rehearsal/叶赵承.pdf) | 单级与两级模拟器、3C 分类、victim 交换、参考工具对照 | 第 1–3 页，0:00–2:30 |
| [葛逸众](rehearsal/葛逸众.md) · [PDF](rehearsal/葛逸众.pdf) | 内核选择、轨迹采集与校验、逐程序 3C 和 victim 收益 | 第 4–6 页，2:30–5:00 |
| [杨雨轩](rehearsal/杨雨轩.md) · [PDF](rehearsal/杨雨轩.pdf) | CACTI 面积、设计空间、AMAT 和排名敏感性、报告统稿 | 第 7–9 页，5:00–8:00 |

成员姓名表示分工。原始开发保留在[来源仓库](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/commits/eb66971b0e601762316c5048945048671b3d10f1/)，本仓库从[已有课程骨架](https://github.com/doflake/CS2202_Project_2/commit/44ca2727c955e498b5058c93ab824030255f3f0a)分阶段迁移。各阶段列出来源、验证和 AI 参与情况。本人复核及最终贡献比例由三人根据实际工作确认。

[初始计划](PLAN.md) · [实际路线图](PROCESS.md) · [个人复核任务](TASKS.md#三人复核分工) · [答辩与 AI 核验](REPORT-DRAFT.md) · [报告源文件](submission/report.html)

## 运行模拟器

在 x86-64 Ubuntu 或 WSL2 Ubuntu 安装 Make、Bash 和支持 C11 的 GCC。以下命令均从仓库根目录执行。

```bash
make test
./build/csim -s 1 -E 1 -b 2 -t tests/direct.trace
./build/csim -s 1 -E 1 -b 2 --l2 1,2,2 -t tests/edge-split.trace
```

单级样例输出 `hits:3 misses:4 evictions:2`。两级样例发出 2 次原始需求，跨行后的 L1 和 L2 分别查询 3 次和 2 次。安装 Valgrind 后运行 `make test-cachegrind`，对照[四项探针](experiments/README.md#cachegrind-对照)。

## 重放四个内核

安装 Python 3.8 或更高版本，在仓库根目录运行 `bash experiments/run.sh`。入口读取归档输入并校验行数和 SHA-256，重建 [24 组开关对照](experiments/results.csv)，筛选 [388 个候选](experiments/configs.csv)，并为其中 276 个合规配置计算[逐程序 AMAT](experiments/amat.csv) 和[六种情景的排名](experiments/rankings.csv)。无需重新采集或安装 CACTI。

[四份轨迹清单](experiments/recorded/manifest.csv) · [3C 和 victim 收益复核](experiments/README.md#四程序独立复现)

**重采与排错**　[安全重采并逐行比较](experiments/README.md#从课程包重新采集) · [victim 容量诊断](experiments/README.md#多大的-victim-才能拦下一半重复未命中)。在仓库根目录执行 `make && python3 -B tests/test_workloads.py` 可运行六项快速检查，无需课程包。

**选型与复算**　[逐项核对 AMAT 和排名](experiments/DESIGN.md#复算分数交点和权重) · [去掉一个程序后谁会胜出](experiments/DESIGN.md#每次少算一个程序首选会变吗)。无需重采，运行 `python3 -B experiments/check_amat.py` 和 `python3 -B experiments/sensitivity.py` 即可检查评分与权重边界。运行 `make && python3 -B -m unittest discover -s tests` 可一次执行两组实验测试。

在干净的 Git 副本中执行以下命令即可逐字节比较五张生成表。重新标定 CACTI 和重画图表的依赖与命令见[实验说明](experiments/README.md)。

```bash
bash experiments/run.sh
git diff --exit-code -- experiments/results.csv experiments/configs.csv experiments/scan-counts.csv experiments/amat.csv experiments/rankings.csv
```

报告首页的 34% / 33% / 33% 是预案。学号、签字仅填写在课程提交副本中。公开仓库保留实名分工与待本人确认项。
