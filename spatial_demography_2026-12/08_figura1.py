"""Figura 1: P90-P10 por periodo e correlacoes de posto (40 blocos)."""
import sys, os
from pathlib import Path
AQUI=Path(__file__).resolve().parent; REPO=AQUI.parent; RES=AQUI/'resultados'
sys.dont_write_bytecode=True
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
S=pd.read_csv(RES/'spearman_bootstrap_blocos_espaciais.csv'); S=S[S.blocks==40]
P=pd.read_csv(RES/'P90_P10_painel_fixo.csv')
periods=["2000–04","2005–09","2010–14","2015–19","2020–21","2022–24"]
comp=["2000–04 vs\n2015–19","2000–04 vs\n2022–24","2015–19 vs\n2022–24"]
sty={"Men":dict(color="#1f5a99",marker="o"),"Women":dict(color="#b85c00",marker="s")}
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'legend.frameon':False,'savefig.dpi':400,'savefig.bbox':'tight'})
fig,(a,b)=plt.subplots(1,2,figsize=(6.85,3.0),gridspec_kw=dict(width_ratios=[1.15,1]))
for s in sty: a.plot(range(6),P[P.sex==s.lower()].p90_p10,label=s,**sty[s])
a.set_xticks(range(6),[p.replace("–","–\n") for p in periods]); a.set_ylim(0,5.6); a.set_ylabel("P90–P10 gap (years)"); a.legend()
x=np.arange(3)
for s,off in (("Men",-0.1),("Women",0.1)):
    z=S[S.sex==s.lower()].set_index(['period1','period2']).loc[[('2000-2004','2015-2019'),('2000-2004','2022-2024'),('2015-2019','2022-2024')]]
    b.errorbar(x+off,z.rho,yerr=[z.rho-z.ci95_low,z.ci95_high-z.rho],fmt=sty[s]["marker"],color=sty[s]["color"],capsize=3)
b.set_xticks(x,comp); b.set_ylim(0,1); b.set_xlim(-0.45,2.45); b.set_ylabel("Spearman rank correlation")
for ax,l in ((a,'a'),(b,'b')): ax.text(-0.18,1.02,l,transform=ax.transAxes,fontweight='bold',fontsize=11)
fig.tight_layout(w_pad=2.0); fig.savefig(RES/'Figure1.png')
