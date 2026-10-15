"""Segment için kodla zorlanan kurallar (docs/pedagoji_kurallari.md). Her ihlal bir hata
mesajı olarak döner; mesajlar LLM'e geri verildiği için neyin düzeltileceğini söyler."""

import re

from tutor.schemas import ImageObject, PlannedSegment, Segment, StoryboardSegment

DURATION_TOLERANCE = 0.20

LATEX_LEAK = re.compile(r"\\[a-zA-Z]+|\^\{|_\{|(?<!\w)\^|(?<!\w)_(?=\w)|\$")
SYMBOL_LEAK = set("√≤≥±×÷²³·∛≠≈∞πΣ∫→←⇒₀₁₂₃₄₅₆₇₈₉⁰¹⁴⁵⁶⁷⁸⁹")


def spoken_leaks(text: str) -> list[str]:
    found = LATEX_LEAK.findall(text) + [ch for ch in text if ch in SYMBOL_LEAK]
    return sorted(set(found))


def check_segment(
    segment: Segment,
    planned: PlannedSegment,
    words_per_second: float,
    board_seg: StoryboardSegment | None = None,
) -> list[str]:
    errors: list[str] = []

    # P20: senaryodaki slaytlarla aynı sayıda ve türde sahne
    if board_seg is not None:
        wanted = [s.kind for s in board_seg.slides]
        got = [s.kind for s in segment.scenes]
        if got != wanted:
            errors.append(
                f"P20: sahneler senaryodaki slaytlarla aynı sayıda ve türde olmalı: {wanted}; "
                f"gelen: {got}"
            )

    # P28: süre
    estimated = segment.word_count() / words_per_second
    target = planned.target_duration_sec
    if abs(estimated - target) > DURATION_TOLERANCE * target:
        wanted = round(target * words_per_second)
        errors.append(
            f"P28: seslendirme toplam {segment.word_count()} kelime; hedef yaklaşık {wanted} "
            f"kelime (±%{int(DURATION_TOLERANCE * 100)})"
        )

    # P22: detaylı segmentte çözümlü örnek
    if planned.depth == "detailed" and not any(s.kind == "worked_example" for s in segment.scenes):
        errors.append("P22: derinlik detailed; en az bir worked_example sahnesi olmalı")

    # P29: en fazla bir görsel
    images = [o for s in segment.scenes for o in s.objects() if isinstance(o, ImageObject)]
    if len(images) > 1:
        errors.append(f"P29: segmentte {len(images)} görsel var; en fazla 1 olmalı")

    # P40: seslendirmede LaTeX / sembol yok
    for scene in segment.scenes:
        for i, step in enumerate(scene.steps):
            if step.say and (leaks := spoken_leaks(step.say.spoken)):
                errors.append(
                    f"P40: sahne {scene.id} adım {i}: seslendirmede sembol/LaTeX var {leaks}; "
                    "sözle yaz"
                )
    return errors
