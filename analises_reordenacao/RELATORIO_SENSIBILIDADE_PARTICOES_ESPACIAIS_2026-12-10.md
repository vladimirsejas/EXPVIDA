# Sensitivity to alternative graph partitions — fixed balanced panels

Date: 10 December 2026  
Branch: `analise-spearman-espacial-2026-12`

## Design

The primary spatial-block bootstrap uses fixed sex-specific panels of 557 male and 554 female microregions stable across all six periods. The main analysis uses 5,000 replications for each graph-contiguous partition (20, 40 and 60 blocks).

To assess dependence on the particular spanning tree, five alternative partitions were generated at each resolution by randomizing the BFS root and neighbor traversal order. Each alternative partition was evaluated with 1,000 paired block-bootstrap replications. The same sampled block sequence was used for both sexes.

The sensitivity analysis focused on the long-term comparison (2000–04 versus 2022–24) and the recent comparison (2015–19 versus 2022–24), including sex-specific Spearman intervals and the paired contrast rho(men)-rho(women).

## Results

Across all five alternative partitions at each resolution:

- The 95% intervals for the long-term sex contrast remained entirely below zero.
- The 95% intervals for the recent sex contrast included zero at every resolution and in all five partition realizations.
- The sex-specific rank-correlation intervals remained positive, and female rank persistence remained higher than male rank persistence in the long-term comparison.
- The range of interval endpoints across alternative partitions is archived in `sensibilidade_replicas_particao_espacial.csv`.

The conclusion is therefore not an artifact of the single deterministic spanning tree used for the primary 5,000-replication bootstrap.

## Limitations

This sensitivity analysis varies the BFS spanning-tree realization, not the underlying graph-partition family. Spectral or multilevel graph partitioning would provide a further, distinct sensitivity analysis. The 1,000 replications per alternative partition are intended to assess partition sensitivity; primary confidence intervals remain based on 5,000 replications for each 20/40/60-block configuration.

## Reproducibility

- Primary analysis: `bootstrap_spearman_blocos_espaciais.py`
- Partition sensitivity: `bootstrap_spearman_partition_sensitivity.py`
- Summary output: `sensibilidade_replicas_particao_espacial.csv`
