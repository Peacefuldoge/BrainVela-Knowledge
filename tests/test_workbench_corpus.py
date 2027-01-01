"""Exercise the same offline index and retrieval endpoints as the EEG workbench."""
from __future__ import annotations

import json
import os
import runpy
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from brainvela_knowledge.api.app import create_app
from brainvela_knowledge.core.config import Settings
from brainvela_knowledge.core.container import build_services

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "corpus" / "workbench"


def run_script(name, *args, cwd=ROOT, **env):
    return subprocess.run(
        [sys.executable, "-B", str(ROOT / "scripts" / name), *map(str, args)],
        cwd=cwd, capture_output=True, encoding="utf-8",
        env={
            **os.environ, "PYTHONUTF8": "1", "RAG_RERANK_PROVIDER": "none",
            "RAG_CHUNK_SIZE": "1000", "RAG_CHUNK_OVERLAP": "150", **env,
        },
    )


def local_config(path):
    return Settings(
        _env_file=None, vector_backend="local", embedding_provider="hashing",
        embedding_dimension=1024, sqlite_path=path, api_key="", rerank_provider="none",
        milvus_collection="workbench_test",
    )


@pytest.fixture(scope="module")
def index_path(tmp_path_factory):
    path = tmp_path_factory.mktemp("workbench") / "isolated.sqlite3"
    bundle = path.parent / "bundle"
    build = run_script("build_corpus.py", "--output-dir", bundle)
    assert build.returncode == 0, build.stderr
    result = run_script(
        "import_corpus.py", "--corpus-dir", bundle, "--sqlite-path", path,
        "--backend", "local", "--embedding", "hashing", "--dimension", "1024",
        "--collection", "workbench_test",
    )
    assert result.returncode == 0, result.stderr
    return path


@pytest.mark.parametrize(("query", "term"), [
    ("预处理默认窗长和步长是多少秒？", "window_seconds"),
    ("连续二维 NPZ 能直接画频谱吗", "load_raw"),
    ("配对质控显示不可比较是什么意思", "not_comparable"),
    ("相对功率的分母频带是多少", "total_band"),
    ("PLI 和 wPLI 的权重有什么区别", "wpli"),
    ("连接热图是重新计算的 wPLI 吗", "fc_heatmap"),
    ("批处理只有前十条，失败文件在哪里找", "manifest_json"),
    ("批次交接摘要会包含文件名和报错吗？", "交接摘要"),
    ("HBN 和 MODMA 怎么映射到 26 通道", "HydroCel"),
    ("TDBRAIN 索引表缺失怎么办", "tdbrain-index"),
    ("交互波形抽点后频谱是否也会抽点？", "signal_preview"),
    ("跨记录 PSD 的 JS 散度表示什么？", "psd_js"),
    ("如何重试失败和待处理的文件？", "retry_failed"),
])
def test_workbench_returns_traceable_task_excerpt(index_path, query, term):
    with TestClient(create_app(local_config(index_path))) as client:
        response = client.post("/v1/retrieve", json={"query": query, "top_k": 3})
        assert response.status_code == 200
        hits = response.json()["results"]
        matching = [h for h in hits if h["source"] == "eeg-workbench" and term in h["content"]]
        assert matching, [(h["section"], h["content"][:60]) for h in hits]
        hit = matching[0]
        assert hit["source"] == "eeg-workbench"
        assert hit["section"] and hit["page"] == 1
        version = "0.6.0" if term == "交接摘要" else "0.4.1"
        assert version in hit["content"][:400] and ".py" in hit["content"][:400]
        assert hit["chunk_id"].startswith(hit["document_id"] + ":")
        doc = client.get("/v1/documents/" + hit["document_id"]).json()
        assert doc["title"] == hit["title"] and doc["status"] == "completed"
        assert not hit["doi"]  # Project notes have no publication DOI.


