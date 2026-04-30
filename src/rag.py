from __future__ import annotations

import math
import re
from pathlib import Path


def _tokenize(text: str) -> list[str]:
    return [t for t in re.split(r"\W+", text.lower()) if len(t) > 1]


def _tf(tokens: list[str]) -> dict[str, float]:
    freq: dict[str, int] = {}
    for t in tokens:
        freq[t] = freq.get(t, 0) + 1
    total = len(tokens) or 1
    return {k: v / total for k, v in freq.items()}


def _cosine(a: dict[str, float], b: dict[str, float]) -> float:
    dot = sum(a.get(k, 0) * b.get(k, 0) for k in a)
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def load_corpus_files(knowledge_dir: Path) -> list[tuple[str, str]]:
    """Return list of (source_name, text) from *.txt under knowledge_dir."""
    if not knowledge_dir.is_dir():
        return []
    out: list[tuple[str, str]] = []
    for p in sorted(knowledge_dir.glob("*.txt")):
        try:
            out.append((p.name, p.read_text(encoding="utf-8")))
        except OSError:
            continue
    return out


def retrieve(query: str, knowledge_dir: Path, top_k: int = 3) -> str:
    """
    Lightweight lexical RAG (TF cosine on word tokens).
    No external vector DB — easy to swap for embeddings + Milvus/PGVector later.
    """
    corpus = load_corpus_files(knowledge_dir)
    if not corpus:
        return ""
    q_tf = _tf(_tokenize(query))
    scored: list[tuple[float, str, str]] = []
    for name, doc in corpus:
        d_tf = _tf(_tokenize(doc))
        score = _cosine(q_tf, d_tf)
        scored.append((score, name, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    parts: list[str] = []
    for score, name, doc in scored[:top_k]:
        snippet = doc.strip().replace("\n", " ")[:800]
        parts.append(f"[{name} | score={score:.3f}]\n{snippet}")
    return "\n\n".join(parts)
