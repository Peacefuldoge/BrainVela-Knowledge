# T2S-SSL 文档总导航（Master Index）

> **整理日期**：2026-12-23（`v11` 文档结构化归档，严格非破坏性迁移：0 删除、0 覆盖、全部历史原件字节级保留并完成前后 SHA-256 校验，详见 [MANIFEST_SHA256.csv](MANIFEST_SHA256.csv)）

## 目录结构

| 目录 / 文件 | 用途 | 文件数 |
|---|---|---:|
| [`01_active_protocols/`](01_active_protocols/) | 现行实验总路线图、执行手册、选模修复规范与工作基线决策 | 4 |
| [`02_manuscript/`](02_manuscript/) | 现行最新论文手稿（`r6`） | 1 |
| [`03_v10_methods_and_evidence/`](03_v10_methods_and_evidence/) | `v10` 方法设计、在线双矩与 Pareto 机制分析、阶段性实验证据与 CSV 审计表 | 23 |
| [`04_v2_plans_and_migration/`](04_v2_plans_and_migration/) | T2S-SSL V2.0 研究计划书及 `v2.0.0` 预处理数据集迁移与同步文档 | 2 |
| [`archive/`](archive/) | 全部历史版本、阶段快照与既有归档（原有子目录原封保留，保证历史 SHA-256 链完整） | 95 |
| [`MANIFEST_SHA256.csv`](MANIFEST_SHA256.csv) | 2026-12-23 全量 124 份原件及新增文件迁移前后路径与 SHA-256 核验台账（含本 `README.md`） | 1 |

---

## 01 · 现行协议与执行入口（`01_active_protocols/`）

- [完整论文实验总路线图（2026-12-23，r8）](01_active_protocols/T2S-SSL_完整论文实验总路线图_20261223_r8.md) — 全流程五阶段排期、1C/1D 规格、外部基线与独立留出口径
- [v10 完整实验执行手册与退火切换决策（2026-12-23，r4）](01_active_protocols/T2S-SSL_v10_完整实验执行手册与退火切换决策_20261223_r4.md) — 现行 PowerShell / 批处理执行入口与核验步骤
- [Stage 1C 有效目标选模与早停修复（2026-12-23）](01_active_protocols/T2S_v10_1C有效目标选模与早停修复_20261223.md) — `active_objectives` 选模与早停规则修复说明
- [0.80 门控与 1 秒窗口基线决策（2026-12-19）](01_active_protocols/T2S-SSL_0.80门控与1秒窗口基线决策_20261219.md) — 四源导联门控（79/64/44/37）与 1 秒窗口工作基线依据

---

## 02 · 现行论文手稿（`02_manuscript/`）

- [T2S-SSL Manuscript v10（2026-12-20，r6）](02_manuscript/T2S_SSL_Manuscript_v10_20261220_r6.md) — 最新正文稿（早期 `r4`/`r5` 位于 `archive/2026-12-22_文档整理/`）

---

## 03 · `v10` 方法设计与实验证据（`03_v10_methods_and_evidence/`）

### 数据划分、留出隔离与对照公平性
- [共享源预训练与下游五折设计（2026-12-20）](03_v10_methods_and_evidence/T2S-SSL_共享源预训练与下游五折设计_20261220.md)
- [独立留出集检验说明（2026-12-20）](03_v10_methods_and_evidence/T2S_v10_独立留出集检验说明_20261220.md)
- [70 人留出集来源（2026-12-20）](03_v10_methods_and_evidence/T2S_v10_留出70人来源_20261220.md)
- [外部预训练对照公平性（2026-12-20）](03_v10_methods_and_evidence/T2S_v10_外部预训练对照公平性_20261220.md)

### 在线双矩约束与 3D Pareto 选模设计
- [Pareto 最优与硬约束选模及早停设计（2026-12-20）](03_v10_methods_and_evidence/Pareto最优与硬约束选模及早停设计_20261220.md)
- [在线双矩约束与 3D Pareto 选模早停实施方案（2026-12-20）](03_v10_methods_and_evidence/在线双矩约束与3D_Pareto选模早停实施方案_20261220.md)
- [在线双矩约束锚点选择：1:1:1 无魔数方案（2026-12-20）](03_v10_methods_and_evidence/在线双矩约束锚点选择_1比1比1无魔数方案_20261220.md)
- [三种约束与选模方案对比（2026-12-20）](03_v10_methods_and_evidence/三种约束与选模方案对比_固定权重_GraphOnly预标定_在线双矩Pareto_20261220.md)
- [v10 新方法完整预训练与微调实验配置及流程图（2026-12-20）](03_v10_methods_and_evidence/v10_新方法完整预训练与微调实验配置及流程图_20261220.md)
- [v10 离线回放与模块化实现总结（2026-12-20）](03_v10_methods_and_evidence/v10_离线回放与模块化实现总结_20261220.md)
- [Fixed 与 Online 损失尺度核对（2026-12-20）](03_v10_methods_and_evidence/T2S_v10_Fixed_Online_损失尺度核对_20261220.md)
- [v10 损失系数和与策略比较（2026-12-20）](03_v10_methods_and_evidence/T2S_v10_系数和与策略比较_20261220.md)

