#!/usr/bin/env python3
"""Sensitivity of fixed-panel EXPVIDA results to the minimum-death threshold."""
import argparse
from pathlib import Path
import pandas as pd
from scipy.stats import spearmanr

PERIODS = ["2000-2004", "2005-2009", "2010-2014", "2015-2019", "2020-2021 pandemia", "2022-2024"]
THRESHOLDS = [50, 75, 100, 125, 150, 200, 250]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("survival_csv")
    ap.add_argument("--out", default="analises_reordenacao")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(args.survival_csv, sep=";")
    df = df[(df.nivel == "microrregiao") & df.e0_80.notna()].copy()
    rows = []
    for threshold in THRESHOLDS:
        for sex, label in ((1, "men"), (2, "women")):
            eligible = df[(df.sexo == sex) & (df.obitos >= threshold)]
            panels = [set(eligible.loc[eligible.periodo == p, "codigo"].astype(int)) for p in PERIODS]
            common = sorted(set.intersection(*panels))
            if not common:
                raise RuntimeError(f"Empty panel at threshold={threshold}, sex={label}")
            a = eligible[eligible.periodo == PERIODS[0]][["codigo", "e0_80"]].rename(columns={"e0_80": "early"})
            b = eligible[eligible.periodo == PERIODS[-1]][["codigo", "e0_80"]].rename(columns={"e0_80": "late"})
            z = a.merge(b, on="codigo")
            z = z[z.codigo.isin(common)].sort_values("codigo")
            if len(z) != len(common):
                raise RuntimeError("Panel merge lost eligible territories")
            first = eligible[(eligible.periodo == PERIODS[0]) & eligible.codigo.isin(common)].e0_80
            last = eligible[(eligible.periodo == PERIODS[-1]) & eligible.codigo.isin(common)].e0_80
            rows.append({
                "minimum_deaths": threshold, "sex": label, "fixed_panel_n": len(common),
                "spearman_2000_04_vs_2022_24": spearmanr(z.early, z.late).statistic,
                "p90_p10_2000_04": first.quantile(.90) - first.quantile(.10),
                "p90_p10_2022_24": last.quantile(.90) - last.quantile(.10),
            })
    result = pd.DataFrame(rows)
    result.to_csv(out / "sensibilidade_limite_obitos.csv", index=False, float_format="%.6f")
    baseline = result[result.minimum_deaths == 100].set_index("sex")
    for sex, expected in {"men": 557, "women": 554}.items():
        if int(baseline.loc[sex, "fixed_panel_n"]) != expected:
            raise RuntimeError(f"Baseline panel mismatch for {sex}")
    print(result.to_string(index=False))
    print("Threshold sensitivity completed; 100-death baseline panel sizes reproduced.")

if __name__ == "__main__":
    main()
