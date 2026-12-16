# PolyBench 实验

## 重放已归档的 trace

在 x86-64 Ubuntu 或 WSL2 Ubuntu 的仓库根目录运行。重放需要 Bash、Make、C11 编译器和 Python 3.8+ 标准库。脚本逐份解压并校验 SHA-256 与行数，检查计数守恒，生成 [24 组 victim 实验结果](results.csv)，再筛选配置、逐程序模拟并评分。归档已含 CACTI 结果，默认重放无需课程工具包。

```bash
make test
bash experiments/run.sh
```

[experiment.py](experiment.py) 统一定义工作负载、缓存组合、面积预算和表格读写。输入文件缺失、行数不符或摘要不符时，先排查原始文件，再重放。

## 筛选、评分与图表

[候选表](configs.csv)对 388 项分别记录面积、时延和筛选原因。276 项过筛后，每项重放四份归档轨迹，得到 [1,104 组计数](scan-counts.csv)。[逐程序 AMAT](amat.csv) 和[综合排名](rankings.csv)分别有 6,624、1,656 行。[选型说明](DESIGN.md)列出延迟出处、mvt 手算、47.21 ns 附近的换位与额外回填情景。

重新标定需 Make、G++ 和课程 `cacti-master.tar.gz`。将包放在仓库上一级，或用 `CACTI_ARCHIVE` 指定路径。重画两幅图另需 Matplotlib 3.6+。以下命令会重写对应的结果文件，可在单独的干净副本执行。

```bash
bash experiments/calibrate.sh
bash experiments/run.sh
python3 -B experiments/plot-amat.py
```

## 从课程包重新采集

将 `polybench-c-4.2.1-beta.tar.gz` 放在仓库上一级，或通过 `POLYBENCH_ARCHIVE` 指定位置。额外依赖为 GCC/G++、GNU awk、binutils、gzip、Valgrind、允许关闭 ASLR 的 x86-64 Linux 环境。

```bash
CAPTURE_DIR=$(mktemp -d)
export CAPTURE_DIR
bash experiments/collect.sh
cat "$CAPTURE_DIR/recorded/manifest.csv"
```

采集环境为 WSL2 Ubuntu、GCC 13.3.0、Valgrind 3.22.0。课程包 SHA-256 分别为 `426519ee8443a5f2175de6a3e9328cda8917a5e33053d0e8f59855ab56d689a4`（PolyBench）和 `2b66d0ec637d12ec2a10cba8fbab4f3f529081bcf11ad1d1047438979eab26cd`（CACTI）。原始 Lackey 日志含取指、初始化和打印。采集脚本以 `-O2 -fno-inline -fno-pie -no-pie` 编译，启用结果输出以保留计算，用 `nm -S` 取得各自 `kernel_*` 的机器码区间，只保留该区间指令产生的 L/S/M 记录。四个内核均从空缓存开始。不同时计入调用方及库函数自身执行的访存。归档中保存精确的压缩 trace 和解压后的摘要。原项目曾在另一个临时目录重采，四份行数逐项一致，但四份内容摘要都改变了。关闭 ASLR 也不足以保证不同启动环境的绝对地址完全相同。要逐项复查下表，请直接重放归档。上面的命令将新输入写入临时目录，下方命令用于比较两份清单。[四份 trace 及清单](recorded/)

```bash
diff -u experiments/recorded/manifest.csv "$CAPTURE_DIR/recorded/manifest.csv"
```

| 程序 | 输入 | trace 行数 | 选型理由 |
|---|---|---:|---|
| gemm | SMALL | 1,348,201 | 矩阵乘法中的重复访问 |
| jacobi-2d | SMALL | 3,717,128 | 二维模板逐轮扫描 |
| nussinov | SMALL | 2,996,115 | 三角形动态规划中的多方向索引 |
| mvt | MEDIUM | 960,801 | 同一矩阵按行、列遍历；400 × 400 个 double 共 1,280,000 B，超过基线 L2 |

## CACTI 面积预算

采用课程包支持的 32 nm 工艺和同一份 `cache.cfg` 模板。下表两套开关实验固定 64 B 行，完整扫描另含 128 B 行。脚本用输出中的整体 **Cache height × width** 求每个缓存的占地。输出同时列出 DDR 接口的 `IO Area`，该项属于单独的接口模型。VC 按全相联、一个读写端口加一个搜索端口建模。单独的交换控制逻辑面积未估算。六个数组的命中时间和尺寸可回查 [CACTI 数值](cacti.csv) 与 [六份工具输出](cacti-output/)。

