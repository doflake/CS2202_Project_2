# 迁移与验证记录

这里记录第 2 组在本仓库的迁移和复核。原项目的开发日期和提交保留在[开发历史](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/commits/eb66971b0e601762316c5048945048671b3d10f1/)中。所有时间均为北京时间（UTC+8）。姓名仅标明复核分工，实际提交、本人确认和 AI 参与分别记录。

## 2026-12-16 · 叶赵承分工 · 模拟器与正确性

- 从 [`eb66971`](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/commit/eb66971b0e601762316c5048945048671b3d10f1) 迁入 C 模拟器、Makefile、课程要求与四组 Cachegrind 计数，同时纳入[原 PR #4](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/pull/4) 的两组边界测试和差异分析。保留原有课程资料，允许 Git 跟踪 `tests/*.trace`，大体积原始 trace 仍忽略。
- 在 WSL2 Ubuntu、GCC 13.3.0 的干净目录执行 `make test`，15 项检查全部通过。行尾与跨行样例的 L1/L2 查询分别为 2/1 和 3/2。
- 17:27 在 [PR #1](https://github.com/doflake/CS2202_Project_2/pull/1) 的 `03705ce` 上复测。课程 5 份 trace × 4 种配置与 `csim-ref` 的命中、未命中和驱逐数全部相同。Valgrind 3.22.0 的四组 Cachegrind 计数与归档逐字节一致，ASan 和 UBSan 检查未见异常。
- 用临时 Python 模型对照 36 种设置，每种生成 240 条含跨行读写和修改的记录，原始需求、逐级 3C 和 victim 计数一致。Codex 执行迁移和验证，叶赵承本人复核待确认。[PR #1](https://github.com/doflake/CS2202_Project_2/pull/1) 于 17:28 合入 main，合并提交为 [3b56eb4](https://github.com/doflake/CS2202_Project_2/commit/3b56eb4c3500e3e94a0c57c119d3a3b86c64da05)。无需部署。

## 2026-12-16 · 葛逸众分工 · PolyBench 输入与开关实验

- 迁入[原项目](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/tree/eb66971b0e601762316c5048945048671b3d10f1/experiments)的采集、重放、四份压缩轨迹、两套布局的 CACTI 参数和 24 组归档计数。保留课程软件包在仓库外，入口 `bash experiments/run.sh` 运行重放。
- 17:29 在 WSL2、Python 3.12.3、GCC 13.3.0 下校验四份输入并运行 15 项回归。24 组计数逐字节相同，分别改错摘要和行数的副本均触发校验失败。
- 17:29–17:32 用同一课程包另行采集，耗时约 141 秒。行数一致，四份摘要均变化。逐行比对和第二次重放发现 5 组计数受地址变化影响，详见[独立复现](experiments/README.md#四程序独立复现)。报告沿用原始归档。
- 17:52 从 [PR #2](https://github.com/doflake/CS2202_Project_2/pull/2) 的提交 [6c1a0b5](https://github.com/doflake/CS2202_Project_2/commit/6c1a0b54ed3444f5b3486d143e2959247df5b56b) 导出干净副本复测。15 项回归、4 项 Cachegrind 探针及 24 组重放均通过，行数和摘要错误均被拦截。17:53 合入 main，合并提交 [a9e3a95](https://github.com/doflake/CS2202_Project_2/commit/a9e3a952c2aa1abf07f48412dea0d53bf97c59e0) 与复测版本的文件树相同。
- 本次由叶赵承代办，使用葛逸众的 doflake 账号发起 PR，迁入提交与合并使用 Hide-Ye。Codex 完成迁移、实验及分析，葛逸众本人复核待确认。无需部署。

## 2026-12-16 · 杨雨轩分工 · 面积扫描、AMAT 与课堂材料

- 基于[原实验版本](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/tree/eb66971b0e601762316c5048945048671b3d10f1/experiments)迁入标定、扫描、评分和绘图脚本及结果。[原 PR #5](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/pull/5) 的 [e5dc623](https://github.com/Hide-Ye/cs2202-p3-memory-hierarchy/commit/e5dc623e4e38f37ed9d9eedd2254f6ec4381d217) 补充单变量对照、mvt 手算及交点解释。主入口现同时生成开关对照和设计排名。
- 17:30 在 WSL2 Ubuntu 重新运行课程 CACTI。基线预算 1.226686 mm²，两张标定表及六份工具输出与原始文件逐字节一致。17:37 从第二阶段提交 `6c1a0b5` 和上述脚本生成干净副本，15 项回归通过，`bash experiments/run.sh` 耗时约 43 秒。4 个内核各重放 276 项合规配置，生成的 5 张 CSV 与归档逐字节相同。
- 用 50 位十进制独立复算 6,624 个 AMAT，最大绝对差小于 10⁻¹² ns，1,656 个名次完全吻合。交点位于 47.2087–47.2088 ns，第三、四名在 47 与 48 ns 时互换。主存及片上额外回填成本分别取 4、1 ns 时，16 KiB 两路 L1 胜出，原首选降到第 70。用 Matplotlib 重绘的两张图逐像素一致。
- 迁入实名讲稿和放映稿，更新[报告](report.pdf)的贡献预案、五条实际提问、重采差异及边界测试。逐页检查 10 页报告、9 页幻灯片和 6 页手册。三份个人稿分别与手册对应两页一致。离线网页在 390 × 844 讲稿模式及 1440 × 900 放映、讲稿模式各检查 9 页，页码与讲者均对应。
- 20:03–20:04 从 [PR #3](https://github.com/doflake/CS2202_Project_2/pull/3) 取回 [1992786](https://github.com/doflake/CS2202_Project_2/commit/1992786d334391f065f739d796fd57316fccee11)，在干净的 WSL2 目录复测。15 项回归、20 组课程参考对照、4 项 Cachegrind 探针和 ASan、UBSan 检查均通过。重新生成的七张 CSV 与六份 CACTI 输出均与归档逐字节一致。独立复算 AMAT 的最大绝对偏差为 6.754 × 10⁻¹⁵ ns，排名差异为 0。
- Cachegrind 启动时提示检测到宿主机 L3。逐项检查原始输出的 `desc` 字段，确认 D1 均为 128 B 直接映射，LL 均为 512 B。前三个探针采用四路 LL，共享末级探针采用直接映射 LL，行大小均为 64 B，与[探针脚本](tests/check-cachegrind.sh)一致。
- 本次由叶赵承代办，使用杨雨轩的 YangYuxuan32 账号发起 PR，迁入提交使用 Hide-Ye。
- Codex 执行迁移、复算、报告修订和文件检查。公开材料仅保留分工与复核状态。杨雨轩及另外两位成员的个人复核、章节主笔、贡献比例和合练仍待本人确认。本次仅更新课程仓库，无需网站部署。

## 2026-12-16 · [PR #3](https://github.com/doflake/CS2202_Project_2/pull/3) 的两项补充

- 20:22，杨雨轩分工，账号 `YangYuxuan32` 发布 [8b882f7](https://github.com/doflake/CS2202_Project_2/commit/8b882f7ba66d6729e4b18524b906562c9a8868cc)。[选型记录](experiments/DESIGN.md)给出每多传 64 B 时片上回填成本的临界值。固定主存 80 ns、每多传 64 B 主存端加 4 ns，用原始计数二分和端点多项式独立计算，均得约 0.144246 ns。
- 20:25，葛逸众分工，账号 `doflake` 发布 [0efbdcb](https://github.com/doflake/CS2202_Project_2/commit/0efbdcbb6d5adc8fcc2f106dba984aa63771bc69)。[实验说明](experiments/README.md)补充从 8 项 VC 扩至 16 项的边际成本。四个内核的增量均与 AMAT 表一致。nussinov 多命中 314 次，距回本还差 100 次。
- 两项均由叶赵承经授权代办，Codex 计算、撰写并核验。GitHub 账号归属记录提交渠道，成员本人的复核与最终贡献声明仍待确认。原始数据、模拟器和报告结论保持不变。
- 20:26–20:27 从 PR 的 `0efbdcb` 干净导出并复跑。课程参考对照 20 组、Cachegrind 探针 4 项和 ASan、UBSan 检查通过。七张 CSV 及六份 CACTI 输出与归档逐字节相同，复算 6,624 个 AMAT 和 1,656 个名次，未发现排名差异。无需网站部署。

## 2026-12-16 · 葛逸众分工 · 重采与 victim 容量诊断

- 23:13–23:16 在 WSL2 Ubuntu 上用同一课程包重采四个内核。采集默认写入新的临时目录，显式指定已有归档或重用上次目录都会在解包前停止。已验证四份压缩文件和清单的 SHA-256 均保持原值。
- [两批输入比较](experiments/compare_captures.py)复现了 17:29 那次重采的 5 组差异，归档自比为 0。23:13 这次有 9 组不同。两次启动环境造成的偏移不同，组数不能当作复现脚本的固定预期。
- 将 nussinov 归档与 23:13 的重采逐条比较，13 条记录的地址各减少 16 B，只有第 6、2,996,109 条的起始地址移入相邻 64 B 行。另用临时副本仅替换这两条，两个布局三个档位的所有计数都与本次重采一致。每个档位的 L1 未命中多 2 次，主存请求多 1 次。正式数据保持不变。
- [容量诊断](experiments/README.md#多大的-victim-才能拦下一半重复未命中)对照全部 24 组原始计数。另用独立 Python 程序按组维护 L1 LRU 列表，逐次记录驱逐块在 512 项 victim 中的位置，8 组门槛及边界命中数都与二分重放一致。大容量仅用于解释重用，未参与面积或 AMAT 排名。
- 23:18 复测通过 15 项模拟器回归和 4 项 Cachegrind 对照。重放 4 个程序的 276 项合规配置后，五张 CSV 与归档逐字节相同。新增测试覆盖输出目录保护、清单重复、行数与 SHA-256、地址差异、半数门槛和真实交换轨迹。
- 叶赵承经授权使用 `doflake` 代办，Codex 实现、试验及撰写。葛逸众本人复核与贡献比例待确认。无需网站部署。

## 2026-12-16 · 杨雨轩分工 · 评分校验与工作负载敏感性

- 23:12 在 `ce14ee4` 的隔离副本中，给扫描计数追加重复行、替换一项摘要或数据集名，旧评分脚本都正常退出。现[评分入口](experiments/amat.py)先核对唯一性、完整性、输入身份、需求数与开关对照，再写出两张评分表。11 种错误输入在 Python 优化模式下也会被拒绝，测试中的原有输出保持不变。
- [十进制复算](experiments/check_amat.py)直接读取原始访问次数，以 50 位精度重建 6,624 个 AMAT，最大绝对偏差为 6.754066 × 10⁻¹⁵ ns。六种情景的 1,656 个名次全部一致。故意改错时延或排名的临时副本均未通过核验。
- [程序组合与权重](experiments/DESIGN.md#每次少算一个程序首选会变吗)固定主存 80 ns，去掉 gemm 后原首选降到第 8，去掉 mvt 后排第 2。其余程序均分剩余权重时，gemm 的下界约为 10.36485%。用排名表的逐程序比值直接计算加权几何平均，在四组网格与边界附近共核对 4,018 组权重。报告保留四程序等权。
- [交点复查](experiments/sensitivity.py)分别在 47–48 ns、0.14–0.15 ns 内二分并重排所有 276 个候选。前者约为 47.20872 ns，只有第三、四名交换。后者约为 0.144246 ns，第一、二名交换，主存取 80 ns 且每额外传输 64 B 在主存端加 4 ns。
- 23:30–23:31 在合入 [PR #4](https://github.com/doflake/CS2202_Project_2/pull/4) 的文件树上复测，原 15 项模拟器回归、4 项 Cachegrind 对照与两组共 12 项 Python 测试均通过。重放后五张 CSV 与归档逐字节相同，原始 trace 与清单摘要不变。
- 叶赵承经授权使用 `YangYuxuan32` 代办，Codex 实现、验证及撰写。杨雨轩本人复核及实际贡献比例待确认。无需网站部署。

## 2026-12-17 · 更新报告、放映稿与三人排练资料

- 影响范围为 [报告](report.pdf)、[放映稿](slides.pdf)、对应 HTML 源文件、[六页排练手册](rehearsal/guide.pdf)、三份个人 PDF 与 Markdown、[分工入口](README.md#组内排练)和复核记录。未改模拟器、实验脚本、轨迹或评分数据。仅同步课程仓库，无网站发布。
- 报告第 10 页解释两轮重采的差异和 mvt 的 162 项诊断门槛，第 11 页列出去掉程序、评分权重与独立复算，第 12 页补足复现步骤。第 1 页标注实名分工、拟主笔及待确认项。放映第 8 页区分 47.21 ns 与 0.144246 ns 的换位条件，第 9 页保留去掉 gemm 的反例。
- 00:39–00:40 在 WSL2 Ubuntu 从 `4c3323d` 的独立副本运行 15 项回归、4 个 Cachegrind 探针和 12 项 Python 测试，均通过。用 `bash experiments/run.sh` 重放，五张 CSV、四份压缩轨迹和清单的 SHA-256 保持原值。独立复算、敏感性和 victim 容量诊断三份输出与上次留存相同。
- 逐页查看 12 页报告、9 页放映稿与 6 页手册。三份个人稿各 2 页，页面渲染和链接与合订本一致。离线 HTML 按五种窗口尺寸验证翻页、讲稿开关、页码跳转和布局，另验证桌面全屏时收起讲稿。九页口播、时间与人名逐页核对。另将探针、3C 图、AMAT 条形图、四组去掉单个程序的排名及 10% / 11% 两处权重结果与 CSV 复算值逐项比较。
- 本机 Microsoft Huihui Desktop 以速率 −1 朗读口播，英文缩写用近似读音，约 418 秒。计划在 2:30、5:00 换人，7:45 结束，给指图和交接约 47 秒，另留 15 秒机动。此为机器估时，三人仍须真人合练。
- Codex 整理文字、印制 PDF 和验证。叶赵承经授权代办[葛逸众个人稿](https://github.com/doflake/CS2202_Project_2/commit/eb23bd7a5616d82ec86e6908561af187c1586dce)和[杨雨轩个人稿](https://github.com/doflake/CS2202_Project_2/commit/7bdf87dd440045b08ed220ea7b6671fbf6050619)，四个远端文件均与本地核验版逐字节相同。学号和签字不进入公开仓库。个人复核、章节主笔和 34% / 33% / 33% 预案由本人确认后再用于课程提交。
