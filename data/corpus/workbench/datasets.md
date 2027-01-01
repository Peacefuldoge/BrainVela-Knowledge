# 批处理失败文件与完整清单

通用 `batch_preprocess` 返回的 `first_files` 只列前十条。按 `manifest_json` 打开完整清单，在 files 中查看每个输入的 status、error、输出和缓存命中情况。另有 `batch_metadata_json` 汇总各记录及其配对报告。遇到部分失败先排查报错，核对目录、文件数和预处理参数，再重试。每个文件单独记录进度，程序中断时正在处理的文件可能需要从头计算。

依据 Core 0.4.1 的 eeg_agent/batch.py（preprocess_dataset）和 docs/README_QC_METADATA.md。

# 批次预检与重试失败任务

工作台修订版 `preview_batch` 先排除输出目录，将已窗口化 NPZ 等输入列入 skipped 并说明原因。核对可处理文件、跳过项和参数后确认。用相同 snapshot 与有效清单设置 `retry_failed=true`，重试失败和待处理的文件，已完成项需通过产物校验。输入、参数或配套文件改变后重新预检。若已完成的结果缺失或损坏，重新执行完整批次以恢复。

依据 Core 0.4.1 工作台修订版的 eeg_agent/batch.py（preview_batch、preprocess_dataset、_initial_entries）。

# 批次交接摘要会包含文件名和报错吗？

在批次结果中点「复制交接摘要」。摘要仅包含全批次统计、已识别的质控问题计数及固定操作建议，排除文件名、路径、通道名、哈希和报错原文。搜索与筛选只改变明细。跳过项未进入处理清单，需复核项应单独检查信号。一个记录可同时有多种问题。本次沿用数指重试时通过产物校验的已完成项，和本次计算命中缓存的数量分开理解。旧清单可能没有耗时与沿用数。完整报告与清单仍可能包含受试者信息，分享前需检查。

依据 BrainVela Core 0.6.0 的 eeg_agent/batch.py（batch_outcome）与 Studio 的批次结果页。

# 批次恢复和缓存命中

同一批任务用相同参数重跑时可复用校验通过的预处理产物。缓存与源文件、配套文件、参数和算法版本有关。BrainVision 的 .vhdr 引用 .eeg 和 .vmrk，EEGLAB 的 .set 可能配有同名 .fdt。迁移时保留相对路径。文件改变或报告缺失会触发重新处理。核对来源清单和 `cache_hit`，不要把重用结果当成独立的实验重复。

依据 Core 0.4.1 的 eeg_agent/reproducibility.py（ArtifactCache）和 eeg_agent/tools.py（preprocess_eeg）。

# 通用目录批处理与数据集专用脚本

普通目录用 `batch_preprocess` 处理数据根内的连续记录，输出目录应独立。专用脚本按数据集识别记录与睁闭眼状态，显式指定 `--data-root` 指向包含 raw_data 的目录，用 `--datasets` 限定数据集，先 `--dry-run` 核对数量。`--layout` 可选 26 或 native。`--window-seconds` 支持多个非重叠窗长。两个入口生成的清单和元数据格式有差异。

依据 Core 0.4.1 的 eeg_agent/batch.py 和 scripts/datasets/preprocess_datasets.py（main）。

# HBN 和 MODMA 的 26 通道映射

专用脚本中，HBN、MODMA 的 native 布局均选 E1 到 E128。标准 26 通道布局分别使用各自的 HydroCel 映射，从 STANDARD_26 的目标名查源电极，并将 Cz 标作在线参考。核对 `preprocessing_config.json` 的 source_mappings 和原始通道名。HBN 读取事件表，MODMA 读取 MAT 和分组表，二者的输入组织和脚本工频设置不同。

依据 Core 0.4.1 的 scripts/datasets/preprocess_datasets.py（settings_for、source_mappings、prepare）。

# TDBRAIN 索引缺失与发布版本

TDBRAIN 对应 V3_1，TDBRAIN_V3_2 对应 V3_2。用 `--tdbrain-index` 指定本地 CSV。工作台修订版也可设置 EEG_TDBRAIN_INDEX。必需列有 TDBRAIN_ID、formal_status、task、bdf_relative_path。task 用 restEC 或 restEO，BDF 相对路径以所选发布目录为基准。先执行 dry-run 核实可用文件。仅处理其他数据集时显式指定 `--datasets`。不要把真实索引表导入知识库。

