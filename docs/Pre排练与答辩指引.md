# 第 2 组 Project 3 Pre 熟悉与排练指引

这份指引用来帮助三位成员在 Pre 前熟悉自己的工作、核对报告数字并完成 8 分钟排练。先读本页，再打开自己的个人讲稿，最后用仓库命令做一次最小复核。

## 使用顺序

1. 先看[放映稿](../slides.pdf)第 1–9 页，记住项目问题、最终选型和自己的三页。第 10 页列出五个模拟讨论题，第 11 页可按程序查 AMAT，附页不占主讲时间。
2. 再看[13 页报告](../report.pdf)中自己负责的页码，重点看表格、公式和限制条件。
3. 打开自己的[个人 Markdown 讲稿](../rehearsal/)，按页读一遍，再合上讲稿回答五道自测题。
4. 在仓库根目录运行本页列出的最小命令，把输出和报告中的数字逐项对照。
5. 与另外两位成员交换提问。每个人都要能解释自己的结论依赖了什么输入、公式和假设。

## 全组先掌握的共同内容

### 一句话问题

在固定的 CACTI 面积预算内，为四个 PolyBench 内核选择 L1、L2、块大小和 victim cache，使相对各自基线的 AMAT 比值的等权几何平均最低。

### 最终主模型

- 工艺节点是 32 nm。
- 面积预算是 1.226686 mm²。
- 主存延迟是 80 ns，四个程序等权。
- 选型是 8 KiB 直接映射 L1、128 KiB 两路 L2、128 B 行，关闭 victim cache。
- 综合相对 AMAT 是 0.34456。
- 报告把片上回填成本和程序权重变化作为额外情景，不能把这些假设混成主模型结论。

### 四个工作负载

| 程序 | 数据规模 | 讲解时要说清的访问特征 |
|---|---|---|
| gemm | SMALL | 矩阵计算和块内重用 |
| jacobi-2d | SMALL | 二维 stencil 的邻域扫描 |
| nussinov | SMALL | 三角动态规划和不规则索引 |
| mvt | MEDIUM | 同一矩阵的行列遍历，冲突和容量压力明显 |

### 从原始记录追到排名

[四份轨迹清单](../experiments/recorded/manifest.csv)合计 9,022,245 条记录。先查[配置筛选](../experiments/configs.csv)，388 组减去超预算的 80 组和无有效阵列的 32 组，还剩 276 组。每组各跑四个程序，得到 [1,104 组计数](../experiments/scan-counts.csv)。按六种情景求出 [6,624 个 AMAT](../experiments/amat.csv)，每四行合成一个配置得分，共 [1,656 条排名](../experiments/rankings.csv)。答辩时先说清所用情景，再比较同一程序的基线和首选。

### 必须区分的三个数字

- `27/27` 是 Cache Lab 官方驱动的得分。
- `20/20` 是五份课程 trace 乘四种配置的标准输出和 `.csim_results` 对照。
- `15` 是本地回归组数。退出码为 0 不能替代对实际得分的检查。

### 共同复核命令

从仓库根目录执行。命令会在本地生成 `build/`，不要把生成目录加入提交。

```bash
make test
make test-cachelab CACHELAB_ARCHIVE=/path/to/cachelab-handout.tar
make test-cachegrind
python3 -B -m unittest discover -s tests
```

主实验使用冻结的归档 trace，通常只需要重放，不需要重新采集。

```bash
bash experiments/run.sh
python3 -B experiments/check_amat.py
python3 -B experiments/sensitivity.py
```

重采稳定性和 victim 容量诊断分别使用以下命令。

```bash
bash experiments/check-stability.sh
python3 -B experiments/victim_window.py
```

## 叶赵承的准备清单

### 负责范围

- 报告第 5 页的模型与正确性
- 报告第 7 页的增强机制
- 放映第 1–3 页，时间为 0:00–2:30
- 重点文件是 [`src/csim.c`](../src/csim.c)、[`src/cache.c`](../src/cache.c)、[`src/threec.c`](../src/threec.c)、[`tests/check-hierarchy.sh`](../tests/check-hierarchy.sh) 和 [`tests/check-cachegrind.sh`](../tests/check-cachegrind.sh)
- 个人讲稿是 [`rehearsal/叶赵承.md`](../rehearsal/叶赵承.md)，对应 PDF 是 [`rehearsal/叶赵承.pdf`](../rehearsal/叶赵承.pdf)

### 先复核什么

