"""Batch importer for local EEG corpus directories (.md, .markdown, .txt, .pdf).

Examples:
    # Import into local SQLite bilingual BM25 + cosine store (no Docker required):
    python scripts/import_corpus.py --corpus-dir data/corpus --backend local --embedding hashing

    # Import into production Milvus 2.6 + BGE-M3:
    python scripts/import_corpus.py --corpus-dir data/corpus --backend milvus --embedding bge
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RAG_ROOT = Path(__file__).resolve().parents[1]
if str(RAG_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(RAG_ROOT / "src"))

from eeg_agent_rag.core.config import Settings
from eeg_agent_rag.core.container import build_services
from eeg_agent_rag.ingestion.loaders import SUPPORTED_SUFFIXES

_SOURCE_HINTS = {
    "mne_docs": ("mne-docs", 2026, "BSD-3-Clause"),
    "eeg_standards": ("eeg-standards", 2026, "internal-doc"),
    "papers": ("local-paper", 2025, "research-paper"),
}


def infer_metadata(path: Path, corpus_dir: Path, default_source: str | None) -> tuple[str, int, str]:
    try:
        rel = path.relative_to(corpus_dir)
        top = rel.parts[0] if len(rel.parts) > 1 else ""
    except ValueError:
        top = ""
    src, year, lic = _SOURCE_HINTS.get(top, ("local-corpus", 2026, "unknown"))
    if default_source:
        src = default_source
    return src, year, lic


def collect_files(corpus_dir: Path, include_pdf: bool) -> list[Path]:
    allowed = set(SUPPORTED_SUFFIXES) if include_pdf else (SUPPORTED_SUFFIXES - {".pdf"})
    return sorted(
        p for p in corpus_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in allowed
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch import local EEG corpus into EEG-Agent-RAG")
    parser.add_argument("--corpus-dir", type=Path, default=Path("data/corpus"))
    parser.add_argument("--backend", choices=["milvus", "local"], default="local")
    parser.add_argument("--embedding", choices=["bge", "hashing"], default="hashing")
    parser.add_argument("--dimension", type=int, default=256)
    parser.add_argument("--sqlite-path", type=Path, default=Path("data/rag.sqlite3"))
    parser.add_argument("--collection", default="eeg_rag_v1")
    parser.add_argument("--source", default=None, help="Override inferred source label")
    parser.add_argument("--include-pdf", action="store_true", help="Also parse PDFs (requires PyMuPDF)")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    files = collect_files(args.corpus_dir, include_pdf=args.include_pdf)
    if args.limit is not None:
        files = files[:args.limit]

    if args.dry_run:
        print(json.dumps({
            "dry_run": True,
            "count": len(files),
            "files": [str(f) for f in files],
        }, ensure_ascii=False, indent=2))
        return

    dim = 1024 if args.embedding == "bge" else args.dimension
    settings = Settings(
        vector_backend=args.backend,
        embedding_provider=args.embedding,
        embedding_dimension=dim,
        sqlite_path=args.sqlite_path,
        milvus_collection=args.collection,
    )
    services = build_services(settings)

    summary = {"indexed": [], "failed": [], "total_chunks": 0}
    for path in files:
        source, year, lic = infer_metadata(path, args.corpus_dir, args.source)
        try:
            info = services.indexing.index_bytes(
                filename=path.name,
                content=path.read_bytes(),
                source=source,
                year=year,
                license=lic,
                force=args.force,
                title=path.stem,
            )
            summary["indexed"].append({
                "file": path.name,
                "source": source,
                "document_id": info.document_id,
                "status": info.status,
                "chunk_count": info.chunk_count,
            })
            summary["total_chunks"] += info.chunk_count
        except Exception as exc:
            summary["failed"].append({"file": path.name, "error": f"{type(exc).__name__}: {exc}"})

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if summary["failed"] and not summary["indexed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
