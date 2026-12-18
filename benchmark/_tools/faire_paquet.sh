#!/usr/bin/env bash
# Assemble le zip de rendu du 31/01/2027 : un dossier par probleme, six fichiers imposes.
# Les plan.md et les fichiers de travail restent en dehors du paquet.
set -euo pipefail
cd "$(dirname "$0")/.."
SORTIE="benchmark_so_$(date +%Y%m%d).zip"
TMP=$(mktemp -d)
PAQUET="$TMP/benchmark"
mkdir -p "$PAQUET"
for d in p[0-9][0-9]_*/; do
  mkdir -p "$PAQUET/${d%/}"
  for f in description.md data.csv data.json reference.tex reference.py results.json metadata.yaml; do
    [ -f "$d$f" ] && cp "$d$f" "$PAQUET/${d%/}/"
  done
done
cp CONVENTIONS.md BANQUE.md "$PAQUET/"
mkdir -p "$PAQUET/_tools"
cp _tools/so_results.py _tools/grille.json _tools/score.py \
   _tools/grille_notation.md _tools/prompts.md "$PAQUET/_tools/"
( cd "$TMP" && zip -qr "$OLDPWD/$SORTIE" benchmark )
rm -rf "$TMP"
echo "paquet ecrit : $SORTIE"
unzip -l "$SORTIE" | tail -3
