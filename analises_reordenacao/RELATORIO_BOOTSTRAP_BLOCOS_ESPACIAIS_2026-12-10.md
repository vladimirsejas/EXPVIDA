# Graph-contiguous spatial-block bootstrap — fixed balanced panel

Date: 10 December 2026  
Working branch: `revisao-artigo-v0.4-2026-12` (original analysis branch retained as provenance)  
Input survival file SHA: `e1a30f18b464a53a6f663f9d237ef7b471e7ca4b`  
Adjacency file SHA: `aa3fe5fae9ae8a00b3708c8e97b1c02840096469`

## 1. Territorial universe and fixed panel

The source file contains 558 analytical microregion codes. The wider 586-code territorial crosswalk also includes 26 state-level unidentified-municipality codes (xx000), code 00000 (unknown/outside Brazil), and special code 52998 outside the panel. The 26 unidentified-municipality codes cannot be assigned to a microregion and are excluded from territorial rankings.

For longitudinal comparability, the primary dispersion, rank and quintile analyses use fixed sex-specific panels containing only microregions with stable observations in all six periods: 557 for men and 554 for women. This avoids changes in the territorial composition of the distribution over time. Available-case pairwise estimates were retained separately as a sensitivity analysis.

## 2. Adjacency graph and partition construction

The adjacency edge list contains 1,556 undirected edges and 555 distinct microregions in one connected component. Two additional eligible units, codes 33013 and 35054, have no edge in the supplied file and were retained as singleton blocks. The spatial partitions therefore cover all 557 eligible geographic units.

For each requested number of blocks (20, 40, 60), a breadth-first spanning tree was built, rooted at the highest-degree node (deterministic tie-break by code). The tree was divided into connected subtrees using a bottom-up size threshold; adjacent pieces were merged when necessary to reach the exact block count, and a connected piece was split along a tree edge if necessary.

| Requested blocks | Minimum size | Median size | Maximum size | Singleton blocks |
|---:|---:|---:|---:|---:|
| 20 | 1 | 28 | 43 | 2 |
| 40 | 1 | 14 | 22 | 2 |
| 60 | 1 | 10 | 14 | 2 |

All non-singleton blocks were verified as connected in the adjacency graph. This is a reproducible graph-contiguous heuristic, not a claim that the partition is unique or optimal.

## 3. Bootstrap design

For each resolution, 5,000 bootstrap replications sampled spatial blocks with replacement. All microregions in a selected block were retained together. The same sampled block sequence was applied to both sexes for paired sex contrasts. Percentile 95% intervals use the 2.5th and 97.5th percentiles. Seeds: 20261230 (20 blocks), 20261250 (40), 20261270 (60).

The implementation uses weighted midranks, mathematically equivalent to explicitly duplicating sampled microregion observations. This equivalence was checked against direct duplication on a bootstrap sample.

## 4. Spearman results

| Blocks | Sex | Comparison | n | rho | 95% interval |
|---:|---|---|---:|---:|---:|
| 20 | Men | 2000–04 vs 2015–19 | 557 | 0.3668 | 0.2119–0.5377 |
| 40 | Men | 2000–04 vs 2015–19 | 557 | 0.3668 | 0.2533–0.4916 |
| 60 | Men | 2000–04 vs 2015–19 | 557 | 0.3668 | 0.2633–0.4704 |
| 20 | Women | 2000–04 vs 2015–19 | 554 | 0.6269 | 0.5306–0.7233 |
| 40 | Women | 2000–04 vs 2015–19 | 554 | 0.6269 | 0.5399–0.7034 |
| 60 | Women | 2000–04 vs 2015–19 | 554 | 0.6269 | 0.5479–0.6954 |
| 20 | Men | 2000–04 vs 2022–24 | 557 | 0.2180 | 0.0634–0.3834 |
| 40 | Men | 2000–04 vs 2022–24 | 557 | 0.2180 | 0.0945–0.3480 |
| 60 | Men | 2000–04 vs 2022–24 | 557 | 0.2180 | 0.1057–0.3335 |
| 20 | Women | 2000–04 vs 2022–24 | 554 | 0.5531 | 0.4544–0.6574 |
| 40 | Women | 2000–04 vs 2022–24 | 554 | 0.5531 | 0.4650–0.6400 |
| 60 | Women | 2000–04 vs 2022–24 | 554 | 0.5531 | 0.4724–0.6254 |
| 20 | Men | 2015–19 vs 2022–24 | 557 | 0.7883 | 0.6987–0.8504 |
| 40 | Men | 2015–19 vs 2022–24 | 557 | 0.7883 | 0.7186–0.8408 |
| 60 | Men | 2015–19 vs 2022–24 | 557 | 0.7883 | 0.7260–0.8349 |
| 20 | Women | 2015–19 vs 2022–24 | 554 | 0.7758 | 0.7188–0.8267 |
| 40 | Women | 2015–19 vs 2022–24 | 554 | 0.7758 | 0.7216–0.8193 |
| 60 | Women | 2015–19 vs 2022–24 | 554 | 0.7758 | 0.7228–0.8211 |