1. 说明 `s`、`E`、`b` 如何决定组数、相联度和块大小。
2. 说明 L1 miss 才会查询 L2，victim 命中后不再查询 L2。
3. 说明 `M` 按读后写处理，跨行访问按覆盖的缓存行拆开。
4. 说明 3C 分类使用同容量、同块大小的全相联 LRU 作为对照。
5. 解释 `test-csim` 读取 `.csim_results`，所以终端计数正确仍可能得到 0 分。

### 必背结果

- `test-csim` 从 0/27 修复为 27/27。
- 五份课程 trace 乘四种配置得到 20/20。
- 对齐 Cachegrind 探针的 L1/D1 miss 是 5，L2/LL 数据 miss 是 3。
- 跨行、`M` 指令和共享 LL 的差异来自统计口径，不是简单的模拟器错误。

### 最小复核

```bash
make test
make test-cachelab CACHELAB_ARCHIVE=/path/to/cachelab-handout.tar
make test-cachegrind
```

### 队友可能问你

- 为什么 Cachegrind 的跨行 miss 少一次？答出 Cachegrind 合并了一次跨行引用，而本模型逐行查询。
- 为什么共享 LL 会多一次？答出取指占用了 Cachegrind 共享的 LL，而本模型的 L2 只统计数据。
- victim 命中后发生什么？答出命中行换回 L1，被替换的有效行进入 victim cache。

## 葛逸众的准备清单

### 负责范围

- 报告第 2–4、6、10、12 页
- 报告第 7 页的 victim 开关对照，第 13 页的重采输入说明
- 放映第 4–6 页，时间为 2:30–5:00
- 重点文件是 [`experiments/collect.sh`](../experiments/collect.sh)、[`experiments/replay.py`](../experiments/replay.py)、[`experiments/compare_captures.py`](../experiments/compare_captures.py)、[`experiments/victim_window.py`](../experiments/victim_window.py) 和 [`experiments/README.md`](../experiments/README.md)
- 个人讲稿是 [`rehearsal/葛逸众.md`](../rehearsal/葛逸众.md)，对应 PDF 是 [`rehearsal/葛逸众.pdf`](../rehearsal/葛逸众.pdf)

### 先复核什么

1. 说清四个程序为什么覆盖矩阵计算、stencil、不规则访问和行列遍历。
2. 说明正式评分使用首次归档 trace，重采只用于稳定性分析。
3. 区分 12 月 16 日的开关计数变化和 12 月 17、18 日的全量排名变化。
4. 解释 mvt 的冲突 miss 很多，但短 victim cache 的命中仍然很少。
5. 说明 162 项 victim 是重用间隔诊断结果，不是预算内的最终选型。

### 必背结果

- 两轮 12 月 16 日开关对照分别有 5/24 和 9/24 组计数变化。
- 两批重采在 80 ns 主模型下各有 50/276 个配置改变名次，但六种情景的首选都保持。
- 基线 mvt 的重复未命中是 169,719 次，161 项命中 75,105 次，162 项命中 95,132 次。
- small-v16 在 nussinov 命中 1,519 次，在 mvt 命中 47 次，四个程序的主存请求都没有减少。

### 最小复核

```bash
python3 -B experiments/victim_window.py
bash experiments/check-stability.sh
```

### 队友可能问你

- 为什么不选 162 项 victim？答出它是容量诊断，缺少对应的面积和时延标定，而且会改变 L2 替换顺序。
- 为什么冲突比例高却不代表 victim 一定有效？答出 victim 还需要短期重用，3C 冲突分类本身没有给出重用距离。
- 为什么正式评分不直接采用重采结果？答出重采地址会改变缓存行归属，因此正式评分冻结同一批归档输入。

## 杨雨轩的准备清单

### 负责范围

- 报告第 5 页的摘要
- 报告第 8–9、11、13 页的选型、敏感性、结论和单变量对照
- 负责报告统稿
- 放映第 7–9 页，时间为 5:00–7:45
- 重点文件是 [`experiments/cacti.csv`](../experiments/cacti.csv)、[`experiments/configs.csv`](../experiments/configs.csv)、[`experiments/amat.csv`](../experiments/amat.csv)、[`experiments/rankings.csv`](../experiments/rankings.csv)、[`experiments/DESIGN.md`](../experiments/DESIGN.md) 和 [`experiments/amat.py`](../experiments/amat.py)
- 个人讲稿是 [`rehearsal/杨雨轩.md`](../rehearsal/杨雨轩.md)，对应 PDF 是 [`rehearsal/杨雨轩.pdf`](../rehearsal/杨雨轩.pdf)

