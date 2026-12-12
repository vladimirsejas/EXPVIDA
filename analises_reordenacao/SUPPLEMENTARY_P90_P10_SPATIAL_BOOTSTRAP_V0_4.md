# Supplementary results — spatial-block uncertainty for P90–P10

**Manuscript:** Convergence Without Stability? Territorial Reordering of Survival across Brazilian Microregions, 2000–2024  
**Branch:** `revisao-artigo-v0.4-2026-12`  
**Output:** `analises_reordenacao/bootstrap_p90_p10_blocos_espaciais.csv`  
**Output blob SHA:** `c95752fdec7a2454a8edb6dcacd674179be4cac9`  
**Execution:** GitHub Actions run `49014435529`, completed successfully on 12 December 2026.

## Endpoint change: 2022–24 minus 2000–04

The table reports the fixed-panel P90–P10 point-estimate change and percentile 95% intervals from 5,000 graph-block bootstrap replications at each partition resolution. Negative values indicate a narrower percentile gap in 2022–24.

| Blocks | Sex | n | Change (years) | 95% spatial-block interval | B | Seed |
|---:|---|---:|---:|---:|---:|---:|
| 20 | Men | 557 | -2.1744 | -2.9845 to -1.2665 | 5000 | 20261320 |
| 20 | Women | 554 | -1.1598 | -1.4964 to -0.8036 | 5000 | 20261320 |
| 40 | Men | 557 | -2.1744 | -2.9604 to -1.5431 | 5000 | 20261340 |
| 40 | Women | 554 | -1.1598 | -1.4842 to -0.8563 | 5000 | 20261340 |
| 60 | Men | 557 | -2.1744 | -2.8530 to -1.6876 | 5000 | 20261360 |
| 60 | Women | 554 | -1.1598 | -1.4630 to -0.8705 | 5000 | 20261360 |

## Interpretation

For both sexes, the 95% intervals for the endpoint change remain entirely below zero at 20, 40 and 60 blocks. The direction of the distributional narrowing is therefore stable across the three tested block resolutions. The interval widths vary with block resolution, as expected under different spatial resampling units. The 40-block estimates are used as the primary presentation in the manuscript; 20- and 60-block results are sensitivity analyses.

## Conditional uncertainty

These intervals resample geographic blocks while holding each microregion's estimated e0–80 value fixed. They quantify uncertainty under the supplied adjacency graph and do not propagate uncertainty from death counts, population exposures, mortality-rate estimation or life-table construction. They are not a complete uncertainty interval for the underlying demographic estimand. The graph's cartographic provenance remains incompletely documented; conclusions are conditional on the supplied edge list.

## Reproduction

Run from repository root:

```bash
python analises_reordenacao/bootstrap_p90_p10_blocos.py BRASIL_microrregioes.csv MICRORREGIOES_VIZINHAS.csv --out analises_reordenacao --B 5000
```

The run used seeds 20261320, 20261340 and 20261360 for 20, 40 and 60 blocks, respectively. All six period-specific P90–P10 intervals are also included in the machine-readable CSV.
