# 快速质控的抽样范围

`assess_eeg_quality` 对三维 NPZ 默认取前 32 窗。连续记录默认取开头至多 120 秒，作为一窗计算。工作台修订版也对二维 NPZ 应用此时长上限，原版将整个二维数组视作一窗。开头正常仍可能漏掉后段异常。只有一窗时，按窗计算的异常比例只能取 0 或 1。裸 NPY 缺采样率时需先按采集记录补齐。

依据 Core 0.4.1 的 eeg_agent/tools.py（assess_eeg_quality）和 eeg_agent/schema.py（QcArgs）。

# 坏导、平坦与高幅值阈值

快速 QC 默认把峰峰值低于 0.25 µV 的窗记为平坦，把绝对幅度超过 250 µV 的窗记为高幅。任一比例超过 10% 即标记对应通道。非有限值或被标记的通道会触发 `requires_review`。先查 `missing_fraction`、单位和原波形，再考虑坏导处理。阈值可调，筛查不会自动删通道，也不能作诊断。

依据 Core 0.4.1 的 eeg_agent/qc.py（assess_windows）和 eeg_agent/schema.py（QcArgs）。

# 工频噪声比缺失

快速质控的 `line_noise_ratios` 用 Welch 频谱计算。分别取 50 和 60 Hz 附近 ±1 Hz 功率中位数与距中心 2–6 Hz 背景中位数的比值，按窗平均。默认比值超过 5 会标记通道。当中心频率加 3 Hz 达到或超过 Nyquist，或缺少频点时，可能没有对应结果。空值不能解读为噪声为零，短窗也会降低估计稳定性。

依据 Core 0.4.1 的 eeg_agent/qc.py（assess_windows）。

# 配对质控与不可比较

`compare_eeg_quality` 核对处理前后相同时段，从保留窗中均匀选最多 64 窗，按名称或源映射匹配实测电极，排除合成、修复和受保护参考通道。没有可配对电极或找不到对应原始采样点时显示 `not_comparable`。此时不应计算改善幅度。检查 `paired_channels`、时间范围和源映射。

依据 Core 0.4.1 的 eeg_agent/quality_reports.py（paired_quality_report）和 eeg_agent/tools.py（compare_eeg_quality）。

# 配对报告的变化量与幸存者偏差

配对 QC 逐窗去均值，差值为处理后减处理前。RMS 或峰峰值（µV）降低可能来自参考、滤波或 ICA 的改变。前后用各自采样率，时间区间相同，采样点数可能不同。仅保留窗参与比较，剔除高噪声窗会造成选择偏差。把 `window_rejection`、比较窗数和原始波形一起报告，避免单凭一个指标宣称质量改善。

依据 Core 0.4.1 的 eeg_agent/quality_reports.py（paired_quality_report）。

# 保留率过低或全部剔窗

预处理的窗口质控独立于快速 QC。默认 `min_keep_fraction=0.5`，保留率低于它时标记 `LOW_RETENTION`，若仍有可用窗可继续生成结果。全部窗口被拒绝时流程报错。先查电压单位、异常通道、事件分段和波形，再记录是否需要调整阈值。降低最低保留率本身不会让被剔除的窗恢复。

依据 Core 0.4.1 的 eeg_universal.py（window_qc、window_cleaned_raw）。

# 旧版本缺少配对报告和元数据

旧版输出只有 NPZ 时，工作台可以预览有效波形，但配对 QC 需要同目录的 `output_metadata.json` 和 `quality_comparison.json` 两份文件。Core 0.4.0 的输出和外部三维 NPZ 可能未生成这两份文件。不能靠改名或复制另一份报告补齐。先用 `validate_eeg` 查完整性，再用 `inspect_output_metadata` 核对输出身份。若需配对报告，请从原始连续记录重新处理并保留同目录的 JSON、CSV、HTML 与来源记录。完整性通过仅说明相应检查通过。

依据 Core 0.4.1 的 eeg_agent/tools.py、eeg_agent/quality_reports.py 和 docs/README_QC_METADATA.md。


# 核验配对报告与历史读数

新输出在 `output_metadata.json` 里记录 NPZ 及 `quality_comparison.json`、CSV、HTML 的 SHA-256。若散列不符，停止使用该报告。请核对来源及原始产物，必要时按记录的设置重新处理。历史结果仍保留原先的读数，被替换的附件不会随该结果导出。旧报告若缺少配套报告散列，`legacy_structure_only` 表示仅核对了配对结构和输出身份。

依据 Core 0.4.1 工作台修订版的 eeg_agent/quality_reports.py（read_verified_reports）及 UI 的 outputs.py。