@pytest.mark.parametrize(("query", "term"), [
    ("原始连续信号和分窗 NPZ 怎么选通道和分析起点？", "start_sec"),
    ("未标定的三列计数 still.txt 能按采样点做信号变换吗？", "start_sample"),
    ("FFT 补零后频率分辨率会提高吗？", "n_fft"),
    ("短时傅里叶 STFT 重叠多少，末尾如何处理？", "overlap"),
    ("CWT 和 Morlet 时频图的颜色能当功率谱密度吗？", "edge_margin_s"),
    ("WPD 小波包怎样选节点重构？", "node_index"),
    ("EEMD 与 CEEMDAN 加噪和 IMF 残差怎么解释？", "noise_ratio"),
    ("HHT 瞬时频率出现零值，边际谱怎么算？", "frequency_valid"),
    ("compare_transforms 变换差值方向和导出哪些数组？", "coefficients.npz"),
])
def test_transform_guides_retrieve_local_versioned_excerpts(index_path, query, term):
    with TestClient(create_app(local_config(index_path))) as client:
        response = client.post("/v1/retrieve", json={
            "source": "eeg-workbench", "query": query, "top_k": 3,
        })
        assert response.status_code == 200
        hits = response.json()["results"]
        # Keep the method, parameter and implementation source in the Agent's short excerpt.
        matches = [h for h in hits if h["title"] == "visualization" and term in h["content"][:400]]
        assert matches, [(h["section"], h["content"][:60]) for h in hits]
        hit = matches[0]
        assert hit["source"] == "eeg-workbench" and hit["section"] and not hit["doi"]
        assert "Core 0.4.2" in hit["content"][:400] and ".py" in hit["content"][:400]
        assert hit["chunk_id"].startswith(hit["document_id"] + ":")


@pytest.mark.parametrize(("query", "doi", "year"), [
    ("Vinck wPLI", "10.1016/j.neuroimage.2011.01.055", 2011),
    ("Nolte 虚部相干", "10.1016/j.clinph.2004.04.029", 2004),
    ("EEG-BIDS 组织数据", "10.1038/s41597-019-0104-8", 2019),
    ("COBIDAS MEEG 报告建议", "10.1038/s41593-020-00709-0", 2020),
])
def test_paper_notes_have_checked_publication_metadata(index_path, query, doi, year):
    with TestClient(create_app(local_config(index_path))) as client:
        response = client.post("/v1/retrieve", json={
            "source": "eeg-methods", "query": query, "top_k": 1, "year_to": year,
        })
        hits = response.json()["results"]
        assert hits and hits[0]["year"] == year and hits[0]["doi"] == doi
        assert "https://doi.org/" + doi in hits[0]["content"][:400]
        doc = client.get("/v1/documents/" + hits[0]["document_id"]).json()
        assert doc["doi"] == doi and doc["source"] == "eeg-methods"


def test_offline_health_reports_actual_backend(tmp_path):
    with TestClient(create_app(local_config(tmp_path / "health.sqlite3"))) as client:
        response = client.get("/health").json()
        assert response["status"] == "ok"
        assert response.get("backend") == "local" and response["milvus"] != "connected"


@pytest.mark.parametrize("mode", ["sparse", "hybrid", "dense"])
def test_unmatched_local_keywords_do_not_return_spurious_evidence(tmp_path, mode):
    config = local_config(tmp_path / "empty-result.sqlite3")
    services = build_services(config)
    services.indexing.index_bytes("qc.md", "质控阈值与标记".encode())
    with TestClient(create_app(config, services)) as client:
        response = client.post("/v1/retrieve", json={"query": "unmatchedneologism", "mode": mode})
        assert response.json()["results"] == []


@pytest.mark.parametrize("query", ["天气预报", "明天的天气如何", "红烧肉怎么做"])
def test_chinese_single_characters_do_not_establish_evidence(index_path, query):
    with TestClient(create_app(local_config(index_path))) as client:
        response = client.post("/v1/retrieve", json={"query": query, "mode": "hybrid"})
        assert response.json()["results"] == []


def test_empty_corpus_does_not_create_an_empty_database(tmp_path):
    path = tmp_path / "missing.sqlite3"
    result = run_script("import_corpus.py", "--corpus-dir", tmp_path, "--sqlite-path", path)
    assert result.returncode != 0 and not path.exists()


