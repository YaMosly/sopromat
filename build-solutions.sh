#!/usr/bin/env bash
# Сборка решений варианта 001: ./build-solutions.sh  ->  solutions-001.pdf
set -euo pipefail
cd "$(dirname "$0")"
PY=python3; [ -x .venv/bin/python ] && PY=.venv/bin/python   # нужен sympy
$PY tools/beams.py > build/beams.log
cd solutions && mkdir -p ../build
for i in 1 2; do
  xelatex -interaction=nonstopmode -halt-on-error -output-directory=../build main.tex > ../build/log.txt 2>&1 || { tail -40 ../build/log.txt; exit 1; }
done
cp ../build/main.pdf ../solutions-001.pdf
grep -E "Overfull" ../build/main.log | head -20 || true
echo "OK: $(pdfinfo ../solutions-001.pdf | grep Pages)"
