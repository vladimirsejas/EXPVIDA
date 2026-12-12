# Audit of the companion cause-specific manuscript

**Date:** 12 December 2026  
**Source audited:** Convergence Without Stability: Territorial Convergence, Rank Reordering, and Cause-Specific Dynamics Across Brazilian Microregions, 2000–2024 (PDF, 7 pages)  
**Scope:** internal scientific, numerical, methodological and editorial audit.  
**Disposition:** not ready for submission in its present form.

## 1. Scientific contribution worth preserving

The manuscript's strongest distinctive contribution is the combination of (i) long-term territorial rank reordering, (ii) the association between male rank changes and homicide-rate changes, (iii) cause-removal counterfactuals, and (iv) the 13-group Shapley decomposition of the change in male territorial variance in e1–80.

The reported endpoint variance change is 1.1402 − 3.8574 = −2.7172 years². The 13 printed Shapley contributions sum to −2.7172 years² (rounding-level closure), consistent with the reported numerical closure error −4.44 × 10⁻¹⁶. This verifies arithmetic closure of the displayed table, not independent reproduction of the life-table counterfactuals or Shapley algorithm.

The reported male homicide-rank association is rho=0.7477 (n=557; 95% interval 0.6262–0.8069); the female association is rho=0.3749 (n=554; 0.2782–0.4539). Removing aggression/legal intervention raises male rank persistence from 0.1758 to 0.3165. These are descriptive ecological associations and must not be written as causal effects.

## 2. Scientific and methodological corrections required

### 2.1 Objective-method-results mismatch

The abstract and methods announce beta convergence, partial rank correlations, spatial concentration, age-specific mortality comparisons, and multiple life-course indicators (e0, e0–80, e15, e60 and q15–60). The displayed results do not provide a complete results section, table or figure for several of these announced analyses.

**Correction required:** either provide the complete estimates, uncertainty and interpretation for each announced analysis, or remove the unsupported promises from the objective and methods. Do not retain an analysis in Methods merely because it was planned.

### 2.2 Shapley decomposition scope

Table 3 decomposes the male variance change only. The manuscript's framing around male–female divergence can lead readers to expect equivalent female cause contributions.

**Correction required:** state clearly that the 13-group decomposition is male-only and restrict the claims accordingly, or produce a corresponding female decomposition with the same estimand, period endpoints, cause taxonomy, closure checks and uncertainty method. Do not imply that the male decomposition explains the sex contrast by itself.

### 2.3 Counterfactual life-table definition

The text describes an exact Shapley decomposition but does not fully specify, in the displayed manuscript, how cause-specific rates are substituted into the life table, how the all-cause schedule is reconstructed, how interactions are allocated, and how the variance functional is evaluated under every coalition.

**Correction required:** provide the formal definition of the coalition value function, cause-group rate construction, life-table recomputation, variance definition and Shapley allocation. State whether population exposures are fixed or vary across counterfactuals. Include code and a machine-readable closure table.

### 2.4 Uncertainty for cause contributions

The manuscript reports UF-clustered intervals for selected cause contributions, but the relationship between those intervals, the Shapley decomposition and the bootstrap resampling scheme needs a complete algorithmic description. The reported aggression contrast interval (−0.6562 to +0.0120) includes zero; the prose must not describe this contrast as statistically unambiguous. Circulatory and neoplastic intervals are wholly below zero in the reported analysis.

**Correction required:** show the exact bootstrap estimand, number of replicates, seed, resampling unit, percentile/BCa interval method, and whether the decomposition is recomputed inside each replicate.

### 2.5 Full-panel and restricted-panel definitions

The manuscript uses 558 microregions and a restricted panel of 520, while homicide correlations have sex-specific valid n values (557 and 554) and restricted n=519. These sample sizes can be valid, but the selection rule and exclusions must be listed and auditable.

**Correction required:** include a supplementary exclusion table by code, sex and reason; distinguish full-panel rank persistence from complete-case homicide correlations; explain the 38 exclusions in the restricted panel and any additional missing observations.

### 2.6 Cause taxonomy

The text says cross-sectional/period tables use 12 groups while longitudinal Shapley uses 13 groups, separating firearm and other undetermined intent. This is defensible only if the mapping is explicit and exhaustive.

**Correction required:** add a cause-code crosswalk showing ICD-10 groups, mutually exclusive membership, treatment of undetermined intent, COVID-19, ill-defined causes and all residual categories. Confirm that each death is assigned once and that the cause totals reconcile to the all-cause denominator in each period, sex and microregion.

### 2.7 Interpretation of ill-defined causes

The reported +0.6063 years² contribution from ill-defined and unspecified causes widens variance while ill-defined mortality falls from 11.68% to 5.25%. This is a data-quality-sensitive result, not a biological or epidemiological mechanism.

**Correction required:** make explicit that changing cause certification/classification can alter the decomposition and that the result is not evidence that better registration itself worsened survival. Include sensitivity analyses for merged cause groups and alternative exposure weighting only if their outputs are archived and reproducible.

## 3. Numerical checks visible in the PDF

- Male variance change: 1.1402 − 3.8574 = −2.7172 years².
- Female variance change: 0.3621 − 1.0294 = −0.6673 years².
- Male endpoint variance reduction: approximately 70.4%.
- Female endpoint variance reduction: approximately 64.8%.
- Sum of the 13 printed male Shapley contributions: −2.7172 years².
- Male aggression Shapley share: 23.1% of net male variance change, with contribution −0.6278 years².
- Ill-defined/unspecified contribution: +0.6063 years² (−22.3% of net change).

These are checks of displayed arithmetic and reported values. They do not establish source-data provenance, algorithmic reproducibility or statistical validity.

## 4. Editorial defects in the supplied PDF

1. Page 2 contains a stray 2222 before the conclusion.
2. Page 4 contains corrupted mathematical notation at the end of the Shapley-method paragraph.
3. Several methods announced in the abstract are not matched by displayed results.
4. The article lacks figures/maps supporting its announced spatial-concentration objective.
5. The references omit DOI/URL details for several entries and need a citation-to-reference audit.
6. The text needs consistent notation for e1–80, e0–80, variance units (years²), rho and confidence intervals.

## 5. Recommended editorial strategy

Do not merge this paper into the Spatial Demography manuscript. The estimands differ: this paper's primary indicator is e1–80 and its distinct contribution is cause-specific decomposition; the Spatial Demography paper uses e0–80 and focuses on distributional narrowing and rank reordering.

For this companion manuscript, the defensible route is to narrow the central claim to the analyses fully reported and reproducible, or complete the missing analyses before submission. The current PDF should not be submitted unchanged.

## 6. Source limitation

The source available for this audit is a rendered PDF, not an editable manuscript source. This audit does not claim to have corrected the PDF itself. No numerical result or method was silently altered. A corrected manuscript file must be generated from the authors' editable source after the missing analyses and methodological definitions have been resolved.
