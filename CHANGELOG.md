# 迁移与验证记录

这里记录第 2 组在本仓库的迁移和复核。原项目的开发日期和提交保留在[开发历史](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/commits/eb66971b0e601762316c5048945048671b3d10f1/)中。所有时间均为北京时间（UTC+8）。姓名仅标明复核分工，实际提交、本人确认和 AI 参与分别记录。

## 2026-12-16 · 叶赵承分工 · 模拟器与正确性

- 从 [`eb66971`](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/commit/eb66971b0e601762316c5048945048671b3d10f1) 迁入 C 模拟器、Makefile、课程要求与四组 Cachegrind 计数，同时纳入[原 PR #4](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/pull/4) 的两组边界测试和差异分析。保留原有课程资料，允许 Git 跟踪 `tests/*.trace`，大体积原始 trace 仍忽略。
- 在 WSL2 Ubuntu、GCC 13.3.0 的干净目录执行 `make test`，15 项检查全部通过。行尾与跨行样例的 L1/L2 查询分别为 2/1 和 3/2。
- 17:27 在 [PR #1](https://github.com/doflake/CS2202_Project_2/pull/1) 的 `03705ce` 上复测。课程 5 份 trace × 4 种配置与 `csim-ref` 的命中、未命中和驱逐数全部相同。Valgrind 3.22.0 的四组 Cachegrind 计数与归档逐字节一致，ASan 和 UBSan 检查未见异常。
- 用临时 Python 模型对照 36 种设置，每种生成 240 条含跨行读写和修改的记录，原始需求、逐级 3C 和 victim 计数一致。Codex 执行迁移和验证，叶赵承本人复核待确认。本阶段无需部署。

## 2026-12-16 · 葛逸众分工 · PolyBench 输入与开关实验

- 迁入[原项目](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/tree/eb66971b0e601762316c5048945048671b3d10f1/experiments)的采集、重放、四份压缩轨迹、两套布局的 CACTI 参数和 24 组归档计数。保留课程软件包在仓库外，入口 `bash experiments/run.sh` 运行重放。
- 17:29 在 WSL2、Python 3.12.3、GCC 13.3.0 下校验四份输入并运行 15 项回归。24 组计数逐字节相同，分别改错摘要和行数的副本均触发校验失败。
- 17:29–17:32 用同一课程包另行采集，耗时约 141 秒。行数一致，四份摘要均变化。逐行比对和第二次重放发现 5 组计数受地址变化影响，详见[独立复现](experiments/README.md#四程序独立复现)。报告沿用原始归档。
- Codex 完成迁移、实验及分析，葛逸众本人复核待确认。设计空间扫描和评分在下一阶段接入，无需部署。
