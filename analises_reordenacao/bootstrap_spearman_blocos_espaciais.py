#!/usr/bin/env python3
"""Graph-contiguous block bootstrap for EXPVIDA rank persistence.

Requires: pandas, numpy, scipy, networkx.
Run from repository root:
python bootstrap_spearman_blocos_espaciais.py BRASIL_microrregioes.csv MICRORREGIOES_VIZINHAS.csv --out analises_reordenacao
"""
import argparse, math
from pathlib import Path
import numpy as np
import pandas as pd
import networkx as nx

PAIRS=[("2000-2004","2015-2019"),("2000-2004","2022-2024"),("2015-2019","2022-2024")]
BASE_SEED=20261210
B_DEFAULT=5000

def make_partition(graph, eligible, k):
    H=graph.copy()
    H.add_nodes_from(eligible)
    components=sorted(nx.connected_components(H),key=lambda c:(-len(c),min(c)))
    isolates=[next(iter(c)) for c in components if len(c)==1]
    main=set().union(*(c for c in components if len(c)>1))
    k_main=k-len(isolates)
    sub=H.subgraph(main)
    root=max(main,key=lambda n:(sub.degree[n],-n))
    tree=nx.bfs_tree(sub,root).to_undirected()
    parent={root:None}; order=[root]
    for u in order:
        for v in tree.neighbors(u):
            if v not in parent:
                parent[v]=u; order.append(v)
    children={u:[] for u in main}
    for v,p in parent.items():
        if p is not None: children[p].append(v)
    target=math.ceil(len(main)/k_main)
    residual={}; parts=[]
    for u in reversed(order):
        piece={u}
        for child in children[u]:
            piece |= residual[child]
        if len(piece)>=target and u!=root:
            parts.append(piece); residual[u]=set()
        else:
            residual[u]=piece
    if residual[root]: parts.append(residual[root])
    while len(parts)>k_main:
        compid={v:i for i,piece in enumerate(parts) for v in piece}
        candidates=[]
        for i,piece in enumerate(parts):
            for u in piece:
                for v in sub.neighbors(u):
                    j=compid[v]
                    if i<j:
                        candidates.append((len(piece)+len(parts[j]),abs(len(piece)-len(parts[j])),i,j))
        if not candidates: raise RuntimeError("No adjacent parts available for merge")
        _,_,i,j=min(candidates)
        parts[i] |= parts[j]; parts.pop(j)
    while len(parts)<k_main:
        idx=max(range(len(parts)),key=lambda i:len(parts[i]))
        piece=parts.pop(idx); tree_piece=tree.subgraph(piece)
        best=None
        for u,v in tree_piece.edges:
            tmp=tree_piece.copy(); tmp.remove_edge(u,v)
            cc=list(nx.connected_components(tmp))
            if len(cc)==2:
                score=abs(len(cc[0])-len(cc[1]))
                if best is None or score<best[0]: best=(score,cc)
        if best is None: raise RuntimeError("Could not split a tree component")
        parts.extend([set(best[1][0]),set(best[1][1])])
    parts.extend([{node} for node in isolates])
    parts=sorted(parts,key=lambda p:min(p))
    for piece in parts:
        if len(piece)>1 and not nx.is_connected(H.subgraph(piece)):
            raise RuntimeError("Non-contiguous block generated")
    if len(parts)!=k or set().union(*parts)!=set(eligible):
        raise RuntimeError("Partition does not cover the eligible universe exactly")
    return parts

def paired_data(df,sex,p1,p2):
    base=df[(df.nivel=="microrregiao")&(df.instavel==0)&(df.sexo==sex)]
    a=base[base.periodo==p1][["codigo","e0_80"]].rename(columns={"e0_80":"x"})
    b=base[base.periodo==p2][["codigo","e0_80"]].rename(columns={"e0_80":"y"})
    return a.merge(b,on="codigo").dropna().sort_values("codigo").reset_index(drop=True)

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
    mask=counts>0
    x=x[mask]; y=y[mask]; w=counts[mask].astype(float)
    rx=weighted_rank(x,w); ry=weighted_rank(y,w)
    mx=np.average(rx,weights=w); my=np.average(ry,weights=w)
    cov=np.sum(w*(rx-mx)*(ry-my))
    vx=np.sum(w*(rx-mx)**2); vy=np.sum(w*(ry-my)**2)
    return cov/np.sqrt(vx*vy)

