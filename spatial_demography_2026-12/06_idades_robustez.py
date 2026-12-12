"""Robustez do contrafactual: sub-registro, Poisson e intervalos da queda P90-P10 por idade. Uso: python 06_idades_robustez.py e0_microregion_summary.csv"""
import sys, os
from pathlib import Path
AQUI=Path(__file__).resolve().parent; REPO=AQUI.parent; RES=AQUI/'resultados'
sys.dont_write_bytecode=True
exec((AQUI/'05_idades.py').read_text().split("SCEN=['observed']")[0])
SCEN=['observed']+list(BANDS)
# 1. Under-registration factor per microregion (Schmertmann-Gonzaga 2010 medians) applied to 2000-04
S=pd.read_csv(sys.argv[1]); S=S[S.pctile==50]
def factors(s):
    codes,D,Y,nat=cube[s,'2010-2014']
    w=S[S.sex==('m' if s==1 else 'f')].pivot(index='microcode',columns='coverage_model',values='e0').loc[codes]
    diff=(w['partial']-w['full']).abs().to_numpy(); out=np.empty(len(codes))
    for i in range(len(codes)):
        m=D[i]/Y[i]; e=lambda f:tabua(list(m*f),[1.0]*len(m),str(s))['e0']; target=e(1)-diff[i]; lo,hi=0.8,3.0
        for _ in range(45):
            mid=(lo+hi)/2; lo,hi=(mid,hi) if e(mid)>target else (lo,mid)
        out[i]=mid
    return out,diff,w
for s in (1,2):
    f,diff,w=factors(s); print('sex',s,'median factor',round(np.median(f),3),'signed diff median full-partial',round((w['full']-w['partial']).median(),3))
F={s:factors(s)[0] for s in (1,2)}
for mult in (1,2):
    for s in (1,2):
        ff=1+(F[s]-1)*mult
        r={c:spearmanr(values(s,P0,None if c=='observed' else c,factor=ff),values(s,P1,None if c=='observed' else c)).statistic for c in SCEN}
        a=values(s,P0,factor=ff)
        print('corr x',mult,'sex',s,'gap0',round(np.quantile(a,.9)-np.quantile(a,.1),2),{c:round(v,3) for c,v in r.items()})
# 2. Poisson noise in death counts, 2000 draws combined with 40-block resampling
k=40; bidx={s:block_indices(pd.DataFrame({'codigo':cube[s,P0][0]}),parts[k]) for s in (1,2)}
rng=np.random.default_rng(20261212); N=2000
import piloto_expectativa as P
def e80v(s,D,Y):  # vectorised e0-80
    m=D/Y; L=np.array(P.LARG[:-1],float); a=np.tile(np.r_[0,0,L[2:]/2],(len(m),1)); m0=m[:,0]; hi=m0>=0.107
    a[:,0]=np.where(hi,0.330 if s==1 else 0.350,(0.045+2.684*m0) if s==1 else (0.053+2.800*m0))
    a[:,1]=np.where(hi,1.352 if s==1 else 1.361,(1.651-2.816*m0) if s==1 else (1.522-1.518*m0))
    q=np.minimum(1,L*m[:,:-1]/(1+(L-a)*m[:,:-1])); l=np.c_[np.ones(len(m)),np.cumprod(1-q,axis=1)]
    return (L*l[:,1:]+a*(l[:,:-1]-l[:,1:])).sum(1)
for s in (1,2): assert np.abs(e80v(s,cube[s,P0][1],cube[s,P0][2])-values(s,P0)).max()<1e-8
res={c:np.empty(N) for c in BANDS}; obs={c:np.empty(N) for c in ['observed']+list(BANDS)}
for r in range(N):
    ch=rng.integers(0,k,size=k); rr={}
    for s in (1,2):
        cnt=np.zeros(len(cube[s,P0][0]),int)
        for j in ch: cnt[bidx[s][j]]+=1
        sim={}
        for p in (P0,P1):
            _,D,Y,nat=cube[s,p]; sim[p]=(rng.poisson(D).astype(float),Y,nat)
        for c in obs:
            vv=[]
            for p in (P0,P1):
                D,Y,nat=sim[p]
                if c!='observed': D=D.copy(); D[:,IDX[c]]=nat[IDX[c]]*Y[:,IDX[c]]
                vv.append(e80v(s,D,Y))
            rr[s,c]=weighted_spearman(vv[0],vv[1],cnt)
    for c in obs: obs[c][r]=rr[1,c]-rr[2,c]
for c in obs: print('poisson diff',c,np.round(np.quantile(obs[c],[.5,.025,.975]),3))
# 3. CIs for the P90-P10 narrowing under each scenario (40 blocks)
rng=np.random.default_rng(BASE_SEED+40)
V={(s,p,c):values(s,p,None if c=='observed' else c) for s in (1,2) for p in (P0,P1) for c in SCEN}
gap=lambda x:np.quantile(x,.9)-np.quantile(x,.1); rows=[]
B=5000; G_={(s,c):np.empty(B) for s in (1,2) for c in SCEN}
for r in range(B):
    ch=rng.integers(0,k,size=k)
    for s in (1,2):
        ix=np.concatenate([bidx[s][j] for j in ch])
        for c in SCEN: G_[s,c][r]=gap(V[s,P1,c][ix])-gap(V[s,P0,c][ix])
for s,n in ((1,'men'),(2,'women')):
    for c in SCEN:
        d=gap(V[s,P1,c])-gap(V[s,P0,c]); lo,hi=np.quantile(G_[s,c],[.025,.975]); dl,dh=np.quantile(G_[s,c]-G_[s,'observed'],[.025,.975])
        rows.append(dict(sex=n,scenario=c,gap_start=gap(V[s,P0,c]),gap_end=gap(V[s,P1,c]),change=d,lo=lo,hi=hi,vs_obs_lo=dl,vs_obs_hi=dh))
g=pd.DataFrame(rows); g.to_csv(RES/'idades_desigualdade.csv',index=False); print(g.round(3).to_string(index=False))
gap=lambda x:np.quantile(x,.9)-np.quantile(x,.1)
for mult in (1,2):
    for s,n in ((1,'men'),(2,'women')):
        ff=1+(F[s]-1)*mult
        for c in ['observed']+list(BANDS):
            nn=None if c=='observed' else c
            a=gap(values(s,P0,nn,factor=ff)); b=gap(values(s,P1,nn)); print(mult,n,c,round(a,2),round(b,2),'change',round(b-a,2))
