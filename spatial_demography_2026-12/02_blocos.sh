#!/bin/sh
# Intervalos por blocos espaciais contiguos com a vizinhanca do IBGE 2022. Rodar de qualquer pasta.
set -e
AQUI=$(cd "$(dirname "$0")" && pwd); REPO=$(dirname "$AQUI")
export PYTHONPATH="$REPO/analises_reordenacao" PYTHONDONTWRITEBYTECODE=1
for s in bootstrap_spearman_blocos_espaciais bootstrap_p90_p10_blocos bootstrap_spearman_partition_sensitivity; do
  python3 "$REPO/analises_reordenacao/$s.py" "$REPO/BRASIL_microrregioes.csv" "$AQUI/resultados/vizinhas_ibge2022.csv" --out "$AQUI/resultados"
done