### 控制器回测、阶段结果与审计数据
- [Stage 1A/1B/1E 完成核查与退火配对比较（2026-12-22）](03_v10_methods_and_evidence/T2S_v10_1E完成与退火配对比较_20261222_2038.md)
- [Stage 1E 学习率逐轮调度表（CSV）](03_v10_methods_and_evidence/T2S_v10_Stage1E_学习率90_100_200_20261220.csv)
- [Online 约束全表与双读出回放（2026-12-22）](03_v10_methods_and_evidence/T2S_v10_Online约束全表与双读出回放_20261222.md)
- [在线双矩控制器机制核查与回测分析 r2（2026-12-21）](03_v10_methods_and_evidence/T2S-SSL_v10_在线双矩控制器机制核查与回测分析_20261221_r2.md)
- [Online CLS 损失权重演化轨迹分析（2026-12-21）](03_v10_methods_and_evidence/T2S-SSL_v10_Online_CLS_损失权重演化轨迹分析_20261221.md)
- [Online 优势与权衡（2026-12-22）](03_v10_methods_and_evidence/T2S_v10_Online优势与权衡_20261222.md)
- [Online 调权可解释性与迁移假设（2026-12-22）](03_v10_methods_and_evidence/T2S_v10_Online调权可解释性与迁移假设_20261222.md)
- [含零死区验证建议（2026-12-22）](03_v10_methods_and_evidence/T2S_v10_含零死区验证建议_20261222.md)
- [Pareto 选模审计（2026-12-22）](03_v10_methods_and_evidence/T2S_v10_Pareto选模审计_20261222.md) · [审计原始数据（CSV）](03_v10_methods_and_evidence/T2S_v10_Pareto选模审计_20261222.csv)
- [Window BAcc 五折汇总（2026-12-20）](03_v10_methods_and_evidence/T2S_v10_Window_BAcc五折汇总_20261220.md)

---

## 04 · V2.0 演进计划与 `v2.0` 数据集迁移（`04_v2_plans_and_migration/`）

- [T2S-SSL V2.0 研究计划书：类 JEPA 与改进损失函数（2026-12-20）](04_v2_plans_and_migration/T2S-SSL_V2.0_类JEPA与改进损失函数计划书_20261220.md)
- [T2S v11：数据集切换 v2.0.0 与全流程同步变更说明（2026-12-23）](04_v2_plans_and_migration/T2S_v11_数据集切换v2.0与全流程同步变更说明_20261223.md) — v2.0.0 数据集（643 文件 / 524 受试者 / 305,990 窗，`TDBRAIN_V3_2`）、SHA-256 清单、mmap 预热、仓库逐文件改动与本文档目录整理记录

---

## 历史归档与 SHA-256 追溯（`archive/`）

- [`archive/2026-12-23_v11整理归档/`](archive/2026-12-23_v11整理归档/) — 本次归档的 11 份已取代文档（整理前 `README.md`、路线图 `r5`/`r6`/`r7`、手册 `20261221`/`r2`/`r3`、`1A1B启动`、`1C停跑核查`、`0036工期估算`、`12-21综合总览`）
- [`archive/2026-12-23_1C选模修复前/`](archive/2026-12-23_1C选模修复前/) — 1C 选模修复前索引快照（原封保留）
- [`archive/2026-12-23_恢复原输出路径前/`](archive/2026-12-23_恢复原输出路径前/) — 恢复原输出路径前快照（原封保留）
- [`archive/2026-12-22_文档整理/`](archive/2026-12-22_文档整理/) — 首次文档整理归档，含 [首次 60 份原件 SHA-256 清单](archive/2026-12-22_文档整理/清单.csv) 与 [增量版本清单](archive/2026-12-22_文档整理/版本清单.csv)（原封保留）
- [`archive/`](archive/) 根目录 — 2026-12-08 至 2026-12-20 早期 1.0 方案、导联门控与预算试跑原始文档（原封保留）

> **完整性说明**：所有从根目录移入分类目录或 `archive/2026-12-23_v11整理归档/` 的原始文件均未改写任何字节（100% 保持原 SHA-256）。因此，部分历史文件内部的早期相对链接指向迁移前路径；日常浏览请统一从本 `README.md` 进入。
