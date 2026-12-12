# Convergence Without Stability? Territorial Reordering of Survival across Brazilian Microregions, 2000–2024

**Target journal:** Spatial Demography  
**Version:** 0.4 — revised 12 December 2026  
**Status:** revised analytical draft; primary graph-contiguous spatial-block bootstrap, five alternative BFS partition realizations per resolution, common-panel sensitivity, fixed-panel descriptive outputs and minimum-death-threshold sensitivity are archived. The adjacency graph's cartographic provenance, uncertainty propagation from deaths/exposures through life tables, a fundamentally different graph-partition family, complete citation verification and submission declarations remain unresolved. Spatial-block intervals for P90–P10 have now been calculated conditionally on the supplied graph and fixed life-table values. Not yet submission-ready.

## Abstract

**Background:** Territorial dispersion can decline even as the relative positions of areas change.

**Objective:** To assess whether the narrowing of temporary life expectancy differences across Brazilian microregions between 2000 and 2024 coincided with stable territorial rankings, and whether patterns differed by sex.

**Methods:** We analyzed e0–80 using fixed balanced panels of 557 male and 554 female microregions observed as stable across all six periods. Distributional change was measured by the P90–P10 gap. Rank persistence was measured by Spearman correlations between paired microregional values. Uncertainty for rank correlations, paired sex contrasts and P90–P10 gaps was estimated using 5,000 spatial-block bootstrap replications for graph-contiguous partitions of 20, 40 and 60 blocks. Sex contrasts used paired resampling of the same blocks.

**Results:** Between 2000–04 and 2022–24, the P90–P10 gap declined from 5.08 to 2.91 years among men (endpoint change −2.17; 95% spatial-block interval −2.96 to −1.54 using 40 blocks) and from 2.76 to 1.60 among women (−1.16; −1.48 to −0.86). Over the same interval, rank persistence was lower among men (rho=0.218; 95% interval 0.095–0.348 using 40 blocks) than women (rho=0.553; 0.465–0.640). The paired difference was −0.335 (−0.445 to −0.214), consistent across all three block resolutions. Between 2015–19 and 2022–24, rank persistence was high in both sexes and their difference was not distinguishable from zero. Mean unweighted e0–80 change from 2000–04 to 2022–24 was +0.76 years among men and +0.95 among women, although e0–80 declined in 199 male and 88 female microregions.

**Conclusion:** Distributional narrowing coexisted with long-term territorial reordering, more pronounced among men. Recent rankings were more stable in both sexes. The analysis is descriptive and does not identify causal mechanisms.

**Keywords:** temporary life expectancy; mortality inequalities; rank persistence; spatial demography; microregions; Brazil.

## 1. Introduction

Territorial inequalities in survival are commonly described through changes in the dispersion of life expectancy across areas. A narrowing distribution indicates that the gap between relatively advantaged and disadvantaged territories has become smaller. Yet a decline in dispersion does not imply that territories preserve their relative positions: the distribution may contract while areas exchange places within it. These are distinct empirical dimensions and should not be inferred from one another.

The distinction is established in the demographic convergence literature. Sigma convergence concerns declining dispersion, whereas gamma convergence concerns changes in the ranking of populations (Boyle & McCarthy, 1999; Borges, 2018). Recent work has explicitly combined measures of dispersion with rank concordance to study subnational mortality trajectories in France, Italy, and Spain; Martin, Camarda, and Riffe (2025), for example, use Kendall's rank correlation to track changes in provincial life-expectancy rankings. The present study does not claim to introduce the distinction between dispersion and rank mobility. Instead, it extends this line of inquiry to Brazilian microregions, a longer period that includes the COVID-19 pandemic, sex-specific comparisons, and uncertainty estimates based on graph-contiguous spatial blocks.

Brazilian research has documented long-standing regional differences in mortality and life expectancy. Borges (2017) described periods of regional divergence and convergence in the country's health transition, including the influence of age groups and causes of death. Borges (2018) discussed demographic convergence measures at subnational level in Latin America. Research in the Netherlands has also examined sigma and beta convergence in regional mortality (Janssen et al., 2016). More recent work has quantified geographic inequalities in Brazilian life expectancy using municipal multilevel analysis (Boing et al., 2020) and examined age- and cause-specific contributions to regional changes in life expectancy and lifespan variation (Almeida Calazans et al., 2023). Studies of adult mortality in Brazilian small areas have additionally documented spatial and temporal heterogeneity by sex, while explicitly addressing death-registration completeness and the instability of local estimates (Queiroz et al., 2020). This evidence is particularly relevant because the present study also relies on subnational mortality schedules, although its outcome and analytical objective differ. Related Brazilian work has developed Bayesian small-area mortality schedules that account for underregistration and quantify uncertainty (Schmertmann & Gonzaga, 2018), as well as probabilistic estimates and projections of age- and sex-specific mortality across municipalities (Gonzaga et al., 2024). These studies reinforce that uncertainty in local mortality estimates is substantive, not merely a technical footnote. However, they do not answer the specific question addressed here: whether a narrowing of the microregional distribution of temporary life expectancy occurred alongside persistence or reordering of the same territories' relative positions over 2000–2024.

