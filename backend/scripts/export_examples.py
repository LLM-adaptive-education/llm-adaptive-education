"""Değerlendirme çıktılarından okunabilir örnek seti (`runs/` git'e girmez; rapor yazan için).

Bir konunun (varsayılan Newton) bütün modellerdeki çıktıları Markdown'a çevrilir:
- `agent1/<model>.md`: kavram haritası (ana → alt kavramlar, ön koşullar) ve ön test (1. tekrar)
- `plan_<profil>.md`: planlayıcının iki profile verdiği plan (derinlikler, yanlış sorular); Agent 2
  ve 3 değerlendirmesinde bütün modellere aynı plan verildi (Gemini'nin konu paketi)
- `agent2/<model>.md`: senaryo (profil a, 1. tekrar)
- `agent3/<model>_<profil>.md`: ders metni (seslendirme ve ekran yazıları)
- `e2e/<birleşim>_<profil>.md` ve `e2e/rapor.md`: uçtan uca birleşimler (`scripts/e2e_combos.py`)
- `temel/`: Agent 2/3'ün girdisi olan Gemini konu paketi (ham JSON ve `konu_bilgisi.md`)

Kullanım (backend klasöründen):
    uv run python scripts/export_examples.py [--topic newton]
Çıktı: `eval/ornekler/<konu>/` (önceki içerik silinmez, dosyalar üzerine yazılır).
"""

import argparse
import json
import shutil
from pathlib import Path

from tutor.config import REPO_ROOT

RUNS = REPO_ROOT / "runs"
EVAL = RUNS / "eval"
E2E = RUNS / "eval_e2e"
OUT = REPO_ROOT / "eval" / "ornekler"
BASE = "gemini__gemini-2.5-flash"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def concept_map_md(cmap: dict, pre: dict | None) -> str:
    names = {c["id"]: c["name"] for c in cmap["concepts"]}
    mains = [c for c in cmap["concepts"] if not c.get("parent_id")]
    lines = [f"# {cmap['topic']}", "", "## Kavram haritası", ""]
    for m in mains:
        lines.append(f"- **{m['name']}**: {m['definition']}")
        for c in cmap["concepts"]:
            if c.get("parent_id") == m["id"]:
                lines.append(f"    - {c['name']}: {c['definition']}")
    lines += ["", f"Ön koşullar ({len(cmap.get('prerequisites', []))}):", ""]
    for p in cmap.get("prerequisites", []):
        first, then = names.get(p["prerequisite_id"], "?"), names.get(p["concept_id"], "?")
        lines.append(f"- {first} → {then}")
    if cmap.get("links"):
        lines += ["", "Yan bağlantılar:", ""]
        for link in cmap["links"]:
            src = names.get(link["source_id"], link["source_id"])
            dst = names.get(link["target_id"], link["target_id"])
            lines.append(f"- {src} —{link['kind']}→ {dst}")
    if pre:
        lines += ["", "## Ön test", ""]
        for i, q in enumerate(pre["questions"], 1):
            concepts = ", ".join(names.get(c, c) for c in q["concept_ids"])
            lines.append(f"{i}. {q['stem']} _(ölçtüğü: {concepts})_")
            for o in q["options"]:
                lines.append(f"    - {'**✓** ' if o['correct'] else ''}{o['text']}")
    return "\n".join(lines) + "\n"


def plan_md(plan: dict, profile: str) -> str:
    lines = [
        f"# Plan, profil {profile} ({plan['topic']})",
        "",
        f"Ton: {plan['tone']} · hız: {plan['pace']} · takma ad: {plan['nickname']}",
        "",
    ]
    for s in plan["segments"]:
        lines.append(
            f"## {s['segment_id']}: {s['concept_name']} ({s['depth']}, hedef "
            f"{s['target_duration_sec']} sn)"
        )
        lines.append("")
        for sub in s["subconcepts"]:
            lines.append(f"- {sub['name']}: `{sub['depth']}`")
        missed = s.get("missed_questions") or []
        if missed:
            lines += ["", "Ön testte yanlış cevaplanan sorular:", ""]
            for q in missed:
                lines.append(f"- {q.get('stem', q)}")
        lines.append("")
    return "\n".join(lines)


