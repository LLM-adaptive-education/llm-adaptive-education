"""Senaryo için kodla zorlanan kurallar (docs/pedagoji_kurallari.md). Her ihlal bir hata
mesajı olarak döner; mesajlar LLM'e geri verildiği için neyin düzeltileceğini söyler."""

from tutor.schemas import LessonPlan, LessonStoryboard

DURATION_TOLERANCE = 0.20


def _theme_key(theme: str | None) -> str | None:
    return theme.strip().casefold() if theme and theme.strip() else None


def check_storyboard(board: LessonStoryboard, plan: LessonPlan) -> list[str]:
    errors: list[str] = []

    # P15: aynı segmentler, aynı sıra
    wanted = [s.segment_id for s in plan.segments]
    got = [s.segment_id for s in board.segments]
    if got != wanted:
        return [
            f"P15: segmentler kısıtlardakiyle aynı ve aynı sırada olmalı: {wanted}; gelen: {got}"
        ]

    previous: str | None = None
    for planned, seg in zip(plan.segments, board.segments, strict=True):
        # P16: slayt süreleri toplamı hedefin ±%20'si
        target = planned.target_duration_sec
        if abs(seg.est_seconds - target) > DURATION_TOLERANCE * target:
            errors.append(
                f"P16: {seg.segment_id}: slayt süreleri toplamı {seg.est_seconds} sn; hedef "
                f"{target} sn (±%{int(DURATION_TOLERANCE * 100)})"
            )
        # P17: detaylı segmentte çözümlü örnek slaytı
        if planned.depth == "detailed" and not any(s.kind == "worked_example" for s in seg.slides):
            errors.append(f"P17: {seg.segment_id}: derinlik detailed; worked_example slaytı olmalı")
        # P29: segment başına en fazla bir görsel
        visuals = sum(1 for s in seg.slides if s.visual_idea)
        if visuals > 1:
            errors.append(f"P29: {seg.segment_id}: {visuals} görsel fikri var; en fazla 1 olmalı")
        # P12: aynı tema art arda iki segmentte kullanılmaz
        theme = _theme_key(seg.interest_theme)
        if theme and theme == previous:
            errors.append(
                f"P12: {seg.segment_id}: '{seg.interest_theme}' teması bir önceki segmentte de "
                "kullanıldı; art arda aynı tema olmaz"
            )
        previous = theme
    return errors