We examine two complementary summaries. First, we measure distributional narrowing using the P90–P10 gap in temporary life expectancy from birth to age 80 (e0–80). This percentile spread is a robust descriptive measure of dispersion; it is not the conventional standard deviation used in some sigma-convergence studies. Second, we measure rank persistence using Spearman's rank correlation between paired microregional e0–80 values across periods. This correlation is a direct rank-association measure related to the broader gamma-convergence literature, but it is not the formal gamma-convergence index proposed in that literature. Quintile transition matrices provide an additional descriptive view of territorial mobility.

Our central question is: **Did the narrowing of the territorial distribution of survival in Brazilian microregions coincide with stable territorial rankings, or did territories change their relative positions—and did this pattern differ between men and women?** We compare six periods from 2000–04 to 2022–24, explicitly separating the pandemic interval from the subsequent period.

## 2. Data and methods

### 2.1 Study area, units and periods

The study uses deaths by municipality of residence from Brazil's Mortality Information System (SIM), 2000–2024, and municipal population estimates by sex and age from the Ministry of Health/DATASUS population series (IBGE/POPSVS) (DATASUS, n.d.; Ministério da Saúde, 2025). Annual deaths and population exposures were summed within each analytical period before rates were calculated. Records with unknown sex or age were excluded from the microregional life tables; deaths with unassignable municipality of residence were not allocated to microregions. No redistribution or correction for death underregistration was applied. Across the six periods, the source inventory reports 15,181 deaths with unknown sex, 79,634 with unknown age, and 50,274 with unassignable municipality of residence; these categories are mutually exclusive in the processing sequence. The resulting microregional estimates therefore describe mortality as recorded in SIM, not mortality corrected for differential registration completeness. Municipalities are aggregated to the 558 geographic microregions defined in the IBGE 1990 regional division (Instituto Brasileiro de Geografia e Estatística [IBGE], 1990). The unit of analysis is the Brazilian microregion as represented in the EXPVIDA analytical file. The territorial crosswalk contains 586 codes, but this total is not the number of analytical microregions: 558 codes correspond to microregions included in the panel; 26 are special municipality codes for an unidentified municipality within a state (xx000), one is the code 00000 (unknown or outside Brazil), and one is the special code 52998 outside the analytical panel. The code-count summary and full territorial reconciliation are archived in `analises_reordenacao/reconciliacao_universo_territorial_558_586.csv`. The 26 unidentified-municipality codes have no assignable microregion and are excluded from territorial rankings. The microregional classification is the 1990 IBGE microregion geography, not the immediate/intermediate regional geography introduced in 2017. The 558 panel microregions are retained in the source file; observations with fewer than 100 deaths for the sex-period combination are flagged as unstable (instavel=1) and excluded. This operational threshold was inherited from the data-production pipeline; it is not a statistical guarantee of precision. Its sensitivity was evaluated using thresholds from 50 to 250 deaths per sex-period (Section 3.6). To ensure comparability across the full time series, the primary analysis uses a fixed sex-specific panel containing only microregions stable in all six periods: 557 for men and 554 for women. Pairwise available-case estimates are retained as a sensitivity analysis. The six periods are 2000–04, 2005–09, 2010–14, 2015–19, 2020–21 (pandemic), and 2022–24.

### 2.2 Outcome

The principal outcome is temporary life expectancy from birth to age 80 (e0–80), calculated from abridged period life tables. For each sex, period and microregion, age-specific mortality rates (m) were calculated as deaths divided by person-years in the intervals 0, 1–4, 5–9, …, 75–79 and 80+. Deaths and person-years were summed across the calendar years in each period. For each closed interval of width n, the probability of death was calculated as q = min[1, n·m / (1 + (n − a)·m)], where a is the average number of years lived in the interval by those dying in it. For ages 5–79, a was set to n/2. For infancy and ages 1–4, sex-specific separation factors were calculated from the infant mortality rate m0 using the Coale–Demeny-type expressions implemented in the analysis code: for males, a0 = 0.330 when m0 ≥ 0.107 and otherwise 0.045 + 2.684·m0; a1–4 = 1.352 when m0 ≥ 0.107 and otherwise 1.651 − 2.816·m0. For females, a0 = 0.350 when m0 ≥ 0.107 and otherwise 0.053 + 2.800·m0; a1–4 = 1.361 when m0 ≥ 0.107 and otherwise 1.522 − 1.518·m0. The life table used radix l0 = 1 and the standard recursive calculation of survivors and person-years lived. The open 80+ interval was assigned q80+ = 1 and L80+ = l80/m80 for the complete life table; however, this open interval is not included in e0–80. The reported e0–80 is specifically the sum of Lx over the intervals 0, 1–4, …, 75–79 divided by l0, and therefore does not depend on the 80+ closure assumption. The infant and child separation-factor procedure follows established demographic life-table practice (Preston et al., 2001). This is a period measure under the observed age-specific mortality schedule, not a forecast of an actual cohort's survival.