| 配置 | L1 / L2（容量、路数） | 关闭时面积 mm² | 加 8 项 mm² | 加 16 项 mm² |
|---|---|---:|---:|---:|
| base | 32 KiB、8 路 / 256 KiB、8 路 | **1.226686** | 1.290064 | 1.291776 |
| small | 16 KiB、4 路 / 128 KiB、8 路 | 0.693672 | 0.757049 | 0.758762 |

面积预算等于基线 L1 的 0.430416 加 L2 的 0.796271 mm²（合计按未舍入值计算）。基线加 VC 的两项仅用于开关对照，在结果中标为 `within_budget=0`。

## Victim cache 的开关对照

`--victim 0/8/16` 选择关闭或全相联 victim 容量（项）。L1 miss 才查启用的 VC。VC 命中则换回 L1，腾出的 L1 行移入 VC；VC miss 才查 L2，VC 满时丢弃最久未使用的一行。模型只计需求流量。下表固定 small 的 L1/L2，取同一程序的同一份 trace。最后一列在三个开关档位取值均相同。

| 程序 | 关闭时 L2 查询 | 8 项拦下的查询 | 16 项拦下的查询 | 主存需求请求 |
|---|---:|---:|---:|---:|
| gemm | 43,126 | 0 | 0 | 1,826 |
| jacobi-2d | 160,323 | 0 | 0 | 2,029 |
| nussinov | 67,673 | 1,205 | 1,519 | 1,179 |
| mvt | 190,702 | 25 | 47 | 40,125 |

- **nussinov** 的 1,519 次命中中，1,470 次对应 L1 冲突 miss，49 次对应容量 miss。16 项比 8 项多拦下 314 次 L2 查询。
- **mvt** 在 base-v0 中有 149,719 次 L1 冲突 miss，base-v16 仅拦下 49 次。3C 的冲突计数说明同容量全相联缓存能命中，8 或 16 项 victim 能否拦截还取决于重用之前它已接收多少次驱逐。base-v0 的 L2 有 19,521 次容量 miss，说明 MEDIUM 输入确实给 L2 施加了容量压力。
- **gemm、jacobi-2d** 在两套布局下均无 VC 命中。这两份 trace 的 L1 冲突 miss 也均为零。
- **查询收益与延迟**。四程序各自固定几何时，开关前后的 L2 miss 完全相同。串行模型里，即使交换耗时取零，开启 VC 的延迟增量仍为 `(VC 查询数 × VC 时延 − VC 命中数 × L2 时延) / 原始需求数`。small-v16 的收支平衡命中率为 0.3809 / 1.09833 = 34.68%；实际最高的 nussinov 为 2.24%，每次需求平均多 0.00805 ns。四个程序在现有两套布局中都无法通过串行 VC 降低 AMAT。这项同布局结论无需假设主存时延。

每行结果含 trace 摘要、配置、面积与原始整数计数。`vc_capacity/conflict/compulsory` 按被拦下的 L1 miss 类型归因。`memory_requests` 等于 L2 需求 miss，未建模脏块写回。重放脚本逐行检查两级的 3C 之和、访问数和 `L2 查询 = L1 miss − VC 命中`，并核对同一几何各开关档位的 L1 计数一致。

## 四程序独立复现

2026 年 12 月 16 日从[来源版本 `eb66971`](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/tree/eb66971b0e601762316c5048945048671b3d10f1)取出归档，在 x86-64 WSL2 Ubuntu、GCC 13.3.0、Python 3.12.3 中重放。四份输入解压后的行数与 SHA-256 都和[清单](recorded/manifest.csv)一致。4 个程序 × 2 套布局 × 3 档 VC 共 24 行，生成的 [results.csv](results.csv) 与来源文件逐字节一致。另在临时副本里分别改错行数和摘要，两种输入都触发了校验错误。

下表单位均为次。前三项计数使用基线缓存 `base-v0`，后续各项比较同一套小缓存 `small-v0` 与 `small-v16`。`SMALL` 是程序数据集规模，`small` 是缓存布局。mvt 使用 `MEDIUM` 数据集，同样可以在 `small` 缓存上运行。

| 内核 | 基线 L1 强制 | 基线 L1 容量 | 基线 L1 冲突 / 总未命中 | 小缓存 L2 查询，关 → 开 | 16 项 VC 命中 / 查询 | 小缓存主存请求，关 → 开 |
|---|---:|---:|---:|---:|---:|---:|
| gemm | 1,826 | 41,300 | 0 / 43,126 | 43,126 → 43,126 | 0 / 43,126 | 1,826 → 1,826 |
| jacobi-2d | 2,028 | 158,295 | 0 / 160,323 | 160,323 → 160,323 | 0 / 160,323 | 2,029 → 2,029 |
| nussinov | 1,179 | 50,012 | 1,254 / 52,445 | 67,673 → 66,154 | 1,519 / 67,673 | 1,179 → 1,179 |
| mvt | 20,201 | 20,000 | 149,719 / 189,920 | 190,702 → 190,655 | 47 / 190,702 | 40,125 → 40,125 |