def storyboard_md(board: dict, model: str) -> str:
    lines = [f"# Senaryo (Agent 2): {model}", ""]
    for s in board["segments"]:
        lines += [f"## {s['segment_id']} · tema: {s.get('interest_theme') or '—'}", ""]
        lines.append(f"Giriş: {s['intro']}")
        lines.append("")
        for sl in s["slides"]:
            lines.append(f"- **{sl['kind']}** ({sl['est_seconds']} sn): {sl['purpose']}")
            for kp in sl["key_points"]:
                lines.append(f"    - {kp}")
            if sl.get("example"):
                lines.append(f"    - _örnek:_ {sl['example']}")
            if sl.get("visual_idea"):
                lines.append(f"    - _görsel:_ {sl['visual_idea']}")
        if s.get("transition"):
            lines += ["", f"Geçiş: {s['transition']}"]
        lines.append("")
    return "\n".join(lines)


def lesson_md(segments: list[dict], title: str) -> str:
    lines = [f"# {title}", ""]
    for seg in segments:
        lines += [
            f"## {seg['segment_id']} · {seg['concept_id']} · {seg['depth']} · hedef "
            f"{seg['target_duration_sec']} sn · tema: {seg.get('interest_theme_used') or '—'}",
            "",
        ]
        for scene in seg["scenes"]:
            lines.append(f"**Sahne {scene['id']} ({scene['kind']})**")
            lines.append("")
            objects = list(scene.get("initial") or [])
            for o in objects:
                if o.get("text"):
                    lines.append(f"> Ekran ({o['type']}, {o['region']}): {o['text']}")
            for step in scene["steps"]:
                o = step.get("object")
                if o and o.get("text"):
                    lines.append(f"> Ekran ({o['type']}, {o['region']}): {o['text']}")
                say = (step.get("say") or {}).get("spoken")
                if say:
                    lines.append(f"- {say}")
            lines.append("")
    return "\n".join(lines)


def segments_of(d: Path) -> list[dict]:
    return [load(f) for f in sorted(d.glob("segment_*.json"))]


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--topic", default="newton")
    args = parser.parse_args()
    topic, out = args.topic, OUT / args.topic

    for d in sorted((EVAL / "agent1" / topic).glob("*/r1")):
        if (d / "02_concept_map.json").exists():
            pre = d / "03_pre_test.json"
            write(
                out / "agent1" / f"{d.parent.name}.md",
                concept_map_md(
                    load(d / "02_concept_map.json"), load(pre) if pre.exists() else None
                ),
            )
    base = EVAL / "agent1" / topic / BASE / "r1"
    for name in ("02_concept_map.json", "03_pre_test.json", "03_post_test.json", "konu_bilgisi.md"):
        (out / "temel").mkdir(parents=True, exist_ok=True)
        shutil.copy(base / name, out / "temel" / name)

    for profile in ("a", "b"):
        plan = EVAL / "agent3" / topic / BASE / f"{profile}_r1" / "05_plan.json"
        write(out / f"plan_{profile}.md", plan_md(load(plan), profile))
        for d in sorted((EVAL / "agent3" / topic).glob(f"*/{profile}_r1")):
            segs = segments_of(d)
            if segs:
                write(
                    out / "agent3" / f"{d.parent.name}_{profile}.md",
                    lesson_md(segs, f"Ders (Agent 3): {d.parent.name}, profil {profile}"),
                )
    for d in sorted((EVAL / "agent2" / topic).glob("*/a_r1")):
        if (d / "06_storyboard.json").exists():
            write(
                out / "agent2" / f"{d.parent.name}.md",
                storyboard_md(load(d / "06_storyboard.json"), d.parent.name),
            )

    for d in sorted(E2E.glob(f"lesson_e2e_{topic}_*")):
        combo, profile = d.name.rsplit("_", 2)[-2:]
        segs = segments_of(d)
        if segs:
            write(
                out / "e2e" / f"{combo.upper()}_{profile}.md",
                lesson_md(segs, f"Uçtan uca birleşim {combo.upper()}, profil {profile}"),
            )
    report = E2E / f"rapor_{topic}.md"
    if report.exists():
        shutil.copy(report, out / "e2e" / "rapor.md")
    print(f"yazıldı: {out.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
