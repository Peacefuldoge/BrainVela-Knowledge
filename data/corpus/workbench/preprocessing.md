# 连续二维 NPZ 与三维窗口数据

先查看 `data.shape`。连续二维 NPZ 是通道 × 采样点，可交给 `preprocess_eeg`。输出三维 NPZ 是窗口 × 通道 × 采样点，直接做频谱、连接、特征和绘图。重复预处理请返回原始连续记录。只有 `features` 或 `fc_alpha` 的 NPZ 不能当 EEG 波形。检查 `sfreq` 为正且有限，通道名个数与通道轴一致。

依据 Core 0.4.1 的 eeg_universal.py（load_raw）和 eeg_visualization.py（read_npz）。

# 采样率缺失与电压单位换算

连续 NPY 缺采样率时，按采集记录补 `input_sfreq`（Hz）和 `input_channels`。连续数值输入的 `mat_unit` 默认 uV。二维 NPZ 在预处理算法 2.0.0 依赖此参数，工作台修订版 2.0.1 优先读文件的 `data_unit`。MNE Raw 的 EEG 用 V。三维 NPZ 绘图读取 `data_unit`，缺失时假定 uV。1 V = 1000 mV = 1,000,000 µV。先核实原始单位，倍率错误会影响幅值和功率。

依据 Core 0.4.1 的 eeg_universal.py（load_raw）和 eeg_visualization.py（read_npz）。

# 预处理窗长与步长

通用预处理默认窗长 `window_seconds` 为 2 秒，目标采样率 `target_sfreq` 为 250 Hz，每窗 500 个采样点。步长 `stride_seconds` 留空时等于窗长。设为 1 秒会产生 50% 重叠。重叠和剔窗都会使窗口累计时长偏离原始记录时长，核对 `window_times_sec` 与保留比例。旧说明中的 1 秒与当前默认值有差异，以已安装版本的参数预览为准。

依据 Core 0.4.1 的 eeg_agent/schema.py（PreprocessArgs）和 eeg_universal.py（make_windows）。

# 带通滤波、工频陷波与重采样

默认带通 0.5–45 Hz，`notch_freqs` 默认请求 50、60 Hz。根据采集环境核实工频。带通上限需低于输入和目标采样率的一半（Nyquist）。每个陷波频率须为正且低于目标 Nyquist，清理时还要低于输入 Nyquist。目标 100 Hz 时默认 50、60 Hz 都无法通过参数校验，核实后可明确传空列表关闭陷波。先滤波后重采样，升采样无法找回原记录中缺失的频段。

依据 Core 0.4.1 的 eeg_agent/schema.py（PreprocessArgs）和 eeg_universal.py（clean_raw）。

# ICA 去眼电的开关与建议参数

通用工具默认 `use_ica=true`、`ica_mode=real_eog`，需要实际眼电通道。缺 EOG 时可能跳过。auto 在缺眼电时尝试代理，proxy 使用额部代理，none 关闭。检查 ICA 记录的模式、原因和实际剔除成分。代理通道含 EEG，需复核误删风险。`propose_preprocessing` 的保守建议关闭 ICA 和缺失通道插值，采纳后仍要核对参数并确认。

依据 Core 0.4.1 的 eeg_universal.py（remove_ocular）、eeg_agent/schema.py 和 eeg_agent/tools.py（propose_preprocessing）。

# 通道选择、映射和插值

`target_count` 选通道数量，`target_channels` 指定有序名称，二者互斥。`source_map` 的方向为目标通道 → 源通道。例如在工作台填 `Fp1=E22`，输出的 Fp1 取自输入的 E22。目标名与源通道名应一一对应。请先核对电极帽和通道表，避免把不同的电极映射到同一名称。仅按数量选 26 路无法保证不同数据集同名同序。缺失电极插值 `interpolate_missing` 默认关闭。启用前核对 montage 和坐标，把合成电极与实际观测分开报告。

依据 Core 0.4.1 的 eeg_agent/schema.py（PreprocessArgs）和 eeg_universal.py（harmonize_raw）。

# 注释与事件分段

外部 `events_tsv` 需有 onset 和 duration 两列，时间用秒。事件标签按 trial_type、event_label、value 的顺序取首个存在的字段。检查事件区间及边界，避免窗口跨越不同状态。忽略注释 `ignore_annotations` 与指定事件文件互斥。保留窗口的 `event_block_ids` 和起止时间可帮助追溯所属区间。

依据 Core 0.4.1 的 eeg_universal.py（load_blocks、make_windows）和 eeg_agent/schema.py。


# 自动通道编号与转置的二维信号

裸 NPY、二维 NPZ 无通道名时按“通道 × 时间”读取，连续预览自动命名为 EEG1、EEG2 等。若数组实际为“时间 × 通道”，请填入完整有序的 `input_channels`。名称数量只匹配第二维时会转置，方阵需先自行确认方向。三维 NPZ 无通道名时显示 Ch1、Ch2 等。自动编号只能在本记录内标识通道，`channels_assumed` 标记会随新预处理输出保存，不能据此跨记录匹配电极。

依据 Core 0.4.1 工作台修订版的 eeg_universal.py（load_raw、window_cleaned_raw）和 eeg_agent/preview.py（_common_channels）。

# 审批修改、拒绝和过期

工作台的预处理确认页列出输入和实际参数。Agent 参数最多修改两轮，每轮修改都需再确认。拒绝后该步骤不执行。确认凭据在十分钟后失效，需重新打开待审批任务复核。目录文件、输入内容或另一个页面的审批版本发生变化时也要重新预览。请核对窗长、通道、单位和 ICA 选择。

依据 Core 0.4.1 工作台修订版的 eeg_agent/session.py（resume_run）、eeg_agent/strategies.py（_approval）及 UI 的 operations.py（Review.check）。
