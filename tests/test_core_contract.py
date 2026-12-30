"""Contract tests verifying BrainVela Knowledge endpoints against BrainVela-Core's RAGClient."""
from __future__ import annotations

import importlib.util
from pathlib import Path

from fastapi.testclient import TestClient

from brainvela_knowledge.api.app import create_app
from brainvela_knowledge.core.config import Settings

CORE_EXPECTED_HIT_FIELDS = {
    "chunk_id",
    "document_id",
    "title",
    "source",
    "doi",
    "year",
    "page",
    "section",
    "score",
    "content",
}

CORE_EXPECTED_DOCUMENT_FIELDS = {
    "document_id",
    "title",
    "source",
    "doi",
    "year",
    "license",
    "status",
    "chunk_count",
    "error",
}


def _make_client(components, api_key: str = "") -> TestClient:
    config = Settings(
        _env_file=None,
        vector_backend="milvus",
        embedding_provider="hashing",
        embedding_dimension=64,
        api_key=api_key,
        milvus_collection="eeg_rag_test",
    )
    return TestClient(create_app(config=config, services=components))


def test_health_contract(components):
    client = _make_client(components, api_key="contract-secret")

    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body == {
        "status": "ok",
        "milvus": "connected",
        "collection": "eeg_rag_test",
    }

    # Core's RAGClient may send X-API-Key on /health when configured.
    resp_with_key = client.get("/health", headers={"X-API-Key": "contract-secret"})
    assert resp_with_key.status_code == 200
    assert resp_with_key.json() == body


def test_retrieve_contract_schema_without_api_key(components):
    client = _make_client(components, api_key="")
    components.indexing.index_bytes(
        "eeg_guideline.md",
        b"# Quality Control\nEEG spectral alpha power and bad channel interpolation guideline.",
        source="ifcn",
        doi="10.1000/eeg.qc",
        year=2024,
        license="CC-BY-4.0",
    )

    for mode in ("hybrid", "dense", "sparse"):
        resp = client.post(
            "/v1/retrieve",
            json={"query": "EEG bad channel interpolation", "top_k": 5, "mode": mode},
        )
        assert resp.status_code == 200, resp.text
        data = resp.json()
        assert data["query"] == "EEG bad channel interpolation"
        assert isinstance(data["results"], list) and len(data["results"]) >= 1

        hit = data["results"][0]
        assert CORE_EXPECTED_HIT_FIELDS.issubset(hit.keys())
        assert isinstance(hit["chunk_id"], str) and hit["chunk_id"]
        assert isinstance(hit["document_id"], str) and hit["document_id"]
        assert isinstance(hit["title"], str) and hit["title"] == "eeg_guideline.md"
        assert isinstance(hit["source"], str) and hit["source"] == "ifcn"
        assert isinstance(hit["doi"], str) and hit["doi"] == "10.1000/eeg.qc"
        assert isinstance(hit["year"], int) and hit["year"] == 2024
        assert isinstance(hit["page"], int) and hit["page"] >= 1
        assert isinstance(hit["section"], str)
        assert isinstance(hit["score"], (int, float))
        assert isinstance(hit["content"], str) and "bad channel" in hit["content"]


def test_retrieve_contract_with_filters_and_rerank_flag(components):
    client = _make_client(components, api_key="")
    components.indexing.index_bytes(
        "older.md",
        b"EEG preprocessing bandpass filter and artifact rejection protocol.",
        source="archive",
        doi="10.1000/old",
        year=2019,
    )
    components.indexing.index_bytes(
        "newer.md",
        b"EEG preprocessing bandpass filter and ICA ocular artifact removal.",
        source="pubmed",
        doi="10.1000/new",
        year=2025,
    )

    resp = client.post(
        "/v1/retrieve",
        json={
            "query": "EEG preprocessing bandpass filter",
            "top_k": 3,
            "mode": "hybrid",
            "year_from": 2023,
            "year_to": 2026,
            "source": "pubmed",
            "rerank": False,
        },
    )
    assert resp.status_code == 200, resp.text
    results = resp.json()["results"]
    assert len(results) == 1
    assert results[0]["source"] == "pubmed"
    assert results[0]["year"] == 2025
    assert CORE_EXPECTED_HIT_FIELDS.issubset(results[0].keys())

    bad_range = client.post(
        "/v1/retrieve",
        json={
            "query": "EEG preprocessing",
            "top_k": 3,
            "mode": "hybrid",
            "year_from": 2026,
            "year_to": 2020,
        },
    )
    assert bad_range.status_code == 422


