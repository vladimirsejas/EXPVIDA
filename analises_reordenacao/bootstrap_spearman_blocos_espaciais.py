#!/usr/bin/env python3
"""Reproduce fixed-panel descriptive statistics and graph-contiguous block bootstrap.

Run from repository root:
python analises_reordenacao/bootstrap_spearman_blocos_espaciais.py BRASIL_microrregioes.csv MICRORREGIOES_VIZINHAS.csv --out analises_reordenacao

Requires pandas, numpy, scipy, networkx.
"""
import argparse, math
from pathlib import Path
import numpy as np
import pandas as pd
import networkx as nx
from scipy.stats import spearmanr

PERIODS=["2000-2004","2005-2009","2010-2014","2015-2019","2020-2021 pandemia","2022-2024"]
PAIRS=[("2000-2004","2015-2019"),("2000-2004","2022-2024"),("2015-2019","2022-2024")]
BASE_SEED=20261210
B_DEFAULT=5000

def fixed_panel_codes(df,sex):
    base=df[(df.nivel=="microrregiao")&(df.sexo==sex)&(df.instavel==0)]
    sets=[set(base.loc[base.periodo==p,"codigo"].astype(int)) for p in PERIODS]
    return set.intersection(*sets)

def paired_data(df,sex,p1,p2):
    fixed=fixed_panel_codes(df,sex)
    base=df[(df.nivel=="microrregiao")&(df.instavel==0)&(df.sexo==sex)&(df.codigo.isin(fixed))]
    a=base[base.periodo==p1][["codigo","e0_80"]].rename(columns={"e0_80":"x"})
    b=base[base.periodo==p2][["codigo","e0_80"]].rename(columns={"e0_80":"y"})
    return a.merge(b,on="codigo").dropna().sort_values("codigo").reset_index(drop=True)

def make_partition(graph,eligible,k):
    """Partition only eligible nodes, supporting multiple induced components."""
    H=graph.subgraph(eligible).copy()
    # Eligible territories absent from the edge list must remain explicit
    # singleton components; subgraph() alone silently drops them.
    H.add_nodes_from(eligible)
    components=sorted(nx.connected_components(H),key=lambda c:(-len(c),min(c)))
    if len(components)>k:
        raise RuntimeError("Requested fewer blocks than connected components")

    # Give every component at least one block; allocate remaining blocks
    # iteratively to the component with the largest current units-per-block.
    allocation=[1 for _ in components]
    while sum(allocation)<k:
        candidates=[i for i,c in enumerate(components) if allocation[i]<len(c)]
        if not candidates:
            raise RuntimeError("Cannot allocate requested number of blocks")
        i=max(candidates,key=lambda j:(len(components[j])/allocation[j],len(components[j]),-min(components[j])))
        allocation[i]+=1

    all_parts=[]
    for component,n_blocks in zip(components,allocation):
        comp=set(component)
        if n_blocks==1:
            all_parts.append(comp)
            continue
        sub=H.subgraph(comp)
        root=max(comp,key=lambda n:(sub.degree[n],-n))
        tree=nx.bfs_tree(sub,root).to_undirected()
        parent={root:None}; order=[root]
        for u in order:
            for v in tree.neighbors(u):
                if v not in parent:
                    parent[v]=u; order.append(v)
        children={u:[] for u in comp}
        for v,p in parent.items():
            if p is not None: children[p].append(v)
        target=math.ceil(len(comp)/n_blocks); residual={}; parts=[]
        for u in reversed(order):
            piece={u}
            for child in children[u]: piece |= residual[child]
            if len(piece)>=target and u!=root:
                parts.append(piece); residual[u]=set()
            else:
                residual[u]=piece
        if residual[root]: parts.append(residual[root])
        while len(parts)>n_blocks:
            compid={v:i for i,piece in enumerate(parts) for v in piece}
            candidates=[]
            for i,piece in enumerate(parts):
                for u in piece:
                    for v in sub.neighbors(u):
                        j=compid[v]
                        if i<j: candidates.append((len(piece)+len(parts[j]),abs(len(piece)-len(parts[j])),i,j))
            if not candidates: raise RuntimeError("No adjacent parts available for merge")
            _,_,i,j=min(candidates); parts[i] |= parts[j]; parts.pop(j)
        while len(parts)<n_blocks:
            idx=max(range(len(parts)),key=lambda i:len(parts[i]))
            piece=parts.pop(idx); tp=tree.subgraph(piece); best=None
            for u,v in tp.edges:
                tmp=tp.copy(); tmp.remove_edge(u,v); cc=list(nx.connected_components(tmp))
                if len(cc)==2:
                    score=abs(len(cc[0])-len(cc[1]))
                    if best is None or score<best[0]: best=(score,cc)
            if best is None: raise RuntimeError("Could not split a tree component")
            parts.extend([set(best[1][0]),set(best[1][1])])
        if len(parts)!=n_blocks or set().union(*parts)!=comp:
            raise RuntimeError("Component partition does not cover its eligible universe")
        if not all(nx.is_connected(H.subgraph(piece)) for piece in parts if len(piece)>1):
            raise RuntimeError("Non-contiguous block generated")
        all_parts.extend(parts)

    all_parts=sorted(all_parts,key=lambda piece:min(piece))
    if len(all_parts)!=k or set().union(*all_parts)!=set(eligible):
        raise RuntimeError("Partition does not cover eligible universe exactly")
    return all_parts

