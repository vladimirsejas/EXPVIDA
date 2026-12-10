# Editorial and reproducibility audit — manuscript v0.4

**Date:** 10 December 2026  
**Working branch:** `revisao-artigo-v0.4-2026-12`  
**Manuscript:** `manuscritos/Convergence_Without_Stability_v0.4.md`  
**Scope:** corrections directly supported by the current versioned repository and explicit separation of completed work from unresolved scientific limitations.

## 1. Corrections completed in this branch

### 1.1 IBGE geographic reference
The bibliography entry for IBGE (1990) previously pointed to a generic, legacy regional-divisions landing page. It now points to the IBGE-hosted PDF of *Divisão regional do Brasil em mesorregiões e microrregiões geográficas*. The data-availability section already used this PDF URL; the bibliography and data-availability reference are now consistent.

### 1.2 Bootstrap report synchronized with the review branch
The spatial-block bootstrap report previously identified the original analysis branch as its working branch and omitted the common-panel sensitivity. It now identifies `revisao-artigo-v0.4-2026-12` as the review branch, preserves the original branch as provenance, and includes all nine common-panel contrasts (554 microregions, 5,000 replications, 20/40/60 blocks).

### 1.3 Common-panel sensitivity and panel composition
The manuscript's common-panel sensitivity is documented in the bootstrap report as a direct test of whether the sex contrast depends on the three-unit difference between the fixed male and female panels. The long-term contrasts remain negative with intervals excluding zero at all three block resolutions; the 2015–19 versus 2022–24 contrast includes zero at all three resolutions.

### 1.4 PRNG documentation
The common-panel script uses an explicit xorshift32 generator. The primary sex-specific bootstrap script uses NumPy `default_rng` (PCG64). The common-panel script's misleading comment suggesting that its stream matched the primary analysis runner has been corrected. The two streams are distinct; reproducibility must be assessed within each script using its own recorded seed and implementation.

## 2. Numerical and interpretive checks against the versioned results

The manuscript's core reported quantities are internally aligned with the archived outputs reviewed for this audit:

- Fixed panels: 557 male and 554 female microregions.
- P90–P10: men 5.0812 years (2000–04) to 2.9068 (2022–24); women 2.7590 to 1.5992.
- Spearman, 2000–04 versus 2022–24: men 0.2180 (40-block interval 0.0945–0.3480); women 0.5531 (0.4650–0.6400).
- Paired sex contrast, same comparison: −0.3351 (40-block interval −0.4453 to −0.2143).
- Recent comparison, 2015–19 versus 2022–24: high rank correlations in both sexes; paired sex contrast includes zero.
- Common-panel sensitivity: long-term contrasts remain negative and exclude zero; recent contrast includes zero.

The common-panel CSV is a sensitivity analysis of the sex contrast. It does not replace the sex-specific-panel estimates of the marginal Spearman correlations.

## 3. Issues that remain scientifically material

These are not silently described as resolved.

### 3.1 Provenance of the adjacency graph — open
The edge list is structurally consistent (1,556 unique undirected edges; no duplicate edges or self-loops; one connected component among 555 coded units). However, the repository does not preserve the source municipal geometry, map edition, CRS, municipality-to-microregion dissolve procedure, exact contiguity predicate, treatment of invalid polygons/islands, or a generator script. The spatial-block inference is therefore conditional on the supplied edge list. An independent reconstruction from source polygons remains necessary for full geographic reproducibility.

### 3.2 Spatial partition sensitivity — partial
Five alternative BFS spanning-tree realizations were tested at each block resolution, with 1,000 paired replications each. The long-term sex contrast remained negative and the recent contrast continued to include zero. This addresses dependence on the chosen BFS tree realization, but not dependence on the broader partitioning family. A materially different graph partition method (e.g. spectral or multilevel) remains untested.

### 3.3 Uncertainty propagation — open
The block bootstrap resamples geographic blocks conditional on the already estimated microregional e0–80 values. It does not propagate uncertainty from death counts, population exposures, mortality-rate estimation, or life-table construction. Its intervals must not be described as total uncertainty for the demographic estimand. A nested or otherwise justified procedure that propagates input/count uncertainty would be a stronger analysis, but requires access to the underlying count and exposure inputs and careful treatment of their dependence.

### 3.4 Fixed-panel selection — partially addressed
The fixed balanced panels improve longitudinal comparability but exclude units unstable in any period. Pairwise available-case estimates are described as a sensitivity analysis; their full numerical comparison should be rechecked and surfaced in a dedicated table before submission. The 554-unit common-panel analysis addresses the sex-panel composition contrast, not selection into the stable panel itself.

### 3.5 Outcome and convergence terminology — controlled, but title remains a reviewer risk
The manuscript correctly states that P90–P10 is a percentile spread, not the conventional standard deviation used in sigma-convergence, and that Spearman correlation is not the formal gamma-convergence index. The title's use of “Convergence” remains potentially provocative. It should be retained only if the abstract, introduction, discussion and cover letter consistently explain that the empirical result is distributional narrowing alongside rank association/reordering, not a claim to have estimated formal sigma- and gamma-convergence indices.

### 3.6 Absolute change versus rank movement — interpretive boundary
Quintile transitions and Spearman correlations describe relative position. They do not show which territories gained or lost the most years of e0–80, nor whether a territory's absolute survival improved. Any statement implying absolute territorial deterioration or improvement from rank movement alone would be unsupported. A supplementary table/map of absolute e0–80 changes would materially strengthen interpretation and should be derived from the frozen analytical file.

### 3.7 Reference audit — not yet complete
The IBGE URL inconsistency has been corrected. A complete citation-to-reference audit remains necessary: every in-text citation must map to one bibliography entry, every bibliography entry must be cited, and DOI/title/author/year metadata must be checked against publisher or Crossref records. Borges (2018), in particular, should not be treated as fully verified merely because it appears in the bibliography; the full metadata and source URL need confirmation.

## 4. Submission blockers still requiring evidence or author decisions

1. Recover and archive the original municipal geometry and the exact adjacency-generation procedure, or retain the current conditional-graph limitation prominently and avoid implying independent spatial reconstruction.
2. Run at least one fundamentally different graph partition sensitivity analysis.
3. Decide whether the journal-facing primary uncertainty claim is explicitly conditional on fixed e0–80 inputs; if not, develop and execute a defensible uncertainty-propagation analysis.
4. Produce and audit the pairwise available-case sensitivity table.
5. Produce absolute e0–80 change summaries alongside relative-rank transitions.
6. Complete the full citation/bibliography metadata audit and anonymized review package.
7. Confirm author details, contributions, funding, competing interests, and final AI-use disclosure.

## 5. Editorial disposition

**The corrections in sections 1–2 are completed in the review branch. The manuscript is not yet submission-ready.** The most consequential remaining weaknesses are adjacency provenance, incomplete uncertainty propagation, incomplete alternative partition-family sensitivity, and the absence of an explicit absolute-change companion to rank mobility. These are substantive reproducibility/inference issues, not cosmetic edits.
