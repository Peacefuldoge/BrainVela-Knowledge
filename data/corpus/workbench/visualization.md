# 全部 17 种图与 HTML 报告

`visualize_eeg` 接收窗口 EEG 的 source、图种 plots 和抽窗上限 max_windows。default 选常用图，all 请求全部 17 种，也可用逗号分隔标识，如 `traces,psd,channel_qc,fc_heatmap`。核对 `generated_figures` 和 `skipped_plots`。部分图失败时仍可查看成功的 PNG。分享 `report_html` 时保留相对路径下的图片，并复查身份信息。

依据 Core 0.4.1 的 eeg_agent/tools.py（visualize_eeg）和 eeg_visualization.py（PLOTS、choose_plots）。

# 波形叠加与堆叠图

`traces` 在同一坐标叠加选中窗口的通道波形，横轴为窗内秒数，纵轴为 µV。`stacked_traces` 给每条曲线加垂直偏移以减少遮挡，不应把通道间距当成真实电压差。静态图默认至多展示 12 路。回到原始时间先核实窗口时间戳。缺少时间字段时，读取器根据窗序及长度估算，无法还原重叠和剔除的间隔。

依据 Core 0.4.1 的 eeg_visualization.py（read_npz、plot_record）。

# PSD、FFT 和时频图

`psd` 将抽中窗口和通道的 Welch 功率谱密度平均后转换为 dB，参考 1 µV²/Hz。`fft` 展示单边幅度谱的均值，单位 µV。两条纵轴不能直接比较。`spectrogram` 在所选窗的第一个通道上画时频图，横轴是窗内秒数，纵轴 Hz，颜色为功率谱密度的 dB 值。局部亮区需结合该通道波形复核。

依据 Core 0.4.1 的 eeg_visualization.py（plot_record、psd_estimate）。

# 频带功率地形图没有电极坐标

`bandpower` 汇总频带相对功率，`bandpower_time` 按原始窗口索引显示趋势，`bandpower_map` 优先显示 Alpha 相对功率分布。先核实 `channel_positions_xyz` 或可匹配的标准电极名。可用位置少于 4 个时静态地形图提示不可用，坐标共线等问题也可能让插值失败。不要把示意圆形布局当头皮位置。

依据 Core 0.4.1 的 eeg_visualization.py（_montage_xy、_topomap、plot_record）。

# 连接热图与新算的 wPLI 矩阵

静态 `fc_heatmap` 优先使用窗口 EEG 中可用的预存 fc，常规预处理保存 Pearson。缺失或无效时从波形算相关。默认按抽中窗口平均、对称化并清零对角线。绘图不会自动读取另一次分析的 wPLI。要看加权相位滞后结果，查 `analyze_connectivity` 返回的 `matrix_npz` 与 `manifest_json`，核对方法和频带。对称化会丢失 imcoh 的符号信息。

依据 Core 0.4.1 的 eeg_visualization.py（fc_matrix）和 eeg_agent/tools.py（analyze_connectivity）。

# 连接圆图、网络图、节点强度与分布

`fc_circle` 用环形布局，`fc_network` 优先使用电极位置，坐标不全时改用圆形排列。默认按绝对值显示最多 35 条边，没画出的边仍可能有数值。`fc_strength` 显示节点与其余通道连接绝对值的均值，`fc_distribution` 统计不重复通道对的有符号值。比较时固定方法、通道集合、色标和边数。

依据 Core 0.4.1 的 eeg_visualization.py（_network、_fc_circle、plot_record）。

# RMS 和通道质控图

`rms` 看窗口与通道均方根幅度的分布，`rms_time` 看各窗跨通道平均 RMS 随起始时间的变化，单位 µV。`channel_qc` 按通道显示 RMS 和峰峰值箱线图，`qc_summary` 汇总质量信息。绘制这些图不会运行快速质控。需筛查阈值时单独调用 `assess_eeg_quality`，需前后配对时查看 `compare_eeg_quality`。

