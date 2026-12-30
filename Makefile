.PHONY: install install-models milvus api test lint init demo
install:
	uv sync --extra dev
install-models:
	uv sync --extra models --extra dev
milvus:
	bash infra/start-milvus.sh
init:
	uv run brainvela-knowledge init
demo:
	uv run brainvela-knowledge ingest data/sample/eeg_methods.md --source demo --license synthetic
	uv run brainvela-knowledge query "EEG quality control" --mode hybrid
api:
	uv run uvicorn brainvela_knowledge.api.app:app --host 127.0.0.1 --port 8010
test:
	uv run pytest -q
lint:
	uv run ruff check src tests