### 2.3 Distributional narrowing

For each sex and period, territorial dispersion is summarized by the difference between the 90th and 10th percentiles of the microregional e0–80 distribution (P90–P10). A decline in this percentile gap indicates a narrowing of the central 80% of the observed territorial distribution. We use the term distributional narrowing rather than treating P90–P10 as interchangeable with the conventional standard deviation used in some sigma-convergence studies. The measure does not imply that all territories improved at the same rate or that territorial ranks remained unchanged.

Between 2000–04 and 2022–24, the P90–P10 gap declined from 5.0812 to 2.9068 years among men and from 2.7590 to 1.5992 years among women. All period-specific values were recalculated directly from the frozen analytical file on the fixed balanced panel and are archived in `analises_reordenacao/P90_P10_painel_fixo.csv`. Spatial-block bootstrap intervals for each period-specific gap and for the endpoint change were calculated with 5,000 replications at 20, 40 and 60 blocks; the full results are archived in `analises_reordenacao/bootstrap_p90_p10_blocos_espaciais.csv`, with endpoint-change intervals summarized in `analises_reordenacao/SUPPLEMENTARY_P90_P10_SPATIAL_BOOTSTRAP_V0_4.md`. The bootstrap resamples graph-contiguous blocks and is conditional on the supplied adjacency graph and the observed e0–80 values.

### 2.4 Rank persistence and reordering

For each sex, Spearman's rank correlation (Spearman, 1904) was calculated between paired microregional e0–80 values in two periods, using the fixed sex-specific panel stable in all six periods. The primary long-term comparisons are 2000–04 versus 2015–19 and 2000–04 versus 2022–24. The recent comparison is 2015–19 versus 2022–24. Available-case pairwise samples are analyzed separately as a sensitivity check.

A lower positive correlation indicates weaker persistence in relative territorial ordering and therefore greater rank reordering. It does not by itself indicate a change in dispersion, absolute improvement, or deterioration. As an available-case sensitivity analysis, each pairwise comparison also uses all microregions with stable observations in both periods; its sample size can therefore differ across comparisons and sexes. These available-case correlations are descriptive and are not assigned the fixed-panel spatial-bootstrap intervals.

### 2.5 Graph-contiguous spatial-block bootstrap and sex comparison

Uncertainty was estimated with 5,000 bootstrap replications for each of three graph-contiguous partitions containing 20, 40 or 60 blocks. The partitions were constructed from the microregion adjacency graph using a breadth-first spanning tree, followed by connected subtree partitioning. In each replication, blocks were sampled with replacement and all eligible microregions within each selected block were retained together. The temporal pair for each microregion remained intact. Percentile 95% intervals are the 2.5th and 97.5th percentiles of the bootstrap distribution.

Sex differences were tested using a paired spatial-block bootstrap: the same sequence of sampled geographic blocks was used for men and women in each replication. The contrast is rho(men) minus rho(women), directly testing the difference between correlations rather than comparing separate confidence intervals. As a panel-composition sensitivity analysis, we repeated the paired sex-contrast bootstrap after restricting both sexes to the intersection of their fixed panels (554 microregions), using the same 20-, 40- and 60-block resolutions and 5,000 replications.

The 555 microregions represented in the adjacency edge list form one connected component. Two microregions in the broader eligible graph universe (33013 and 35054) have no edge in that file and were retained as singleton blocks. The versioned repository does not preserve the source municipal geometry, its edition/CRS, the polygon-dissolution procedure or the exact contiguity predicate used to construct the edge list; accordingly, the bootstrap is reproducible conditional on the supplied adjacency file, but the graph cannot currently be independently reconstructed from the underlying geometry. The fixed female panel contains 554 microregions and the fixed male panel 557; the same geographic block draws were applied to both sexes, with absent units contributing no observations. Among non-singleton blocks, sizes were 18–43 for 20 blocks, 8–22 for 40 blocks, and 5–14 for 60 blocks; each partition also contains the same two singleton units. The partition is a reproducible graph-contiguous heuristic, not a unique or optimal regionalization. To assess sensitivity to the chosen spanning tree, five additional partitions were generated at each resolution by randomizing the BFS root and neighbor traversal order, with 1,000 paired bootstrap replications per partition. This tests sensitivity to BFS tree realizations, not to a fundamentally different graph-partition family. The interval-level summaries were inspected against `analises_reordenacao/sensibilidade_replicas_particao_espacial.csv`: across all five alternative BFS realizations at each resolution, long-term sex-contrast intervals remained entirely below zero, while recent-comparison intervals included zero. This sensitivity changes the spanning-tree realization, not the graph-partition family; spectral or multilevel partitioning remains untested. The 27-UF cluster bootstrap is retained as a separate geographic-cluster robustness analysis.


### 2.6 Quintile transitions

