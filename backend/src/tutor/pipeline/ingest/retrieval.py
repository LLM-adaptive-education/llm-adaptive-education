"""Kaynak parçaları içinde arama. Faz 1 sürümü sözcük tabanlıdır (BM25); embedding tabanlı
arama ileride aynı arayüzle eklenecek."""

import math
import re
from collections import Counter

from tutor.schemas import Chunk

_WORD = re.compile(r"\w+", re.UNICODE)


def tokenize(text: str) -> list[str]:
    # Türkçe büyük/küçük harf: "I" → "ı", "İ" → "i"
    text = text.replace("I", "ı").replace("İ", "i").lower()
    return [t for t in _WORD.findall(text) if len(t) > 1]


class LexicalRetriever:
    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75) -> None:
        self.chunks = chunks
        self._docs = [Counter(tokenize(c.text)) for c in chunks]
        self._lens = [sum(d.values()) for d in self._docs]
        self._avg = (sum(self._lens) / len(self._lens)) if self._lens else 0.0
        df: Counter[str] = Counter()
        for d in self._docs:
            df.update(d.keys())
        n = len(chunks)
        self._idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        self.k1, self.b = k1, b

    def search(self, query: str, k: int = 4) -> list[Chunk]:
        terms = tokenize(query)
        scored = []
        for i, doc in enumerate(self._docs):
            score = 0.0
            for t in terms:
                tf = doc.get(t, 0)
                if not tf:
                    continue
                norm = 1 - self.b + self.b * self._lens[i] / (self._avg or 1)
                score += self._idf.get(t, 0) * tf * (self.k1 + 1) / (tf + self.k1 * norm)
            if score > 0:
                scored.append((score, i))
        scored.sort(key=lambda x: (-x[0], x[1]))
        return [self.chunks[i] for _, i in scored[:k]]