**mvt 的冲突率为何不能当作 VC 命中率？** 基线 L1 的冲突占比为 `149719 / (20201 + 20000 + 149719) = 78.83%`。这表示同容量全相联 LRU 能命中。若被驱逐的行在重用前已被挤出 16 项 VC，仍然需要访问 L2。基线加 16 项 VC 只命中 49 次。小缓存的 47 次命中属于另一套容量和路数，不能从基线的冲突数中扣除。

**nussinov 为何少查 L2 却没有加速？** 对 `small-v16`，命中率为 `1519 / 67673 = 2.24%`。主存请求数不变。假设串行查询且交换耗时为零，每次 L1 miss 都花 0.3809 ns，仅 VC 命中才省去 1.09833 ns 的 L2 查询。回本门槛为 `0.3809 / 1.09833 = 34.68%`，显著高于实测命中率。

### 行数一样，为什么还要比较 SHA-256？

2026 年 12 月 16 日另用同一份 PolyBench 包在 WSL2 中运行 `collect.sh`，只写入临时目录。对原始和重采的每条记录按行比较，四个程序的操作类型与访问长度全部相同，行数也相同，地址出现以下变化。表中差值按重采地址减归档地址计算，摘要只展示前 12 位。

| 内核 | 归档 SHA-256 | 重采 SHA-256 | 地址不同的记录数 | 变化量 |
|---|---|---|---:|---|
| gemm | `9e21b056d6af` | `a3d978e2f9d5` | 1 | 1 条 +64 B |
| jacobi-2d | `43f2474fb7f8` | `b22947eafe1f` | 7 | 7 条 +64 B |
| nussinov | `c428043d12f7` | `fb53a571e31e` | 13 | 13 条 +64 B |
| mvt | `49514e6f762e` | `8db40b7b7aa3` | 320,001 | 320,000 条 −4,096 B，1 条 +64 B |

使用相同的模拟器与配置，分别重放两套输入。扣除输入摘要列，24 行中有 5 行出现计数变化。nussinov 的 `base-v16` 和 `small-v16` 命中数分别由 785、1,519 变为 778、1,516。mvt 的三个基线开关档位均从 39,731 次主存请求降至 39,727 次。地址映射的变化会影响对照，故报告和排名始终使用仓库归档。表中偏移仅描述此次重采，其他环境的偏移可能不同。

## Cachegrind 对照

```bash
make test-cachegrind
# 重采短探针的计数 CSV
bash tests/check-cachegrind.sh > experiments/cachegrind-results.csv
```

这是验证数据，不是 PolyBench 主实验。已用 Ubuntu 24.04 x86-64 的 Valgrind 3.22.0 实跑，原始整数计数见 [cachegrind-results.csv](cachegrind-results.csv)。脚本先用 Lackey 记录同一静态非 PIE 探针的整个进程，并过滤工具提示，再用 Cachegrind 比较 D1、LL 的数据 miss（读加写）。探针启用显式的 I1/D1/LL 配置，普通读会参与退出状态，固定的代码和数据地址可独立复现。

- **对齐基线**。I1/D1 为 128 B 直接映射，LL 为 512 B 4 路，块为 64 B。两边 L1/D1 都为 5 次数据 miss，L2/LL 都为 3 次。
- **跨行访问**。从对齐块的第 63 个偏移读取两个字节。本项目为两次行查询，L1/L2 各 2 次 miss。Cachegrind 合并为一次引用，D1/LL 各 1 次 miss。
- **修改指令**。对一个地址执行 `incb`。本项目将 Lackey 的 `M` 拆为读后写，共两次需求操作。Cachegrind 记一次数据引用，双方各级 miss 均为 1。
- **共享 LL**。把 LL 改为 512 B 直接映射。探针跳到与首个数据块映射同组的新代码行，Cachegrind 的取指占用该组。D1 数据 miss 都为 3，Cachegrind 的 LL 数据 miss 为 3，本项目的数据专用 L2 miss 为 2。

[Valgrind Cachegrind 模拟说明](https://valgrind.org/docs/manual/cg-manual.html#cg-manual.sim-tech-specs)
