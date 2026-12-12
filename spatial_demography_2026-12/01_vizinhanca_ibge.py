"""Contiguidade (vertice compartilhado) a partir da malha IBGE 2022. Uso: python 01_vizinhanca_ibge.py BR_Microrregioes_2022.zip"""
import sys, os
from pathlib import Path
AQUI=Path(__file__).resolve().parent; REPO=AQUI.parent; RES=AQUI/'resultados'
sys.dont_write_bytecode=True
import zipfile, tempfile
import pandas as pd, shapefile
# 2 adjacency from IBGE 2022 polygons (shared vertex = neighbours)
import shapefile
tmp=tempfile.mkdtemp(); zipfile.ZipFile(sys.argv[1]).extractall(tmp)
sf=shapefile.Reader(tmp+'/BR_Microrregioes_2022.shp',encoding='utf-8')
V={}
for rec,s in zip(sf.records(),sf.shapes()):
    c=int(rec['CD_MICRO'])
    for pt in s.points:
        V.setdefault((round(pt[0],5),round(pt[1],5)),set()).add(c)
E=set()
for cs in V.values():
    cs=sorted(cs)
    E|={(i,j) for n,i in enumerate(cs) for j in cs[n+1:]}
pd.DataFrame(sorted(E),columns=['microrregiao_a','microrregiao_b']).to_csv(RES/'vizinhas_ibge2022.csv',sep=';',index=False)
print('arestas',len(E))
