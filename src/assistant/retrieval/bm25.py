from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


_TOKEN_RE = re.compile(r"[A-Za-z0-9_]+")


def tokenize(text: str) -> list[str]:
    return [t.lower() for t in _TOKEN_RE.findall(text)]


@dataclass(frozen=True)
class Hit:
    doc_id: str
    score: float
    doc: dict[str, Any]


class SimpleBM25:
    """
    Lightweight BM25 implementation to avoid hard dependency.
    If you install `rank-bm25`, prefer using it for speed.
    """

    def __init__(self, docs: list[dict[str, Any]], text_key: str = "text", k1: float = 1.2, b: float = 0.75):
        self.docs = docs
        self.text_key = text_key
        self.k1 = k1
        self.b = b

        self.tokens = [tokenize(d.get(text_key, "")) for d in docs]
        self.doc_len = [len(t) for t in self.tokens]
        self.avgdl = sum(self.doc_len) / max(1, len(self.doc_len))

        # df
        df: dict[str, int] = {}
        for toks in self.tokens:
            for term in set(toks):
                df[term] = df.get(term, 0) + 1
        self.df = df
        self.N = len(docs)

    def _idf(self, term: str) -> float:
        n_qi = self.df.get(term, 0)
        return math.log(1 + (self.N - n_qi + 0.5) / (n_qi + 0.5))

    def search(self, query: str, k: int = 5) -> list[Hit]:
        q = tokenize(query)
        if not q:
            return []
        hits: list[Hit] = []
        for i, toks in enumerate(self.tokens):
            score = 0.0
            dl = self.doc_len[i]
            if dl == 0:
                continue
            tf: dict[str, int] = {}
            for t in toks:
                tf[t] = tf.get(t, 0) + 1
            for term in q:
                f = tf.get(term, 0)
                if f == 0:
                    continue
                idf = self._idf(term)
                denom = f + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
                score += idf * (f * (self.k1 + 1)) / denom
            if score > 0:
                doc = self.docs[i]
                hits.append(Hit(doc_id=str(doc.get("doc_id", i)), score=float(score), doc=doc))
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:k]


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    docs: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            docs.append(json.loads(line))
    return docs


def save_jsonl(path: Path, docs: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for d in docs:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")