def test_retrieve_and_documents_contract_with_api_key(components):
    client = _make_client(components, api_key="shared-rag-key")
    components.indexing.index_bytes(
        "connectivity.md",
        b"EEG functional connectivity using wPLI and coherence in alpha band.",
        source="neuroimage",
        doi="10.1000/wpli",
        year=2025,
        license="MIT",
    )

    payload = {"query": "EEG wPLI coherence", "top_k": 5, "mode": "hybrid"}
    assert client.post("/v1/retrieve", json=payload).status_code == 401
    assert client.post("/v1/retrieve", json=payload, headers={"X-API-Key": "wrong"}).status_code == 401
    assert client.get("/v1/documents").status_code == 401
    assert client.get("/v1/documents", headers={"X-API-Key": "wrong"}).status_code == 401

    headers = {"X-API-Key": "shared-rag-key"}
    retrieve_resp = client.post("/v1/retrieve", json=payload, headers=headers)
    assert retrieve_resp.status_code == 200
    assert len(retrieve_resp.json()["results"]) == 1

    docs_resp = client.get("/v1/documents", params={"limit": 50}, headers=headers)
    assert docs_resp.status_code == 200
    docs = docs_resp.json()
    assert isinstance(docs, list) and len(docs) == 1
    doc = docs[0]
    assert CORE_EXPECTED_DOCUMENT_FIELDS.issubset(doc.keys())
    assert doc["title"] == "connectivity.md"
    assert doc["source"] == "neuroimage"
    assert doc["doi"] == "10.1000/wpli"
    assert doc["year"] == 2025
    assert doc["status"] == "completed"
    assert doc["chunk_count"] >= 1


def test_agent_tool_adapter_env_resolution(monkeypatch):
    adapter_path = Path(__file__).resolve().parents[1] / "examples" / "agent_tool_adapter.py"
    spec = importlib.util.spec_from_file_location("agent_tool_adapter", adapter_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    monkeypatch.delenv("BRAINVELA_RAG_BASE_URL", raising=False)
    monkeypatch.delenv("BRAINVELA_RAG_API_KEY", raising=False)
    monkeypatch.delenv("EEG_RAG_BASE_URL", raising=False)
    monkeypatch.delenv("RAG_BASE_URL", raising=False)
    monkeypatch.delenv("EEG_RAG_API_KEY", raising=False)
    monkeypatch.delenv("RAG_API_KEY", raising=False)

    default_client = module.RAGToolClient()
    assert default_client.base_url == "http://127.0.0.1:8010"
    assert default_client.api_key == ""

    monkeypatch.setenv("RAG_BASE_URL", "http://127.0.0.1:8011/")
    monkeypatch.setenv("RAG_API_KEY", "legacy-key")
    fallback_client = module.RAGToolClient()
    assert fallback_client.base_url == "http://127.0.0.1:8011"
    assert fallback_client.api_key == "legacy-key"

    monkeypatch.setenv("EEG_RAG_BASE_URL", "http://127.0.0.1:8012/")
    monkeypatch.setenv("EEG_RAG_API_KEY", "stack-key")
    preferred_client = module.RAGToolClient()
    assert preferred_client.base_url == "http://127.0.0.1:8012"
    assert preferred_client.api_key == "stack-key"

    monkeypatch.setenv("BRAINVELA_RAG_BASE_URL", "http://127.0.0.1:8013/")
    monkeypatch.setenv("BRAINVELA_RAG_API_KEY", "new-key")
    current_client = module.RAGToolClient()
    assert current_client.base_url == "http://127.0.0.1:8013"
    assert current_client.api_key == "new-key"

    explicit_client = module.RAGToolClient(base_url="http://127.0.0.1:9000/", api_key="")
    assert explicit_client.base_url == "http://127.0.0.1:9000"
    assert explicit_client.api_key == ""
