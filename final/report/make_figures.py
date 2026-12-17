"""Generates the TikZ result figures of the report from the score files in eval/.

Run from the repository root: python3 final/report/make_figures.py
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "figures"
NAMES = {
    "openai:gpt-6.1-terra": "GPT-6.1 Terra",
    "openai:gpt-6-luna": "GPT-6 Luna",
    "gemini:gemini-2.5-flash": "Gemini 2.5 Flash",
    "alibaba:qwen4-max": "Qwen4-Max",
    "alibaba:qwen3.8-flash": "Qwen3.8 Flash",
    "alibaba:deepseek-v4.1-flash": "DeepSeek V4.1 Flash",
    "evren:gemma-4-31b": "Gemma 4 31B",
    "local:Qwen/Qwen2.5-14B-Instruct": "Qwen2.5-14B",
    "local:Qwen/Qwen2.5-7B-Instruct": "Qwen2.5-7B",
}
judge = json.loads((ROOT / "eval/judge/scores.json").read_text())


def forest(key: str, x0: float, title: str) -> list[str]:
    models = sorted(judge[key]["models"].items(), key=lambda kv: -kv[1]["bt"])
    sx = lambda v: x0 + (v + 6) * 0.43  # -6..4.5 -> 4.5 cm
    out = [rf"\node[font=\footnotesize\bfseries] at ({sx(-0.75):.2f},0.75) {{{title}}};"]
    for t in (-6, -4, -2, 0, 2, 4):
        style = "black!45" if t == 0 else "black!12"
        out.append(rf"\draw[{style}] ({sx(t):.2f},0.35) -- ({sx(t):.2f},-4.35) "
                   rf"node[below,font=\scriptsize,black!70] {{${t}$}};")
    for i, (m, v) in enumerate(models):
        y = -0.5 * i
        lo, hi = v["ci95"]
        out.append(rf"\node[left,font=\scriptsize] at ({x0 - 0.05:.2f},{y:.2f}) {{{NAMES[m]}}};")
        out.append(rf"\draw[accent,line width=1pt] ({sx(lo):.2f},{y:.2f}) -- ({sx(hi):.2f},{y:.2f});")
        out.append(rf"\fill[accent] ({sx(v['bt']):.2f},{y:.2f}) circle (2.1pt);")
    return out


body = forest("pairwise_agent3", 0, "Segment writing (Agent 3)")
body += forest("pairwise_agent2", 7.6, "Storyboard (Agent 2)")
(OUT / "bt.tex").write_text("\\begin{tikzpicture}\n" + "\n".join(body) + "\n\\end{tikzpicture}\n")

# Quality against cost per lesson (API models with a list price)
dec = {
    "alibaba:qwen4-max": 0.2135, "openai:gpt-6.1-terra": 0.154, "openai:gpt-6-luna": 0.0162,
    "gemini:gemini-2.5-flash": 0.1877, "alibaba:deepseek-v4.1-flash": 0.0569,
    "alibaba:qwen3.8-flash": 0.0184,
}
q = lambda m: 1 / (1 + math.exp(-judge["pairwise_agent3"]["models"][m]["bt"]))
sx = lambda c: (math.log10(c) + 2) * 7.2
sy = lambda v: (v - 0.5) * 11
b = []
for c in (0.01, 0.02, 0.05, 0.1, 0.2):
    b.append(rf"\draw[black!12] ({sx(c):.2f},0) -- ({sx(c):.2f},4.95); "
             rf"\node[below,font=\scriptsize,black!70] at ({sx(c):.2f},0) {{\${c:g}}};")
for v in (0.5, 0.6, 0.7, 0.8, 0.9):
    b.append(rf"\draw[black!12] (0,{sy(v):.2f}) -- (10.4,{sy(v):.2f}); "
             rf"\node[left,font=\scriptsize,black!70] at (0,{sy(v):.2f}) {{{v:.1f}}};")
for m, c in dec.items():
    side = "above" if "gemini" in m else "left" if c > 0.1 else "right"
    b.append(rf"\fill[accent] ({sx(c):.2f},{sy(q(m)):.2f}) circle (2.6pt) "
             rf"node[{side}=3pt,black,fill=white,inner sep=1.5pt,font=\scriptsize] {{{NAMES[m]}}};")
b.append(r"\node[font=\footnotesize] at (5.2,-0.95) {Cost per lesson (list price, log scale)};")
b.append(r"\node[font=\footnotesize,rotate=90] at (-1.0,2.4) {Segment quality $q$};")
(OUT / "cost.tex").write_text("\\begin{tikzpicture}\n" + "\n".join(b) + "\n\\end{tikzpicture}\n")

# Planned segment durations of two learners (end-to-end run, same topic package)
NAMES_EN = ["Law of inertia", "Newton's second law", "Action and reaction",
            "Free-body diagrams, systems", "Friction", "Stacked bodies", "Accelerating vehicles"]
A = [("detailed", 90), ("detailed", 150), ("detailed", 90), ("detailed", 155), ("detailed", 150),
     ("detailed", 90), ("detailed", 115)]
B = [("standard", 25), ("standard", 40), ("standard", 25), ("standard", 40), ("standard", 20),
     None, ("standard", 35)]
b = []
for x0, rows, title in ((0, A, "Learner A: 7 segments, 840 s"), (6.3, B, "Learner B: 6 segments, 185 s")):
    b.append(rf"\node[anchor=west,font=\footnotesize\bfseries] at ({x0 - 0.1},0.62) {{{title}}};")
    b.append(rf"\draw[black!40] ({x0},0.3) -- ({x0},-3.3);")
    for i, r in enumerate(rows):
        y = -0.5 * i
        if r is None:
            b.append(rf"\node[anchor=west,font=\scriptsize\itshape,black!60] at ({x0},{y}) {{already known: skipped}};")
            continue
        w = r[1] * 0.029
        col = "accent" if r[0] == "detailed" else "accent!45"
        b.append(rf"\fill[{col}] ({x0},{y - 0.15:.2f}) rectangle ({x0 + w:.2f},{y + 0.15:.2f});"
                 rf"\node[anchor=west,font=\scriptsize] at ({x0 + w:.2f},{y}) {{{r[1]} s}};")
for i, n in enumerate(NAMES_EN):
    b.append(rf"\node[left,font=\scriptsize] at (-0.05,{-0.5 * i}) {{{n}}};")
b.append(r"\fill[accent] (0,-3.85) rectangle (0.3,-3.65); \node[anchor=west,font=\scriptsize] at (0.35,-3.75) {detailed};")
b.append(r"\fill[accent!45] (2.1,-3.85) rectangle (2.4,-3.65); \node[anchor=west,font=\scriptsize] at (2.45,-3.75) {standard};")
(OUT / "plans.tex").write_text("\\begin{tikzpicture}\n" + "\n".join(b) + "\n\\end{tikzpicture}\n")