As a descriptive complement, microregions were classified into sex- and period-specific quintiles of e0–80. Transition matrices were calculated for the same three period comparisons. The share remaining in the same quintile and the share moving by at least two quintiles were used to summarize rank mobility. Quintiles are relative to each period's distribution and should not be interpreted as fixed life-expectancy thresholds. The six complete 5×5 count matrices, with row and column totals, are archived in `analises_reordenacao/SUPPLEMENTARY_TABLES_QUINTILE_TRANSITIONS_V0_4.md`; the source machine-readable file is `analises_reordenacao/matrizes_transicao_quintis_painel_fixo.csv`.

### 2.7 Use of an AI language model

An LLM (ChatGPT) was used during preparation to assist with coding and statistical workflow development, literature discovery, and manuscript drafting. The human author(s) must independently verify the code, numerical outputs, interpretations, references, and final text and accept responsibility for the submitted work. This disclosure should be reviewed and confirmed by the author(s) before submission.

## 3. Results

### 3.1 Declining dispersion

The P90–P10 gap narrowed between 2000–04 and 2022–24 in both sexes. Table 1 reports the recalculated values for all six periods. The pandemic period interrupted the decline in dispersion, followed by a lower gap in 2022–24. With 40 blocks, the estimated endpoint change (2022–24 minus 2000–04) was −2.1744 years among men (95% spatial-block interval −2.9604 to −1.5431) and −1.1598 years among women (−1.4842 to −0.8563). The intervals for the endpoint changes remained entirely below zero at 20 and 60 blocks as well. These intervals quantify spatial-block resampling uncertainty conditional on the observed life-table values and supplied graph; they do not propagate uncertainty from death counts, exposures or life-table construction. The distribution narrowed over the full observation window, but this does not establish that territorial trajectories were parallel.

**Table 1. P90–P10 gap in temporary life expectancy (e0–80), by sex and period**

| Period | Men (n) | Men P90–P10 (years) | Women (n) | Women P90–P10 (years) |
|---|---:|---:|---:|---:|
| 2000–04 | 557 | 5.0812 | 554 | 2.7590 |
| 2005–09 | 557 | 3.9643 | 554 | 2.3320 |
| 2010–14 | 557 | 3.1182 | 554 | 1.8410 |
| 2015–19 | 557 | 3.0479 | 554 | 1.6288 |
| 2020–21 (pandemic) | 557 | 3.3805 | 554 | 2.0654 |
| 2022–24 | 557 | 2.9068 | 554 | 1.5992 |

Note: n is the number of microregions in the fixed sex-specific panel stable in all six periods (instavel=0).

### 3.2 Long-term rank reordering

Table 2 summarizes rank persistence for all three comparisons using the 40-block partition as the primary spatial resolution. Among men, Spearman's correlation was 0.3668 (n=557; 95% interval 0.2533–0.4916) between 2000–04 and 2015–19, and 0.2180 (n=557; 0.0945–0.3480) between 2000–04 and 2022–24. Among women, the corresponding correlations were higher: 0.6269 (n=554; 0.5399–0.7034) and 0.5531 (n=554; 0.4650–0.6400), respectively. Thus, territorial rank persistence over the long term was lower among men.

**Table 2. Spearman rank persistence and 95% spatial-block bootstrap intervals (40 blocks)**

| Sex | Comparison | n | Spearman rho | 95% interval |
|---|---|---:|---:|---:|
| Men | 2000–04 vs 2015–19 | 557 | 0.3668 | 0.2533–0.4916 |
| Men | 2000–04 vs 2022–24 | 557 | 0.2180 | 0.0945–0.3480 |
| Men | 2015–19 vs 2022–24 | 557 | 0.7883 | 0.7186–0.8408 |
| Women | 2000–04 vs 2015–19 | 554 | 0.6269 | 0.5399–0.7034 |
| Women | 2000–04 vs 2022–24 | 554 | 0.5531 | 0.4650–0.6400 |
| Women | 2015–19 vs 2022–24 | 554 | 0.7758 | 0.7216–0.8193 |

The direct sex contrasts are shown in Table 3. With 40 contiguous blocks, the paired difference in correlations (men minus women) was −0.2601 (95% interval −0.3749 to −0.1295) for 2000–04 versus 2015–19, and −0.3351 (−0.4453 to −0.2143) for 2000–04 versus 2022–24. Both intervals excluded zero. The corresponding estimates remained negative for 20 and 60 blocks. Across five alternative BFS spanning-tree realizations per resolution, the long-term sex contrast remained below zero and the recent contrast continued to include zero.

**Table 3. Paired difference in Spearman correlations (men minus women), spatial-block bootstrap**

| Comparison | Difference | 20 blocks: 95% interval | 40 blocks: 95% interval | 60 blocks: 95% interval |
|---|---:|---:|---:|---:|
| 2000–04 vs 2015–19 | −0.2601 | −0.4035 to −0.0793 | −0.3749 to −0.1295 | −0.3621 to −0.1489 |
| 2000–04 vs 2022–24 | −0.3351 | −0.4764 to −0.1523 | −0.4453 to −0.2143 | −0.4402 to −0.2199 |
| 2015–19 vs 2022–24 | 0.0125 | −0.0526 to 0.0648 | −0.0478 to 0.0676 | −0.0397 to 0.0620 |

