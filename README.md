<p align="center"><a href="https://github.com/Peacefuldoge/BrainVela-Core">Core</a> · <a href="https://github.com/Peacefuldoge/BrainVela-Studio">Studio</a> · <strong>Knowledge</strong></p>

<p align="center">
  <a href="docs/brand/banner.svg"><img src="docs/brand/banner.svg" width="100%" alt="BrainVela Knowledge · Read the signal. Trace the evidence."></a>
</p>
<p align="center">
  <a href="https://github.com/Peacefuldoge/BrainVela-Knowledge/releases/tag/v0.6.0"><img src="https://img.shields.io/badge/Knowledge-v0.6.0-126c74?style=flat-square" alt="Knowledge v0.6.0"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.11–3.13-35659a?style=flat-square" alt="Python 3.11–3.13"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MPL--2.0-516078?style=flat-square" alt="MPL 2.0"></a>
</p>

<h1 align="center">BrainVela Knowledge · 从分析问题追溯到引用片段</h1>

想核对预处理参数，或了解某种连接指标的适用条件？在 Studio 里检索指南和方法摘要，展开引用查看出处。需要检索自己的文献时，可以单独部署混合检索服务。

<p align="center">
  <a href="https://github.com/Peacefuldoge/BrainVela-Knowledge/releases/download/v0.6.0/brainvela_knowledge-0.6.0-py3-none-any.whl"><strong>下载 Python 安装包</strong></a> · <a href="https://github.com/Peacefuldoge/BrainVela-Knowledge/releases/tag/v0.6.0">版本说明</a> · <a href="#local">本地体验</a> · <a href="#deploy">独立部署</a> · <a href="#evaluate">检索评测</a> · <a href="docs/workbench-corpus.zh-CN.md">建库指南</a>
</p>

<a name="local"></a>

## 用内置知识库查一条证据

准备 Python 3.11–3.13、Git、pip 和 venv。首次安装需要联网。已有配套组件时，在 Core 目录运行最后一行即可。

```bash
git clone https://github.com/Peacefuldoge/BrainVela-Core.git
cd BrainVela-Core
python -m brainvela
```

1. 打开工作台的 **知识库**，点击 **检查连接**。
2. 选择 **Vinck 的 wPLI 文章**，点击 **检索证据**。
3. 展开 **定位原始片段**，核对文档编号、片段编号和 DOI。检索结果指向已收录的摘要，引用前请核对论文原文。

<p align="center">
  <a href="docs/citations.png"><img src="docs/citations.png" width="355" alt="Studio 中的检索结果与引用定位。"></a><br>
  <em>Studio 中的检索结果与引用定位。</em>
</p>

## 选择运行方式