def block_indices(z,blocks):
    lookup={int(code):i for i,code in enumerate(z.codigo)}
    return [np.array([lookup[c] for c in sorted(block) if c in lookup],dtype=int) for block in blocks]

def weighted_rank(values,weights):
    unique,inverse=np.unique(values,return_inverse=True)
    group_weight=np.bincount(inverse,weights=weights,minlength=len(unique))
    cumulative=np.cumsum(group_weight)
    midrank=cumulative-group_weight+(group_weight+1)/2
    return midrank[inverse]

def weighted_spearman(x,y,counts):
    mask=counts>0; x=x[mask]; y=y[mask]; w=counts[mask].astype(float)
    rx=weighted_rank(x,w); ry=weighted_rank(y,w)
    mx=np.average(rx,weights=w); my=np.average(ry,weights=w)
    cov=np.sum(w*(rx-mx)*(ry-my))
    vx=np.sum(w*(rx-mx)**2); vy=np.sum(w*(ry-my)**2)
    return cov/np.sqrt(vx*vy)

def bootstrap_rho(z,bidx,rng,B):
    n=len(z); out=np.empty(B); nb=len(bidx); x=z.x.to_numpy(); y=z.y.to_numpy()
    for r in range(B):
        chosen=rng.integers(0,nb,size=nb); counts=np.zeros(n,dtype=np.int16)
        for j in chosen: counts[bidx[j]]+=1
        out[r]=weighted_spearman(x,y,counts)
    return out

def bootstrap_difference(zm,zf,bm,bf,rng,B):
    out=np.empty(B); nb=len(bm); xm,ym=zm.x.to_numpy(),zm.y.to_numpy(); xf,yf=zf.x.to_numpy(),zf.y.to_numpy()
    for r in range(B):
        chosen=rng.integers(0,nb,size=nb); cm=np.zeros(len(zm),dtype=np.int16); cf=np.zeros(len(zf),dtype=np.int16)
        for j in chosen: cm[bm[j]]+=1; cf[bf[j]]+=1
        out[r]=weighted_spearman(xm,ym,cm)-weighted_spearman(xf,yf,cf)
    return out

