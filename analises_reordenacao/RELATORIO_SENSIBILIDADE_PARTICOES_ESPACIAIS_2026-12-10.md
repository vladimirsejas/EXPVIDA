# Sensitivity to alternative graph partitions

Date: 10 December 2026  
Branch: `analise-spearman-espacial-2026-12`

## Design

The main spatial-block bootstrap used one deterministic breadth-first spanning-tree partition at each resolution (20, 40 and 60 blocks), with 5,000 bootstrap replications. To assess whether conclusions depended on the particular spanning tree, five additional partitions were generated at each resolution by randomizing the BFS root and neighbor traversal order. Each alternative partition was evaluated with 1,000 paired block-bootstrap replications.

The sensitivity analysis focused on the two substantive contrasts: 2000–04 versus 2022–24 (long-term reordering) and 2015–19 versus 2022–24 (recent rank persistence). It estimated the sex-specific Spearman intervals and the paired difference rho(men)-rho(women).

## Results

Across all 5 alternative partitions at each resolution:

- The 95% intervals for the long-term sex contrast (men minus women) remained entirely below zero.
- The 95% intervals for the recent sex contrast included zero at every resolution and in all five partition realizations.
- The sex-specific rank-correlation intervals remained positive and their relative ordering did not reverse: female rank persistence remained higher than male rank persistence in the long-term comparison.
- The range of interval endpoints across alternative partitions is archived in `sensibilidade_replicas_particao_espacial.csv`.

This supports the conclusion that the main finding is not an artifact of the single deterministic spanning tree used for the 5,000-replication primary bootstrap.

## Limitations

This is a sensitivity analysis across five alternative realizations of the same BFS spanning-tree partition heuristic. It does not compare fundamentally different graph-partition algorithms (for example, spectral or multilevel graph partitioning). The 1,000 bootstrap replications per alternative partition are used to assess partition sensitivity, while the primary intervals remain those based on 5,000 replications per 20/40/60-block configuration.

## Reproducibility

- Primary analysis: `bootstrap_spearman_blocos_espaciais.py`
- Partition sensitivity: `bootstrap_spearman_partition_sensitivity.py`
- Summary output: `sensibilidade_replicas_particao_espacial.csv`
