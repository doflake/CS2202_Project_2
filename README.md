# 计算机组成原理 · 第 2 组 · 设计存储层次

CS2202 · Project 3 · Designing a Memory Hierarchy

在固定的缓存面积预算下，如何为四个 PolyBench 内核选择 L1、L2 和 victim cache，使平均访存时间（AMAT）尽可能低？

[课程要求](REQUIREMENTS.md) · [课程资料](docs/) · [模拟器与边界测试](tests/README.md) · [迁移与验证记录](CHANGELOG.md)

## 协作分工

| 姓名 | 负责复核的内容 | 课堂展示 |
|---|---|---|
| 叶赵承 | 单级与两级模拟器、3C 分类、victim 交换、参考工具对照 | 第 1–3 页，0:00–2:30 |
| 葛逸众 | 内核选择、轨迹采集与校验、逐程序 3C 和 victim 收益 | 第 4–6 页，2:30–5:00 |
| 杨雨轩 | CACTI 面积、设计空间、AMAT 和排名敏感性、报告统稿 | 第 7–9 页，5:00–8:00 |

成员姓名表示分工。原始开发保留在[来源仓库](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/commits/eb66971b0e601762316c5048945048671b3d10f1/)，本仓库从[已有课程骨架](https://github.com/doflake/CS2202_Project_2/commit/44ca2727c955e498b5058c93ab824030255f3f0a)分阶段迁移。各阶段列出来源、验证和 AI 参与情况。本人复核及最终贡献比例由三人根据实际工作确认。

## 运行模拟器

在 x86-64 Ubuntu 或 WSL2 Ubuntu 安装 Make、Bash 和支持 C11 的 GCC。以下命令均从仓库根目录执行。

```bash
make test
./build/csim -s 1 -E 1 -b 2 -t tests/direct.trace
./build/csim -s 1 -E 1 -b 2 --l2 1,2,2 -t tests/edge-split.trace
```

单级样例输出 `hits:3 misses:4 evictions:2`。两级样例发出 2 次原始需求，跨行后的 L1 和 L2 分别查询 3 次和 2 次。安装 Valgrind 后运行 `make test-cachegrind`，对照[四项探针](experiments/README.md#cachegrind-对照)。

## 重放四个内核

安装 Python 3.8 或更高版本，在仓库根目录运行 `bash experiments/run.sh`。入口读取归档输入并校验行数和 SHA-256，重建 [24 组开关对照](experiments/results.csv)。无需重新采集。

[四份轨迹清单](experiments/recorded/manifest.csv) · [3C 和 victim 收益复核](experiments/README.md#四程序独立复现)
