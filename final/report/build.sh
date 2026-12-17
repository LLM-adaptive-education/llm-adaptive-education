#!/bin/sh
# Builds report.pdf. Needs a LaTeX distribution with the packages listed in report.tex.
cd "$(dirname "$0")" && python3 make_figures.py && python3 make_references.py &&
for i in 1 2 3; do pdflatex -interaction=nonstopmode -halt-on-error report.tex >/dev/null || { tail -30 report.log; exit 1; }; done
rm -f report.aux report.toc report.out report.loa
