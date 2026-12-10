# Convergence Without Stability? Territorial Reordering of Survival across Brazilian Microregions, 2000–2024

**Target journal:** Spatial Demography  
**Version:** 0.4 — 10 December 2026  
**Status:** spatial-block analysis completed; analytical draft, not ready for submission.

## Abstract

**Background:** Territorial inequality in survival can decline while the relative positions of areas change. Dispersion and rank stability are distinct dimensions of territorial change.

**Objective:** To examine whether changes in the dispersion of temporary life expectancy coexist with territorial reordering across Brazilian microregions from 2000 to 2024, and whether the pattern differs between men and women.

**Data and methods:** We use the EXPVIDA microregional file, containing life-table indicators for 558 microregions across six periods. The primary outcome is temporary life expectancy from birth to age 80 (e0–80). Dispersion is summarized by the P90–P10 gap. Rank persistence is measured by Spearman correlations between paired microregional e0–80 values across periods. Uncertainty is assessed with 5,000 spatial-block bootstrap replications for graph-contiguous partitions of 20, 40 and 60 blocks, constructed from the microregion adjacency graph. Sex contrasts use paired resampling of the same spatial blocks for both sexes.

**Results:** The P90–P10 gap declined from 5.1 to 2.9 years among men and from 2.8 to 1.6 years among women between 2000–04 and 2022–24. Yet rank persistence over the same interval was lower among men (Spearman rho=0.218; 95% spatial-block interval 0.095–0.348 using 40 blocks) than among women (rho=0.553; 0.465–0.640). The paired difference (men minus women) was −0.335 (95% interval −0.445 to −0.214). These conclusions were directionally consistent across 20- and 60-block partitions. Between 2015–19 and 2022–24, rank persistence was high in both sexes (men 0.788; women 0.769), and the sex difference was not distinguishable from zero.

**Conclusion:** Declining territorial dispersion coexisted with substantial long-term reordering, particularly among men. The recent post-pandemic transition showed much greater rank persistence in both sexes. These results describe territorial rankings and dispersion; they do not identify causal mechanisms.

**Keywords:** temporary life expectancy; territorial inequality; rank stability; sigma convergence; microregions; Brazil; spatial demography.

## 1. Introduction

Territorial inequalities in survival are often assessed by comparing the dispersion of mortality or life-expectancy indicators across areas. A decline in dispersion is commonly interpreted as convergence. However, convergence in the distribution of outcomes does not imply that the same territories retain their relative positions. A country may exhibit a narrower gap between high- and low-survival areas while experiencing substantial changes in which areas occupy those positions.

This distinction is consequential for spatial demography. If territorial rankings are unstable, policies based on historical disadvantage may fail to identify the areas currently facing the greatest relative disadvantage. Conversely, high rank persistence suggests that territorial positions remain comparatively durable even when overall dispersion changes.

This study separates two dimensions of territorial change in Brazil: (1) sigma convergence, measured by the P90–P10 gap in temporary life expectancy, and (2) rank persistence, measured by Spearman correlations between the same microregions across periods. We examine six periods from 2000–04 to 2022–24 and compare men and women.

Our central question is: **Did the decline in territorial dispersion of survival coincide with stable territorial rankings, or did Brazilian microregions change their relative positions—and did this reordering differ by sex?**

## 2. Data and methods

### 2.1 Study area, units and periods

The unit of analysis is the Brazilian microregion as represented in the EXPVIDA analytical file. The analysis includes up to 558 microregions, with pairwise comparisons restricted to territories observed in both periods and flagged as stable (instavel=0). The six periods are 2000–04, 2005–09, 2010–14, 2015–19, 2020–21 (pandemic), and 2022–24.

### 2.2 Outcome

The principal outcome is temporary life expectancy from birth to age 80 (e0–80), calculated from abridged life tables. It represents expected years lived between ages 0 and 80 under the period-specific mortality schedule. It should not be confused with the H10 Shapley estimand, which uses e1–80 and addresses a different question.

### 2.3 Sigma convergence

