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