Note: The same sampled geographic blocks were used for men and women within each bootstrap replication.

As a sensitivity analysis using the common panel of 554 microregions for both sexes, the paired sex contrasts were −0.2688 (95% interval −0.3811 to −0.1425) for 2000–04 versus 2015–19, −0.3428 (−0.4523 to −0.2176) for 2000–04 versus 2022–24, and 0.0107 (−0.0484 to 0.0668) for 2015–19 versus 2022–24, using 40 blocks. These estimates were close to the primary sex-specific-panel contrasts (−0.2601, −0.3351 and 0.0125, respectively), and the substantive conclusions were unchanged across all three block resolutions. The common-panel bootstrap results are archived in `analises_reordenacao/diferenca_sexos_bootstrap_painel_comum_554.csv`.

### 3.3 Recent rank persistence

Between 2015–19 and 2022–24, rank persistence was high in both sexes: 0.7883 among men (n=557; 95% spatial-block interval 0.7186–0.8408 using 40 blocks) and 0.7758 among women (n=554; 0.7216–0.8193). With 40 contiguous blocks, the paired sex difference was 0.0125 (−0.0478 to 0.0676), which was not distinguishable from zero. The 20- and 60-block intervals likewise included zero.

The contrast between long-term and recent comparisons indicates that the greatest reordering occurred over the longer interval beginning in 2000–04. The post-2015 ordering was considerably more stable in both sexes.

### 3.4 Quintile mobility

Table 4 presents the percentage of microregions remaining in the same e0–80 quintile and moving by at least two quintiles. Between 2000–04 and 2022–24, 21.90% of male microregions remained in the same quintile, while 44.70% moved by at least two quintiles. Among women, 35.02% remained in the same quintile and 25.27% moved by at least two quintiles. These descriptive transitions are consistent with greater long-term rank mobility among men.

Between 2015–19 and 2022–24, same-quintile retention increased to 47.40% among men and 50.90% among women; the share moving by at least two quintiles fell to 13.11% and 11.91%, respectively.

**Table 4. Quintile transition summaries**

| Sex | Comparison | Same quintile (%) | Moved at least two quintiles (%) |
|---|---|---:|---:|
| Men | 2000–04 vs 2015–19 | 25.13 | 38.78 |
| Women | 2000–04 vs 2015–19 | 40.07 | 21.66 |
| Men | 2000–04 vs 2022–24 | 21.90 | 44.70 |
| Women | 2000–04 vs 2022–24 | 35.02 | 25.27 |
| Men | 2015–19 vs 2022–24 | 47.40 | 13.11 |
| Women | 2015–19 vs 2022–24 | 50.90 | 11.91 |

### 3.5 Absolute changes in temporary life expectancy

Rank mobility describes relative position, so it does not establish whether microregions gained or lost years of temporary life expectancy. We therefore calculated the paired change in e0–80 between 2000–04 and 2022–24 for every microregion in the fixed sex-specific panels. These are unweighted territorial summaries: each microregion contributes once, irrespective of population size. The empirical 10th and 90th percentiles are order-statistic summaries; no additional uncertainty interval is attached to these descriptive changes.

**Table 5. Absolute change in e0–80 between 2000–04 and 2022–24**

| Sex | n | Mean change (years) | Median change (years) | P10 (years) | P90 (years) | Microregions with increase | Microregions with decrease |
|---|---:|---:|---:|---:|---:|---:|---:|
| Men | 557 | 0.755 | 1.014 | −2.047 | 3.210 | 358 (64.3%) | 199 (35.7%) |
| Women | 554 | 0.950 | 1.039 | −0.327 | 2.040 | 466 (84.1%) | 88 (15.9%) |

The mean change was positive in both sex-specific panels, but the distribution was heterogeneous: 199 male and 88 female microregions had lower e0–80 in 2022–24 than in 2000–04. The wider lower tail among men indicates that the stronger male rank reordering coexisted with a more dispersed pattern of absolute territorial changes. These summaries are not population-weighted and do not identify causes of local change.

### 3.6 Sensitivity to the minimum-death threshold

The fixed-panel definition was recalculated using minimum thresholds of 50, 75, 100, 125, 150, 200 and 250 deaths per sex-period. Across these specifications, the long-term Spearman correlation between 2000–04 and 2022–24 changed only modestly: from 0.2180 to 0.2096 among men and from 0.5511 to 0.5639 among women. The corresponding descriptive difference (men minus women) remained negative, ranging from −0.3332 to −0.3543. The panel sizes declined from 557 to 552 among men and from 557 to 535 among women as the threshold increased from 50 to 250 deaths. The P90–P10 endpoint values were also similar across thresholds: 2.91 years among men and 1.58–1.60 years among women in 2022–24. These results indicate that the direction and approximate magnitude of the long-term sex contrast are not driven by the specific 100-death cutoff. This threshold sensitivity is descriptive; spatial-bootstrap intervals were not recalculated for each alternative threshold.

