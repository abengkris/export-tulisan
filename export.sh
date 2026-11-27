#!/bin/bash
# ./export.sh naskah.md novel all
# ./export.sh bab/ novel docx
# ./export.sh bab/ novel all --merge --title "Rumah yang Tidak Mau Mendengar"
set -e
INPUT="${1:-}"
TYPE="${2:-auto}"
FORMAT="${3:-all}"
shift 3 || true
# sisa argumen diteruskan: --merge --title ... --author ... --output ...
if [ -z "$INPUT" ]; then
  echo "Pakai: ./export.sh <input> [type] [format] [opsi tambahan]"
  echo "Contoh file:  ./export.sh naskah.md novel all"
  echo "Contoh batch: ./export.sh bab/ novel docx"
  echo "Contoh buku:  ./export.sh bab/ novel all --merge --title \"Rumah yang Tidak Mau Mendengar\""
  python3 export.py --list-types
  exit 1
fi
python3 export.py --input "$INPUT" --type "$TYPE" --format "$FORMAT" "$@"
