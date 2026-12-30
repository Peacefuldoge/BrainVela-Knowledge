"""Tests for section parsing, bilingual Chinese/English tokenization, and local BM25+RRF store."""
from __future__ import annotations

import sys
import types

from brainvela_knowledge.core.config import Settings
from brainvela_knowledge.core.container import build_services
from brainvela_knowledge.ingestion.chunker import chunk_pages
from brainvela_knowledge.ingestion.loaders import Page
from brainvela_knowledge.retrieval.tokenize import contains_cjk, tokenize_text
from brainvela_knowledge.schemas.models import RetrievalRequest
from brainvela_knowledge.storage.milvus import MilvusVectorStore


def test_markdown_section_breadcrumbs_and_cross_page():
    pages = [
        Page(1, "# EEG Preprocessing\n\n## Filtering\nApply 0.5-45 Hz bandpass filter.\n"),
        Page(2, "Continue describing notch filtering at 50 Hz.\n\n## ICA\nRemove EOG artifacts.\n"),
    ]
    chunks = chunk_pages(pages, chunk_size=200, overlap=20)
    sections = [c.section for c in chunks]
    assert "EEG Preprocessing > Filtering" in sections
    assert "EEG Preprocessing > ICA" in sections
    # Page 2's opening text inherits the active Filtering section from page 1.
    page2_notch = [c for c in chunks if c.page == 2 and "notch" in c.text]
    assert page2_notch and page2_notch[0].section == "EEG Preprocessing > Filtering"


def test_academic_numbered_and_chinese_headings():
    text = (
        "Abstract\nResting-state EEG is widely used.\n\n"
        "2.1 Data Preprocessing\nWe applied a 1-45 Hz filter.\n\n"
        "一、坏导检测\n对平坦导联与极端幅值通道进行标记。\n"
    )
    chunks = chunk_pages([Page(1, text)], chunk_size=500, overlap=50)
    sections = {c.section for c in chunks}
    assert "Abstract" in sections
    assert "2.1 Data Preprocessing" in sections
    assert "一、坏导检测" in sections


def test_bilingual_tokenization_matches_chinese_and_dotted_apis():
    zh = tokenize_text("抑郁症静息态脑电带通滤波Raw.filter")
    assert "带通" in zh and "滤波" in zh
    assert "raw.filter" in zh and "filter" in zh
    assert contains_cjk("带通滤波") is True
    assert contains_cjk("bandpass filter") is False


def test_milvus_default_analyzer_is_chinese(monkeypatch):
    fake = types.ModuleType("pymilvus")
    fake.MilvusClient = lambda **kwargs: object()
    monkeypatch.setitem(sys.modules, "pymilvus", fake)
    store = MilvusVectorStore("http://localhost:19530", "eeg_rag_v2", 1024)
    assert store.analyzer_params() == {"type": "chinese"}
    store_std = MilvusVectorStore("http://localhost:19530", "eeg_rag_v1", 1024, analyzer="standard")
    assert store_std.analyzer_params() == {"type": "standard"}


def test_local_sqlite_hybrid_search_chinese_and_sections(tmp_path):
    cfg = Settings(
        vector_backend="local",
        embedding_provider="hashing",
        embedding_dimension=64,
        sqlite_path=tmp_path / "local.sqlite3",
        milvus_collection="test_col",
    )
    services = build_services(cfg)
    md = (
        "# 预处理规范\n\n"
        "## 带通滤波与陷波\n"
        "静息态脑电推荐使用 0.5-45 Hz 带通滤波，并针对中国地区 50 Hz 工频执行陷波滤波。\n\n"
        "## 伪迹去除\n"
        "使用 ICA 分解去除眼电与心电伪迹。\n"
    ).encode("utf-8")
    info = services.indexing.index_bytes("guide.md", md, source="eeg-standards", year=2026)
    assert info.status == "completed" and info.chunk_count >= 2

    hits = services.retrieval.retrieve(
        RetrievalRequest(query="50 Hz 陷波滤波", top_k=2, mode="hybrid")
    )
    assert hits
    assert "带通滤波" in hits[0].content
    assert "带通滤波与陷波" in hits[0].section
    assert hits[0].source == "eeg-standards"
