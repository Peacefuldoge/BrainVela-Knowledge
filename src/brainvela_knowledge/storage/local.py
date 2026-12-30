"""Lightweight local SQLite store with bilingual BM25 + dense cosine + RRF hybrid search.

Used when Docker Milvus is not running (e.g. Windows local dev or offline corpus verification).
Production deployments keep the default ``BRAINVELA_RAG_VECTOR_BACKEND=milvus``.
"""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

from brainvela_knowledge.retrieval.tokenize import keyword_query_terms, tokenize_text
from brainvela_knowledge.schemas.models import RetrievalHit
from brainvela_knowledge.storage.sqlite import transaction


def _cosine(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)


class LocalSQLiteVectorStore:
    def __init__(
        self, path: Path | str, collection: str, dimension: int, *, hashing: bool = False,
    ):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.collection = collection
        self.dimension = dimension
        self.hashing = hashing
        self.ensure_collection()

    def _connect(self):
        return transaction(self.path)

    def ensure_collection(self) -> None:
        with self._connect() as con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS chunks (
                    id TEXT PRIMARY KEY,
                    collection TEXT NOT NULL,
                    document_id TEXT NOT NULL,
                    content TEXT NOT NULL,
                    tokens_json TEXT NOT NULL,
                    title TEXT NOT NULL,
                    source TEXT NOT NULL,
                    doi TEXT NOT NULL DEFAULT '',
                    license TEXT NOT NULL DEFAULT 'unknown',
                    section TEXT NOT NULL DEFAULT '',
                    year INTEGER NOT NULL DEFAULT 0,
                    page INTEGER NOT NULL DEFAULT 0,
                    dense_json TEXT NOT NULL
                )
            """)
            con.execute(
                "CREATE INDEX IF NOT EXISTS idx_chunks_col_doc ON chunks(collection, document_id)"
            )

    def insert(self, rows: list[dict[str, Any]]) -> None:
        if not rows:
            return
        with self._connect() as con:
            con.executemany("""
                INSERT OR REPLACE INTO chunks
                  (id, collection, document_id, content, tokens_json, title, source,
                   doi, license, section, year, page, dense_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                (
                    row["id"],
                    self.collection,
                    row["document_id"],
                    row["content"],
                    json.dumps(tokenize_text(row["content"]), ensure_ascii=False),
                    row.get("title", ""),
                    row.get("source", ""),
                    row.get("doi", ""),
                    row.get("license", "unknown"),
                    row.get("section", ""),
                    int(row.get("year") or 0),
                    int(row.get("page") or 0),
                    json.dumps(row.get("dense", [])),
                )
                for row in rows
            ])

    def delete_document(self, document_id: str) -> None:
        with self._connect() as con:
            con.execute(
                "DELETE FROM chunks WHERE collection=? AND document_id=?",
                (self.collection, document_id),
            )

    def ping(self) -> bool:
        with self._connect() as con:
            con.execute("SELECT 1").fetchone()
        return True

    def count(self) -> int:
        with self._connect() as con:
            row = con.execute(
                "SELECT COUNT(*) FROM chunks WHERE collection=?", (self.collection,)
            ).fetchone()
        return int(row[0]) if row else 0

    @staticmethod
    def _bm25_scores(query_tokens: list[str], doc_tokens_list: list[list[str]]) -> list[float]:
        n_docs = len(doc_tokens_list)
        if not n_docs or not query_tokens:
            return [0.0] * n_docs
        avgdl = sum(len(toks) for toks in doc_tokens_list) / max(n_docs, 1)
        df: Counter[str] = Counter()
        for toks in doc_tokens_list:
            for term in set(toks):
                df[term] += 1
        k1, b = 1.5, 0.75
        scores: list[float] = []
        unique_q = list(dict.fromkeys(query_tokens))
        for toks in doc_tokens_list:
            dl = len(toks) or 1
            tf = Counter(toks)
            score = 0.0
            for term in unique_q:
                freq = tf.get(term, 0)
                if freq == 0:
                    continue
                doc_freq = df.get(term, 0)
                idf = math.log(1.0 + (n_docs - doc_freq + 0.5) / (doc_freq + 0.5))
                denom = freq + k1 * (1.0 - b + b * dl / max(avgdl, 1.0))
                score += idf * (freq * (k1 + 1.0)) / denom
            scores.append(score)
        return scores

    def search(
        self,
        query: str,
        vector: list[float] | None,
        mode: str,
        limit: int,
        year_from: int | None = None,
        year_to: int | None = None,
        source: str | None = None,
    ) -> list[RetrievalHit]:
        if mode in ("dense", "hybrid") and vector is None:
            raise ValueError(f"{mode.title()} search needs a query embedding")

        where = ["collection=?"]
        params: list[Any] = [self.collection]
        if year_from is not None:
            where.append("year >= ?")
            params.append(int(year_from))
        if year_to is not None:
            where.append("year <= ?")
            params.append(int(year_to))
        if source:
            where.append("source = ?")
            params.append(source)

        with self._connect() as con:
            rows = con.execute(
                f"SELECT * FROM chunks WHERE {' AND '.join(where)}",
                params,
            ).fetchall()
        if not rows:
            return []

        doc_tokens = [json.loads(row["tokens_json"]) for row in rows]
        keyword_only = mode == "sparse" or self.hashing
        terms = keyword_query_terms(query) if keyword_only else tokenize_text(query)
        bm25 = self._bm25_scores(terms, doc_tokens)
        dense_scores = (
            [_cosine(vector, json.loads(row["dense_json"])) for row in rows]
            if vector is not None and mode in ("dense", "hybrid")
            else [0.0] * len(rows)
        )

        if mode == "sparse":
            ranked = sorted(range(len(rows)), key=lambda i: bm25[i], reverse=True)
            final_scores = {i: bm25[i] for i in ranked}
        elif mode == "dense":
            ranked = sorted(range(len(rows)), key=lambda i: dense_scores[i], reverse=True)
            final_scores = {i: dense_scores[i] for i in ranked}
        else:
            # Reciprocal Rank Fusion (k=60), mirroring Milvus RRFRanker(60).
            sparse_order = sorted(range(len(rows)), key=lambda i: bm25[i], reverse=True)
            dense_order = sorted(range(len(rows)), key=lambda i: dense_scores[i], reverse=True)
            rrf: dict[int, float] = {i: 0.0 for i in range(len(rows))}
            for rank, idx in enumerate(sparse_order, start=1):
                if bm25[idx] > 0:
                    rrf[idx] += 1.0 / (60.0 + rank)
            for rank, idx in enumerate(dense_order, start=1):
                rrf[idx] += 1.0 / (60.0 + rank)
            ranked = sorted(range(len(rows)), key=lambda i: (rrf[i], bm25[i], dense_scores[i]), reverse=True)
            final_scores = rrf

        # Hash collisions alone do not establish a match. Real semantic embeddings
        # may still retrieve evidence with no terms in common with the query.
        if keyword_only:
            ranked = [i for i in ranked if bm25[i] > 0]
        hits: list[RetrievalHit] = []
        for idx in ranked[:limit]:
            row = rows[idx]
            hits.append(RetrievalHit(
                chunk_id=str(row["id"]),
                document_id=str(row["document_id"]),
                content=str(row["content"]),
                title=str(row["title"]),
                source=str(row["source"]),
                doi=str(row["doi"]),
                license=str(row["license"]),
                year=int(row["year"] or 0),
                page=int(row["page"] or 0),
                section=str(row["section"] or ""),
                score=float(final_scores[idx]),
            ))
        return hits
