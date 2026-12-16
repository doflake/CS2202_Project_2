# 迁移与验证记录

这里记录第 2 组在本仓库的迁移和复核。原项目的开发日期和提交保留在[开发历史](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/commits/eb66971b0e601762316c5048945048671b3d10f1/)中。所有时间均为北京时间（UTC+8）。姓名仅标明复核分工，实际提交、本人确认和 AI 参与分别记录。

## 2026-12-16 · 叶赵承分工 · 模拟器与正确性

- 从 [`eb66971`](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/commit/eb66971b0e601762316c5048945048671b3d10f1) 迁入 C 模拟器、Makefile、课程要求与四组 Cachegrind 计数，同时纳入[原 PR #4](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/pull/4) 的两组边界测试和差异分析。保留原有课程资料，允许 Git 跟踪 `tests/*.trace`，大体积原始 trace 仍忽略。
- 在 WSL2 Ubuntu、GCC 13.3.0 的干净目录执行 `make test`，15 项检查全部通过。行尾与跨行样例的 L1/L2 查询分别为 2/1 和 3/2。
- Codex 执行迁移和回归检查。课程参考程序与 Cachegrind 的复查结果将记录在本阶段 PR，叶赵承的个人复核待确认。本阶段无需部署。