### 先复核什么

1. 说清 CACTI 面积筛选先于 AMAT 排名，所有候选使用同一节点和同一面积口径。
2. 说清 AMAT 分母是原始需求数，跨行拆分只增加行查询，不改变需求数。
3. 说明四个程序的相对 AMAT 取等权几何平均。
4. 区分主存延迟变化造成的第三、四名换位，和片上回填成本造成的第一、二名换位。
5. 解释 mvt 的 L1 查询变慢后，未命中减少也可能不能抵消命中时间增加。

### 必背结果

- CACTI 基线预算是 1.226686 mm²，工艺是 32 nm。
- 标称主存延迟是 80 ns，8 KiB 直接映射 L1、128 KiB 两路 L2、128 B 行的综合相对 AMAT 是 0.34456。
- 主存延迟约 47.21 ns 时发生第三、四名换位。
- 片上回填交点约 0.144246 ns，补测 0.1442 ns 时归档和两批重采选择不同。
- 去掉 gemm 后，原首选从第一降到第八。

### 最小复核

```bash
python3 -B experiments/check_amat.py
python3 -B experiments/sensitivity.py
```

### 队友可能问你

- 为什么 16 KiB L1 不一定更快？答出 CACTI 命中时间增加，mvt 节省的 L2 查询成本不足以抵消每次 L1 查询变慢。
- 为什么 80 ns 是近似值？答出报告引用公开的 DDR3-1333 Core i7 测量，并取 70 多 ns 的高段为 80 ns 主模型。
- 为什么程序权重会改变冠军？答出四程序的访问模式不同，gemm 的权重边界约为 10.36485% 到 99.88131%。

## 8 分钟排练方法

### 第一轮按稿讲

每人只看自己的三页和个人稿，按放映稿计时。目标是 7:45 讲完，8:00 立刻停。记录两次交接是否在 2:30 和 5:00 发生。

### 第二轮交叉讲

每人回答另外一位成员的一道问题。不能只复述结论，要说出输入、公式或计数来源。例如，叶赵承解释 162 项 victim 的用途，葛逸众解释 47.21 ns 交点，杨雨轩解释 Cachegrind 的跨行差异。

### 第三轮无稿讲

只允许打开 [`slides.pdf`](../slides.pdf) 和本页的共同数字，不看个人稿。每人用一句话回答以下四个问题。

1. 项目要优化什么？
2. 最终主模型选了什么？
3. 最容易被问的假设是什么？
4. 结果在哪个条件下会变？

## Pre 前一天检查表

- [ ] 三人都能打开自己的个人 Markdown 和 PDF。
- [ ] 三人都能从报告页脚找到自己的章节。
- [ ] 三人都能解释一个表格里的数字如何由原始 CSV 得到。
- [ ] 三人都完成一次自己的最小复核命令。
- [ ] 三人完成一轮 7:45 以内的完整合练。
- [ ] 三人各准备两个不依赖 AI 的追问答案。
- [ ] 合练时记录 2:30、5:00 和结束时间。

## 答辩时的共同原则

- 先说模型口径，再说数字，最后说限制条件。
- 把主模型、额外敏感性情景和重采反例分开。
- 不能把 GitHub 账号自动当作亲自完成的证明。报告已标注授权代办，成员应按实际工作核对自己的表述。
- Handout 要求问答时不使用 AI，所以答辩前要靠理解和手算熟悉材料。
- 如果不确定，先指出报告中的假设和复现入口，不要临时编造实验结果。

## 仓库入口速查

- [README 与运行说明](../README.md)
- [任务清单](../TASKS.md)
- [项目路线图与阶段负责人](../PROCESS.md#章节主笔与阶段负责人)
- [报告源稿](../submission/report.html)
- [在线讲稿网页](../submission/slides.html)
- [报告与答辩草稿](../REPORT-DRAFT.md)
- [测试说明](../tests/README.md)
- [实验说明](../experiments/README.md)
- [原始 trace 清单](../experiments/recorded/manifest.csv)
- [重采稳定性摘要](../experiments/recaptures/stability.csv)

## 完成标准

完成这份指引后，每位成员应能在不看答案的情况下讲清自己的三页、解释一个核心实验、运行一个复核命令，并回答另一位成员的一道问题。三人完成一次 7:45 以内的合练后，再把实际交接时间记录到[报告草稿的合练表](../REPORT-DRAFT.md#8-分钟分工与讲解提示)中。
