"""Contrafactual por faixa de idade: persistencia das posicoes, 2000-04 x 2022-24."""
import sys, os
from pathlib import Path
AQUI=Path(__file__).resolve().parent; REPO=AQUI.parent; RES=AQUI/'resultados'
sys.dont_write_bytecode=True
import sys, numpy as np, pandas as pd, networkx as nx
from scipy.stats import spearmanr
sys.path.insert(0,str(REPO/'analises_reordenacao')); sys.path.insert(0,str(REPO))
from bootstrap_spearman_blocos_espaciais import make_partition, block_indices, weighted_spearman, fixed_panel_codes, BASE_SEED
from piloto_expectativa import tabua, INICIO
U=str(REPO)+'/'
R=pd.read_csv(U+'BRASIL_taxas_por_idade.csv',sep=';'); R=R[R.nivel=='microrregiao'].astype({'codigo':int})
M=pd.read_csv(U+'BRASIL_microrregioes.csv',sep=';'); M=M[M.nivel=='microrregiao'].astype({'codigo':int})
E=pd.read_csv(RES/'vizinhas_ibge2022.csv',sep=';'); G=nx.Graph(); G.add_edges_from(E.astype(int).itertuples(index=False,name=None))
elig=set(M[M.instavel==0].codigo); parts={k:make_partition(G,elig,k) for k in (20,40,60)}
P0,P1='2000-2004','2022-2024'
BANDS={'0-4':[0,4],'5-14':[5,14],'15-39':[15,39],'40-59':[40,59],'60-79':[60,79]}
IDX={b:[i for i,a in enumerate(INICIO) if lo<=a<=hi] for b,(lo,hi) in BANDS.items()}
ALL=sorted(M.periodo.unique())
cube={}
for s in (1,2):
    codes=np.array(sorted(fixed_panel_codes(M,s)))
    for p in ALL:
        z=R[(R.sexo==s)&(R.periodo==p)]
        D=z.pivot(index='codigo',columns='idade_inicio',values='obitos')[INICIO]; Y=z.pivot(index='codigo',columns='idade_inicio',values='pessoas_ano')[INICIO]
        cube[s,p]=(codes,D.loc[codes].to_numpy(float),Y.loc[codes].to_numpy(float),D.sum().to_numpy(float)/Y.sum().to_numpy(float))
def e80(s,m): return np.array([tabua(list(r),[1.0]*len(r),str(s))['e0_80'] for r in m])
def values(s,p,neutral=None,factor=None):
    codes,D,Y,nat=cube[s,p]; m=D/Y
    if factor is not None: m=m*factor[:,None]
    if neutral:
        m=m.copy(); m[:,IDX[neutral]]=nat[IDX[neutral]]
    return e80(s,m)
# check: recomputed values equal the project file
for s in (1,2):
    for p in ALL:
        ref=M[(M.sexo==s)&(M.periodo==p)].set_index('codigo').e0_80.loc[cube[s,p][0]].to_numpy()
        assert np.abs(values(s,p)-ref).max()<6e-5,(s,p,np.abs(values(s,p)-ref).max())
print('life tables reproduce project file')
SCEN=['observed']+list(BANDS)
V={(s,p,c):values(s,p,None if c=='observed' else c) for s in (1,2) for p in (P0,P1) for c in SCEN}
rho={(s,c):spearmanr(V[s,P0,c],V[s,P1,c]).statistic for s in (1,2) for c in SCEN}
gap=lambda x:np.quantile(x,.9)-np.quantile(x,.1)
rows=[]; 
for k in (20,40,60):
    bidx={s:block_indices(pd.DataFrame({'codigo':cube[s,P0][0]}),parts[k]) for s in (1,2)}
    rng=np.random.default_rng(BASE_SEED+k); B=5000
    boot={(s,c):np.empty(B) for s in (1,2) for c in SCEN}
    for r in range(B):
        ch=rng.integers(0,k,size=k)
        for s in (1,2):
            cnt=np.zeros(len(cube[s,P0][0]),int)
            for j in ch: cnt[bidx[s][j]]+=1
            for c in SCEN: boot[s,c][r]=weighted_spearman(V[s,P0,c],V[s,P1,c],cnt)
    q=lambda a:np.quantile(a,[.025,.975])
    for c in SCEN:
        d={'blocks':k,'scenario':c,'rho_men':rho[1,c],'rho_women':rho[2,c],'diff':rho[1,c]-rho[2,c]}
        d['diff_lo'],d['diff_hi']=q(boot[1,c]-boot[2,c])
        for s,n in ((1,'men'),(2,'women')):
            d[n+'_lo'],d[n+'_hi']=q(boot[s,c])
            d['change_'+n]=rho[s,c]-rho[s,'observed']; d['change_'+n+'_lo'],d['change_'+n+'_hi']=q(boot[s,c]-boot[s,'observed'])
        rows.append(d)
out=pd.DataFrame(rows); out.to_csv(RES/'idades_contrafactual.csv',index=False)
for s,n in ((1,'men'),(2,'women')):
    for c in SCEN:
        a,b=gap(V[s,P0,c]),gap(V[s,P1,c]); print(n,c,f'gap {a:.3f} -> {b:.3f} change {b-a:+.3f}')
pd.set_option('display.width',200)
print(out[out.blocks==40].drop(columns='blocks').round(3).T.to_string())
print('adjacent periods')
for s in (1,2):
    for a,b in zip(ALL[:-1],ALL[1:]): print(s,a,b,round(spearmanr(values(s,a),values(s,b)).statistic,3))
