# Supplemental validation — EXPVIDA rank reordering manuscript
Date: 10 December 2026
Branch: `analise-spearman-espacial-2026-12`
Input: `BRASIL_microrregioes.csv` (main blob SHA `e1a30f18b464a53a6f663f9d237ef7b471e7ca4b`)

## Work completed in this supplement
The uploaded source file was read directly (6,696 rows; 19 columns). The analysis subset was restricted to `nivel=microrregiao` and `instavel=0`. P90 and P10 were recalculated for each sex and period using the linear quantile convention (Pandas default). All six Spearman comparisons were independently recalculated from pairwise intersections. The quintile-transition summaries were recalculated using period- and sex-specific quintiles based on average survival ranks with deterministic tie handling (`rank(method="first")` before equal-count quintile assignment).

## Recalculated dispersion
| Sex | Period | n | P10 | P90 | P90-P10 |
|---|---|---:|---:|---:|---:|
| Men | 2000-2004 | 557 | 65.9952 | 71.0764 | 5.0812 |
| Men | 2005-2009 | 557 | 66.8899 | 70.8542 | 3.9643 |
| Men | 2010-2014 | 557 | 67.2358 | 70.3540 | 3.1182 |
| Men | 2015-2019 | 557 | 67.6231 | 70.6711 | 3.0479 |
| Men | 2020-2021 pandemic | 557 | 66.3018 | 69.6823 | 3.3805 |
| Men | 2022-2024 | 557 | 67.6593 | 70.5661 | 2.9068 |
| Women | 2000-2004 | 554 | 71.3419 | 74.1009 | 2.7590 |
| Women | 2005-2009 | 555 | 72.0567 | 74.3918 | 2.3352 |
| Women | 2010-2014 | 556 | 72.5650 | 74.4098 | 1.8448 |
| Women | 2015-2019 | 556 | 72.9243 | 74.5564 | 1.6321 |
| Women | 2020-2021 pandemic | 554 | 71.7572 | 73.8227 | 2.0654 |
| Women | 2022-2024 | 556 | 72.8398 | 74.4410 | 1.6012 |

## Spearman point estimates independently confirmed
| Sex | Comparison | n | rho |
|---|---|---:|---:|
| Men | 2000-2004 vs 2015-2019 | 557 | 0.366826 |
| Men | 2000-2004 vs 2022-2024 | 557 | 0.217965 |
| Men | 2015-2019 vs 2022-2024 | 557 | 0.788259 |
| Women | 2000-2004 vs 2015-2019 | 554 | 0.626914 |
| Women | 2000-2004 vs 2022-2024 | 554 | 0.553052 |
| Women | 2015-2019 vs 2022-2024 | 556 | 0.769031 |

These point estimates agree with the archived results CSV.

## Quintile mobility rechecked
| Sex | Comparison | n | Same quintile (%) | Move >=2 quintiles (%) |
|---|---|---:|---:|---:|
| Men | 2000-2004 vs 2015-2019 | 557 | 25.13 | 38.78 |
| Men | 2000-2004 vs 2022-2024 | 557 | 21.90 | 44.70 |
| Men | 2015-2019 vs 2022-2024 | 557 | 47.40 | 13.11 |
| Women | 2000-2004 vs 2015-2019 | 554 | 40.07 | 21.66 |
| Women | 2000-2004 vs 2022-2024 | 554 | 35.02 | 25.27 |
| Women | 2015-2019 vs 2022-2024 | 556 | 50.00 | 11.87 |

## Remaining inferential limitation — do not overstate
The existing confidence intervals and sex contrasts are based on 5,000 bootstrap replications of 27 UF clusters. This is a geographic-cluster bootstrap and preserves all microregions within sampled UFs. It is not the requested graph-contiguous microregion-block bootstrap (20, 40, 60 blocks). The latter has NOT been executed in this supplement. Consequently, the manuscript must describe the current intervals precisely as UF-cluster bootstrap intervals and must not claim that cross-UF spatial dependence has been fully handled. The adjacency file exists in the repository, but the contiguous graph partitioning and sensitivity analysis remain a submission-blocking analysis.

## Additional submission work still outstanding
1. Execute and document graph-contiguous block bootstrap for 20, 40 and 60 blocks, with paired sex contrasts.
2. Verify all quintile transition matrices (not only the summary percentages) and archive their construction script.
3. Reconcile the 558 analytical microregion universe with the 586 historical codes in the territorial registry.
4. Complete systematic literature review and verify references.
5. Complete authorship, affiliations, funding, ethics/data governance, conflicts and contributions.
6. Freeze the complete analysis inputs and outputs with hashes and prepare the final journal files.

## Interpretation
The recalculated dispersion and rank summaries support coexistence of declining P90-P10 dispersion and long-term territorial rank reordering, more pronounced among men in comparisons beginning in 2000-04. The most recent 2015-19 to 2022-24 comparison shows high rank persistence in both sexes. These are descriptive ecological findings and do not establish causal mechanisms.


## Status update — 10/12/2026

The graph-contiguous spatial-block bootstrap listed above as pending has now been completed for 20, 40 and 60 blocks, with 5,000 replications per configuration. See `RELATORIO_BOOTSTRAP_BLOCOS_ESPACIAIS_2026-12-10.md`. The report also documents two units absent from the adjacency edge list and the corrected paired sex contrasts. The remaining work is editorial and methodological review described in the current manuscript, not the execution of the first spatial-block bootstrap.


## Subsequent fixed-panel update — 10/12/2026

The primary manuscript analysis was subsequently standardized to a fixed six-period panel (557 male and 554 female microregions stable in all six periods). This fixed-panel analysis supersedes available-case P90–P10 and pairwise Spearman estimates for the main manuscript. See `P90_P10_painel_fixo.csv`, `spearman_bootstrap_blocos_espaciais.csv`, `diferenca_sexos_bootstrap_blocos_espaciais.csv`, and `RELATORIO_BOOTSTRAP_BLOCOS_ESPACIAIS_2026-12-10.md`. The earlier available-case estimates remain archived as sensitivity material.