**Table 6. Sensitivity of long-term rank association to the minimum-death threshold**

| Minimum deaths | Men n | Men rho | Women n | Women rho | Difference in rho (men − women) |
|---:|---:|---:|---:|---:|---:|
| 50 | 557 | 0.2180 | 557 | 0.5511 | −0.3332 |
| 75 | 557 | 0.2180 | 554 | 0.5531 | −0.3351 |
| 100 (primary) | 557 | 0.2180 | 554 | 0.5531 | −0.3351 |
| 125 | 555 | 0.2108 | 553 | 0.5510 | −0.3402 |
| 150 | 555 | 0.2108 | 553 | 0.5510 | −0.3402 |
| 200 | 554 | 0.2103 | 545 | 0.5538 | −0.3435 |
| 250 | 552 | 0.2096 | 535 | 0.5639 | −0.3543 |

Note: Each threshold defines a new sex-specific balanced panel requiring the threshold to be met in all six periods. The difference in correlations is descriptive and does not have a separately estimated confidence interval in this threshold analysis.

**Available-case rank sensitivity.** Pairwise Spearman correlations using all stable observations available in both periods were: men, 0.3668 (n=557), 0.2180 (n=557), and 0.7883 (n=557); women, 0.6269 (n=554), 0.5531 (n=554), and 0.7690 (n=556), for 2000–04 versus 2015–19, 2000–04 versus 2022–24, and 2015–19 versus 2022–24, respectively. The first two comparisons reproduce the fixed-panel estimates because their available-case samples equal the fixed panels. In the recent female comparison, two additional microregions are available under pairwise inclusion, and the correlation is 0.7690 rather than 0.7758 in the 554-unit fixed panel. These are descriptive sensitivity estimates without separate spatial-bootstrap intervals.

## 4. Discussion

The results identify two related but distinct features of territorial change in temporary life expectancy. The P90–P10 gap narrowed between 2000–04 and 2022–24 in both sex-specific panels, showing that the distance between the 90th and 10th percentiles of the microregional distribution became smaller. This is evidence of a narrower distribution, not by itself evidence that all territories improved at similar rates or that the full distribution became more equal under every measure. The pandemic interval interrupted the downward pattern: the P90–P10 gap increased in 2020–21 relative to 2015–19 in both sexes, before declining again in 2022–24. The percentile gap in the final period was slightly below its 2015–19 value in both panels. Mean unweighted e0–80 increased between 2000–04 and 2022–24 in both panels, but the territorial distribution of absolute changes was heterogeneous: 199 male and 88 female microregions had lower values in the final period.

The rank results show that this narrowing coexisted with changes in the relative ordering of microregions. The long-term Spearman correlations were positive but modest among men (0.2180 for 2000–04 versus 2022–24) and higher among women (0.5531). These values indicate that some rank association persisted, particularly among women; they do not imply that the original ordering was either fully preserved or completely reversed. The paired spatial-block contrasts provide the direct evidence for the sex difference: the men-minus-women differences were negative in both long-term comparisons, and their intervals excluded zero at 20, 40 and 60 blocks. Importantly, the same pattern remained when both sexes were restricted to the common panel of 554 microregions. This sensitivity analysis makes it unlikely that the long-term contrast is an artefact of the three-territory difference between the sex-specific panels.

The temporal pattern was not uniform. Between 2015–19 and 2022–24, Spearman correlations were high in both sexes (0.7883 among men and 0.7758 among women), while the paired sex contrast was close to zero and its interval included zero at all three block resolutions. This indicates substantial rank persistence over this more recent comparison, not an absence of territorial movement. The contrast with the longer comparisons should also be interpreted in light of their different time spans: a comparison covering more years provides more opportunity for relative positions to change. The results therefore support a distinction between long-term rank reordering and comparatively high recent rank persistence, rather than a claim that reordering stopped after 2015.

The quintile transitions offer a complementary descriptive perspective. Between 2000–04 and 2022–24, 44.70% of male microregions and 25.27% of female microregions moved by at least two quintiles; same-quintile retention was 21.90% and 35.02%, respectively. These patterns are consistent with the lower long-term Spearman correlation among men. However, quintiles are recalculated within each period. A transition therefore represents a change in relative position within the contemporaneous distribution, not a crossing of a fixed threshold in years of life expectancy. Nor does a quintile transition alone quantify the absolute gain or loss in e0–80.

The findings contribute to the study of territorial mortality differences by showing that distributional narrowing and rank persistence need not move together. They also illustrate why a single dispersion statistic cannot describe whether the same territories remain relatively advantaged or disadvantaged over time. The analysis complements Brazilian studies of regional mortality change and geographic inequalities in life expectancy (Borges, 2017; Boing et al., 2020; Almeida Calazans et al., 2023), while adding a longitudinal account of rank association across microregions and a direct paired comparison between sexes. Spearman correlation is used here as a measure of rank association related to the gamma-convergence literature; it is not presented as the formal gamma-convergence index. Likewise, the P90–P10 gap is a percentile-based measure of dispersion and should not be equated with the conventional standard deviation used in some sigma-convergence analyses.

