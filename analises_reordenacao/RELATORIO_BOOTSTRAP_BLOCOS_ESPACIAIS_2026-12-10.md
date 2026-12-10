# Graph-contiguous spatial-block bootstrap — EXPVIDA

Date: 10 December 2026  
Repository: vladimirsejas/EXPVIDA  
Branch: `analise-spearman-espacial-2026-12`  
Input: `BRASIL_microrregioes.csv` (main blob SHA `e1a30f18b464a53a6f663f9d237ef7b471e7ca4b`)  
Adjacency: `MICRORREGIOES_VIZINHAS.csv` (main blob SHA `aa3fe5fae9ae8a00b3708c8e97b1c02840096469`)

## 1. Data and graph audit

The uploaded survival file contains 6,696 rows and 19 columns. The analytic subset uses `nivel=microrregiao` and `instavel=0`. The adjacency edge list contains 1,556 undirected edges and 555 distinct microregions in one connected component. Two eligible units, codes 33013 and 35054, do not occur in the edge list. They were retained as singleton blocks rather than silently dropped. Thus, the spatial partition covers all 557 eligible microregions in the relevant period/sex comparison universe.

## 2. Contiguous partition construction

For each requested number of blocks (20, 40, 60), a breadth-first spanning tree was built on the adjacency graph, rooted at the highest-degree node (deterministic tie-break by code). The spanning tree was divided into connected subtrees using a bottom-up size threshold; adjacent pieces were merged when necessary to reach the exact requested block count, and a connected piece was split along a tree edge if necessary. The two units absent from the adjacency edge list remained singleton blocks.

All non-singleton blocks were verified to induce connected subgraphs in the supplied adjacency graph. Block-size diagnostics:

| Requested blocks | Minimum | Median | Maximum | Singleton blocks |
|---:|---:|---:|---:|---:|
| 20 | 1 | 28 | 43 | 2 |
| 40 | 1 | 14 | 22 | 2 |
| 60 | 1 | 10 | 14 | 2 |

This is an explicit, reproducible graph-contiguous partitioning heuristic, not a claim that these are unique or optimal spatial regions. The results should be interpreted as sensitivity to three spatial resolutions under this partition construction.

## 3. Bootstrap design

For each partition, 5,000 bootstrap replications sampled the spatial blocks with replacement. All microregions in a selected block were retained together. The temporal pair for each microregion remained intact. Sex contrasts used the same sampled block sequence for men and women in each replication. Percentile intervals use the 2.5th and 97.5th percentiles. Seeds: 20261230 (20 blocks), 20261250 (40), and 20261270 (60).

The implementation uses weighted midranks, mathematically equivalent to explicitly duplicating sampled microregion observations, to compute Spearman correlations efficiently. This equivalence was checked against direct duplication on a bootstrap sample.

## 4. Spearman results

Point estimates are unchanged across partition resolutions because the observed paired datasets are unchanged. Spatial-block intervals are:

| Blocks | Sex | Comparison | rho | 95% interval |
|---:|---|---|---:|---:|
| 20 | Men | 2000–04 vs 2015–19 | 0.3668 | 0.2119–0.5377 |
| 40 | Men | 2000–04 vs 2015–19 | 0.3668 | 0.2533–0.4916 |
| 60 | Men | 2000–04 vs 2015–19 | 0.3668 | 0.2633–0.4704 |
| 20 | Women | 2000–04 vs 2015–19 | 0.6269 | 0.5306–0.7233 |
| 40 | Women | 2000–04 vs 2015–19 | 0.6269 | 0.5399–0.7034 |
| 60 | Women | 2000–04 vs 2015–19 | 0.6269 | 0.5479–0.6954 |
| 20 | Men | 2000–04 vs 2022–24 | 0.2180 | 0.0634–0.3834 |
| 40 | Men | 2000–04 vs 2022–24 | 0.2180 | 0.0945–0.3480 |
| 60 | Men | 2000–04 vs 2022–24 | 0.2180 | 0.1057–0.3335 |
| 20 | Women | 2000–04 vs 2022–24 | 0.5531 | 0.4544–0.6574 |
| 40 | Women | 2000–04 vs 2022–24 | 0.5531 | 0.4650–0.6400 |
| 60 | Women | 2000–04 vs 2022–24 | 0.5531 | 0.4724–0.6254 |
| 20 | Men | 2015–19 vs 2022–24 | 0.7883 | 0.6987–0.8504 |
| 40 | Men | 2015–19 vs 2022–24 | 0.7883 | 0.7186–0.8408 |
| 60 | Men | 2015–19 vs 2022–24 | 0.7883 | 0.7260–0.8349 |
| 20 | Women | 2015–19 vs 2022–24 | 0.7690 | 0.7013–0.8269 |
| 40 | Women | 2015–19 vs 2022–24 | 0.7690 | 0.7128–0.8140 |
| 60 | Women | 2015–19 vs 2022–24 | 0.7690 | 0.7148–0.8155 |

