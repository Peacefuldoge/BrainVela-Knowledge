# Verification history

## BrainVela Knowledge v0.6.0

Run `python -m pytest -q` and `ruff check src tests` after installing `.[dev]`. The migration tests exercise both import paths, legacy and current module launchers, environment precedence, API branding and guide availability. To check an installed wheel outside the source tree, run `brainvela-knowledge --help`, `brainvela-rag --help` and `eeg-rag --help`.

## Offline workbench (2026-12-29)

The [workbench guide](docs/workbench-corpus.zh-CN.md) describes both
`brainvela-studio --local-rag` and the separate index build, evaluation and HTTP
commands. The index contains nine Markdown documents, with 48 sections from five
project guides and four summaries of published methods. These runs used SQLite,
1024-dimensional hashing, the built-in Chinese tokenizer, 1000-character chunks,
150 characters of overlap and no reranker.

### Fixed questions

Each of the [52 Chinese questions](data/sample/workbench_eval.jsonl) has one
target section. On the revised corpus, hybrid and sparse ranked the section
about a failure beyond the first ten batch entries second. The remaining
51 targets ranked first in both modes.

| Local mode | Target first | Target in top 3 | MRR@3 | nDCG@3 |
| --- | ---: | ---: | ---: | ---: |
| Hybrid | 51 / 52 | 52 / 52 | 0.99038 | 0.99290 |
| Sparse | 51 / 52 | 52 / 52 | 0.99038 | 0.99290 |
| Dense hashing | 48 / 52 | 52 / 52 | 0.96154 | 0.97161 |

### Separate check using alternative phrasings

Eight [additional questions](data/sample/workbench_paraphrase_eval.jsonl)
and their target sections were selected before the first search. The first
pass ranked split FIF fourth and interruption recovery sixth. The latter
question about restarting a directory job also matched general batch guidance.
After clarifying the two sections in [datasets.md](data/corpus/workbench/datasets.md),
we reran the same questions with the original labels. The source file prefixes
below are the first 12 hexadecimal characters of its SHA-256 in these runs.

| Hybrid run | datasets.md | Target first | Target in top 3 | MRR@3 | nDCG@3 |
| --- | --- | ---: | ---: | ---: | ---: |
| Initial | `6411e0d1f082` | 6 / 8 | 6 / 8 | 0.750 | 0.750 |
| After clarification | `742d42538144` | 8 / 8 | 8 / 8 | 1.000 | 1.000 |

Both the temporary HTTP service and a fresh CLI-built index produced these
rankings. The second pass measures the effect of editing the guides for known
queries. These small regression sets do not estimate accuracy on unseen questions.

### Integration checks

The full RAG suite passed (58 tests). Ruff checked src, tests and the three
corpus scripts. A loopback Uvicorn service was started through the UI launcher's
service context. Core's RAGClient returned 24 citations for the eight questions.
Each `document_id` and `chunk_id` matched the corresponding file hash and section
position. A separate DOI lookup, an unmatched query, HTTP 401 without the key,
normal shutdown, restoration of the prior UI settings and removal of the
temporary index were also checked. This run did not exercise Milvus, BGE,
reranker inference, a model server or participant files.

## Earlier verification (2026-10-26)

- Source code successfully parsed/compiled with Python 3.13.5.
- `PYTHONPATH=src pytest -q`: **18 passed** (offline mock-backed tests).
- A complete smoke workflow was exercised using a fake vector store: PDF/text parsing,
  deduplicating indexer, retry after failed batch, metadata filtering, REST API auth,
  citation output and SSE streaming.
- A pymilvus call-shape test checks hybrid requests (Dense, raw-text BM25, filters, RRF).
- Live Milvus Standalone, actual BGE model download/inference, Qwen3 vLLM completion,
  external PubMed HTTP calls, and Docker image building **were not run** because this
  packaging environment has no outbound PyPI/network access or Milvus service.
- `uv.lock` is intentionally absent. Generate it in a networked WSL2 environment with
  `uv sync --extra dev --extra models`, inspect, then commit if desired.

Known limitations and production hardening items are documented in `docs/architecture.md`.