For each sex and period, territorial dispersion is summarized by the difference between the 90th and 10th percentiles of the microregional e0–80 distribution (P90–P10). A decline in this gap is interpreted as sigma convergence in the observed distribution. It does not imply that all territories improved at the same rate or that territorial ranks remained unchanged.

Between 2000–04 and 2022–24, the P90–P10 gap declined from 5.1 to 2.9 years among men and from 2.8 to 1.6 years among women. These descriptive estimates are drawn from the EXPVIDA versioned analytical summary and must be regenerated from the frozen input before journal submission.

### 2.4 Rank persistence and reordering

For each sex, Spearman's rank correlation was calculated between paired microregional e0–80 values in two periods. The primary long-term comparisons are 2000–04 versus 2015–19 and 2000–04 versus 2022–24. The recent comparison is 2015–19 versus 2022–24. Pairwise samples include territories present in both periods and flagged stable in the source file.

A lower positive correlation indicates weaker persistence in relative territorial ordering and therefore greater rank reordering. It does not by itself indicate a change in dispersion, absolute improvement, or deterioration.

### 2.5 Cluster bootstrap and sex comparison

Uncertainty was estimated using 5,000 bootstrap replications. The 27 UFs were sampled with replacement, retaining all eligible microregions within each selected UF. This preserves within-UF clustering and the paired temporal structure of the microregional observations. Percentile 95% intervals are the 2.5th and 97.5th percentiles of the bootstrap distribution. The random seed was 20261210.

Sex differences were tested using a paired cluster bootstrap: the same sequence of sampled UFs was used for men and women in each replication. The contrast is rho(men) minus rho(women). This directly tests the difference between correlations rather than comparing separate confidence intervals.

This approach accounts for clustering at the UF level but does not constitute a bootstrap based on contiguous microregional blocks. The repository contains a microregion adjacency file; a sensitivity analysis using contiguous spatial blocks of 20, 40 and 60 units remains necessary before submission. The spatial-block analysis was implemented using a breadth-first spanning tree of the adjacency graph, partitioned into connected subtrees. The 555 microregions represented in the adjacency file form one connected component; two eligible microregions (33013 and 35054) have no edge in that file and were retained as singleton blocks. Block sizes were 18–43 for 20 blocks, 8–22 for 40 blocks, and 5–14 for 60 blocks (including the two singletons). This is a graph-contiguous sensitivity analysis; it does not establish that the chosen partition is unique or eliminate all dependence on partition construction. UF-cluster intervals are retained as a separate robustness analysis.

### 2.6 Quintile transitions

As a descriptive complement, microregions were classified into sex- and period-specific quintiles of e0–80. Transition matrices were calculated for the same three period comparisons. The share remaining in the same quintile and the share moving by at least two quintiles were used to summarize rank mobility. Quintiles are relative to each period's distribution and should not be interpreted as fixed life-expectancy thresholds.

## 3. Results

### 3.1 Declining dispersion

The P90–P10 gap narrowed between 2000–04 and 2022–24 in both sexes: from 5.0812 to 2.9068 years among men and from 2.7590 to 1.6012 years among women. This is consistent with sigma convergence in the distribution of e0–80. It does not establish that territorial trajectories were parallel.

### 3.2 Long-term rank reordering

Among men, Spearman's correlation was 0.3668 (n=557; 95% UF-bootstrap interval 0.2138–0.5750) between 2000–04 and 2015–19, and 0.2180 (n=557; 0.0673–0.4027) between 2000–04 and 2022–24.

Among women, the corresponding correlations were higher: 0.6269 (n=554; 0.5168–0.7194) and 0.5531 (n=554; 0.4442–0.6450), respectively. Thus, territorial rank persistence over the long term was lower among men.

With 40 contiguous blocks, the paired difference in correlations (men minus women) was −0.2601 (95% interval −0.3749 to −0.1295) for 2000–04 versus 2015–19, and −0.3351 (−0.4453 to −0.2143) for 2000–04 versus 2022–24. Both intervals excluded zero. The corresponding estimates remained negative for 20 and 60 blocks.

### 3.3 Recent rank persistence

