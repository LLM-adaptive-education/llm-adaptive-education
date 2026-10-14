"""Türkçe harf → viseme eşlemesi. Türkçe yazım büyük ölçüde sesletime denk geldiği için
kelime zamanlamasından kural tabanlı viseme dizisi üretilebilir (bkz. docs/tts_arastirmasi.md).

Normalize viseme etiketleri (avatar bunları çizer):
    rest · A · E · I · O · U · MBP · FV · L · CONS (diğer ünsüzler)"""

from tutor.schemas import VisemeEvent, WordTiming

VISEMES = ("rest", "A", "E", "I", "O", "U", "MBP", "FV", "L", "CONS")

_LETTER = {
    "a": "A", "â": "A",
    "e": "E",
    "ı": "I", "i": "I", "î": "I",
    "o": "O", "ö": "O",
    "u": "U", "ü": "U", "û": "U",
    "m": "MBP", "b": "MBP", "p": "MBP",
    "f": "FV", "v": "FV",
    "l": "L",
}  # fmt: skip


def letter_viseme(ch: str) -> str | None:
    ch = ch.replace("I", "ı").replace("İ", "i").lower()
    if ch in _LETTER:
        return _LETTER[ch]
    return "CONS" if ch.isalpha() else None


def visemes_from_words(words: list[WordTiming]) -> list[VisemeEvent]:
    """Her kelimenin süresini harflerine eşit böler; ardışık aynı viseme'leri birleştirir,
    kelimeler arası boşluklarda ağzı kapatır (rest)."""
    events: list[VisemeEvent] = []
    prev_end = 0
    for w in words:
        if w.start_ms > prev_end + 30:
            events.append(VisemeEvent(viseme="rest", start_ms=prev_end))
        labels = [v for v in (letter_viseme(c) for c in w.word) if v]
        if labels:
            step = max(1, (w.end_ms - w.start_ms) // len(labels))
            for i, label in enumerate(labels):
                if not events or events[-1].viseme != label:
                    events.append(VisemeEvent(viseme=label, start_ms=w.start_ms + i * step))
        prev_end = w.end_ms
    events.append(VisemeEvent(viseme="rest", start_ms=prev_end))
    return events
