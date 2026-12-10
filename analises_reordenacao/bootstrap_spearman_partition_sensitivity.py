#!/usr/bin/env python3
"""Sensitivity of EXPVIDA spatial-block bootstrap to alternative BFS partitions.

Run from repository root:
python analises_reordenacao/bootstrap_spearman_partition_sensitivity.py BRASIL_microrregioes.csv MICRORREGIOES_VIZINHAS.csv --out analises_reordenacao
"""
import argparse, random
from pathlib import Path
import numpy as np
import pandas as pd
import networkx as nx
from scipy.stats import spearmanr
from bootstrap_spearman_blocos_espaciais import (
    paired_data, block_indices, bootstrap_rho, bootstrap_difference
)

PAIRS=[("2000-2004","2022-2024"),("2015-2019","2022-2024")]

def random_bfs_partition(graph, eligible, k, seed):
    rng=random.Random(seed)
    H=graph.subgraph(eligible).copy()
    # Preserve eligible territories missing from the adjacency edge list as isolates.
    H.add_nodes_from(eligible)
    components=sorted(nx.connected_components(H),key=lambda c:(-len(c),min(c)))
    isolates=[next(iter(c)) for c in components if len(c)==1]
    main=set().union(*(c for c in components if len(c)>1))
    km=k-len(isolates); sub=H.subgraph(main)
    root=rng.choice(sorted(main))
    parent={root:None}; order=[root]; tree=nx.Graph(); tree.add_node(root)
    for u in order:
        neighbors=list(sub.neighbors(u)); rng.shuffle(neighbors)
        for v in neighbors:
            if v not in parent:
                parent[v]=u; order.append(v); tree.add_edge(u,v)
    children={u:[] for u in main}
    for v,p in parent.items():
        if p is not None: children[p].append(v)
    target=int(np.ceil(len(main)/km)); residual={}; parts=[]
    for u in reversed(order):
        piece={u}
        for child in children[u]: piece |= residual[child]
        if len(piece)>=target and u!=root:
            parts.append(piece); residual[u]=set()
        else: residual[u]=piece
    if residual[root]: parts.append(residual[root])
    while len(parts)>km:
        compid={v:i for i,piece in enumerate(parts) for v in piece}
        candidates=[]
        for i,piece in enumerate(parts):
            for u in piece:
                for v in sub.neighbors(u):
                    j=compid[v]
                    if i<j: candidates.append((len(piece)+len(parts[j]),abs(len(piece)-len(parts[j])),i,j))
        _,_,i,j=min(candidates); parts[i] |= parts[j]; parts.pop(j)
    while len(parts)<km:
        idx=max(range(len(parts)),key=lambda i:len(parts[i]))
        piece=parts.pop(idx); tree_piece=tree.subgraph(piece); best=None
        for u,v in tree_piece.edges:
            tmp=tree_piece.copy(); tmp.remove_edge(u,v)
            cc=list(nx.connected_components(tmp))
            if len(cc)==2:
                score=abs(len(cc[0])-len(cc[1]))
                if best is None or score<best[0]: best=(score,cc)
        parts.extend([set(best[1][0]),set(best[1][1])])
    parts.extend([{x} for x in isolates]); parts=sorted(parts,key=lambda p:min(p))
    if len(parts)!=k or set().union(*parts)!=set(eligible):
        raise RuntimeError("Partition does not cover eligible microregions")
    if not all(nx.is_connected(H.subgraph(p)) for p in parts if len(p)>1):
        raise RuntimeError("A generated block is not contiguous")
    return parts

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("survival_csv"); ap.add_argument("adjacency_csv")
    ap.add_argument("--out",default="analises_reordenacao")
    ap.add_argument("--B",type=int,default=1000)
    ap.add_argument("--partitions",type=int,default=5)
    args=ap.parse_args()
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(args.survival_csv,sep=";")
    edges=pd.read_csv(args.adjacency_csv,sep=";")
    graph=nx.Graph()
    graph.add_edges_from(edges[["microrregiao_a","microrregiao_b"]].astype(int).itertuples(index=False,name=None))
    eligible=set(df[(df.nivel=="microrregiao")&(df.instavel==0)].codigo.astype(int).unique())
    rows=[]
    for k in (20,40,60):
        for rep in range(1,args.partitions+1):
            blocks=random_bfs_partition(graph,eligible,k,20261210+1000*k+rep)
            rng=np.random.default_rng(500000+100*k+rep)
            for p1,p2 in PAIRS:
                zm=paired_data(df,1,p1,p2); zf=paired_data(df,2,p1,p2)
                for z,label in ((zm,"men"),(zf,"women")):
                    vals=bootstrap_rho(z,block_indices(z,blocks),rng,args.B)
                    lo,hi=np.quantile(vals,[.025,.975])
                    rows.append({"blocks":k,"partition_rep":rep,"sex":label,"period1":p1,"period2":p2,
                                 "rho":spearmanr(z.x,z.y).statistic,"ci_low":lo,"ci_high":hi,"B":args.B})
                vals=bootstrap_difference(zm,zf,block_indices(zm,blocks),block_indices(zf,blocks),rng,args.B)
                lo,hi=np.quantile(vals,[.025,.975])
                delta=spearmanr(zm.x,zm.y).statistic-spearmanr(zf.x,zf.y).statistic
                rows.append({"blocks":k,"partition_rep":rep,"sex":"difference_men_minus_women",
                             "period1":p1,"period2":p2,"rho":delta,"ci_low":lo,"ci_high":hi,"B":args.B})
    raw=pd.DataFrame(rows)
    raw.to_csv(out/"sensibilidade_replicas_particao_espacial_raw.csv",index=False)
    summary=(raw.groupby(["blocks","sex","period1","period2"])
             .agg(partitions=("partition_rep","nunique"),ci_low_min=("ci_low","min"),
                  ci_low_max=("ci_low","max"),ci_high_min=("ci_high","min"),
                  ci_high_max=("ci_high","max")).reset_index())
    summary.to_csv(out/"sensibilidade_replicas_particao_espacial.csv",index=False)
    print(summary.to_string(index=False))

if __name__=="__main__": main()