依据 Core 0.4.1 的 eeg_visualization.py（_qc_numbers、plot_record）和 eeg_agent/tools.py。

# 交互波形抽点和单窗矩阵

`signal_preview` 默认每通道最多显示 1000 个波形点。放大或平移会重新读取可见时段的原始采样点。需要抽点时保留首尾，点数允许时也保留各选中通道的最高和最低点，局部次峰可能漏掉。游标按实际时刻定位。峰峰值、频谱和连接仍按所选完整片段计算。交互连接矩阵按当前窗的波形重算 Pearson，`stored_check` 单列已保存矩阵的形状和数值检查。平坦通道相关无定义，填零不能解释为无关联。趋势来自抽中的窗口，缺时间戳时不要推断原始记录时间。

依据 Core 0.4.1 工作台修订版的 eeg_agent/preview.py（signal_preview、_fc_check）。

# 压缩 NPZ 过大与预览限制

先看解压后的体积和单窗大小。工作台修订版默认预览上限为 512 MiB，同时检查文件大小和全部成员的展开体积。交互预览与跨记录对比只保留选中的 data 和 fc 窗口，压缩流仍需解压校验。图表报告等离线工具可能整体读取数据。减少 max_windows 无法绕过文件体积检查。超限时请分段导出新的副本，保留通道、单位、采样率和时间索引。交互地形位置仅在文件给出完整有效坐标时提供。

依据 Core 0.4.1 工作台修订版的 eeg_agent/preview.py（inspect_numeric、_windowed、_positions）和 eeg_visualization.py。


# 高采样率频谱的显示频点

交互 Welch 功率谱最多传输 2048 个频点。频点很多时，保留每个所选通道在 45 Hz 以内和全频范围的真实峰值，再用剩余名额补充频点。游标读数对应实际保留的频率，横轴间隔可能不均匀。切换全部频率时，峰值的位置可能改变。频带积分使用完整频点。

依据 Core 0.4.1 工作台修订版的 eeg_agent/preview.py（_display_bins、_powers）及 UI 的 signals.jsx（Spectrum）。

# 固定视图与并排查看

固定视图会记录文件指纹、窗口、通道和显示参数。重新打开或导出时需能读取原文件且内容未变。并排查看时先核对通道、单位、窗长、参考方式和频段。共用纵轴有利于检查相对幅度，无法保证采集条件一致。保存 PNG 或导出离线报告前，核对选中的图层和窗口。

依据 Core 0.4.1 工作台修订版的 eeg_agent/preview.py（signal_preview）及 UI 的 workbench.py、views.py 和 compare.jsx。

# transform_eeg 原始连续信号、分窗 NPZ 与未标定 TXT 计数

11 种单通道变换可直接处理未分段的原始记录。`visualize_eeg` 提供 17 种窗口图。`channel` 默认首个 EEG 通道。连续记录用 `window=0`，分窗 API 窗号从 0 起。`start_sec` 从记录或当前窗开头计秒，默认 `duration_sec=2`，不跨窗。默认不去趋势。三列 TXT（`*_still.txt`）没有采样率和标定，用 `start_sample=0`、`sample_count=1000` 取计数，界面从 1 编号。默认减均值，频率单位为周期/采样点。片段限 32 至 65536 点，模态分解及 HHT 最多 16384 点。

依据 Core 0.4.2 的 eeg_agent/schema.py 和 transforms.py。

# FFT 补零和频率分辨率、STFT 窗长与重叠

`transform_eeg` 的快速傅里叶变换 FFT 默认用矩形窗。电压信号的单边振幅谱为 µV，功率谱密度为 µV²/Hz。读取相位前检查 `phase_valid`。FFT 和 STFT 的 `n_fft=0` 跟随实际窗长，补零只加密频点，无法提高真实频率分辨率。想看振荡出现的时段，用短时傅里叶变换 STFT。默认 Hann 窗，`window_seconds=0.5`、`overlap=0.75`，只算完整窗。末尾未纳入点数见 `unused_samples`。未标定计数用 `window_samples`，默认 128 点。

