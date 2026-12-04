"""Şemanın anlatamadığı kurallar (docs/hakem_rubrigi.md). Pydantic doğrulamasından sonra çalışır.

Bağlam (`ctx`) iş maddesini hazırlayan kodun bildikleridir: hangi maddelerde "uygulanamaz"
verilebileceği, şık sayısı, yeniden kontrol edilecek ifadelerin sırası. Dönen liste boşsa cevap
geçerlidir; değilse her eleman bir sorunun Türkçe açıklamasıdır."""

import re
import unicodedata

from pydantic import BaseModel

from .models import (
    Check,
    FaithfulnessOut,
    FaithfulnessVerifyOut,
    PairwiseOut,
    SolverOut,
    ToneOut,
)


def _checks(out: BaseModel) -> dict[str, Check]:
    return {k: v for k, v in out if isinstance(v, Check)}


def problems(out: BaseModel, ctx: dict) -> list[str]:
    errs: list[str] = []
    checks = _checks(out)
    if checks:
        na_allowed = set(ctx.get("na_allowed", []))
        for key, c in checks.items():
            if c.answer == "na" and key not in na_allowed:
                errs.append(f"{key}: bu maddede 'na' verilemez")
            if c.answer != "na" and key in set(ctx.get("na_required", [])):
                errs.append(f"{key}: bu maddede yalnızca 'na' verilebilir")
            if c.answer == "no" and not c.reason.strip():
                errs.append(f"{key}: 'no' için gerekçe boş")
    if isinstance(out, FaithfulnessOut):
        for i, c in enumerate(out.claims):
            if not c.claim.strip():
                errs.append(f"claims[{i}]: ifade boş")
            if c.label != "not_in_source" and not c.evidence.strip():
                errs.append(f"claims[{i}]: {c.label} için kanıt boş")
    if isinstance(out, FaithfulnessVerifyOut):
        got = [v.claim_index for v in out.verdicts]
        want = list(ctx.get("claim_indices", []))
        if sorted(got) != sorted(want):
            errs.append(f"verdicts: beklenen ifade sıraları {want}, gelen {got}")
        for v in out.verdicts:
            if v.label != "not_in_source" and not v.evidence.strip():
                errs.append(f"verdicts[{v.claim_index}]: {v.label} için kanıt boş")
    if isinstance(out, (PairwiseOut, ToneOut)) and not out.reason.strip():
        errs.append("reason: gerekçe boş")
    if isinstance(out, SolverOut):
        n_options: dict[str, int] = ctx.get("n_options", {})
        got = [a.question_id for a in out.answers]
        if sorted(got) != sorted(n_options):
            errs.append(f"answers: beklenen sorular {sorted(n_options)}, gelen {got}")
        for a in out.answers:
            n = n_options.get(a.question_id)
            if n is not None and not 0 <= a.option_index < n:
                errs.append(
                    f"{a.question_id}: şık 0–{n - 1} arasında olmalı, gelen {a.option_index}"
                )
    return errs


def _norm(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold()
    text = re.sub(r"[–—−]", "-", text)
    text = re.sub(r"[\"'“”‘’`*_$\\]", "", text)
    return re.sub(r"\s+", " ", text).strip(" .,;:…")


def evidence_in_source(evidence: str, source: str) -> bool:
    """Kanıt alıntısı kaynakta birebir geçiyor mu (büyük/küçük harf, boşluk, tırnak ve LaTeX
    işaretleri yok sayılır; "..." ile atlanan parçalar ayrı ayrı aranır). Geçmemesi cevabı
    geçersiz kılmaz; puanlarda kalite işareti olarak sayılır."""
    src = _norm(source)
    parts = [p for p in re.split(r"\s*(?:\.\.\.|…)\s*", _norm(evidence)) if p]
    return bool(parts) and all(p in src for p in parts)
