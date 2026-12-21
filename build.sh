#!/usr/bin/env bash
# Сборка: ./build.sh  (пересчёт чисел + PDF)
set -euo pipefail
cd "$(dirname "$0")"
python3 tools/calc.py > build.calc.txt
cd src && mkdir -p ../build
for i in 1 2; do
  xelatex -interaction=nonstopmode -halt-on-error -output-directory=../build main.tex > ../build/log.txt 2>&1 || { tail -40 ../build/log.txt; exit 1; }
done
cp ../build/main.pdf "../Сопромат - вариант 001.pdf"
grep -E "Overfull" ../build/main.log | head -20 || true
echo "OK: $(pdfinfo '../Сопромат - вариант 001.pdf' | grep Pages)"