The study does not identify the mechanisms behind the observed rank changes. Differential age- or cause-specific mortality, population composition, data quality and broader territorial conditions are plausible subjects for further investigation, but they were not tested as explanations in this analysis. In particular, results from separate cause-of-death decompositions cannot establish that a specific cause generated the rank reordering unless the decomposition is explicitly connected to the same e0–80 outcome, territorial universe and period comparisons. The present evidence is therefore descriptive and ecological: it documents how the distribution and relative ordering of territorial survival changed, not why those changes occurred or what happened to individuals within each microregion.

## 5. Limitations

First, e0–80 is an aggregate period life-table measure and depends on the quality of mortality and population exposure data. The SIM inputs were not corrected for underregistration, and records with unknown sex or age or unassignable municipality were excluded from microregional estimates. Registration completeness is known to vary geographically and over time in Brazil; consequently, observed territorial differences and rank changes may partly reflect differential data quality rather than mortality alone (Queiroz et al., 2020; Schmertmann & Gonzaga, 2018). The 100-death stability threshold is an inherited operational rule rather than a statistical guarantee of precision. The threshold sensitivity analysis (Section 3.6) showed that the long-term sex contrast remained negative across thresholds from 50 to 250 deaths, although spatial-bootstrap intervals were not recalculated for each threshold. Previous work on Brazilian small areas has shown that death-registration completeness and local estimation instability vary geographically and over time (Queiroz et al., 2020); the present analysis does not independently re-estimate registration completeness or propagate this source of uncertainty. Bayesian and probabilistic approaches developed for Brazilian small areas explicitly model uncertainty arising from underregistration and sparse events (Schmertmann & Gonzaga, 2018; Gonzaga et al., 2024). Second, the analysis is ecological and cannot support individual-level inference. Third, the graph-block bootstrap uses a breadth-first spanning-tree partition heuristic. Five alternative BFS tree realizations per block count were run, and their numerical interval summaries were inspected. Across these realizations, long-term sex-contrast intervals remained below zero and recent-comparison intervals included zero. This tests sensitivity to BFS tree realizations, not to a fundamentally different graph-partition family; spectral or multilevel methods remain untested. The adjacency edge list is structurally connected and contains no duplicate edges or self-loops, but its source municipal geometry, map edition, coordinate reference system and exact contiguity rule are not recoverable from the versioned materials. The spatial inference is therefore conditional on the supplied graph; independent reconstruction from the original polygons remains pending. The separate UF-cluster bootstrap is a robustness analysis, not a substitute for the graph-block procedure. Fourth, the fixed balanced panel excludes microregions flagged as unstable in any of the six periods; results may therefore differ from available-case analyses that allow the territorial composition to vary. Fifth, the spatial-block bootstrap intervals are conditional on the estimated e0–80 values: they quantify uncertainty from resampling geographic blocks, but do not propagate uncertainty from the underlying mortality counts, population exposures, or life-table construction. The P90–P10 spatial-block intervals are now reported, including the endpoint change, but remain conditional on the supplied adjacency graph and estimated e0–80 values. They do not propagate uncertainty from death counts, population exposures or life-table construction; the manuscript therefore does not interpret them as total uncertainty for the demographic estimand. Finally, two eligible units were absent from the adjacency edge list and treated as singleton blocks; this limitation should be considered when interpreting spatial-block uncertainty.

## 6. Conclusion

Between 2000–04 and 2022–24, the P90–P10 distribution of temporary life expectancy narrowed across Brazilian microregions, while rank persistence over the same long-term comparison was lower among men than women. The common-panel sensitivity analysis and paired spatial-block bootstrap support this sex contrast. Between 2015–19 and 2022–24, rank correlations were high in both sexes, although this shorter comparison should not be interpreted as evidence that territorial movement ceased. Mean unweighted e0–80 increased in both sex-specific panels over the full interval, but declines remained in 199 male and 88 female microregions. Taken together, the findings show that average territorial gains, distributional narrowing and rank persistence describe distinct dimensions of the geography of survival in Brazil.

## Data and code availability

