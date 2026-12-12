#!/usr/bin/env python3
"""Spatial-block bootstrap CIs for fixed-panel P90-P10 gaps in e0-80.

Run from repository root:
python analises_reordenacao/bootstrap_p90_p10_blocos.py BRASIL_microrregioes.csv MICRORREGIOES_VIZINHAS.csv --out analises_reordenacao --B 5000

Intervals are conditional on the supplied adjacency graph and observed e0-80
values. They do not propagate death-count, exposure, or life-table uncertainty.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from bootstrap_spearman_blocos_espaciais import (
    PERIODS, fixed_panel_codes, make_partition
)

SEEDS = {20: 20261320, 40: 20261340, 60: 20261360}
ENDPOINTS = ("2000-2004", "2022-2024")


def weighted_gap(values, weights):
    keep = weights > 0
    sample = np.repeat(values[keep], weights[keep].astype(int))
    if len(sample) == 0:
        raise ValueError("Empty bootstrap sample")
    return float(np.quantile(sample, .90) - np.quantile(sample, .10))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("survival_csv")
    ap.add_argument("adjacency_csv")
    ap.add_argument("--out", default="analises_reordenacao")
    ap.add_argument("--B", type=int, default=5000)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(args.survival_csv, sep=";")
    edges = pd.read_csv(args.adjacency_csv, sep=";")
    import networkx as nx
    graph = nx.Graph()
    graph.add_edges_from(
        edges[["microrregiao_a", "microrregiao_b"]]
        .astype(int).itertuples(index=False, name=None)
    )
    eligible = set(df[(df.nivel == "microrregiao") &
                      (df.instavel == 0)].codigo.astype(int).unique())

    rows = []
    for k in (20, 40, 60):
        blocks = make_partition(graph, eligible, k)
        rng = np.random.default_rng(SEEDS[k])
        for sex, label in ((1, "men"), (2, "women")):
            panel = fixed_panel_codes(df, sex)
            codes = sorted(panel)
            lookup = {code: i for i, code in enumerate(codes)}
            bidx = [np.array([lookup[x] for x in sorted(block) if x in lookup],
                             dtype=int) for block in blocks]
            if any(len(x) == 0 for x in bidx):
                bidx = [x for x in bidx if len(x)]
            values = {}
            for period in PERIODS:
                part = df[(df.nivel == "microrregiao") &
                          (df.sexo == sex) & (df.periodo == period) &
                          (df.codigo.isin(panel))][["codigo", "e0_80"]].dropna()
                part = part.set_index("codigo").reindex(codes)
                if part.e0_80.isna().any():
                    raise ValueError(f"Missing fixed-panel e0-80 values: {label}, {period}")
                values[period] = part.e0_80.to_numpy(dtype=float)

            boot = {period: np.empty(args.B) for period in PERIODS}
            boot_change = np.empty(args.B)
            for r in range(args.B):
                chosen = rng.integers(0, len(bidx), size=len(bidx))
                weights = np.zeros(len(codes), dtype=np.int16)
                for j in chosen:
                    weights[bidx[j]] += 1
                for period in PERIODS:
                    boot[period][r] = weighted_gap(values[period], weights)
                boot_change[r] = boot[ENDPOINTS[1]][r] - boot[ENDPOINTS[0]][r]

            point = {p: float(np.quantile(values[p], .90) -
                              np.quantile(values[p], .10)) for p in PERIODS}
            for period in PERIODS:
                lo, hi = np.quantile(boot[period], [.025, .975])
                rows.append({
                    "blocks": k, "sex": label, "estimand": "P90_P10",
                    "period": period, "estimate": point[period],
                    "ci95_low": lo, "ci95_high": hi, "B": args.B,
                    "seed": SEEDS[k], "n": len(codes)
                })
            delta = point[ENDPOINTS[1]] - point[ENDPOINTS[0]]
            lo, hi = np.quantile(boot_change, [.025, .975])
            rows.append({
                "blocks": k, "sex": label, "estimand": "change_2022_24_minus_2000_04",
                "period": "2022-2024 minus 2000-2004", "estimate": delta,
                "ci95_low": lo, "ci95_high": hi, "B": args.B,
                "seed": SEEDS[k], "n": len(codes)
            })

    result = pd.DataFrame(rows)
    result.to_csv(out / "bootstrap_p90_p10_blocos_espaciais.csv", index=False)
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
