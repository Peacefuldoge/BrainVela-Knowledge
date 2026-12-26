"""Build the first-batch real EEG corpus under data/corpus/ from local authoritative sources.

Sources:
1. Installed MNE-Python API docs (signatures + docstrings extracted directly from mne).
2. EEG-Agent-Core preprocessing/QC/feature/visualization specifications + bilingual standards guide.
3. Local peer-reviewed plain-text papers & project research notes (plus a catalog of local PDFs).
"""
from __future__ import annotations

import inspect
import json
import shutil
from pathlib import Path

RAG_ROOT = Path(__file__).resolve().parents[1]
CORPUS_DIR = RAG_ROOT / "data" / "corpus"
CORE_ROOT = Path(r"c:\Users\student\Work\EEG-Agent-Core")
DOCS_ROOT = Path(r"D:\ZZZ\Document")


def _format_api_entry(label: str, obj) -> str:
    try:
        sig = str(inspect.signature(obj))
    except (TypeError, ValueError):
        sig = "(...)"
    doc = inspect.getdoc(obj) or ""
    # Keep docstring concise and high-signal (parameters & notes without giant Sphinx RST bloat).
    lines = doc.splitlines()
    trimmed = "\n".join(lines[:95]).strip()
    return f"## {label}\n\n```python\n{label}{sig}\n```\n\n{trimmed}\n"


def build_mne_docs(out_dir: Path) -> list[str]:
    import mne

    out_dir.mkdir(parents=True, exist_ok=True)
    created: list[str] = []
    groups = {
        "mne_preprocessing_filters_reference.md": (
            f"# MNE-Python {mne.__version__} Preprocessing & Filtering API Reference",
            [
                ("mne.io.BaseRaw.filter", mne.io.BaseRaw.filter),
                ("mne.io.BaseRaw.notch_filter", mne.io.BaseRaw.notch_filter),
                ("mne.io.BaseRaw.resample", mne.io.BaseRaw.resample),
                ("mne.io.BaseRaw.set_eeg_reference", mne.io.BaseRaw.set_eeg_reference),
                ("mne.io.BaseRaw.interpolate_bads", mne.io.BaseRaw.interpolate_bads),
            ],
        ),
        "mne_ica_artifacts.md": (
            f"# MNE-Python {mne.__version__} ICA & Artifact Removal API Reference",
            [
                ("mne.preprocessing.ICA", mne.preprocessing.ICA),
                ("mne.preprocessing.ICA.fit", mne.preprocessing.ICA.fit),
                ("mne.preprocessing.ICA.find_bads_eog", mne.preprocessing.ICA.find_bads_eog),
                ("mne.preprocessing.ICA.find_bads_ecg", mne.preprocessing.ICA.find_bads_ecg),
                ("mne.preprocessing.find_eog_events", mne.preprocessing.find_eog_events),
                ("mne.preprocessing.find_ecg_events", mne.preprocessing.find_ecg_events),
                ("mne.preprocessing.create_eog_epochs", mne.preprocessing.create_eog_epochs),
            ],
        ),
        "mne_io_and_montage.md": (
            f"# MNE-Python {mne.__version__} Data I/O & Montage API Reference",
            [
                ("mne.io.read_raw_edf", mne.io.read_raw_edf),
                ("mne.io.read_raw_bdf", mne.io.read_raw_bdf),
                ("mne.io.read_raw_eeglab", mne.io.read_raw_eeglab),
                ("mne.io.read_raw_brainvision", mne.io.read_raw_brainvision),
                ("mne.io.read_raw_fif", mne.io.read_raw_fif),
                ("mne.channels.make_standard_montage", mne.channels.make_standard_montage),
            ],
        ),
        "mne_spectral_and_epochs.md": (
            f"# MNE-Python {mne.__version__} Spectral Analysis & Epochs API Reference",
            [
                ("mne.io.BaseRaw.compute_psd", mne.io.BaseRaw.compute_psd),
                ("mne.time_frequency.psd_array_welch", mne.time_frequency.psd_array_welch),
                ("mne.Epochs", mne.Epochs),
            ],
        ),
    }
    for filename, (title, entries) in groups.items():
        body = [title, "", f"Source: Installed `mne` package v{mne.__version__} docstrings.", ""]
        for label, obj in entries:
            body.append(_format_api_entry(label, obj))
        dest = out_dir / filename
        dest.write_text("\n".join(body), encoding="utf-8")
        created.append(str(dest))
    return created


def build_eeg_standards(out_dir: Path) -> list[str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    created: list[str] = []

    core_docs = [
        ("README_V040.md", "core_v040_qc_and_guardrails.md"),
        ("README_QC_METADATA.md", "core_v041_paired_qc_metadata.md"),
        ("README_FEATURES.md", "core_handcrafted_features_34.md"),
        ("compare_signal_quality.md", "core_signal_quality_comparison.md"),
        ("docs/visualization.zh-CN.md", "core_visualization_guide_zh.md"),
    ]
    for rel_src, dst_name in core_docs:
        src = CORE_ROOT / rel_src
        if src.is_file():
            dst = out_dir / dst_name
            shutil.copyfile(src, dst)
            created.append(str(dst))

    guide = """# EEG Preprocessing & Reporting Standards (Bilingual / 中英双语规范)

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
"""
    guide_path = out_dir / "eeg_preprocessing_guidelines_zh_en.md"
    guide_path.write_text(guide, encoding="utf-8")
    created.append(str(guide_path))
    return created


def build_papers_and_catalog(out_dir: Path) -> tuple[list[str], int]:
    out_dir.mkdir(parents=True, exist_ok=True)
    created: list[str] = []

    # Real plain-text peer-reviewed paper in D:\ZZZ\Document\paper
    paper_dir = DOCS_ROOT / "paper"
    txt_paper = paper_dir / "ALL-0467_Symptom_dimensions_of_resting_state_electroencephalographic_functional_connectivity_in_autism_fulltext.txt"
    if txt_paper.is_file():
        dst = out_dir / txt_paper.name
        shutil.copyfile(txt_paper, dst)
        created.append(str(dst))

    # Real T2S-SSL research notes
    t2s_doc = DOCS_ROOT / "T2S-SSL_DOC" / "README.md"
    if t2s_doc.is_file():
        dst = out_dir / "T2S_SSL_DOC_README.md"
        shutil.copyfile(t2s_doc, dst)
        created.append(str(dst))

    # Catalog all local PDFs so users can ingest them in one command once PyMuPDF is installed.
    catalog = []
    if paper_dir.is_dir():
        for path in sorted(paper_dir.iterdir()):
            if path.is_file() and path.suffix.lower() in {".pdf", ".txt", ".md"}:
                catalog.append({
                    "filename": path.name,
                    "path": str(path),
                    "size_bytes": path.stat().st_size,
                    "ext": path.suffix.lower(),
                })
    catalog_path = CORPUS_DIR / "paper_catalog.json"
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    return created, len(catalog)


def main() -> None:
    mne_files = build_mne_docs(CORPUS_DIR / "mne_docs")
    std_files = build_eeg_standards(CORPUS_DIR / "eeg_standards")
    paper_files, pdf_count = build_papers_and_catalog(CORPUS_DIR / "papers")
    print(json.dumps({
        "corpus_dir": str(CORPUS_DIR),
        "mne_docs": len(mne_files),
        "eeg_standards": len(std_files),
        "papers_text": len(paper_files),
        "paper_catalog_total": pdf_count,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