The mortality inputs are publicly available from the Ministry of Health's SIM open-data portal (https://dadosabertos.saude.gov.br/dataset/sim). Municipal population-by-age-and-sex estimates are provided through the Ministry of Health/DATASUS population data portal (https://www.gov.br/saude/pt-br/composicao/seidigi/demas/dados-populacionais/dados-populacionais). The territorial framework is documented by IBGE's regional-division materials (https://www.ibge.gov.br/biblioteca/visualizacao/monografias/GEBIS%20-%20RJ/DRB/Divisao%20regional_v01.pdf). The derived microregional analytical file, fixed-panel P90–P10 estimates and spatial-bootstrap intervals, complete fixed-panel quintile transition matrices and their supplementary presentation, adjacency data, territorial crosswalk reconciliation, statistical scripts, common-panel bootstrap sensitivity results, alternative-BFS partition sensitivity outputs, P90–P10 bootstrap results and their supplementary report, and bootstrap reports are archived in the EXPVIDA repository. For double-anonymous peer review, an anonymized repository link should be supplied at submission; the identifying repository link and branch should be disclosed after the review process. The versioned working copy for this manuscript is maintained in the `revisao-artigo-v0.4-2026-12` branch.

## Ethics statement

Ethics approval was not applicable because the study is a secondary analysis of publicly available, aggregated mortality and population data and contains no individually identifiable records.

## Declarations

Funding, competing interests, author contributions, author names, affiliations, corresponding-author details, and ORCID identifiers must be confirmed on the separate title page and in the submission system before submission.

## References

Almeida Calazans, J., Guimarães, R., & Nepomuceno, M. R. (2023). Diferenciais regionais da mortalidade no Brasil: contribuição dos grupos etários e de causas de óbito sobre a variação da esperança de vida e da dispersão da idade à morte entre 2008 e 2018. *Revista Brasileira de Estudos de População, 40*, e0244. https://doi.org/10.20947/S0102-3098a0244

Boing, A. F., Boing, A. C., Wagner, K. J. P., & Subramanian, S. V. (2020). Narrowing geographic inequality in life expectancy in Brazil: A multilevel analysis between 1991 and 2010. *Public Health, 180*, 102–108. https://doi.org/10.1016/j.puhe.2019.11.015

Borges, G. M. (2017). Health transition in Brazil: Regional variations and divergence/convergence in mortality. *Cadernos de Saúde Pública, 33*(8), e00080316. https://doi.org/10.1590/0102-311X00080316

Borges, G. M. (2018). Teorías y medidas de convergencia demográfica: una aplicación a nivel subnacional en América Latina. *Notas de Población, 45*(106), 37–64. Comisión Económica para América Latina y el Caribe. https://www.cepal.org/es/publicaciones/43794-teorias-medidas-convergencia-demografica-aplicacion-nivel-subnacional-america

Boyle, G. E., & McCarthy, T. G. (1999). Simple measures of convergence in per capita GDP: A note on some further international evidence. *Applied Economics Letters, 6*(6), 343–347. https://doi.org/10.1080/135048599353041

DATASUS. (n.d.). *Sistema de Informação sobre Mortalidade (SIM): bancos de dados de disseminação de mortalidade*. Ministério da Saúde. https://dadosabertos.saude.gov.br/dataset/sim

Gonzaga, M. R., Queiroz, B. L., Freire, F. H. M. A., Monteiro-da-Silva, J. H. C., Lima, E. E. C., Silva-Júnior, W. P., Diógenes, V. H. D., Flores-Ortiz, R., da Costa, L. C. C., Pinto-Junior, E. P., Ichihara, M. Y., Teixeira, C. S. S., Alves, F. J. O., Rocha, A. S., Ferreira, A. J. F., Barreto, M. L., Katikireddi, S. V., Dundas, R., & Leyland, A. H. (2024). Estimation and probabilistic projection of age- and sex-specific mortality rates across Brazilian municipalities between 2010 and 2030. *Population Health Metrics, 22*, Article 9. https://doi.org/10.1186/s12963-024-00329-x

Instituto Brasileiro de Geografia e Estatística. (1990). *Divisão regional do Brasil em mesorregiões e microrregiões geográficas*. IBGE. https://www.ibge.gov.br/biblioteca/visualizacao/monografias/GEBIS%20-%20RJ/DRB/Divisao%20regional_v01.pdf

Janssen, F., van den Hende, A., de Beer, J. A. A., & van Wissen, L. J. G. (2016). Sigma and beta convergence in regional mortality: A case study of the Netherlands. *Demographic Research, 35*, 81–116. https://doi.org/10.4054/DemRes.2016.35.4

Martin, J., Camarda, C. G., & Riffe, T. (2025). Spatial trends in mortality convergence: The cases of France, Italy, and Spain, 1975–2019. *European Journal of Population, 41*, Article 21. https://doi.org/10.1007/s10680-025-09745-7

Ministério da Saúde. (2025). *Estudo de estimativas populacionais por município, idade e sexo: 2000–2024*. https://www.gov.br/saude/pt-br/composicao/seidigi/demas/dados-populacionais/dados-populacionais

Preston, S. H., Heuveline, P., & Guillot, M. (2001). *Demography: Measuring and modeling population processes*. Blackwell Publishers.

Queiroz, B. L., Lima, E. E. C., Freire, F. H. M. A., & Gonzaga, M. R. (2020). Temporal and spatial trends of adult mortality in small areas of Brazil, 1980–2010. *Genus, 76*, Article 36. https://doi.org/10.1186/s41118-020-00105-3

Schmertmann, C. P., & Gonzaga, M. R. (2018). Bayesian estimation of age-specific mortality and life expectancy for small areas with defective vital records. *Demography, 55*(4), 1363–1388. https://doi.org/10.1007/s13524-018-0695-2

Spearman, C. (1904). The proof and measurement of association between two things. *The American Journal of Psychology, 15*(1), 72–101. https://doi.org/10.2307/1412159