## 5. Direct sex contrasts

Contrast is rho(men) minus rho(women), using paired resampling of identical spatial blocks:

| Blocks | Comparison | Difference | 95% interval |
|---:|---|---:|---:|
| 20 | 2000–04 vs 2015–19 | -0.2601 | -0.4035 to -0.0793 |
| 40 | 2000–04 vs 2015–19 | -0.2601 | -0.3749 to -0.1295 |
| 60 | 2000–04 vs 2015–19 | -0.2601 | -0.3621 to -0.1489 |
| 20 | 2000–04 vs 2022–24 | -0.3351 | -0.4764 to -0.1523 |
| 40 | 2000–04 vs 2022–24 | -0.3351 | -0.4453 to -0.2143 |
| 60 | 2000–04 vs 2022–24 | -0.3351 | -0.4402 to -0.2199 |
| 20 | 2015–19 vs 2022–24 | 0.0192 | -0.0483 to 0.0752 |
| 40 | 2015–19 vs 2022–24 | 0.0192 | -0.0424 to 0.0774 |
| 60 | 2015–19 vs 2022–24 | 0.0192 | -0.0348 to 0.0720 |

The long-term sex contrasts remain negative and their intervals exclude zero at all three resolutions. The 2015–19 to 2022–24 contrast includes zero at all three resolutions. This supports a robust descriptive statement of lower long-term rank persistence among men, but not a sex difference in the recent post-2015 comparison.

## 6. Corrections to the prior UF-bootstrap report

The previously archived sex-contrast point estimates were incorrectly reported as the bootstrap medians rather than the observed difference between the two sample Spearman coefficients. Recalculation gives observed differences of -0.260088, -0.335087, and 0.019228 for the three comparisons. The spatial-block analysis reports the correct point contrasts. The previous UF-bootstrap confidence intervals are not overwritten; the manuscript now uses the spatial-block results as its primary uncertainty analysis.

## 7. Interpretation and limitations

The analysis supports coexistence of declining P90–P10 dispersion and long-term territorial rank reordering, with lower rank persistence among men in comparisons beginning in 2000–04. The recent 2015–19 to 2022–24 period shows high rank persistence in both sexes and no statistically distinguishable sex contrast.

Limitations: (1) the partition is based on one deterministic BFS spanning tree per block count; alternative graph partition algorithms and repeated partition realizations would further test partition sensitivity; (2) two microregions absent from the edge list are singleton blocks; (3) the bootstrap quantifies sampling variability under the chosen block scheme, not all possible spatial dependence structures; (4) these are ecological descriptive associations and do not identify causes of rank reordering.

## 8. Reproducibility files

- `spearman_bootstrap_blocos_espaciais.csv`
- `diferenca_sexos_bootstrap_blocos_espaciais.csv`
- `diagnostico_particoes_espaciais.csv`
- `bootstrap_spearman_blocos_espaciais.py`

Run from the repository root:

```bash
python bootstrap_spearman_blocos_espaciais.py BRASIL_microrregioes.csv MICRORREGIOES_VIZINHAS.csv --out analises_reordenacao
```
