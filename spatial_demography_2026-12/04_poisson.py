"""Variacao aleatoria das contagens de obitos (Poisson, 2000 sorteios, 40 blocos)."""
import sys, os
from pathlib import Path
AQUI=Path(__file__).resolve().parent; REPO=AQUI.parent; RES=AQUI/'resultados'
sys.dont_write_bytecode=True
import sys, pandas as pd, numpy as np, networkx as nx
sys.path.insert(0,str(REPO/'analises_reordenacao'))
from bootstrap_spearman_blocos_espaciais import make_partition, weighted_spearman, fixed_panel_codes
U=str(REPO)+'/'
tx=pd.read_csv(U+'BRASIL_taxas_por_idade.csv',sep=';'); tx=tx[tx.nivel=='microrregiao'].copy(); tx['codigo']=tx.codigo.astype(int)
d=pd.read_csv(U+'BRASIL_microrregioes.csv',sep=';')
MIC=sorted(tx.codigo.unique()); AG=sorted(tx.idade_inicio.unique()); PER=['2000-2004','2022-2024']
t=tx.set_index(['codigo','periodo','sexo','idade_inicio']).reindex(pd.MultiIndex.from_product([MIC,PER,[1,2],AG]))
sh=(len(MIC),2,2,len(AG))
D=t.obitos.fillna(0).values.reshape(sh).astype(float); P=t.pessoas_ano.values.reshape(sh).astype(float)
W=np.array([1,4]+[5]*15,float)
def e080(m,s):
    m0=m[...,0]; big=m0>=0.107
    a0=np.where(big,.330 if s==0 else .350,(.045+2.684*m0) if s==0 else (.053+2.800*m0))
    a1=np.where(big,1.352 if s==0 else 1.361,(1.651-2.816*m0) if s==0 else (1.522-1.518*m0))
    l=np.ones(m.shape[:-1]); T=0
    for i in range(17):
        n=W[i]; a=a0 if i==0 else a1 if i==1 else n/2
        q=np.minimum(1,n*m[...,i]/(1+(n-a)*m[...,i])); l2=l*(1-q); T=T+n*l2+a*(l-l2); l=l2
    return T
g=pd.read_csv(RES/'vizinhas_ibge2022.csv',sep=';'); G=nx.Graph(); G.add_edges_from(g.values.tolist())
eligible=set(d[(d.nivel=='microrregiao')&(d.instavel==0)].codigo.astype(int))
blocks=make_partition(G,eligible,40)
keep={k:sorted(fixed_panel_codes(d,k+1)) for k in (0,1)}
idx={k:np.array([MIC.index(c) for c in keep[k]]) for k in (0,1)}
bidx={k:[np.array([keep[k].index(c) for c in sorted(b) if c in set(keep[k])],int) for b in blocks] for k in (0,1)}
rng=np.random.default_rng(20261212); B=2000
obs={k:np.stack([e080(D[idx[k],p,k]/P[idx[k],p,k],k) for p in (0,1)]) for k in (0,1)}
out=np.empty((B,2,3)); noise={k:np.zeros((2,len(idx[k]))) for k in (0,1)}; sq={k:np.zeros((2,len(idx[k]))) for k in (0,1)}
for r in range(B):
    ch=rng.integers(0,len(blocks),len(blocks))
    for k in (0,1):
        sim=np.stack([e080(rng.poisson(D[idx[k],p,k])/P[idx[k],p,k],k) for p in (0,1)])
        noise[k]+=sim; sq[k]+=sim**2
        c=np.zeros(len(idx[k]),int)
        for j in ch: c[bidx[k][j]]+=1
        gap=lambda x: np.quantile(np.repeat(x,c),.9)-np.quantile(np.repeat(x,c),.1)
        out[r,k]=(weighted_spearman(sim[0],sim[1],c),gap(sim[1])-gap(sim[0]),0)
diff=out[:,0,0]-out[:,1,0]
for k,n in ((0,'men'),(1,'women')):
    q=lambda x: np.quantile(x,[.025,.5,.975]).round(3)
    print(n,'rho sim',q(out[:,k,0]),'gap change sim',q(out[:,k,1]))
    var=sq[k]/B-(noise[k]/B)**2
    rel=[1-var[p].mean()/obs[k][p].var() for p in (0,1)]
    r=np.corrcoef(obs[k][0],obs[k][1])[0,1]
    print(n,'sd of count noise (years)',np.sqrt(var.mean(1)).round(3),'reliability',np.round(rel,3),'pearson',round(r,3),'disattenuated',round(r/np.sqrt(rel[0]*rel[1]),3))
print('diff men-women',np.quantile(diff,[.025,.5,.975]).round(3),'share<0',(diff<0).mean())
