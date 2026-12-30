"""Standalone HTTP adapter and BrainVela-Core registration example for BrainVela-Knowledge."""
from __future__ import annotations

import os
from typing import Any

import httpx


class RAGToolClient:
    """Thin HTTP client for BrainVela-Knowledge endpoints used by BrainVela-Core."""

    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        timeout: float = 90.0,
    ) -> None:
        resolved_url = (
            base_url
            or os.getenv("BRAINVELA_RAG_BASE_URL")
            or os.getenv("EEG_RAG_BASE_URL")
            or os.getenv("RAG_BASE_URL")
            or "http://127.0.0.1:8010"
        )
        self.base_url = resolved_url.rstrip("/")
        if api_key is not None:
            self.api_key = api_key
        else:
            self.api_key = os.getenv(
                "BRAINVELA_RAG_API_KEY", os.getenv("EEG_RAG_API_KEY") or os.getenv("RAG_API_KEY") or ""
            )
        self.timeout = timeout

    def _headers(self) -> dict[str, str]:
        return {"X-API-Key": self.api_key} if self.api_key else {}

    def health(self) -> dict[str, Any]:
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.get(f"{self.base_url}/health", headers=self._headers())
            resp.raise_for_status()
            return resp.json()

    def list_documents(self, limit: int = 50) -> list[dict[str, Any]]:
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.get(
                f"{self.base_url}/v1/documents",
                headers=self._headers(),
                params={"limit": limit},
            )
            resp.raise_for_status()
            return resp.json()

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        mode: str = "hybrid",
        year_from: int | None = None,
        year_to: int | None = None,
        source: str | None = None,
        rerank: bool | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"query": query, "top_k": top_k, "mode": mode}
        if year_from is not None:
            payload["year_from"] = year_from
        if year_to is not None:
            payload["year_to"] = year_to
        if source is not None:
            payload["source"] = source
        if rerank is not None:
            payload["rerank"] = rerank
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.post(
                f"{self.base_url}/v1/retrieve",
                headers=self._headers(),
                json=payload,
            )
            resp.raise_for_status()
            return resp.json()


def lookup_eeg_evidence(
    question: str,
    top_k: int = 5,
    mode: str = "hybrid",
    year_from: int | None = None,
    year_to: int | None = None,
    source: str | None = None,
    rerank: bool | None = None,
) -> dict[str, Any]:
    """Standalone helper mirroring the BrainVela-Core `lookup_eeg_evidence` tool."""
    return RAGToolClient().retrieve(
        query=question,
        top_k=top_k,
        mode=mode,
        year_from=year_from,
        year_to=year_to,
        source=source,
        rerank=rerank,
    )


def example_core_registration() -> None:
    """Example: wire BrainVela-Knowledge into BrainVela-Core.

    Requires `brainvela` (from BrainVela-Core) to be installed in the same Python env.
    """
    from brainvela import EEGSession, register_rag_tool

    client = RAGToolClient()
    base_url, api_key = client.base_url, client.api_key
    data_root = os.getenv("BRAINVELA_DATA_ROOT", os.getenv("EEG_DATA_ROOT", "./data"))
    output_root = os.getenv("BRAINVELA_OUTPUT_ROOT", os.getenv("EEG_OUTPUT_ROOT", "./outputs"))

    # Option 1: pass rag_base_url directly to EEGSession (or set BRAINVELA_RAG_BASE_URL env var).
    session = EEGSession(
        data_root=data_root,
        output_root=output_root,
        rag_base_url=base_url,
        rag_api_key=api_key,
    )
    print("RAG enabled on session:", session.rag_enabled)

    # Option 2: register `lookup_eeg_evidence` explicitly onto an existing EEGTools registry.
    register_rag_tool(session.tools, base_url=base_url, api_key=api_key)
    result = session.query_rag("Which EEG preprocessing parameters should be reported?", top_k=3)
    print("Citations:", result.get("citations", []))


if __name__ == "__main__":
    client = RAGToolClient()
    print("Health:", client.health())
    print("Documents:", client.list_documents(limit=10))
    print(
        "Retrieve:",
        client.retrieve("Which EEG preprocessing parameters should be reported?", top_k=3),
    )