依据 Core 0.4.2 的 eeg_agent/transform_spectral.py 和 docs/transform-spectral.zh-CN.md。

# CWT 与 Morlet 小波时频图的颜色和边缘效应

`transform_eeg` 的连续小波变换 CWT 默认采用 `cmor1.5-1.0`。Morlet 的周期数 `cycles` 默认 6，增大可改善频率区分，时间定位会变粗。电压信号按 `fmin_hz` 到 `fmax_hz` 线性取点，`n_freqs` 默认 48。默认下限 2 Hz，上限取 45 Hz 和采样率的 0.4 倍中较小者。未标定计数用 `fmin_cps` 和 `fmax_cps`。颜色表示复系数模平方，不能按功率谱密度积分。若两端的 `edge_margin_s` 范围重叠，试着延长片段或提高最低频率。

依据 Core 0.4.2 的 eeg_agent/transform_spectral.py 和 docs/transform-spectral.zh-CN.md。

# DWT 离散小波与 WPD 小波包的层数、节点和重构

`transform_eeg` 的 DWT、WPD 默认用 `wavelet=db4`、`mode=periodization`。`level=0` 自动取最高可用层数与 4 的较小值，手动最多 8 层且受小波基和片段长度限制。DWT 分别重构近似分量和各层细节。WPD 的末层节点按频率从低到高排序，`node_index` 从 0 开始，默认 `-1` 自动选系数能量最大的节点。单节点重构只保留该部分，完整重构使用全部系数。各频带边界是标称值。对称延拓或长度无法整分时，边界系数可能改变能量总和。

依据 Core 0.4.2 的 eeg_agent/transform_spectral.py 和 docs/transform-spectral.zh-CN.md。

# EMD、EEMD 与 CEEMDAN 的加噪、IMF 和残差

`transform_eeg` 的经验模态分解 EMD 提取本征模态函数（IMF）和残差。默认 `max_imfs=5`、`max_siftings=50`。EEMD 按输入标准差设置噪声强度，再对多次分解的同阶 IMF 求平均。CEEMDAN 逐阶自适应加噪。两种集合方法默认 `noise_ratio=0.05`、`trials=8`、`seed=42`。片段限 32 至 16384 点，集合次数乘以点数不超过 262144。各 IMF 加残差可重建分析片段。模态可能混叠，重建误差小不能证明各分量独立，分量能量之和也未必等于输入能量。

依据 Core 0.4.2 的 eeg_agent/transform_emd.py 和 docs/transform-emd.zh-CN.md。

# Hilbert 包络、HHT 瞬时频率的零值与边际谱

`transform_eeg` 的 Hilbert 适合查看窄带信号的包络和展开相位。希尔伯特–黄变换 HHT 默认 `decomposition=emd`，逐个 IMF 分析，残差不入谱。先看 `frequency_valid`，标记为 0 时瞬时频率数组中的零仅占位。端点、低幅及其邻域、负频和超出奈奎斯特范围的点会被剔除。默认 `min_amplitude_ratio=0.001`，`frequency_bins=64`。电压信号的边际谱按频率箱累计有效包络的时间积分，单位 µV·s，不能当作功率谱密度。

依据 Core 0.4.2 的 eeg_agent/transform_emd.py 和 docs/transform-emd.zh-CN.md。

# compare_transforms 变换结果对照、差值与导出

把两次 `transform_eeg` 的 `transform_ref` 分别传给 `compare_transforms` 的 `left` 和 `right`。方法、采样率、点数、去趋势、变换版本及方法参数一致时，数值差为右减左（B − A）。条件不同时分别列读数。起点不同不会自动对齐事件。未标定计数不能和电压直接对照。工作台变换报告包内 `primary.csv` 只含主图数值，`transform.json` 记录参数和校验值，`coefficients.npz` 含完整数组与分析片段。分享前核对授权及记录标识。

依据 Core 0.4.2 的 eeg_agent/transform_compare.py、transforms.py 和 UI 的 eeg_agent_ui/outputs.py。
