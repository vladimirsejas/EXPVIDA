"""Sensibilidade ao sub-registro. Uso: python 03_subregistro.py e0_microregion_summary.csv (estimativas publicas de Schmertmann e Gonzaga, 2018)"""
import sys, os
from pathlib import Path
AQUI=Path(__file__).resolve().parent; REPO=AQUI.parent; RES=AQUI/'resultados'
sys.dont_write_bytecode=True
import pandas as pd, numpy as np, os
src=sys.argv[1]
tx=pd.read_csv(REPO/'BRASIL_taxas_por_idade.csv',sep=';',dtype={'codigo':str}); tx=tx[tx.nivel=='microrregiao']
d=pd.read_csv(REPO/'BRASIL_microrregioes.csv',sep=';',dtype={'codigo':str}); d=d[d.nivel=='microrregiao']
ok=d.groupby(['sexo','codigo']).instavel.max()
MIC=sorted(tx.codigo.unique()); AG=sorted(tx.idade_inicio.unique()); PER=sorted(tx.periodo.unique())
t=tx.set_index(['codigo','periodo','sexo','idade_inicio']).reindex(pd.MultiIndex.from_product([MIC,PER,[1,2],AG]))
sh=(len(MIC),len(PER),2,18)
D=t.obitos.fillna(0).values.reshape(sh).astype(float); P=t.pessoas_ano.values.reshape(sh).astype(float)
W=np.array([1,4]+[5]*15,float)
def tab(m,s,cap=False):
    m0=m[...,0]; big=m0>=0.107
    a0=np.where(big,.330 if s==0 else .350,(.045+2.684*m0) if s==0 else (.053+2.800*m0))
    a1=np.where(big,1.352 if s==0 else 1.361,(1.651-2.816*m0) if s==0 else (1.522-1.518*m0))
    l=np.ones(m.shape[:-1]); T=0
    for i in range(17):
        n=W[i]; a=a0 if i==0 else a1 if i==1 else n/2
        q=np.minimum(1,n*m[...,i]/(1+(n-a)*m[...,i])); l2=l*(1-q); T=T+n*l2+a*(l-l2); l=l2
    return T if cap else T+l/m[...,17]
with np.errstate(divide='ignore',invalid='ignore'): M=D/P
# check reproduction of e0-80
for k in (0,1):
    for p in (0,2):
        ref=d[(d.sexo==k+1)&(d.periodo==PER[p])].set_index('codigo').reindex(MIC).e0_80.values
        print('check',k,PER[p],np.nanmax(np.abs(tab(M[:,p,k],k,True)-ref)))
s_=pd.read_csv(src); s_=s_[s_.pctile==50]; s_['cod']=s_.microcode.astype(str)
sg=lambda cm: s_[s_.coverage_model==cm].pivot(index='cod',columns='sex',values='e0').reindex(MIC)[['m','f']].values
delta=sg('full')-sg('partial'); print('delta nan',np.isnan(delta).sum())
i2010=PER.index('2010-2014'); iend=PER.index('2022-2024'); i00=PER.index('2000-2004')
def factor(k):  # published 2010 correction, matched to 2010-14 e0
    lo=np.full(len(MIC),.7); hi=np.full(len(MIC),3.0); goal=tab(M[:,i2010,k],k)-delta[:,k]
    for _ in range(50):
        mid=(lo+hi)/2; up=tab(M[:,i2010,k]*mid[:,None],k)>goal; lo=np.where(up,mid,lo); hi=np.where(up,hi,mid)
    return (lo+hi)/2
uf=np.array([c[:2] for c in MIC]); rng=np.random.default_rng(20261212)
UF=sorted(set(uf)); draws=[np.concatenate([np.where(uf==u)[0] for u in rng.choice(UF,len(UF))]) for _ in range(5000)]
sp=lambda a,b: pd.Series(a).corr(pd.Series(b),method='spearman')
gap=lambda x: np.quantile(x,.9)-np.quantile(x,.1)
V={k:np.array([ok.get((k+1,c),1)==0 for c in MIC]) for k in (0,1)}
rows=[];res={}
F={0:factor(0),1:factor(1)}
for start,i,mults in (('2010-14',i2010,(0,0.5,1)),('2000-04',i00,(0,1,1.5,2))):
    for mu in mults:
        X={}
        for k in (0,1):
            c=1+mu*(F[k]-1)
            X[k]=(tab(M[:,i,k]*c[:,None],k,True), tab(M[:,iend,k],k,True))
        rho={k:sp(X[k][0][V[k]],X[k][1][V[k]]) for k in (0,1)}
        boot=[]
        for dr in draws[:2000]:
            boot.append([sp(X[k][0][dr[V[k][dr]]],X[k][1][dr[V[k][dr]]]) for k in (0,1)])
        boot=np.array(boot); diff=boot[:,0]-boot[:,1]
        for k,sx in enumerate(('men','women')):
            g0,g1=gap(X[k][0][V[k]]),gap(X[k][1][V[k]])
            rows.append(dict(start=start,multiplier=mu,sex=sx,gap_start=g0,gap_end=g1,reduction_pct=100*(g0-g1)/g0,rho=rho[k],
              lo=np.quantile(boot[:,k],.025),hi=np.quantile(boot[:,k],.975)))
        print(start,mu,'diff',round(rho[0]-rho[1],3),np.quantile(diff,[.025,.975]).round(3))
r=pd.DataFrame(rows); print(r.round(3).to_string(index=False))
r.to_csv(RES/'sensibilidade_subregistro.csv',index=False)
print(np.median(F[0]),np.median(F[1]))
