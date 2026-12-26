# EEG Preprocessing & Reporting Standards (Bilingual / 中英双语规范)

## 1. 信号加载与物理单位校验 (Loading & Physical Units)
- 支持原始格式：EDF, BDF, EEGLAB (`.set`), BrainVision (`.vhdr`), FIF (`.fif`), CNT (`.cnt`), NPY/NPZ/MAT。
- 必须显式记录采样率 (`sfreq`, Hz)、通道名称与参考电极配置（如 Cz、双侧乳突或在线平均参考）。
- 物理单位统一转换为微伏 (`µV`) 用于报告与特征计算；严禁在缺乏缩放依据时静默混合 `V` / `mV` / `µV`。

## 2. 滤波与重采样 (Filtering & Resampling)
- 工频陷波 (`notch_filter`)：按采集地区选择 `50 Hz`（中国/欧洲）或 `60 Hz`（北美）及其谐波。
- 带通滤波 (`bandpass_filter`)：静息态与抑郁/精神疾病常用 `0.5–45 Hz` 或 `1–45 Hz`；若运行 ICA，通常建议先使用 `1 Hz` 高通副本拟合 ICA 解混矩阵，再将该权重应用到 `0.5 Hz` 或目标频段数据上以减少慢漂移干扰。
- 重采样 (`resample`)：目标采样率（如 `250 Hz`）必须大于等于带通上限的 2.5–3 倍（满足 Nyquist 并留足过渡带）。禁止先降采样再对已混叠高频做带通。

## 3. 坏导检测、插值与重参考 (Bad Channels, Interpolation & Referencing)
- 坏导检测准则：平坦导联（方差接近 0）、极端幅值、非有限值（NaN/Inf）、持续工频噪声或与邻近导联低相关（PREP pipeline 思想）。
- 坏导插值 (`interpolate_bads`)：应基于真实电极坐标（如 `standard_1020` / `standard_1005`）执行球面样条插值；禁止静默伪造不存在的虚拟物理导联。
- 公共平均参考 (`CAR` / `set_eeg_reference('average')`) 必须在剔除或插值坏导之后执行，避免坏导噪声污染全部通道。

## 4. ICA 伪迹去除 (ICA Artifact Removal)
- 常用算法：FastICA / Infomax / Extended-Infomax / Picard。
- 若存在真实 EOG/ECG 参考通道，优先使用 `find_bads_eog` / `find_bads_ecg` 自动标记并结合人工/质量指标复核。
- 若无真实 EOG 通道，仅在明确标注为 `proxy` 模式时使用额叶通道代理，且必须在输出元数据中显式记录剔除成分索引与理由，不得隐式宣称等价于真实 EOG 标定。
- 常见需报告的 ICA 元数据：算法名称、拟合高通频率、有效成分数、被剔除成分数量与编号。

## 5. 分窗与质量控制 (Windowing & Paired Quality Control)
- 静息态分窗常用 `1 s`–`4 s` 窗长，明确记录重叠率 (`stride`) 与保留窗比例 (`min_keep_fraction`)。
- 预处理前后配对质控（Paired QC）：必须在相同的物理通道与保留时间窗上对比滤波前后工频比、极值比例、RMS、SNR 指标，防止因丢弃高噪声窗带来的幸存者偏差（survivorship bias）。

## 6. 必备报告清单 (COBIDAS-MEEG & BIDS-EEG Reporting Checklist)
- 数据集来源、受试者数量、睁眼/闭眼状态 (`EO`/`EC`)、通道数与蒙太奇名称。
- 原始采样率、目标采样率、滤波类型/阶数/截止频率与陷波频率。
- 坏导检测阈值、平均剔除/插值通道数与参考方案。
- ICA 算法与剔除规则、分窗参数、窗剔除比例及受试者级数据划分（防止数据泄漏）。
- 功能连接指标（`pearson`, `coh`, `imcoh`, `plv`, `pli`, `wpli`）必须明确频带定义、窗口长度与统计描述口径。
