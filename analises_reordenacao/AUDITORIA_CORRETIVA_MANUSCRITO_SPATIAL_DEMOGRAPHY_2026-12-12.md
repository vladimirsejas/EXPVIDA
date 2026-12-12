# Work log — deep audit and corrective work on Spatial Demography manuscript v0.4

**Date:** 12 December 2026  
**Branch:** `revisao-artigo-v0.4-2026-12`  
**Manuscript:** `manuscritos/Convergence_Without_Stability_v0.4.md`  
**No changes were made to `main`.**

## 1. Corrections committed

1. Corrected the manuscript target journal metadata to *Spatial Demography*, matching the journal named in the supplied PDF and the separate title-page checklist.
2. Updated the manuscript status to distinguish completed analyses from open scientific and editorial limitations.
3. Replaced the stale statement that alternative-BFS interval summaries had not been inspected. The archived summary file was checked: across five alternative BFS realizations at each of 20, 40 and 60 blocks, long-term male-minus-female intervals remained below zero, while recent-period intervals included zero.
4. Explicitly stated that the BFS sensitivity does not test a different partition family; spectral or multilevel partitioning remains untested.
5. Explicitly stated that spatial-block intervals are conditional on estimated e0–80 and do not propagate death-count, exposure or life-table uncertainty.
6. Explicitly stated that P90–P10 confidence intervals and intervals for its endpoint change were not previously available; point estimates must not be presented as inferentially significant changes.
7. Added a supplementary Markdown document with all six complete 5×5 quintile transition matrices and row/column totals, derived from the versioned CSV.
8. Linked the complete matrices and supplement from the manuscript methods and data-availability statement.

## 2. Numerical checks completed against versioned outputs

### Fixed-panel P90–P10

Source: `analises_reordenacao/P90_P10_painel_fixo.csv`.

- Men: 5.081200 years in 2000–04; 2.906820 in 2022–24.
- Women: 2.758980 years in 2000–04; 1.599220 in 2022–24.
- The six-period fixed panels contain 557 men and 554 women.

### Quintile matrices

Source: `analises_reordenacao/matrizes_transicao_quintis_painel_fixo.csv`.

All six matrices were checked. Each sums exactly to its panel size (557 or 554). Diagonal retention and movement by at least two quintiles were recalculated from the 25 cells and reproduce manuscript Table 4 to two decimal places:

| Sex | Comparison | Same quintile | Moved ≥2 quintiles |
|---|---|---:|---:|
| Men | 2000–04 vs 2015–19 | 25.13% | 38.78% |
| Women | 2000–04 vs 2015–19 | 40.07% | 21.66% |
| Men | 2000–04 vs 2022–24 | 21.90% | 44.70% |
| Women | 2000–04 vs 2022–24 | 35.02% | 25.27% |
| Men | 2015–19 vs 2022–24 | 47.40% | 13.11% |
| Women | 2015–19 vs 2022–24 | 50.90% | 11.91% |

### Spatial bootstrap

Source: `analises_reordenacao/RELATORIO_BOOTSTRAP_BLOCOS_ESPACIAIS_2026-12-10.md`.

The 5,000-replication primary bootstrap and 5,000-replication common-panel sensitivity are archived for 20, 40 and 60 graph-contiguous blocks. The common-panel sensitivity (554 units in each sex) preserves negative long-term contrasts with intervals excluding zero and recent contrasts with intervals including zero.

### Alternative BFS realizations

Source: `analises_reordenacao/sensibilidade_replicas_particao_espacial.csv`.

Five alternative BFS spanning-tree realizations per resolution were inspected. Long-term contrast intervals remain entirely negative; recent contrast intervals include zero. This does not establish robustness to a fundamentally different graph-partition algorithm.

## 3. New P90–P10 spatial uncertainty analysis

Added `analises_reordenacao/bootstrap_p90_p10_blocos.py` and a CI workflow step to calculate 5,000 graph-block bootstrap replications for the P90–P10 gap in each of the six periods and for the 2022–24 minus 2000–04 change, separately by sex, at 20, 40 and 60 blocks.

**Execution status:** the GitHub Actions run was triggered by the commit adding this step. Its numerical results are not certified in this document until the run completes successfully and the output file `analises_reordenacao/bootstrap_p90_p10_blocos_espaciais.csv` is inspected. If the run fails, the P90–P10 intervals remain pending and the manuscript's explicit limitation must remain.

## 4. Scientific issues not silently treated as solved

1. **Adjacency provenance:** 1,556 unique undirected edges, no self-loops or duplicate edges, one connected component of 555 coded units; two eligible units are singleton blocks. The municipal source geometry, edition, CRS, dissolve procedure and contiguity predicate are not preserved. Results are conditional on the supplied graph.
2. **Alternative partition family:** no spectral or multilevel partition analysis has been executed.
3. **Life-table uncertainty:** the graph bootstrap resamples blocks conditional on the estimated life tables. It does not propagate count/exposure uncertainty through mortality rates and life-table construction.
4. **Panel selection:** fixed panels exclude units unstable in any of the six periods. Threshold sensitivity is descriptive and does not have spatial-bootstrap intervals for every threshold.
5. **Absolute changes:** the existing table reports unweighted changes (+0.755 years men; +0.950 women), with decreases in 199 male and 88 female microregions. These are descriptive and have no spatial intervals.
6. **References:** a full citation-to-reference and DOI/metadata audit against publishers/Crossref remains required. Borges (2018) remains incompletely verified.
7. **Submission package:** anonymized repository access, title page, authorship/CRediT, affiliations, funding, competing interests, AI disclosure confirmation, and journal-format compliance require author confirmation. These details were not invented.

## 5. Submission disposition

The manuscript has been improved and the archived outputs have been cross-checked, but it must not be represented as fully submission-ready while the adjacency provenance, full uncertainty propagation, alternative partition family, complete reference audit and author declarations remain unresolved. The P90–P10 bootstrap result is an additional pending check until the Actions run succeeds and its output is inspected.
