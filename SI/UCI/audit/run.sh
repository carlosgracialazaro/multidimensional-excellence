#!/bin/bash
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
if [ "$#" -gt 0 ]; then
  export KORF_TEMP_INPUT="$(mktemp)"
  trap 'rm -f -- "$KORF_TEMP_INPUT"' EXIT
  LC_ALL=C awk -F';' '$3=="CM - UCI World Championships" && $6=="Elite" && $7>=2010 && $7<=2020 && (($1=="cyclo-cross"&&$2=="Individual")||($1=="road"&&($2=="Individual Road Race"||$2=="Individual Time Trial"))||($1=="track"&&$2=="Individual Pursuit")||($1=="mountain-bike"&&$2=="Cross-country Olympic"))' "$1" >"$KORF_TEMP_INPUT"
  python exact.py
  python check.py
else
  python exact.py
fi
