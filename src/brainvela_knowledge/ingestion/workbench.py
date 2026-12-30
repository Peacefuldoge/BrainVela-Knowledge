"""Reviewed corpus allowlist and bibliographic metadata for original Chinese notes."""
from pathlib import Path

GUIDES = ("analysis.md", "datasets.md", "preprocessing.md", "quality.md", "visualization.md")
PAPERS = {
    "nolte_2004.md": ("Nolte et al. · 虚部相干", 2004, "10.1016/j.clinph.2004.04.029"),
    "vinck_2011.md": ("Vinck et al. · wPLI", 2011, "10.1016/j.neuroimage.2011.01.055"),
    "pernet_2019.md": ("Pernet et al. · EEG-BIDS", 2019, "10.1038/s41597-019-0104-8"),
    "pernet_2020.md": ("Pernet et al. · COBIDAS MEEG", 2020, "10.1038/s41593-020-00709-0"),
}


def workbench_files(directory: Path) -> list[Path]:
    """Only ship reviewed files, even if other local notes are present."""
    files = [directory / name for name in (*GUIDES, *PAPERS)]
    for path in files:
        if not path.is_file() or path.is_symlink() or not path.stat().st_size:
            raise ValueError(f"Missing or invalid workbench guide: {path.name}")
    return files


def workbench_metadata(path: Path) -> dict:
    """Call only for an allowlisted guide or verified copy."""
    if path.name in PAPERS:
        title, year, doi = PAPERS[path.name]
        return dict(source="eeg-methods", year=year, doi=doi, title=title,
                    license="MIT (summary only)")
    if path.name in GUIDES:
        return dict(source="eeg-workbench", year=2026, title=path.stem, license="MIT")
    raise ValueError(f"Unrecognised guide: {path.name}")