依据 Core 0.4.1 工作台修订版的 scripts/datasets/preprocess_datasets.py（_tdbrain_rows、discover）。

# PRED_CT 与 LEMON 的输入和状态

PRED_CT（PRED+CT）按静息态 .set 记录导入，native 用 STANDARD_64，清理后从状态信号分段。LEMON 专用流程读取归档中的 BrainVision 三件套，脚本将 S200 对应到睁眼、S210 对应到闭眼。VEOG 属于辅助通道。LEMON 的标准 26 路配置开启缺失通道插值。比较前核查标签、实测电极及插值记录。

依据 Core 0.4.1 的 scripts/datasets/preprocess_datasets.py（prepare、read_lemon、settings_for）。

# 跨数据集和版本对照

比较时先核对记录身份、采样率、单位、参考、窗长、通道映射和睁闭眼状态。专用对照脚本按通道名重排，在窗口起止样本和状态上取交集。检查 `missing_left`、`missing_right`、`no_common_windows` 和保留率，再解释共同窗的波形相关与 FC 边差。两个发布版本或两种布局可能覆盖同一人，不能合并当作独立样本。

依据 Core 0.4.1 的 scripts/datasets/compare_signal_quality.py 和 docs/compare_signal_quality.md。

# 跨记录 PSD 的 JS 散度与 FC 误差

工作台的 `compare_recordings` 从窗口化 NPZ 选择映射一致的共同实测通道，对抽窗平均的 PSD 插值到共同频率网格并归一化。`psd_js` 是以 bit 计的 Jensen–Shannon 散度，反映谱形差异。`fc_mae` 衡量 Pearson 非对角边的平均绝对差。先看参考、采样率、通道排除和各对的不可比较原因。汇总谱相近也可能有幅度差，不能替代同一时段的配对质控。

依据 Core 0.4.1 工作台修订版的 eeg_agent/preview.py（compare_recordings、_common_channels、_pair）。

# 共享报告与 BIDS 元数据

工作台输出元数据 `output_metadata.json` 采用项目自定义格式，无法直接作为 BIDS 的 EEG 元数据文件 `*_eeg.json`。导出到 EEG-BIDS 时需单独核对 EEGReference、SamplingFrequency、PowerLineFrequency、通道与电极信息等要求。报告、CSV 和来源文件可能含身份信息与绝对路径，外发前逐项审查。检索只发送方法问题和必要筛选条件，避免附带参与者编号、原始文件或项目路径。

依据 Core 0.4.1 的 eeg_agent/quality_reports.py 和 [BIDS EEG 规范](https://bids-specification.readthedocs.io/en/stable/modality-specific-files/electroencephalography.html)。


# 分片 FIF 和外部配套文件

长时间的 FIF 记录可能被拆成多个相互引用的分卷，例如 raw.fif 和 raw-1.fif。通用预处理和批次预检会检查 MNE 解析出的文件集合。遇到 split FIF 时不能通过单文件校验，因为只选首个文件可能丢失后段信号，仅凭首文件散列也无法确认整组输入。核对各卷是否齐全，另存为受支持且自包含的记录副本。保留原始分片、转换记录和时间信息。

依据 Core 0.4.1 工作台修订版的 eeg_agent/reproducibility.py（source_paths）和 eeg_agent/tools.py（_resolve）。

# 进程中断后恢复任务

电脑重启或程序突然退出后，先查看任务状态。目录批处理按文件保存进度。用相同的输入目录和参数重新预检并确认，已完成且通过校验的缓存可复用。若有完整的失败清单，可直接复核并重试未完成项。正在处理的单个文件需要从头计算。Agent 任务另有检查点，可在任务区恢复上次中断的步骤。正在运行的任务不能重复恢复。系统会在进程退出后释放文件锁，空的锁文件可以保留。若旧版本留下写有进程号的锁，请先核对旧进程。

依据 Core 0.4.1 工作台修订版的 eeg_agent/locking.py（exclusive_file）和 eeg_agent/session.py（resume_run）。
