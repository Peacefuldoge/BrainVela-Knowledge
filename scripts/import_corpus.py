"""Batch importer for local EEG corpus directories (.md, .markdown, .txt, .pdf).

Examples:
    # Import into local SQLite bilingual BM25 + cosine store (no Docker required):
    python scripts/import_corpus.py --corpus-dir build/corpus --sqlite-path build/demo.sqlite3

    # Import into production Milvus 2.6 + BGE-M3:
    python scripts/import_corpus.py --corpus-dir build/corpus --backend milvus --embedding bge
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from brainvela_knowledge.core.config import Settings
from brainvela_knowledge.core.container import build_services
from brainvela_knowledge.ingestion.loaders import SUPPORTED_SUFFIXES
from brainvela_knowledge.ingestion.workbench import GUIDES, PAPERS, workbench_files

WORKBENCH = Path(__file__).resolve().parents[1] / "data" / "corpus" / "workbench"
_SOURCE_HINTS = {
    "mne_docs": ("mne-docs", 2026, "BSD-3-Clause"),
    "eeg_standards": ("eeg-standards", 2026, "internal-doc"),
    "papers": ("local-paper", 0, "unknown"),
}


def infer_metadata(path: Path, corpus_dir: Path, content: bytes) -> dict:
    # A user document with the same filename must not inherit a paper's DOI.
    if path.parent.name == "workbench" and path.name in (*GUIDES, *PAPERS):
        original = WORKBENCH / path.name
        if original.is_file() and original.read_bytes() == content:
            from brainvela_knowledge.ingestion.workbench import workbench_metadata
            return workbench_metadata(path)
    try:
        rel = path.relative_to(corpus_dir)
        top = rel.parts[0] if len(rel.parts) > 1 else corpus_dir.name
    except ValueError:
        top = ""
    src, year, lic = _SOURCE_HINTS.get(top, ("local-corpus", 0, "unknown"))
    return dict(source=src, year=year, license=lic, title=path.stem)


def collect_files(corpus_dir: Path, include_pdf: bool) -> list[Path]:
    if corpus_dir.resolve() == WORKBENCH.resolve():
        return workbench_files(corpus_dir)
    allowed = set(SUPPORTED_SUFFIXES) if include_pdf else (SUPPORTED_SUFFIXES - {".pdf"})
    files = sorted(
        p for p in corpus_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in allowed
    )
    for path in files:
        if path.is_symlink() or not path.resolve().is_relative_to(corpus_dir.resolve()):
            raise ValueError(f"Unexpected linked file: {path.name}")
    manifest = corpus_dir / "corpus_manifest.json"
    if manifest.exists():
        bundle = json.loads(manifest.read_text(encoding="utf-8"))
        if not isinstance(bundle, dict) or bundle.get("format") != "eeg-workbench-corpus-v1":
            raise ValueError("Unsupported corpus manifest")
        actual = {p.relative_to(corpus_dir).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in files}
        if actual != bundle.get("files"):
            raise ValueError("Files differ from the corpus manifest. Build a fresh bundle.")
    return files


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch import local EEG corpus into BrainVela Knowledge")
    parser.add_argument("--corpus-dir", type=Path, default=WORKBENCH,
                        help="Defaults to the reviewed workbench guides only")
    parser.add_argument("--backend", choices=["milvus", "local"], default="local")
    parser.add_argument("--embedding", choices=["bge", "hashing"], default="hashing")
    parser.add_argument("--dimension", type=int, help="Override BRAINVELA_RAG_EMBEDDING_DIMENSION for hashing")
    parser.add_argument("--sqlite-path", type=Path, help="Override BRAINVELA_RAG_SQLITE_PATH")
    parser.add_argument("--collection", help="Override BRAINVELA_RAG_MILVUS_COLLECTION")
    parser.add_argument("--source", default=None, help="Override inferred source label")
    parser.add_argument("--include-pdf", action="store_true", help="Also parse PDFs (requires PyMuPDF)")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    try:
        files = collect_files(args.corpus_dir, include_pdf=args.include_pdf)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.limit is not None:
        if args.limit < 1:
            parser.error("--limit must be positive")
        files = files[:args.limit]
    if not files:
        parser.error("No supported documents found in the selected corpus")

    if args.dry_run:
        print(json.dumps({
            "dry_run": True,
            "count": len(files),
            "files": [str(f) for f in files],
        }, ensure_ascii=False, indent=2))
        return

    overrides = {
        "embedding_dimension": 1024 if args.embedding == "bge" else args.dimension,
        "sqlite_path": args.sqlite_path,
        "milvus_collection": args.collection,
    }
    settings = Settings(
        vector_backend=args.backend,
        embedding_provider=args.embedding,
        **{key: value for key, value in overrides.items() if value is not None},
    )
    services = build_services(settings)

    summary = {"indexed": [], "failed": [], "total_chunks": 0}
    for path in files:
        try:
            content = path.read_bytes()
            metadata = infer_metadata(path, args.corpus_dir, content)
            if args.source:
                metadata["source"] = args.source
            info = services.indexing.index_bytes(
                filename=path.name, content=content, force=args.force, **metadata,
            )
            summary["indexed"].append({
                "file": path.name,
                "source": info.source,
                "doi": info.doi,
                "document_id": info.document_id,
                "status": info.status,
                "chunk_count": info.chunk_count,
            })
            summary["total_chunks"] += info.chunk_count
        except Exception as exc:
            summary["failed"].append({"file": path.name, "error": f"{type(exc).__name__}: {exc}"})

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if summary["failed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
