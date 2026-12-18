#!/bin/sh
# Convert dated reports in this folder to PDF via pandoc + XeLaTeX.
# Usage:
#   ./build_pdf.sh                 # all YYYY-MM-DD_HHMM_*.md reports
#   ./build_pdf.sh report.md ...   # selected report(s)
set -eu

DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

if [ "$(uname -s)" = "Darwin" ]; then
  mainfont=${PDF_MAINFONT:-"Arial Unicode MS"}
  monofont=${PDF_MONOFONT:-"Menlo"}
else
  mainfont=${PDF_MAINFONT:-"DejaVu Sans"}
  monofont=${PDF_MONOFONT:-"DejaVu Sans Mono"}
fi

command -v pandoc >/dev/null 2>&1 || {
  echo "build_pdf.sh: pandoc not found" >&2
  exit 1
}
command -v xelatex >/dev/null 2>&1 || {
  echo "build_pdf.sh: xelatex not found" >&2
  exit 1
}

if [ "$#" -eq 0 ]; then
  set -- "$DIR"/[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]_*.md
fi

for src in "$@"; do
  case "$src" in
    /*) ;;
    *) src="$DIR/$src" ;;
  esac
  if [ ! -f "$src" ]; then
    echo "build_pdf.sh: report not found: $src" >&2
    exit 1
  fi
  out=${src%.md}.pdf
  printf '%s -> %s\n' "$(basename "$src")" "$(basename "$out")"
  pandoc "$src" -o "$out" \
    --pdf-engine=xelatex \
    -V geometry:margin=2cm \
    -V fontsize=10pt \
    -V mainfont="$mainfont" \
    -V monofont="$monofont"
done
