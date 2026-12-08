"""
Mortalidade infantojuvenil pos-COVID a partir de arquivos ja existentes no EXPVIDA (somente leitura).
Entradas (em C:\\EXPVIDA, separador ponto e virgula):
  BRASIL_taxas_por_idade.csv, CAUSAS_MUNICIPIO.csv, POP_MUNICIPIO.csv
Saidas: tres CSV em TABELAS/. Requer: pandas, numpy, scipy, statsmodels.
Uso: python 01_mortalidade_infantojuvenil_pos_covid.py  (ajuste DIR se necessario)
"""
import sys
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy.stats import chi2

DIR = sys.argv[1] if len(sys.argv) > 1 else r"C:\EXPVIDA" + "\\"
OUT = "TABELAS/"
PER = ['2000-2004', '2005-2009', '2010-2014', '2015-2019', '2020-2021', '2022-2024']
PRE = PER[:4]
MID = dict(zip(PER, [2002.5, 2007.5, 2012.5, 2017.5, 2021, 2023.5]))

def rd(f):
    d = pd.read_csv(DIR + f, sep=';')
    d['periodo'] = d.periodo.str.replace(' pandemia', '')
    return d

# --- 1. Brasil, taxas por faixa e sexo, IC de Poisson exato, razao vs 2015-2019
t = rd('BRASIL_taxas_por_idade.csv')
b = t[t.nivel == 'brasil'].copy()
b['faixa'] = b.idade_inicio.map({0: '<1', 1: '1-4', 5: '5-9', 10: '10-14', 15: '15-19'})
g = b.dropna(subset=['faixa']).groupby(['faixa', 'periodo', 'sexo'])[['obitos', 'pessoas_ano']].sum().reset_index()
g['taxa'] = g.obitos / g.pessoas_ano * 1e5
g['lo'] = np.where(g.obitos > 0, chi2.ppf(.025, 2 * g.obitos) / 2, 0) / g.pessoas_ano * 1e5
g['hi'] = chi2.ppf(.975, 2 * (g.obitos + 1)) / 2 / g.pessoas_ano * 1e5
ref = g[g.periodo == '2015-2019'].set_index(['faixa', 'sexo']).taxa
g['razao_vs_1519'] = [r.taxa / ref[(r.faixa, r.sexo)] for r in g.itertuples()]
g.to_csv(OUT + 'brasil_taxas_faixas_infantojuvenis.csv', index=False)

# --- 2. Causas (faixas 0 e 1-14): observado 2022-2024 vs extrapolacao Poisson log-linear de 2000-2019
c = rd('CAUSAS_MUNICIPIO.csv'); p = rd('POP_MUNICIPIO.csv')
cb = c.groupby(['periodo', 'sexo', 'faixa', 'causa']).obitos.sum().reset_index()
pb = p.groupby(['periodo', 'sexo', 'faixa']).pessoas_ano.sum().reset_index()
m = cb.merge(pb, on=['periodo', 'sexo', 'faixa'])
rows = []
for (fx, cs), d in m.groupby(['faixa', 'causa']):
    if fx not in ('0', '1-14'):
        continue
    s = d.groupby('periodo')[['obitos']].sum().reindex(PER).fillna(0)
    s['pessoas_ano'] = pb[pb.faixa == fx].groupby('periodo').pessoas_ano.sum().reindex(PER).values
    if s.loc['2015-2019', 'obitos'] < 200 or (s.loc[PRE, 'obitos'] < 20).any():
        continue
    r = s.obitos / s.pessoas_ano * 1e5
    X = sm.add_constant(np.array([MID[k] for k in PRE]) - 2010)
    fit = sm.GLM(s.loc[PRE, 'obitos'].values, X, family=sm.families.Poisson(),
                 offset=np.log(s.loc[PRE, 'pessoas_ano'].values)).fit()
    esp = np.exp(fit.params[0] + fit.params[1] * (MID['2022-2024'] - 2010) + np.log(s.loc['2022-2024', 'pessoas_ano']))
    obs = s.loc['2022-2024', 'obitos']
    rows.append(dict(faixa=fx, causa=cs, obitos_1519=s.loc['2015-2019', 'obitos'], taxa_1519=r['2015-2019'],
                     taxa_2021=r['2020-2021'], taxa_2224=r['2022-2024'], razao_vs_1519=r['2022-2024'] / r['2015-2019'],
                     obs_2224=obs, esp_tendencia=esp, razao_obs_esp=obs / esp,
                     slope_pct_ano=(np.exp(fit.params[1]) - 1) * 100))
pd.DataFrame(rows).to_csv(OUT + 'causas_infantis_pos_vs_tendencia.csv', index=False)

# --- 3. UF: razao 2022-2024/2015-2019 (0 e 1-14 anos), IC log-Poisson, Q de Cochran e I2
u = t[t.nivel == 'uf'].copy()
u['grp'] = np.where(u.idade_inicio == 0, '<1', np.where(u.idade_inicio < 15, '1-14', None))
gu = u.dropna(subset=['grp']).groupby(['codigo', 'grp', 'periodo'])[['obitos', 'pessoas_ano']].sum().reset_index()
gu['taxa'] = gu.obitos / gu.pessoas_ano * 1e5
w = gu.pivot_table(index=['codigo', 'grp'], columns='periodo', values='taxa')
ob = gu.pivot_table(index=['codigo', 'grp'], columns='periodo', values='obitos')
w['r_2224_1519'] = w['2022-2024'] / w['2015-2019']; w['r_2021_1519'] = w['2020-2021'] / w['2015-2019']
w['se_log'] = np.sqrt(1 / ob['2022-2024'] + 1 / ob['2015-2019'])
w['lo'] = np.exp(np.log(w.r_2224_1519) - 1.96 * w.se_log); w['hi'] = np.exp(np.log(w.r_2224_1519) + 1.96 * w.se_log)
w.reset_index().to_csv(OUT + 'uf_razao_2224_vs_1519.csv', index=False)
for gr in ['<1', '1-14']:
    x = w.xs(gr, level='grp'); l = np.log(x.r_2224_1519); wt = 1 / x.se_log ** 2
    mu = (wt * l).sum() / wt.sum(); Q = (wt * (l - mu) ** 2).sum(); k = len(x) - 1
    print(gr, 'Q=%.1f p=%.2g I2=%.1f%%' % (Q, chi2.sf(Q, k), max(0, (Q - k) / Q) * 100))