def test_import_respects_isolated_database_settings_and_does_not_misattribute_paper(tmp_path):
    source = tmp_path / "workbench"
    source.mkdir()
    (source / "vinck_2011.md").write_text("A different article entirely.", encoding="utf-8")
    db = tmp_path / "configured.sqlite3"
    result = run_script(
        "import_corpus.py", "--corpus-dir", source, cwd=tmp_path,
        RAG_SQLITE_PATH=str(db), RAG_MILVUS_COLLECTION="workbench_test",
        RAG_VECTOR_BACKEND="local", RAG_EMBEDDING_PROVIDER="hashing",
        RAG_EMBEDDING_DIMENSION="1024",
    )
    assert result.returncode == 0, result.stderr
    assert db.exists() and not (tmp_path / "data" / "rag.sqlite3").exists()
    with TestClient(create_app(local_config(db))) as client:
        result = client.post("/v1/retrieve", json={"query": "different article"})
        hit, = result.json()["results"]
        assert hit["source"] == "local-corpus" and not hit["doi"] and hit["year"] == 0


def test_workbench_build_excludes_unreviewed_files_and_refuses_dirty_output(tmp_path):
    # Loading the module does not trigger any optional document exports.
    script = runpy.run_path(str(ROOT / "scripts" / "build_corpus.py"))
    build = script.get("build_workbench")
    assert build is not None
    source = tmp_path / "source"
    source.mkdir()
    for file in CORPUS.glob("*.md"):
        (source / file.name).write_bytes(file.read_bytes())
    (source / "unreviewed.md").write_text("do not index", encoding="utf-8")
    dest = tmp_path / "bundle"
    build(source, dest)
    assert (dest / "preprocessing.md").is_file()
    assert not (dest / "unreviewed.md").exists()
    with pytest.raises(FileExistsError):
        build(source, dest)


def test_bundle_rejects_extra_or_changed_files_before_import(tmp_path):
    dest = tmp_path / "bundle"
    result = run_script("build_corpus.py", "--output-dir", dest)
    assert result.returncode == 0, result.stderr
    output = json.loads(result.stdout)
    assert set(output["files"]) == {f"workbench/{p.name}" for p in CORPUS.glob("*.md")}
    database = tmp_path / "new.sqlite3"
    args = ("import_corpus.py", "--corpus-dir", dest, "--sqlite-path", database)
    extra = dest / "private.txt"
    extra.write_text("unreviewed", encoding="utf-8")
    assert run_script(*args).returncode != 0 and not database.exists()
    extra.unlink()
    (dest / "workbench" / "quality.md").write_text("changed", encoding="utf-8")
    assert run_script(*args).returncode != 0 and not database.exists()


def evaluate(index_path, queries, report_path):
    result = run_script(
        "evaluate_retrieval.py", "--dataset", queries, "--k", "3", "--output", report_path,
        RAG_SQLITE_PATH=str(index_path), RAG_MILVUS_COLLECTION="workbench_test",
        RAG_VECTOR_BACKEND="local", RAG_EMBEDDING_PROVIDER="hashing",
        RAG_EMBEDDING_DIMENSION="1024",
    )
    assert result.returncode == 0, result.stderr
    return json.loads(report_path.read_text(encoding="utf-8"))


def test_evaluation_resolves_section_labels_without_hashes(index_path, tmp_path):
    queries = ROOT / "data" / "sample" / "workbench_eval.jsonl"
    report = evaluate(index_path, queries, tmp_path / "report.json")
    missed = [d["query"] for d in report["details"] if d["recall_at_k"] < 1]
    assert not missed
    assert report["summary"]["queries"] >= 40
    assert report["summary"]["embedding_model"] == "hashing"
    assert all(d["retrieved_chunk_ids"] for d in report["details"])


def test_demo_evaluation_survives_crlf_and_still_accepts_chunk_ids(tmp_path):
    path = tmp_path / "sample.sqlite3"
    services = build_services(local_config(path))
    sample = ROOT / "data" / "sample" / "eeg_methods.md"
    data = sample.read_text(encoding="utf-8").replace("\n", "\r\n").encode()
    services.indexing.index_bytes(sample.name, data, source="demo")
    doc = services.indexing.index_bytes("extra.md", b"Unambiguous exercise")
    demo = sample.with_name("eeg_eval.jsonl").read_text(encoding="utf-8").strip()
    ids = {"query": "Unambiguous exercise", "relevant_chunk_ids": [doc.document_id + ":000000"]}
    queries = tmp_path / "mixed.jsonl"
    queries.write_text(demo + "\n" + json.dumps(ids), encoding="utf-8")
    report = evaluate(path, queries, tmp_path / "mixed.json")
    assert report["summary"]["recall_at_k"] == 1
    assert report["details"][-1]["retrieved"][0] == ids["relevant_chunk_ids"][0]