Between 2015–19 and 2022–24, rank persistence was high in both sexes: 0.7883 among men (n=557; 95% UF-bootstrap interval 0.6819–0.8473) and 0.7690 among women (n=556; 0.7160–0.8118). With 40 contiguous blocks, the paired sex difference was 0.0192 (−0.0424 to 0.0774), which was not distinguishable from zero. The 20- and 60-block intervals likewise included zero.

The contrast between long-term and recent comparisons indicates that the greatest reordering occurred over the longer interval beginning in 2000–04. The post-2015 ordering was considerably more stable in both sexes.

### 3.4 Quintile mobility

Between 2000–04 and 2022–24, 21.9% of male microregions remained in the same e0–80 quintile, while 44.7% moved by at least two quintiles. Among women, 35.0% remained in the same quintile and 25.3% moved by at least two quintiles. These descriptive transitions are consistent with greater long-term rank mobility among men.

Between 2015–19 and 2022–24, same-quintile retention increased to 47.40% among men and 50.00% among women; the share moving by at least two quintiles fell to 13.11% and 11.87%, respectively.

## 4. Discussion

The findings show why dispersion and rank stability should be treated as distinct dimensions of territorial change. The P90–P10 gap declined in both sexes, indicating a narrowing of the distribution of temporary life expectancy. Yet the rank correlations reveal that this convergence did not occur with stable territorial ordering. The long-term association between microregional positions was especially weak among men.

The sex contrast is not uniform across time. Men showed lower rank persistence than women in comparisons beginning in 2000–04, and the paired bootstrap supports those differences. In contrast, the 2015–19 to 2022–24 comparison showed high rank persistence in both sexes and no statistically distinguishable difference. This suggests that the long-term reordering was not simply repeated at the same intensity in the most recent period.

The quintile transitions provide an interpretable complement to the correlations. The larger proportion of men moving at least two quintiles between 2000–04 and 2022–24 is consistent with the lower Spearman correlation. Because quintiles are recalculated within each period, these movements describe relative position, not fixed thresholds of survival.

The results do not identify why territories changed positions. Possible explanations include differential changes in mortality by age and cause, changes in population composition, data quality, and territorial development. These mechanisms require separate analyses. In particular, cause-specific mortality contributions should not be used to infer that a specific cause produced the rank reordering unless the relevant decomposition is explicitly linked to the same estimand and territorial ranking.

## 5. Limitations

First, e0–80 is an aggregate period life-table measure and depends on the quality of mortality and population exposure data. Second, the analysis is ecological and cannot support individual-level inference. Third, the UF bootstrap uses 27 clusters; although it preserves within-UF clustering, it does not fully model spatial dependence between neighboring microregions across UF boundaries. Fourth, the contiguous-block bootstrap uses one deterministic breadth-first spanning-tree partition for each requested block count; alternative graph partition algorithms and repeated partition realizations should be examined in future sensitivity work. Fifth, P90–P10 was recalculated from the frozen source file and archived with the analysis outputs. Finally, the microregion universe should be reconciled with the 586 historical codes in the territorial registry. Two eligible units were absent from the adjacency edge list and treated as singleton blocks; this limitation should be considered when interpreting spatial-block uncertainty.

## 6. Conclusion

Brazilian microregions experienced a narrowing of the territorial distribution of temporary life expectancy between 2000–04 and 2022–24, but this sigma convergence coexisted with substantial changes in relative territorial ordering. Long-term rank reordering was stronger among men than women. In the more recent 2015–19 to 2022–24 interval, territorial rankings were considerably more stable in both sexes. The distinction between convergence and rank stability is therefore essential to describing the geography of survival in Brazil.

## Data and code availability

The input data and reproducible analysis scripts are maintained in the EXPVIDA GitHub repository. The analysis branch for this version is `analise-spearman-espacial-2026-12`.

## Declarations

Author names, affiliations, funding, ethics statement, conflicts of interest, and contribution statements must be completed before submission.

## References

The bibliography requires a systematic update and verification against the final framing of the manuscript. References from the earlier EXPVIDA manuscript should not be carried forward automatically; each cited work must be checked for bibliographic accuracy and direct relevance to sigma convergence, rank mobility, spatial demography, and Brazilian mortality.