## 5. Paired sex contrasts

Contrast is rho(men) minus rho(women), using identical sampled geographic blocks:

| Blocks | Comparison | Difference | 95% interval |
|---:|---|---:|---:|
| 20 | 2000–04 vs 2015–19 | -0.2601 | -0.4035 to -0.0793 |
| 40 | 2000–04 vs 2015–19 | -0.2601 | -0.3749 to -0.1295 |
| 60 | 2000–04 vs 2015–19 | -0.2601 | -0.3621 to -0.1489 |
| 20 | 2000–04 vs 2022–24 | -0.3351 | -0.4764 to -0.1523 |
| 40 | 2000–04 vs 2022–24 | -0.3351 | -0.4453 to -0.2143 |
| 60 | 2000–04 vs 2022–24 | -0.3351 | -0.4402 to -0.2199 |
| 20 | 2015–19 vs 2022–24 | 0.0125 | -0.0526 to 0.0648 |
| 40 | 2015–19 vs 2022–24 | 0.0125 | -0.0478 to 0.0676 |
| 60 | 2015–19 vs 2022–24 | 0.0125 | -0.0397 to 0.0620 |

The long-term sex contrasts remain negative and their intervals exclude zero at all three resolutions. The recent contrast includes zero at all three resolutions.

## 6. Partition-realization sensitivity

Five alternative BFS spanning-tree realizations were generated at each resolution by randomizing the root and neighbor traversal order. Each realization used 1,000 paired bootstrap replications. Under these alternatives, long-term sex-contrast intervals remained entirely below zero, while recent sex-contrast intervals continued to include zero. The range of interval endpoints is archived in `sensibilidade_replicas_particao_espacial.csv`.

This tests sensitivity to the spanning-tree realization, but does not compare fundamentally different graph-partition algorithms (e.g. spectral or multilevel partitioning).

## 7. Interpretation and limitations

The fixed-panel analysis supports coexistence of a declining P90–P10 gap and long-term territorial rank reordering, with lower long-term rank persistence among men. The recent 2015–19 to 2022–24 comparison shows high rank persistence in both sexes and no statistically distinguishable sex contrast.

The two units absent from the edge list were retained as singleton blocks. The bootstrap quantifies uncertainty under the selected graph-block scheme, not all possible spatial dependence structures. These are ecological descriptive associations and do not identify causes of rank reordering.


## 9. Common-panel sensitivity: 554 microregions in both sexes

A separate paired bootstrap restricted both sexes to the intersection of the fixed panels (554 microregions). It used 5,000 replications at each block resolution and the same paired geographic-block draws for men and women. This addresses the possibility that the sex contrast is driven by the three territories present in the male panel but absent from the female panel.

| Blocks | Comparison | Difference in rho (men − women) | 95% interval |
|---:|---|---:|---:|
| 20 | 2000–04 vs 2015–19 | −0.268775 | −0.403049 to −0.084870 |
| 20 | 2000–04 vs 2022–24 | −0.342789 | −0.481225 to −0.161972 |
| 20 | 2015–19 vs 2022–24 | 0.010688 | −0.052999 to 0.061747 |
| 40 | 2000–04 vs 2015–19 | −0.268775 | −0.381124 to −0.142471 |
| 40 | 2000–04 vs 2022–24 | −0.342789 | −0.452299 to −0.217558 |
| 40 | 2015–19 vs 2022–24 | 0.010688 | −0.048433 to 0.066830 |
| 60 | 2000–04 vs 2015–19 | −0.268775 | −0.367657 to −0.160579 |
| 60 | 2000–04 vs 2022–24 | −0.342789 | −0.442656 to −0.228229 |
| 60 | 2015–19 vs 2022–24 | 0.010688 | −0.044118 to 0.061155 |

The long-term contrasts remain negative with intervals excluding zero at all three resolutions; the recent contrast includes zero throughout. This independently supports the conclusion that the long-term sex contrast is not an artifact of the three-unit difference in panel composition.

Reproducibility files:
- `analises_reordenacao/bootstrap_painel_comum_554.py`
- `analises_reordenacao/diferenca_sexos_bootstrap_painel_comum_554.csv`

The CSV records B=5,000 and seeds 20261230, 20261250 and 20261270 for 20, 40 and 60 blocks, respectively. The panel-common result is a sensitivity analysis of the sex contrast; it does not replace the sex-specific fixed-panel estimates of the marginal Spearman correlations.