| 需求 | 运行方式 | 数据与依赖 |
| --- | --- | --- |
| 查询内置指南与方法摘要 | 从 Core 启动，或在已安装的 Studio 中运行 `brainvela-studio --local-rag` | 5 份指南、4 份摘要。本地临时索引随正常退出清理，检索无需 Docker、模型权重或 LLM |
| 导入自己的 PDF、Markdown 或 TXT | [部署独立服务](#deploy) | SQLite 管理文档，Milvus 提供向量与 BM25 检索，可选重排与模型生成 |

**v0.6.0** 新增批次交接指南。试问“批次交接摘要会包含文件名和报错吗？”或“如何重试失败和待处理的文件？”。重启本地工作台即可载入新版指南。

### 从 EEG-Agent-RAG 迁移

- 新包 `brainvela-knowledge` 提供 `brainvela-knowledge` 和 `brainvela-rag` 命令。安装后可用 `python -m brainvela_knowledge --help` 检查。旧的 `eeg-rag` 命令、`python -m eeg_agent_rag` 和 `eeg_agent_rag.*` 导入仍可用。
- 请在新环境安装 v0.6.0，避免同时安装两个分发包覆盖同名兼容入口。继续使用原有 SQLite 文件、Milvus 集合和 HTTP 路由，无须因更名重建索引。
- 服务端优先级为显式构造参数、系统环境变量、`.env`、默认值。在同一来源中 `BRAINVELA_RAG_*` 优先，旧 `RAG_*` 保持兼容。客户端也可继续读取 `EEG_RAG_BASE_URL` 与 `EEG_RAG_API_KEY`。

## Standalone retrieval service

This release includes offline automated tests. Docker Milvus and GPU model serving were not verified in the packaging environment. For research use only.

## 1. What is implemented?

- Local PDF / Markdown / UTF-8 TXT ingest; page-aware chunks and source metadata.
- Content-hash deduplication, retry and file-level reindex; SQLite document registry.
- Milvus 2.6 schema with **dense 1024-d embeddings** and **built-in BM25** sparse vectors.
- Dense-only, BM25-only, Hybrid (RRF) retrieval; optional BGE CrossEncoder reranking.
- Controlled metadata filters (`year_from`, `year_to`, `source`) rather than raw filters.
- OpenAI-compatible Qwen3/vLLM answer generation, citation IDs `[S1]` and SSE token streaming.
- REST API / Swagger, API key option, standalone CLI and BrainVela-Core tool adapter.
- Offline mock-backed tests; retrieval metrics (Recall@K, MRR@K, nDCG@K, p50/p95 latency).
- Optional PubMed abstract import (search terms, PMID, DOI, year; **no full-text scraping**).

Not implemented yet: OCR, scientific table extraction, distributed task queue, PostgreSQL,
full tenant ACL/RBAC, GraphRAG, atomic Milvus/SQLite transactions, automated citation
entailment verification, or clinical-quality validation. See `docs/architecture.md`.

<a name="deploy"></a>

## 2. Quick start (Windows 11 + WSL2 / Ubuntu)

Prerequisites: Docker Desktop with WSL integration, [uv](https://docs.astral.sh/uv/),
Python 3.11–3.13. Milvus Standalone runs in Docker; API/Embedding runs natively in WSL.

```bash
git clone https://github.com/Peacefuldoge/BrainVela-Knowledge.git
cd BrainVela-Knowledge
cp .env.example .env

# Download the official, pinned Milvus 2.6 Standalone Compose file and start it.
# The script downloads from Milvus official release and starts Milvus + etcd + MinIO.
bash infra/start-milvus.sh

docker compose -f infra/milvus-standalone.yml ps

# CPU/GPU embedding support: first install Python deps and optional model deps.
uv sync --extra models --extra dev

# Ensure Milvus collection exists; first indexing downloads BAAI/bge-m3 (~GBs).
uv run brainvela-knowledge init
uv run brainvela-knowledge ingest data/sample/eeg_methods.md --source demo --license synthetic
uv run brainvela-knowledge query "How do we check EEG bad channels?" --mode hybrid

# HTTP API and Swagger (a second terminal)
uv run uvicorn brainvela_knowledge.api.app:app --host 127.0.0.1 --port 8010
```

- API docs: `http://127.0.0.1:8010/docs`
- Milvus console: `http://127.0.0.1:9091/webui/`
- Real LLM answers require an independent running vLLM server (see section 4).
- This profile requires Milvus and a network connection for the first model download.
  The [offline workbench profile](docs/workbench-corpus.zh-CN.md) uses local SQLite.
- Because API keys are blank by default, bind the API to localhost and do not expose it
  to an untrusted network. For shared use, set `BRAINVELA_RAG_API_KEY` and configure TLS/proxy.

Test retrieval via HTTP:

```bash
curl -s -X POST http://127.0.0.1:8010/v1/retrieve \
  -H 'Content-Type: application/json' \
  -d '{"query":"Which quality-control checks are useful for EEG?","mode":"hybrid","top_k":3}'
```

Upload another paper:

```bash
curl -X POST http://127.0.0.1:8010/v1/documents \
  -F 'file=@/path/to/paper.pdf' \
  -F 'source=local-paper' -F 'year=2025' \
  -F 'doi=10.xxxx/example' -F 'license=check-source'
```

If `BRAINVELA_RAG_API_KEY` is set, add `-H 'X-API-Key: your-secret'` to each request.
**HTTP indexing waits until all chunks are committed** (no background queue in v0.1).

## 3. Test without BGE weights (quick interface smoke test)

Use a **new collection name** so a 64-dimensional demo vector collection never collides
with your BGE-M3 1024-dimensional collection:

```dotenv
BRAINVELA_RAG_EMBEDDING_PROVIDER=hashing
BRAINVELA_RAG_EMBEDDING_DIMENSION=64
BRAINVELA_RAG_MILVUS_COLLECTION=eeg_rag_hash_demo_v1
BRAINVELA_RAG_RERANK_PROVIDER=none
```

Now `uv sync --extra dev` is sufficient (no `--extra models`). Run `init`, `ingest`
and `query` as above. Hashing vectors are deterministic keyword sketches **not actual
semantic embeddings**, and must not be used for scientific benchmarking.

To revert, restore `bge`, `1024`, and use `eeg_rag_v1` collection name. Existing
collections should be versioned and reindexed when embedding/analyzer settings change.

## 4. Connect existing Qwen3-8B / vLLM

Run your **existing vLLM uv environment in a separate terminal**. For example,
replace the path with your own model folder:

```bash
vllm serve /home/zzz/models/Qwen3-8B \
    --served-model-name qwen3-8b \
    --host 127.0.0.1 --port 8000 \
    --max-model-len 8192 --gpu-memory-utilization 0.70
```

Change `.env` in the RAG repo to:

```dotenv
BRAINVELA_RAG_LLM_BASE_URL=http://127.0.0.1:8000/v1
BRAINVELA_RAG_LLM_API_KEY=EMPTY
BRAINVELA_RAG_LLM_MODEL=qwen3-8b
```

Example:

```bash
curl -X POST http://127.0.0.1:8010/v1/answer \
  -H 'Content-Type: application/json' \
  -d '{"query":"What does the document say about preprocessing?","top_k":3}'

# Streaming SSE (sources -> token* -> done)
curl -N -X POST http://127.0.0.1:8010/v1/answer/stream \
  -H 'Content-Type: application/json' \
  -d '{"query":"How should EEG quality control be documented?"}'
```

For 32 GB GPU use, consider leaving vLLM in its own env/process while running
BGE/CrossEncoder on CPU or an isolated GPU budget. If GPU memory is tight, set
`BRAINVELA_RAG_EMBEDDING_DEVICE=cpu`; this may increase latency substantially.

To enable actual reranking:

```dotenv
BRAINVELA_RAG_RERANK_PROVIDER=cross-encoder
BRAINVELA_RAG_RERANK_MODEL=BAAI/bge-reranker-v2-m3
```

This requires `uv sync --extra models` and downloads the additional model.

## 5. Main directory layout

```text
src/brainvela_knowledge/
  api/app.py                 FastAPI, upload, retrieve, answer, streaming SSE
  core/config.py             Settings and environment validation
  core/container.py          dependency construction/injection
  ingestion/loaders.py       PDF / TXT / MD parser
  ingestion/chunker.py       page-aware text splitting
  embeddings/providers.py    BGE-M3 / deterministic demo embedder
  storage/milvus.py          Milvus 2.6 schema / Dense / BM25 / Hybrid
  storage/metadata.py        SQLite document status/metadata
  retrieval/rerank.py        CrossEncoder / noop
  pipelines/indexing.py      indexing, retry, cleanup, dedup
  pipelines/retrieval.py     query orchestration
  pipelines/answer.py        evidence-anchored generation
  generation/citations.py    citation formatting and ID checks
  generation/llm.py          OpenAI-compatible vLLM client
  evaluation/metrics.py      retrieval metric formulas
scripts/import_pubmed.py     optional, rate-limited E-utilities abstract importer
scripts/evaluate_retrieval.py recall@k / MRR@k / nDCG@k report
examples/agent_tool_adapter.py   standalone Agent tool integration
infra/start-milvus.sh       official version-pinned Docker Compose bootstrap
tests/                      fully offline unit / mocked-API tests
```

The repository deliberately does **not** import LangGraph: call `/v1/retrieve` as
an Agent Tool from BrainVela-Core. The RAG service is also independently usable.

## 6. PubMed import (abstracts only)

Set a contact email (required by this helper) and use a modest number of records:

```bash
uv run python scripts/import_pubmed.py \
  --query '(electroencephalography[MeSH Terms]) AND (depression)' \
  --email your-research-email@example.com --limit 20
```

PubMed abstract and full-text reuse terms are not universal. Do not assume a PubMed
index entry means a paper is open-access or redistributable. For paper PDFs, prefer
PMC Open Access works with verified per-article license and provenance.

<a name="evaluate"></a>

## 7. Retrieval evaluation and ablations

Run the [52 workbench questions](data/sample/workbench_eval.jsonl) and
[8 alternative phrasings](data/sample/workbench_paraphrase_eval.jsonl) separately.
Both use `relevant_sections` labels in the form `title#section`. Each run saves the
retrieved chunk IDs for audit. Use a fresh database for each corpus snapshot.
See [test results](TESTING.md) for the before-and-after checks.

Use either `relevant_sections` or `relevant_chunk_ids` per query. Sample file
`data/sample/eeg_eval.jsonl` is **synthetic and very small**, suitable for a pipeline
smoke test only. Its section labels assume `brainvela-knowledge ingest data/sample/eeg_methods.md`
was used with the default document title.

```bash
uv run python scripts/evaluate_retrieval.py --dataset data/sample/eeg_eval.jsonl \
  --mode sparse --k 5 --output data/sparse.json
uv run python scripts/evaluate_retrieval.py --dataset data/sample/eeg_eval.jsonl \
  --mode dense --k 5 --output data/dense.json
uv run python scripts/evaluate_retrieval.py --dataset data/sample/eeg_eval.jsonl \
  --mode hybrid --k 5 --output data/hybrid.json
uv run python scripts/evaluate_retrieval.py --dataset data/sample/eeg_eval.jsonl \
  --mode hybrid --rerank --k 5 --output data/hybrid_rerank.json
```

Record embedding model, corpus snapshot, chunking strategy, index revision, search
configuration and hardware in any published benchmark. RRF score, BM25 score and
COSINE score have **different scales**; compare ranking metrics, not their raw scores.

## 8. Run offline unit/API tests

```bash
uv sync --extra dev
uv run pytest -q
# Optionally:
uv run ruff check src tests
```

The project contains mock-backed tests for import, failure recovery, duplicate ingest,
file deletion, filter behavior, citation IDs, SSE, API key and ranking metrics.
**These tests do not establish that Milvus/vLLM was successfully launched on your machine.**

## 9. WSL troubleshooting

- `Connection refused on :19530`: check Docker Desktop WSL integration and
  `docker compose -f infra/milvus-standalone.yml ps`.
- Model OOM: lower vLLM's GPU memory allocation or run Embedding/Reranker on CPU.
- Wrong embedding dimension: use a new collection name and reindex; never reuse
  a 64-d demo collection for BGE-M3's 1024-d vectors.
- Scanned PDFs: v0.1 rejects them rather than silently returning empty chunks;
  add a vetted OCR stage for this corpus type.
- Chinese BM25 behavior: the `standard` analyzer is not optimized for Chinese.
  Benchmark an appropriate Chinese tokenizer/analyzer before using bilingual corpora.
- `502 LLM/RAG backend error`: verify `BRAINVELA_RAG_LLM_BASE_URL` and served model ID in vLLM.

## 10. Integration with BrainVela-Core & BrainVela-Studio

`BrainVela-Knowledge` acts as the standalone literature/protocol retrieval backend for
`BrainVela-Core` (`lookup_eeg_evidence` tool) and `BrainVela-Studio` (`/rag` command,
workbench RAG search, and citation rendering).

For a temporary local index, run `brainvela-studio --local-rag` with matching UI,
Core and RAG packages installed. The launcher sets the address and key for this
invocation. For an existing service or a persistent index, use the following
environment variables and launch the UI without `--local-rag`.

### Shared environment variables

Set these in `BrainVela-Core` and `BrainVela-Studio` so they point to this service:

```dotenv
BRAINVELA_RAG_BASE_URL=http://127.0.0.1:8010
BRAINVELA_RAG_API_KEY=your-shared-secret   # must match BRAINVELA_RAG_API_KEY in BrainVela-Knowledge (optional if unset)
```

Legacy clients can continue using `EEG_RAG_BASE_URL` / `EEG_RAG_API_KEY` or `RAG_BASE_URL` / `RAG_API_KEY`.

### Three-service startup flow

1. **Start BrainVela-Knowledge** (default `http://127.0.0.1:8010`):
   ```bash
   bash infra/start-milvus.sh
   uv run brainvela-knowledge init
   uv run brainvela-knowledge ingest data/sample/eeg_methods.md --source demo --license synthetic
   uv run uvicorn brainvela_knowledge.api.app:app --host 127.0.0.1 --port 8010
   ```
2. **Verify health**: `GET http://127.0.0.1:8010/health` returns `{"status":"ok","milvus":"connected",...}`.
3. **Connect BrainVela-Core / BrainVela-Studio**: export `BRAINVELA_RAG_BASE_URL=http://127.0.0.1:8010`
   (also export `BRAINVELA_RAG_API_KEY` if required by the server), then run `brainvela-studio`
   or create `EEGSession(data_root=..., output_root=..., rag_base_url=...)`. See
   `examples/agent_tool_adapter.py` for direct Python usage and tool registration.

## 11. Roadmap and documented constraints

See [architecture](docs/architecture.md) and [API reference](docs/api.md). Recommended
next steps: async durable ingestion queue + PostgreSQL registry, improved PDF/table
parsing, collection schema migrations, tenant isolation, prompt injection tests, logging,
actual Milvus integration tests, grounded answer verification, and a knowledge-base UI.

**Medical usage disclaimer:** information retrieval and citation support only; not
medical diagnosis, clinical decision-making, or autonomous patient management.


## 许可与署名

项目代码采用 [MPL 2.0](LICENSE)。原 MIT 版权及许可声明见 [NOTICE](NOTICE)。[品牌资源与使用说明](https://github.com/Peacefuldoge/BrainVela-Core/blob/agent_dev/docs/brand/README.md)。论文、摘要和数据按各自的授权条款使用。
