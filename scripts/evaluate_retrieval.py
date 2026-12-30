"""Grounded retrieval evaluation from manually curated JSONL qrels.

Use "relevant_chunk_ids": ["docid:000001"] or "relevant_sections": ["title#section"].
Usage: uv run python scripts/evaluate_retrieval.py --dataset data/sample/eeg_eval.jsonl
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from brainvela_knowledge.core.config import Settings
from brainvela_knowledge.core.container import build_services
from brainvela_knowledge.evaluation.metrics import ndcg_at_k, recall_at_k, reciprocal_rank_at_k
from brainvela_knowledge.schemas.models import RetrievalRequest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--mode", choices=["dense", "sparse", "hybrid"], default="hybrid")
    parser.add_argument("--rerank", action="store_true")
    parser.add_argument("--output", type=Path, default=Path("data/eval_results.json"))
    args = parser.parse_args()
    if args.k < 1 or args.k > 30:
        parser.error("--k must be 1..30")
    records = [json.loads(line) for line in args.dataset.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not records:
        parser.error("Evaluation set is empty")
    config = Settings()
    services = build_services(config)
    details = []
    for item in records:
        if bool(item.get("relevant_chunk_ids")) == bool(item.get("relevant_sections")):
            parser.error("Provide either relevant_chunk_ids or relevant_sections for each question")
        target = "relevant_sections" if item.get("relevant_sections") else "relevant_chunk_ids"
        labels = item[target]
        if not isinstance(labels, list) or not all(isinstance(s, str) and s.strip() for s in labels):
            parser.error(f"{target} must be a list of nonempty strings")
        request = RetrievalRequest(
            query=item["query"], top_k=args.k, mode=args.mode, rerank=args.rerank
        )
        started = time.perf_counter()
        hits = services.retrieval.retrieve(request)
        latency = (time.perf_counter() - started) * 1000
        ids = [h.chunk_id for h in hits]
        sections = [f"{h.title}#{h.section}" for h in hits]
        retrieved = sections if target == "relevant_sections" else ids
        relevant = set(labels)
        # A repeated section still occupies its rank but cannot earn another gain.
        unique_at_rank = [s if s not in retrieved[:i] else "" for i, s in enumerate(retrieved)]
        details.append({
            "query": item["query"], "retrieved": retrieved,
            "target": target, "retrieved_chunk_ids": ids, "retrieved_sections": sections,
            "relevant": sorted(relevant), "latency_ms": latency,
            "recall_at_k": recall_at_k(retrieved, relevant, args.k),
            "mrr_at_k": reciprocal_rank_at_k(retrieved, relevant, args.k),
            "ndcg_at_k": ndcg_at_k(unique_at_rank, relevant, args.k),
        })
    latencies = sorted(x["latency_ms"] for x in details)
    p95 = latencies[min(len(latencies) - 1, int(0.95 * len(latencies)))]
    summary = {
        "dataset": str(args.dataset), "queries": len(details),
        "mode": args.mode, "rerank": args.rerank, "k": args.k,
        "recall_at_k": statistics.mean(x["recall_at_k"] for x in details),
        "mrr_at_k": statistics.mean(x["mrr_at_k"] for x in details),
        "ndcg_at_k": statistics.mean(x["ndcg_at_k"] for x in details),
        "latency_p50_ms": statistics.median(latencies), "latency_p95_ms": p95,
        "backend": config.vector_backend,
        "embedding_model": "hashing" if config.embedding_provider == "hashing" else config.embedding_model,
        "embedding_dimension": config.embedding_dimension,
        "reranker_model": config.rerank_model if args.rerank and config.rerank_provider != "none" else "none",
        "collection": config.milvus_collection,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"summary": summary, "details": details}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Details written to {args.output}")


if __name__ == "__main__":
    main()
