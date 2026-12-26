"""Bilingual (Chinese + English) tokenization helpers for BM25/local retrieval."""
from __future__ import annotations

import re

_TOKEN_RE = re.compile(
    r"[A-Za-z0-9]+(?:[._-][A-Za-z0-9]+)*"
    r"|[\u4e00-\u9fff]+"
)


def _segment_cjk(segment: str) -> list[str]:
    """Use jieba when available; otherwise emit CJK unigrams and overlapping bigrams."""
    try:
        import jieba  # type: ignore[import-not-found]
    except ImportError:
        tokens = list(segment)
        if len(segment) >= 2:
            tokens.extend(segment[i:i + 2] for i in range(len(segment) - 1))
        return tokens
    return [tok.strip() for tok in jieba.cut_for_search(segment) if tok.strip()]


def tokenize_text(text: str) -> list[str]:
    """Tokenize mixed Chinese/English technical EEG text into lowercase search terms."""
    tokens: list[str] = []
    for match in _TOKEN_RE.findall(text):
        if "\u4e00" <= match[0] <= "\u9fff":
            tokens.extend(_segment_cjk(match))
        else:
            lowered = match.lower()
            tokens.append(lowered)
            # Also expose sub-tokens for dotted/hyphenated identifiers like Raw.filter or BIDS-EEG.
            if any(sep in lowered for sep in (".", "_", "-")):
                tokens.extend(part for part in re.split(r"[._-]+", lowered) if part)
    return tokens


def contains_cjk(text: str) -> bool:
    return any("\u4e00" <= ch <= "\u9fff" for ch in text)