def fixed_panel_descriptives(df,out):
    p90=[]; matrices=[]
    for sex,label in ((1,"men"),(2,"women")):
        fixed=fixed_panel_codes(df,sex)
        for period in PERIODS:
            z=df[(df.nivel=="microrregiao")&(df.sexo==sex)&(df.periodo==period)&(df.codigo.isin(fixed))].e0_80.dropna()
            p90.append({"sex":label,"period":period,"n":len(z),"p10":z.quantile(.10),"p90":z.quantile(.90),"p90_p10":z.quantile(.90)-z.quantile(.10)})
        for p1,p2 in PAIRS:
            a=df[(df.nivel=="microrregiao")&(df.sexo==sex)&(df.periodo==p1)&(df.codigo.isin(fixed))][["codigo","e0_80"]].rename(columns={"e0_80":"x"})
            b=df[(df.nivel=="microrregiao")&(df.sexo==sex)&(df.periodo==p2)&(df.codigo.isin(fixed))][["codigo","e0_80"]].rename(columns={"e0_80":"y"})
            z=a.merge(b,on="codigo").dropna()
            z["q1"]=pd.qcut(z.x.rank(method="first"),5,labels=False)+1
            z["q2"]=pd.qcut(z.y.rank(method="first"),5,labels=False)+1
            tab=pd.crosstab(z.q1,z.q2).reindex(index=range(1,6),columns=range(1,6),fill_value=0)
            row={"sex":label,"period1":p1,"period2":p2,"n":len(z)}
            for i in range(1,6):
                for j in range(1,6): row[f"q{i}_to_q{j}"]=int(tab.loc[i,j])
            matrices.append(row)
    pd.DataFrame(p90).to_csv(out/"P90_P10_painel_fixo.csv",index=False)
    pd.DataFrame(matrices).to_csv(out/"matrizes_transicao_quintis_painel_fixo.csv",index=False)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("survival_csv"); ap.add_argument("adjacency_csv")
    ap.add_argument("--out",default="analises_reordenacao"); ap.add_argument("--B",type=int,default=B_DEFAULT)
    args=ap.parse_args(); out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(args.survival_csv,sep=";")
    edges=pd.read_csv(args.adjacency_csv,sep=";")
    graph=nx.Graph(); graph.add_edges_from(edges[["microrregiao_a","microrregiao_b"]].astype(int).itertuples(index=False,name=None))
    eligible=set(df[(df.nivel=="microrregiao")&(df.instavel==0)].codigo.astype(int).unique())
    fixed_panel_descriptives(df,out)
    result_rows=[]; diff_rows=[]; diag_rows=[]
    for k in (20,40,60):
        blocks=make_partition(graph,eligible,k); sizes=np.array([len(p) for p in blocks])
        diag_rows.append({"blocks":k,"n_blocks":len(blocks),"min_size":int(sizes.min()),"median_size":float(np.median(sizes)),
                          "max_size":int(sizes.max()),"singleton_blocks":int((sizes==1).sum()),
                          "all_non_singleton_blocks_connected":True})
        rng=np.random.default_rng(BASE_SEED+k)
        for p1,p2 in PAIRS:
            zm=paired_data(df,1,p1,p2); zf=paired_data(df,2,p1,p2)
            for z,label in ((zm,"men"),(zf,"women")):
                vals=bootstrap_rho(z,block_indices(z,blocks),rng,args.B); lo,med,hi=np.quantile(vals,[.025,.5,.975])
                result_rows.append({"blocks":k,"sex":label,"period1":p1,"period2":p2,"n":len(z),
                                    "rho":spearmanr(z.x,z.y).statistic,"ci95_low":lo,"bootstrap_median":med,
                                    "ci95_high":hi,"B":args.B,"seed":BASE_SEED+k})
            vals=bootstrap_difference(zm,zf,block_indices(zm,blocks),block_indices(zf,blocks),rng,args.B)
            lo,med,hi=np.quantile(vals,[.025,.5,.975])
            delta=spearmanr(zm.x,zm.y).statistic-spearmanr(zf.x,zf.y).statistic
            diff_rows.append({"blocks":k,"comparison":"men_minus_women","period1":p1,"period2":p2,
                              "difference_rho":delta,"ci95_low":lo,"bootstrap_median":med,"ci95_high":hi,
                              "B":args.B,"seed":BASE_SEED+k})
    pd.DataFrame(result_rows).to_csv(out/"spearman_bootstrap_blocos_espaciais.csv",index=False)
    pd.DataFrame(diff_rows).to_csv(out/"diferenca_sexos_bootstrap_blocos_espaciais.csv",index=False)
    pd.DataFrame(diag_rows).to_csv(out/"diagnostico_particoes_espaciais.csv",index=False)

if __name__=="__main__": main()
