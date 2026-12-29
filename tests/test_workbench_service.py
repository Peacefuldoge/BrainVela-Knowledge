"""A temporary, private, self-contained index for the Web client."""

from __future__ import annotations

import httpx
import pytest


def test_local_service_uses_only_packaged_corpus_and_closes(tmp_path, monkeypatch):
    from eeg_agent_rag.workbench import local_workbench_service

    production = tmp_path / "unrelated.sqlite3"
    production.write_bytes(b"leave this alone")
    monkeypatch.setenv("RAG_SQLITE_PATH", str(production))
    monkeypatch.setenv("RAG_API_KEY", "unrelated-key")
    monkeypatch.setenv("RAG_EMBEDDING_PROVIDER", "bge")
    monkeypatch.setenv("RAG_VECTOR_BACKEND", "milvus")
    with local_workbench_service() as (url, key):
        assert url.startswith("http://127.0.0.1:") and key and key != "unrelated-key"
        with httpx.Client(base_url=url, trust_env=False) as client:
            assert client.get("/health").json()["backend"] == "local"
            query = {"query": "Vinck 的 wPLI 文章", "top_k": 1, "source": "eeg-methods"}
            assert client.post("/v1/retrieve", json=query).status_code == 401
            reply = client.post("/v1/retrieve", json=query, headers={"X-API-Key": key})
            assert reply.status_code == 200, reply.text
            assert reply.json()["results"][0]["doi"] == "10.1016/j.neuroimage.2011.01.055"
            query = {
                "query": "预处理默认窗长和步长是多少秒？",
                "top_k": 3,
                "source": "eeg-workbench",
            }
            guides = client.post("/v1/retrieve", json=query, headers={"X-API-Key": key}).json()
            assert any("预处理窗长" in row["section"] for row in guides["results"])
    assert production.read_bytes() == b"leave this alone"
    with pytest.raises(httpx.TransportError):
        httpx.get(url + "/health", timeout=0.25, trust_env=False)
