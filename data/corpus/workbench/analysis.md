# Welch 功率谱密度与频率分辨率

`analyze_spectrum` 读取三维 EEG，默认最多抽 32 窗。Welch PSD 表示单位频率的功率（µV²/Hz），沿频率积分得频带功率（µV²）。`psd_estimate` 的分段长度最多约 2 秒，受实际窗长限制。250 Hz 下若每段 500 点，频点间隔为 0.5 Hz。1 秒窗约 1 Hz，低频带可能只有少数频点。频点间隔无法保证分开两个近邻峰。

依据 Core 0.4.1 的 eeg_visualization.py、eeg_agent/tools.py 及 [SciPy Welch 文档](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.welch.html)。

# 相对功率的分母频带与百分比

特征提取将各频带功率除以 `total_band` 内的积分功率，分母默认 1–45 Hz。`relative_power_alpha=0.2` 表示占比 20%。绘图按百分比显示，低采样率时绘图分母上限还受可用频率约束。特征默认频带 delta 1–4、theta 4–8、alpha 8–13、beta 13–30、gamma 30–45 Hz。自定义频带可重叠，比例之和不保证为 1。

依据 Core 0.4.1 的 eeg_agent/features.py（extract_handcrafted_features）和 eeg_visualization.py（bandpower）。

# 34 项特征和 CSV 导出

`extract_features` 按窗口 × 通道提取 14 项基础特征，每个频带另有功率、相对功率、对数功率和微分熵 4 项。默认五带共 34 项。自定义频带后请读 `feature_names` 和 `feature_units`。结果里的 `output_csv` 是表格，`features_npz` 存数组和窗口索引，`manifest_json` 记录设置和缺失统计。不同窗仍可能来自同一人，训练测试划分先按参与者分组。

依据 Core 0.4.1 的 eeg_agent/features.py、eeg_agent/tools.py（extract_features）和 docs/README_FEATURES.md。

# 微分熵与谱熵的区别

高斯微分熵 DE 依赖信号尺度，Core 以 µV 为参考，单位为 nats。零方差时检查 NaN 和缺失计数。频带 DE 默认 `band_de_method=filtered`，先双向带通再算方差，短窗可能无法滤波。psd 选项用 Welch 频带功率估计方差，两种结果需分开报告。谱熵 `spectral_entropy` 衡量归一化频点功率的分布，不能用 DE 的单位解释。

依据 Core 0.4.1 的 eeg_agent/features.py（extract_handcrafted_features）和 docs/README_FEATURES.md。

# Pearson 相关、相干和虚部相干

连接工具 `analyze_connectivity` 默认 pearson，按窗算宽带相关再平均。要看频段相干可选 coh，取归一化互谱的模，不能当作平方相干。imcoh 取带符号的虚部，矩阵反对称，交换通道会翻转符号。符号取决于通道顺序，不能据此推断因果方向。记录方法、参考、频带、抽窗和警告。

依据 Core 0.4.1 的 eeg_agent/schema.py（ConnectivityArgs）和 eeg_agent/connectivity.py（compute_connectivity）。

# PLV、PLI 和 wPLI 的权重差异

SciPy 路径中，plv 先归一化互谱相位向量，再取均值的模。pli 对互谱虚部的符号取均值后取绝对值。wpli 按虚部绝对值加权，接近零的虚部影响较小。这里计算普通加权相位滞后指数，不能替代去偏平方估计。共同信号和样本量仍需考虑，连接值本身无法证明脑区间因果。

依据 Core 0.4.1 的 eeg_agent/connectivity.py（compute_connectivity）及 [Vinck 等，2011](https://doi.org/10.1016/j.neuroimage.2011.01.055)。

# 连接分析的 SciPy 和 MNE 后端

SciPy 默认按 `segment_seconds=1` 分段，在窗、短时傅里叶片段和频带内频点上汇集观测。可选 MNE 后端使用多窗 Fourier 估计并在频率上平均，结果可能不同。记录 `estimator`、`n_observations` 和分辨率。短窗、重叠片段和少量窗可能导致估计不稳定，观测数不能直接当独立样本量。

依据 Core 0.4.1 的 eeg_agent/connectivity.py 和 [MNE-Connectivity 文档](https://mne.tools/mne-connectivity/stable/generated/mne_connectivity.spectral_connectivity_epochs.html)。


# 如何回查检索证据

证据卡中的 S1、S2 仅表示本次检索的结果顺序。展开“定位原始片段”查看文档编号 document_id 和片段编号 chunk_id。新检索结果会保存服务返回的编号和最多 400 字符的摘要，报告也会列出来源和编号。核查论文时应沿 DOI 查阅原文。知识库更新可能更换文档编号，建议为复现实验保留当时的语料清单。

依据 Core 0.4.1 工作台修订版的 eeg_agent/rag.py（RAGClient.retrieve）及 UI 的 assistant.jsx、report.py。
