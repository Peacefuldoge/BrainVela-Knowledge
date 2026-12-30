"""Build a portable workbench corpus. Other reference exports are explicitly opt-in."""
from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from brainvela_knowledge.ingestion.workbench import workbench_files

RAG_ROOT = Path(__file__).resolve().parents[1]


def build_workbench(source: Path, dest: Path) -> list[Path]:
    files = workbench_files(source)
    dest.mkdir(parents=True, exist_ok=False)
    return [shutil.copyfile(path, dest / path.name) for path in files]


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


def build_eeg_standards(core_root: Path, out_dir: Path) -> list[Path]:
    """Export known Core documentation only. Do not scan user directories."""
    sources = {
        "README_V040.md": "core_v040_qc_and_guardrails.md",
        "README_QC_METADATA.md": "core_v041_paired_qc_metadata.md",
        "README_FEATURES.md": "core_handcrafted_features_34.md",
        "compare_signal_quality.md": "core_signal_quality_comparison.md",
        "visualization.zh-CN.md": "core_visualization_guide_zh.md",
    }
    out_dir.mkdir(parents=True, exist_ok=False)
    created = []
    for name, dest in sources.items():
        src = core_root / "docs" / name
        if not src.is_file():
            src = core_root / name  # Older Core checkouts.
        if not src.resolve(strict=True).is_relative_to(core_root.resolve()):
            raise ValueError(f"Core document outside checkout: {name}")
        created.append(shutil.copyfile(src, out_dir / dest))
    return created


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("build/corpus"),
                        help="A new directory. Existing directories are never overwritten.")
    parser.add_argument("--core-root", type=Path, help="Also copy five Core reference documents")
    parser.add_argument("--include-mne", action="store_true", help="Also export installed MNE docs")
    args = parser.parse_args()
    output = args.output_dir
    try:
        output.mkdir(parents=True, exist_ok=False)
        files = build_workbench(RAG_ROOT / "data/corpus/workbench", output / "workbench")
        if args.core_root:
            files.extend(build_eeg_standards(args.core_root, output / "eeg_standards"))
        if args.include_mne:
            files.extend(Path(p) for p in build_mne_docs(output / "mne_docs"))
    except (OSError, ValueError, ImportError) as exc:
        parser.error(str(exc))
    manifest = {
        "format": "eeg-workbench-corpus-v1",
        "files": {
            path.relative_to(output).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in files
        },
    }
    data = json.dumps(manifest, ensure_ascii=False, indent=2)
    (output / "corpus_manifest.json").write_text(data + "\n", encoding="utf-8")
    print(data)


if __name__ == "__main__":
    main()
