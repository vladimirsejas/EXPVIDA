#!/usr/bin/env python3
"""Common-territory (554 microregions) paired spatial-block bootstrap sensitivity.

Run from repository root:
python analises_reordenacao/bootstrap_painel_comum_554.py BRASIL_microrregioes.csv MICRORREGIOES_VIZINHAS.csv --out analises_reordenacao --B 5000
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from bootstrap_spearman_blocos_espaciais import (
    PERIODS, PAIRS, make_partition, block_indices, bootstrap_difference
)

def paired_common(df, sex, p1, p2, common):
    base=df[(df.nivel=="microrregiao") & (df.sexo==sex) & (df.instavel==0) & (df.codigo.isin(common))]
    a=base[base.periodo==p1][["codigo","e0_80"]].rename(columns={"e0_80":"x"})
    b=base[base.periodo==p2][["codigo","e0_80"]].rename(columns={"e0_80":"y"})
    z=a.merge(b,on="codigo").dropna().sort_values("codigo").reset_index(drop=True)
    if len(z)!=len(common):
        raise ValueError(f"Expected {len(common)} common territories, got {len(z)} for sex={sex}, {p1}/{p2}")
    return z

class XorShift32:
    """Deterministic xorshift32 PRNG used by this common-panel sensitivity runner.

The primary sex-specific bootstrap script uses NumPy default_rng (PCG64); this
common-panel script intentionally has its own explicit stream. Do not describe
the two streams as identical. The CSV records the seed and B for this runner.
"""
    def __init__(self, seed):
        self.state = seed & 0xffffffff
    def random(self):
        x = self.state
        x ^= (x << 13) & 0xffffffff
        x ^= x >> 17
        x ^= (x << 5) & 0xffffffff
        self.state = x & 0xffffffff
        return self.state / 4294967296.0
    def integers(self, low, high, size):
        return np.fromiter((low + int(self.random() * (high-low)) for _ in range(size)),
                           dtype=np.int64, count=size)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("survival_csv"); ap.add_argument("adjacency_csv")
    ap.add_argument("--out",default="analises_reordenacao"); ap.add_argument("--B",type=int,default=5000)
    args=ap.parse_args(); out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(args.survival_csv,sep=";")
    edges=pd.read_csv(args.adjacency_csv,sep=";")
    graph_edges=edges[["microrregiao_a","microrregiao_b"]].astype(int)
    graph=__import__("networkx").Graph()
    graph.add_edges_from(graph_edges.itertuples(index=False,name=None))
    eligible={}
    for sex in (1,2):
        d=df[(df.nivel=="microrregiao")&(df.sexo==sex)&(df.instavel==0)]
        sets=[set(d.loc[d.periodo==p,"codigo"].astype(int)) for p in PERIODS]
        eligible[sex]=set.intersection(*sets)
    common=eligible[1]&eligible[2]
    if len(common)!=554:
        raise ValueError(f"Expected common panel of 554, found {len(common)}")
    rows=[]
    for k,seed in ((20,20261230),(40,20261250),(60,20261270)):
        blocks=make_partition(graph,common,k)
        bf=block_indices(pd.DataFrame({"codigo":sorted(common)}),blocks)
        for p1,p2 in PAIRS:
            zm=paired_common(df,1,p1,p2,common)
            zf=paired_common(df,2,p1,p2,common)
            # Align block indices to the sorted common-code order used by partition.
            lookup={code:i for i,code in enumerate(sorted(common))}
            bidx=[np.array([lookup[x] for x in sorted(b)]) for b in blocks]
            rng=XorShift32(seed)
            vals=bootstrap_difference(zm,zf,bidx,bidx,rng,args.B)
            lo,med,hi=np.quantile(vals,[.025,.5,.975])
            delta=spearmanr(zm.x,zm.y).statistic-spearmanr(zf.x,zf.y).statistic
            rows.append({"blocks":k,"n_common":len(common),"period1":p1,"period2":p2,
                         "difference_rho_men_minus_women":delta,"ci95_low":lo,
                         "bootstrap_median":med,"ci95_high":hi,"B":args.B,"seed":seed})
    result=pd.DataFrame(rows)
    result.to_csv(out/"diferenca_sexos_bootstrap_painel_comum_554.csv",index=False)
    print(result.to_string(index=False))
    print(f"\nCOMMON_PANEL_N={len(common)}; OUTPUT={out/'diferenca_sexos_bootstrap_painel_comum_554.csv'}")

if __name__=="__main__": main()
