"""Figura 2 (mapa). Uso: python 07_mapa.py BR_Microrregioes_2022.zip"""
import sys, os
from pathlib import Path
AQUI=Path(__file__).resolve().parent; REPO=AQUI.parent; RES=AQUI/'resultados'
sys.dont_write_bytecode=True
# Methods: internacional/Figure2_map.png
# 1. Life expectancy between ages 0 and 80 per microregion and sex, uncorrected, 2000-2004 and 2022-2024.
# 2. Only microregions with at least 100 deaths in every one of the six periods for that sex.
# 3. Each period ranked separately and converted to percentiles among the retained microregions.
# 4. Map shows end percentile minus start percentile; excluded units in grey, lagoons in blue. Boundaries: IBGE 2022, joined by code.
import tempfile
import numpy as np, pandas as pd, matplotlib.pyplot as plt, shapefile, zipfile, os
from matplotlib.path import Path
from matplotlib.collections import PathCollection
from matplotlib.colors import TwoSlopeNorm
from matplotlib.patches import Patch
U=str(REPO)+'/'
tmp=tempfile.mkdtemp(); zipfile.ZipFile(sys.argv[1]).extractall(tmp)
sf=shapefile.Reader(tmp+'/BR_Microrregioes_2022.shp',encoding='utf-8')
def path_of(shp):
    pts=np.asarray(shp.points,float); parts=list(shp.parts)+[len(pts)]; V=[];C=[]
    for a,b in zip(parts[:-1],parts[1:]):
        r=pts[a:b]; g=np.round(r/0.02); r=r[np.r_[True,np.any(np.diff(g,axis=0)!=0,axis=1)]]
        if len(r)<4: continue
        c=np.full(len(r),Path.LINETO); c[0]=Path.MOVETO; c[-1]=Path.CLOSEPOLY; V.append(r);C.append(c)
    return Path(np.vstack(V),np.concatenate(C))
codes=[str(r['CD_MICRO']) for r in sf.records()]; paths=[path_of(s) for s in sf.shapes()]
d=pd.read_csv(U+'BRASIL_microrregioes.csv',sep=';',dtype={'codigo':str}); d=d[d.nivel=='microrregiao']
ok=d.groupby(['sexo','codigo']).instavel.max(); out={}
for s in (1,2):
    keep=[c for c in sorted(d.codigo.unique()) if ok[(s,c)]==0]
    w=d[d.sexo==s].pivot(index='codigo',columns='periodo',values='e0_80').loc[keep]
    pc=lambda x:100*(x.rank()-1)/(len(x)-1)
    out[s]=pc(w['2022-2024'])-pc(w['2000-2004'])
WATER=set(codes)-set(d.codigo)
assert WATER=={'43777','43888'}   # Lagoa Mirim, Lagoa dos Patos
cmap=plt.get_cmap('PuOr'); norm=TwoSlopeNorm(0,-60,60)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'xtick.labelsize':8.5,'axes.labelsize':9,'legend.fontsize':8.5,'savefig.dpi':400,'savefig.bbox':'tight','legend.frameon':False})
fig,axs=plt.subplots(1,2,figsize=(6.85,3.95))
fig.subplots_adjust(left=0.01,right=0.99,top=0.93,bottom=0.17,wspace=0.02)
for ax,s,title,lt in zip(axs,(1,2),('Men','Women'),'ab'):
    fc=[cmap(norm(out[s][c])) if c in out[s].index else ((0.80,0.89,0.96,1) if c in WATER else (0.45,0.45,0.45,1)) for c in codes]
    ax.add_collection(PathCollection(paths,facecolors=fc,edgecolors='#555555',linewidths=0.3))
    ax.set_xlim(-74.3,-34.5); ax.set_ylim(-34,5.6); ax.set_aspect(1/np.cos(np.radians(14))); ax.axis('off')
    ax.text(0,1.0,f'{lt}  {title}',transform=ax.transAxes,fontsize=10,fontweight='bold')
cax=fig.add_axes([0.22,0.12,0.4,0.03])
cb=fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=cmap),cax=cax,orientation='horizontal',extend='both',ticks=[-60,-30,0,30,60])
cb.set_label('Change in percentile rank (positive = moved up)')
fig.legend(handles=[Patch(color=(0.45,0.45,0.45),label='Excluded (< 100 deaths)'),Patch(color=(0.80,0.89,0.96),label='Lagoons')],loc='lower right',bbox_to_anchor=(1.0,0.0))
fig.savefig(RES/'Figure2_map.png')
plt.close(fig)