def bootstrap_rho(z,bidx,rng,B):
    n=len(z); out=np.empty(B); nb=len(bidx)
    x=z.x.to_numpy(); y=z.y.to_numpy()
    for r in range(B):
        chosen=rng.integers(0,nb,size=nb)
        counts=np.zeros(n,dtype=np.int16)
        for j in chosen: counts[bidx[j]]+=1
        out[r]=weighted_spearman(x,y,counts)
    return out

def bootstrap_difference(zm,zf,bm,bf,rng,B):
    out=np.empty(B); nb=len(bm)
    xm,ym=zm.x.to_numpy(),zm.y.to_numpy()
    xf,yf=zf.x.to_numpy(),zf.y.to_numpy()
    for r in range(B):
        chosen=rng.integers(0,nb,size=nb)
        cm=np.zeros(len(zm),dtype=np.int16); cf=np.zeros(len(zf),dtype=np.int16)
        for j in chosen:
            cm[bm[j]]+=1; cf[bf[j]]+=1
        out[r]=weighted_spearman(xm,ym,cm)-weighted_spearman(xf,yf,cf)
    return out

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("survival_csv"); ap.add_argument("adjacency_csv")
    ap.add_argument("--out",default="analises_reordenacao")
    ap.add_argument("--B",type=int,default=B_DEFAULT)
    args=ap.parse_args()
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(args.survival_csv,sep=";")
    edges=pd.read_csv(args.adjacency_csv,sep=";")
    graph=nx.Graph()
    graph.add_edges_from(edges[["microrregiao_a","microrregiao_b"]].astype(int).itertuples(index=False,name=None))
    eligible=set(df[(df.nivel=="microrregiao")&(df.instavel==0)].codigo.astype(int).unique())
    result_rows=[]; diff_rows=[]; diag_rows=[]
    for k in (20,40,60):
        blocks=make_partition(graph,eligible,k)
        sizes=np.array([len(p) for p in blocks])
        diag_rows.append({"blocks":k,"n_blocks":len(blocks),"min_size":int(sizes.min()),
                          "median_size":float(np.median(sizes)),"max_size":int(sizes.max()),
                          "singleton_blocks":int((sizes==1).sum()),
                          "all_non_singleton_blocks_connected":True})
        rng=np.random.default_rng(BASE_SEED+k)
        for p1,p2 in PAIRS:
            zm=paired_data(df,1,p1,p2); zf=paired_data(df,2,p1,p2)
            for z,label in ((zm,"men"),(zf,"women")):
                bidx=block_indices(z,blocks)
                vals=bootstrap_rho(z,bidx,rng,args.B)
                lo,med,hi=np.quantile(vals,[.025,.5,.975])
                from scipy.stats import spearmanr
                rho=spearmanr(z.x,z.y).statistic
                result_rows.append({"blocks":k,"sex":label,"period1":p1,"period2":p2,"n":len(z),
                                    "rho":rho,"ci95_low":lo,"bootstrap_median":med,"ci95_high":hi,
                                    "B":args.B,"seed":BASE_SEED+k})
            bm=block_indices(zm,blocks); bf=block_indices(zf,blocks)
            vals=bootstrap_difference(zm,zf,bm,bf,rng,args.B)
            lo,med,hi=np.quantile(vals,[.025,.5,.975])
            delta=spearmanr(zm.x,zm.y).statistic-spearmanr(zf.x,zf.y).statistic
            diff_rows.append({"blocks":k,"comparison":"men_minus_women","period1":p1,"period2":p2,
                              "difference_rho_men_minus_women":delta,"ci95_low":lo,
                              "bootstrap_median":med,"ci95_high":hi,"B":args.B,"seed":BASE_SEED+k})
    pd.DataFrame(result_rows).to_csv(out/"spearman_bootstrap_blocos_espaciais.csv",index=False)
    pd.DataFrame(diff_rows).to_csv(out/"diferenca_sexos_bootstrap_blocos_espaciais.csv",index=False)
    pd.DataFrame(diag_rows).to_csv(out/"diagnostico_particoes_espaciais.csv",index=False)

if __name__=="__main__": main()
