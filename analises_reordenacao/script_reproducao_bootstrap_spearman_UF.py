#!/usr/bin/env python3
"""Reproduz Spearman e bootstrap por conglomerados UF para EXPVIDA."""
import argparse
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

COMPARISONS=[("2000-2004","2015-2019"),("2000-2004","2022-2024"),("2015-2019","2022-2024")]

def get_pair(df, sex, p1, p2):
    base=df[(df.nivel=="microrregiao") & (df.instavel==0)]
    a=base[(base.sexo==sex)&(base.periodo==p1)][["codigo","uf","e0_80"]].rename(columns={"e0_80":"x"})
    b=base[(base.sexo==sex)&(base.periodo==p2)][["codigo","e0_80"]].rename(columns={"e0_80":"y"})
    return a.merge(b,on="codigo").dropna().reset_index(drop=True)

def boot_rho(z, rng, B):
    groups=[g.index.to_numpy() for _,g in z.groupby("uf")]
    vals=np.empty(B)
    for b in range(B):
        chosen=rng.integers(0,len(groups),len(groups))
        ix=np.concatenate([groups[j] for j in chosen])
        vals[b]=spearmanr(z.loc[ix,"x"],z.loc[ix,"y"]).statistic
    return vals

def paired_difference(df,p1,p2,rng,B):
    m=get_pair(df,1,p1,p2); f=get_pair(df,2,p1,p2)
    ufs=sorted(set(m.uf)&set(f.uf))
    gm={u:m.index[m.uf.eq(u)].to_numpy() for u in ufs}
    gf={u:f.index[f.uf.eq(u)].to_numpy() for u in ufs}
    vals=np.empty(B)
    for b in range(B):
        chosen=rng.choice(ufs,size=len(ufs),replace=True)
        im=np.concatenate([gm[u] for u in chosen if len(gm[u])])
        jf=np.concatenate([gf[u] for u in chosen if len(gf[u])])
        vals[b]=spearmanr(m.loc[im,"x"],m.loc[im,"y"]).statistic-spearmanr(f.loc[jf,"x"],f.loc[jf,"y"]).statistic
    return vals

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--B",type=int,default=5000)
    ap.add_argument("--seed",type=int,default=20261210)
    ap.add_argument("--out",default=".")
    args=ap.parse_args()
    df=pd.read_csv(args.csv,sep=";")
    rng=np.random.default_rng(args.seed)
    rows=[]
    for sex,label in [(1,"homens"),(2,"mulheres")]:
        for p1,p2 in COMPARISONS:
            z=get_pair(df,sex,p1,p2)
            vals=boot_rho(z,rng,args.B)
            q=np.quantile(vals,[.025,.5,.975])
            rows.append([label,p1,p2,len(z),spearmanr(z.x,z.y).statistic,*q])
    pd.DataFrame(rows,columns=["sexo","periodo1","periodo2","n","rho","ic95_inf","mediana_bootstrap","ic95_sup"]).to_csv(f"{args.out}/resultados_spearman_bootstrap_UF.csv",index=False)
    diffs=[]
    for p1,p2 in COMPARISONS:
        vals=paired_difference(df,p1,p2,rng,args.B)
        q=np.quantile(vals,[.025,.5,.975])
        diffs.append([p1,p2,*q,float(np.mean(vals>0))])
    pd.DataFrame(diffs,columns=["periodo1","periodo2","diferenca_rho_homens_menos_mulheres","ic95_inf","mediana_bootstrap","ic95_sup","proporcao_replicas_positiva"]).to_csv(f"{args.out}/diferenca_spearman_sexo_bootstrap_UF.csv",index=False)

if __name__=="__main__":
    main()
