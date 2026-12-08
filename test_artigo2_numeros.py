# -*- coding: utf-8 -*-
"""Liga cada numero citado no manuscrito do Artigo 2 (Rebep) ao CSV de origem.
Uso: python test_artigo2_numeros.py [pasta_dos_CSV] [artigo2_rebep_final.md]
Cada linha: ROTULO | valor no texto | valor recalculado | OK/FALHA. Sai com codigo 1 se algo falhar."""
import sys, os
import pandas as pd, numpy as np

D = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
rd = lambda f: pd.read_csv(os.path.join(D, f), sep=';')
P = rd('CALAZANS_SERIE_PERIODOS.csv'); P['periodo'] = P['periodo'].str.replace(' pandemia', '', regex=False).str.strip()
A = rd('CALAZANS_SERIE_ANUAL.csv'); C = rd('CALAZANS_COBERTURA_SIM.csv'); R = rd('CALAZANS_TABELA_REPLICACAO.csv')
falhas = []
def chk(rot, texto, calc, tol=0.006):
    ok = abs(texto - calc) <= tol
    print(f"{'OK    ' if ok else 'FALHA '}{rot:62s} texto={texto:<9g} calculado={calc:.4f}")
    if not ok: falhas.append(rot)

PER = ['2000-2004', '2005-2009', '2010-2014', '2015-2019', '2020-2021', '2022-2024']
def gap_p(sexo, cor, per, col):
    s = P[(P.nivel == 'regiao') & (P.sexo == sexo) & (P.correcao == cor) & (P.periodo == per)][col]
    return s.max() - s.min()
def gap_a(sexo, cor, ano, col='e0'):
    s = A[(A.nivel == 'regiao') & (A.sexo == sexo) & (A.correcao == cor) & (A.ano == ano)][col]
    return s.max() - s.min()
def br(sexo, cor, ano, col='e0'):
    return A[(A.nivel == 'brasil') & (A.sexo == sexo) & (A.correcao == cor) & (A.ano == ano)][col].iloc[0]
def brp(sexo, cor, per, col):
    return P[(P.nivel == 'brasil') & (P.sexo == sexo) & (P.correcao == cor) & (P.periodo == per)][col].iloc[0]
def dp_uf(sexo, cor, per, col):
    return P[(P.nivel == 'uf') & (P.sexo == sexo) & (P.correcao == cor) & (P.periodo == per)][col].std(ddof=1)

# Tabela 2
T2 = [('homens','ibge','e0',[5.02,5.22,5.36,5.66,7.04,5.66]), ('homens','ibge2024','e0',[2.33,0.90,1.05,1.66,2.44,1.72]),
      ('homens','sem_correcao','e0',[5.08,2.87,0.91,1.09,2.06,1.18]), ('homens','ibge2024','e_dagger',[2.85,2.26,2.11,1.90,1.45,1.59]),
      ('mulheres','ibge','e0',[4.52,4.75,4.98,5.19,7.16,5.24]), ('mulheres','ibge2024','e0',[2.82,1.36,0.63,0.67,2.16,0.69]),
      ('mulheres','sem_correcao','e0',[3.14,1.97,1.16,0.25,1.81,0.37]), ('mulheres','ibge2024','e_dagger',[2.30,1.92,1.36,0.93,0.56,0.71])]
for sx, cor, col, vals in T2:
    for per, v in zip(PER, vals): chk(f'T2 {sx} {col} {cor} {per}', v, gap_p(sx, cor, per, col))
# Resumo e Resultados: series anuais, revisao 2024
for sx, ano, v in [('homens',2000,2.64),('homens',2008,0.72),('homens',2010,0.71),('homens',2018,1.74),('homens',2020,3.61),('homens',2021,1.43),('homens',2022,1.58),('homens',2024,1.67),
                   ('mulheres',2000,3.15),('mulheres',2008,1.13),('mulheres',2011,0.63),('mulheres',2018,0.80),('mulheres',2020,3.04),('mulheres',2022,0.56),('mulheres',2024,0.50)]:
    chk(f'anual e0 rev2024 {sx} {ano}', v, gap_a(sx, 'ibge2024', ano))
for sx, a0, a1, v0, v1 in [('homens',2000,2019,4.92,5.85),('mulheres',2000,2019,4.50,5.27)]:
    chk(f'anual e0 rev2013 {sx} {a0}', v0, gap_a(sx,'ibge',a0)); chk(f'anual e0 rev2013 {sx} {a1}', v1, gap_a(sx,'ibge',a1))
m = [gap_a('mulheres','ibge2024',a) for a in range(2011, 2020)]
chk('mulheres rev2024 2011-2019 minimo', 0.52, min(m)); chk('mulheres rev2024 2011-2019 maximo', 0.80, max(m))
# e-dagger
chk('e† Brasil homens 2000-04', 16.24, brp('homens','ibge2024','2000-2004','e_dagger')); chk('e† Brasil homens 2022-24', 14.20, brp('homens','ibge2024','2022-2024','e_dagger'))
chk('e† Brasil mulheres 2000-04', 13.82, brp('mulheres','ibge2024','2000-2004','e_dagger')); chk('e† Brasil mulheres 2022-24', 11.98, brp('mulheres','ibge2024','2022-2024','e_dagger'))
for sx, cor, v0, v1 in [('homens','ibge',2.82,1.71),('homens','sem_correcao',3.28,1.73),('mulheres','ibge',2.11,0.96),('mulheres','sem_correcao',3.02,0.90)]:
    chk(f'gap e† {sx} {cor} 2000-04', v0, gap_p(sx,cor,'2000-2004','e_dagger')); chk(f'gap e† {sx} {cor} 2022-24', v1, gap_p(sx,cor,'2022-2024','e_dagger'))
chk('gap e† anual homens 2008 rev2024', 2.17, gap_a('homens','ibge2024',2008,'e_dagger')); chk('gap e† anual homens 2018 rev2024', 1.87, gap_a('homens','ibge2024',2018,'e_dagger'))
for sx, c, per, v in [('homens','e_dagger','2000-2004',1.01),('homens','e_dagger','2022-2024',0.75),('mulheres','e_dagger','2000-2004',0.97),('mulheres','e_dagger','2022-2024',0.54)]:
    chk(f'DP UFs e† {sx} {per}', v, dp_uf(sx,'ibge2024',per,c))
for sx, vals in [('homens',[1.43,1.04,1.06,1.22,1.50,1.21]),('mulheres',[1.50,0.89,0.81,0.92,1.51,1.03])]:
    for per, v in zip(PER, vals): chk(f'DP UFs e0 {sx} {per}', v, dp_uf(sx,'ibge2024',per,'e0'))
# Brasil e0 e pandemia
chk('e0 Brasil homens 2019', 72.80, br('homens','ibge2024',2019)); chk('e0 Brasil homens 2021', 69.15, br('homens','ibge2024',2021)); chk('e0 Brasil homens 2024', 72.71, br('homens','ibge2024',2024))
chk('queda 2020 homens', 1.74, br('homens','ibge2024',2019)-br('homens','ibge2024',2020)); chk('queda 2020 mulheres', 1.10, br('mulheres','ibge2024',2019)-br('mulheres','ibge2024',2020))
def reg(sx, ano): return A[(A.nivel=='regiao')&(A.sexo==sx)&(A.correcao=='ibge2024')&(A.ano==ano)].set_index('unidade')['e0']
for sx, ano, rg, v in [('homens',2020,'Norte',3.03),('homens',2020,'Nordeste',2.36),('homens',2020,'Centro-Oeste',2.20),('homens',2020,'Sudeste',1.44),('homens',2020,'Sul',0.69),('mulheres',2020,'Norte',2.46),('mulheres',2020,'Sul',0.18)]:
    chk(f'perda e0 2020 vs 2019 {sx} {rg}', v, reg(sx,2019)[rg]-reg(sx,ano)[rg])
chk('perda 2021 vs 2019 Sul homens', 3.97, reg('homens',2019)['Sul']-reg('homens',2021)['Sul'])
d22 = (reg('homens',2019)-reg('homens',2022)); chk('perda 2022 homens minima', 0.52, d22.min()); chk('perda 2022 homens maxima', 1.15, d22.max())
w22 = (reg('mulheres',2019)-reg('mulheres',2022)); chk('perda 2022 mulheres minima', 0.63, w22.min()); chk('perda 2022 mulheres maxima', 1.08, w22.max())
chk('perda 2024 homens maxima', 0.43, (reg('homens',2019)-reg('homens',2024)).max()); chk('perda 2024 mulheres maxima', 0.39, (reg('mulheres',2019)-reg('mulheres',2024)).max())
# Tabela 1 (replicacao)
for cor, med, lo, hi in [('ibge','e0',-0.08,0.01),('ibge','e_dagger',-0.89,0.25),('ibge2024','e0',-1.98,3.48),('sem_correcao','e0',-1.86,6.11)]:
    s = R[(R.correcao==cor)&(R.medida==med)]['diferenca']
    chk(f'T1 {cor} {med} minimo (n={len(s)})', lo, s.min()); chk(f'T1 {cor} {med} maximo', hi, s.max())
# Cobertura
def impl(rev): return C[(C.revisao==rev)&(C.implausivel==1)]
i13, i24 = impl('ibge'), impl('ibge2024')
chk('combinacoes por revisao', 4950, len(C[C.revisao=='ibge'])); chk('implausiveis rev2013', 1028, len(i13)); chk('  cobertura >1,05', 897, (i13.cobertura>1.05).sum()); chk('  cobertura <0,50', 131, (i13.cobertura<0.50).sum())
r5 = i13[i13.nivel=='regiao']; chk('rev2013 regioes implausiveis', 167, len(r5)); chk('  no Sul e Sudeste', 138, r5.unidade.isin(['Sul','Sudeste']).sum())
chk('implausiveis rev2024', 69, len(i24)); chk('  em 2024', 33, (i24.ano==2024).sum()); chk('  entre 2000 e 2004', 26, (i24.ano<=2004).sum())
uf = i24[i24.nivel=='uf'].unidade.value_counts()
for u, v in [('MA',15),('DF',8),('RN',6)]: chk(f'  UF {u}', v, uf.get(u, -1))
def cob(rev, un, sx, ano): return C[(C.revisao==rev)&(C.nivel=='regiao')&(C.unidade==un)&(C.sexo==sx)&(C.ano==ano)&(C.faixa=='todas')].cobertura.iloc[0]
for un, a, v in [('Sudeste',2000,0.93),('Sudeste',2010,1.07),('Sudeste',2024,1.17),('Sul',2000,0.96),('Sul',2010,1.09),('Sul',2024,1.17)]: chk(f'cob rev2013 homens {un} {a}', v, cob('ibge',un,'homens',a), 0.011)
for un, a, v in [('Norte',2000,0.66),('Nordeste',2000,0.68),('Norte',2024,0.98),('Nordeste',2024,1.00)]: chk(f'cob rev2024 homens {un} {a}', v, cob('ibge2024',un,'homens',a), 0.011)

# ---- decomposicao 2008-2018 (Tabelas 2 e 3, derivados citados no texto)
Dc = rd('CALAZANS_DECOMP_2008_2018.csv'); Pv = rd('PROVA_ARTIGO2_DECOMP_HOMENS_2008_2018.csv')
def dcs(sx, med): return Dc[(Dc.sexo==sx)&(Dc.medida==med)&(Dc.correcao=='ibge2024')&(Dc.nivel.isin(['regiao','brasil']))].pivot_table(index='causa',columns='unidade',values='contribuicao',aggfunc='sum')
def pcs(med): return Pv[Pv.medida==med].pivot_table(index='causa',columns='unidade',values='contribuicao',aggfunc='sum')
for sx in ['homens','mulheres']:
    for med in ['e0','e_dagger']:
        t = dcs(sx, med); ch = A[(A.sexo==sx)&(A.correcao=='ibge2024')&(A.ano.isin([2008,2018]))&(A.nivel.isin(['regiao','brasil']))].pivot(index='unidade',columns='ano',values=med)
        chk(f'fechamento Horiuchi {sx} {med} (max |soma-mudanca|)', 0.0, (t.sum()-(ch[2018]-ch[2008]).reindex(t.columns)).abs().max(), 1e-4)
e0, ed, pe0, ped = dcs('homens','e0'), dcs('homens','e_dagger'), pcs('e0'), pcs('e_dagger')
chk('ganho Sul - Nordeste e0 homens', 1.12, e0['Sul'].sum()-e0['Nordeste'].sum(), 0.006)
chk('agressoes Sul - Nordeste', 0.57, pe0.loc['agressoes','Sul']-pe0.loc['agressoes','Nordeste'], 0.006)
chk('agressoes / diferenca (%)', 51, 100*(pe0.loc['agressoes','Sul']-pe0.loc['agressoes','Nordeste'])/(e0['Sul'].sum()-e0['Nordeste'].sum()), 0.6)
chk('transporte Sul - Nordeste', 0.26, pe0.loc['transporte','Sul']-pe0.loc['transporte','Nordeste'], 0.006)
chk('demais externas Sul - Nordeste', -0.16, pe0.loc['externas_demais','Sul']-pe0.loc['externas_demais','Nordeste'], 0.006)
chk('causas externas Sul - Nordeste', 0.66, e0.loc['causas_externas','Sul']-e0.loc['causas_externas','Nordeste'], 0.006)
for c, v in [('neoplasias',0.39),('circulatorio',0.30),('respiratorio',0.25),('perinatais',-0.21),('endocrinas_nutricionais',-0.11),('mal_definidas',-0.08)]:
    chk(f'Sul - Nordeste e0 {c}', v, e0.loc[c,'Sul']-e0.loc[c,'Nordeste'], 0.006)
chk('e† homens: Nordeste menos Sul (total)', -0.31, ed['Nordeste'].sum()-ed['Sul'].sum(), 0.006)
chk('agressoes e† Nordeste - Sul', 0.39, ped.loc['agressoes','Nordeste']-ped.loc['agressoes','Sul'], 0.006)
for c, v in [('respiratorio',-0.29),('circulatorio',-0.18),('perinatais',-0.16)]:
    chk(f'e† Nordeste - Sul {c}', v, ed.loc[c,'Nordeste']-ed.loc[c,'Sul'], 0.006)
chk('transporte e† Nordeste - Sul', 0.16, ped.loc['transporte','Nordeste']-ped.loc['transporte','Sul'], 0.006)
E = rd('CALAZANS_EXTERNAS_2008_2018.csv'); ag = E[E.causa=='agressoes']; jov = ag[ag.grupo_etario.isin(['15-19','20-24','25-29'])].groupby('regiao').contribuicao.sum(); tot = ag.groupby('regiao').contribuicao.sum()
for rg, vj, vt in [('Norte',-0.34,-0.48),('Nordeste',-0.33,-0.41)]: chk(f'agressoes 15-29 {rg}', vj, jov[rg], 0.006); chk(f'agressoes total {rg}', vt, tot[rg], 0.006)
chk('agressoes 15-29 Sudeste', 0.10, jov['Sudeste'], 0.006); chk('agressoes 15-29 Sul', 0.11, jov['Sul'], 0.006)
# ---- participacao de agressoes sem mal definidas (homens 15-29, SIM sem correcao)
fs = os.path.join(D, 'sensibilidade_mal_definidas_homens_15_29.csv')
if os.path.exists(fs):
    S = pd.read_csv(fs); sg = lambda rg, per, col: 100*S[(S.regiao==rg)&(S.periodo==per)][col].iloc[0]
    for rg, p0, v0, p1, v1 in [('Nordeste','2005-2009',49.3,'2015-2019',58.3),('Norte','2005-2009',47.8,'2015-2019',55.9),('Sul','2005-2009',39.5,'2015-2019',41.5),('Sudeste','2005-2009',42.6,'2015-2019',36.7)]:
        chk(f'agressoes sem R, {rg} {p0}', v0, sg(rg,p0,'share_agr_defined'), 0.06); chk(f'agressoes sem R, {rg} {p1}', v1, sg(rg,p1,'share_agr_defined'), 0.06)
    for rg, v0, v1 in [('Nordeste',9.1,2.7),('Norte',11.3,3.5)]:
        chk(f'participacao R, {rg} 2000-04', v0, sg(rg,'2000-2004','share_R'), 0.06); chk(f'participacao R, {rg} 2015-19', v1, sg(rg,'2015-2019','share_R'), 0.06)
else: print('AVISO: sensibilidade_mal_definidas_homens_15_29.csv nao encontrado na pasta (participacoes de agressoes nao verificadas)')
try:
    J = rd('CALAZANS_EDAGGER_JULIA.csv'); V = rd('CALAZANS_EDAGGER_VARIANTES.csv')
    melhor = min(J.groupby('variante').dif_e_dagger.apply(lambda x: x.abs().max()).min(), V.groupby('variante').diferenca.apply(lambda x: x.abs().max()).min())
    chk('menor diferenca maxima de e† entre as variantes testadas', 0.64, melhor, 0.006)
    pior = J[(J.idade_final.astype(str) != J.idade_final.astype(str).iloc[0]) | (J.grupo_final.astype(str) != J.grupo_final.astype(str).iloc[0])].groupby('variante').dif_e0.apply(lambda x: x.abs().max()).min()
    ok = pior > 0.08; print(f"{'OK    ' if ok else 'FALHA '}variantes que mudam o grupo final: menor erro maximo de e0 > 0,08{'':27s} calculado={pior:.4f}")
    if not ok: falhas.append('variantes e0')
except Exception as ex: print('AVISO variantes:', ex)
for sx, lo, hi in [('homens',-0.89,-0.43),('mulheres',-0.57,0.25)]:
    s_ = R[(R.correcao=='ibge')&(R.medida=='e_dagger')&(R.sexo==sx)].diferenca; chk(f'e† rev2013 dif minima {sx}', lo, s_.min()); chk(f'e† rev2013 dif maxima {sx}', hi, s_.max())
# ---- Robustez: tendencias (OLS com erros-padrao Newey-West, 2 defasagens, IC normal 95%) e DP ponderado
def wsd(g, v='e0'):
    w = g.pessoas_ano.values; m = np.average(g[v].values, weights=w); return float(np.sqrt(np.average((g[v].values-m)**2, weights=w)))
def serie(sx, cor, a0, a1, medida):
    ys = []; anos = [a for a in range(a0, a1+1) if a not in (2020, 2021)]
    for a in anos:
        if medida == 'gap': g = A[(A.nivel=='regiao')&(A.sexo==sx)&(A.correcao==cor)&(A.ano==a)].e0; ys.append(g.max()-g.min())
        elif medida == 'dp_reg': ys.append(wsd(A[(A.nivel=='regiao')&(A.sexo==sx)&(A.correcao==cor)&(A.ano==a)]))
        else: ys.append(wsd(A[(A.nivel=='uf')&(A.sexo==sx)&(A.correcao==cor)&(A.ano==a)]))
    return np.array(anos, float), np.array(ys)
def nw(x, y, L=2):
    X = np.column_stack([np.ones_like(x), x-x[0]]); b = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X@b; n = len(y)
    S = (X*e[:,None]).T @ (X*e[:,None])
    for l in range(1, L+1):
        G = (X[l:]*e[l:,None]).T @ (X[:-l]*e[:-l,None]); S += (1-l/(L+1))*(G+G.T)
    XtXi = np.linalg.inv(X.T@X); se = np.sqrt(np.diag(XtXi@S@XtXi))
    return b[1], b[1]-1.96*se[1], b[1]+1.96*se[1]
for rot, sx, cor, a0, a1, med, vals in [
    ('gap rev2024 homens 2008-2019','homens','ibge2024',2008,2019,'gap',(0.10,0.07,0.14)),
    ('gap rev2013 homens 2008-2019','homens','ibge',2008,2019,'gap',(0.05,0.04,0.07)),
    ('dp regioes rev2024 homens 2008-2019','homens','ibge2024',2008,2019,'dp_reg',(0.043,0.027,0.058)),
    ('dp UFs rev2024 homens 2008-2019','homens','ibge2024',2008,2019,'dp_uf',(0.024,0.013,0.036)),
    ('gap rev2024 homens 2010-2024','homens','ibge2024',2010,2024,'gap',(0.067,0.033,0.100)),
    ('dp regioes rev2024 homens 2010-2024','homens','ibge2024',2010,2024,'dp_reg',(0.026,0.014,0.038)),
    ('dp UFs rev2024 homens 2010-2024','homens','ibge2024',2010,2024,'dp_uf',(0.012,-0.001,0.024)),
    ('gap sem correcao homens 2008-2019','homens','sem_correcao',2008,2019,'gap',(-0.09,-0.16,-0.02)),
    ('gap sem correcao homens 2010-2024','homens','sem_correcao',2010,2024,'gap',(0.00,-0.03,0.04)),
    ('gap rev2024 mulheres 2008-2019','mulheres','ibge2024',2008,2019,'gap',(-0.02,-0.06,0.01))]:
    x, y = serie(sx, cor, a0, a1, med); b, lo, hi = nw(x, y)
    for nm, v, c in zip(('inclinacao','IC inf','IC sup'), vals, (b, lo, hi)): chk(f'Robustez {rot} {nm}', v, c, 0.0061)
for ano, v in [(2008,0.25),(2018,0.68)]:
    chk(f'DP ponderado entre regioes homens rev2024 {ano}', v, wsd(A[(A.nivel=='regiao')&(A.sexo=='homens')&(A.correcao=='ibge2024')&(A.ano==ano)]))
mn = min(A[(A.nivel=='regiao')&(A.sexo=='homens')&(A.correcao=='ibge2024')&(A.ano==2008)].obitos); chk('menor total regional de obitos masculinos 2008 (mil) >= 43', 43.0, min(43.0, mn/1000), 0.0)
# ---- Tabelas do manuscrito final (markdown) contra os CSV
if len(sys.argv) > 2:
    md = open(sys.argv[2], encoding='utf-8').read().split('\n')
    num = lambda x: float(x.replace('−','-').replace(',','.').replace('*','').strip())
    def tabela(titulo):
        i = next(k for k, l in enumerate(md) if l.replace('*','').startswith(titulo)); out = []
        for l in md[i+1:]:
            if l.startswith('|'): out.append([c.strip().replace('*','') for c in l.strip('|').split('|')])
            elif out: break
        return out
    ORD = ['Norte','Nordeste','Sudeste','Sul','Centro-Oeste','Brasil']
    t1 = tabela('TABELA 1'); bloco = None
    for r in t1[2:]:
        if r[0].startswith('Esperança de vida'): bloco = 'e0'; continue
        if r[0].startswith('Dispersão'): bloco = 'e_dagger'; continue
        if r[0] in ORD:
            for sx, c0 in [('homens',1),('mulheres',4)]:
                for ano, c in [(2008,c0),(2018,c0+1)]:
                    cal = A[(A.sexo==sx)&(A.correcao=='ibge2024')&(A.ano==ano)&(A.unidade==r[0])&(A.nivel.isin(['regiao','brasil']))][bloco].iloc[0]; chk(f'Tabela 1 {bloco} {sx} {r[0]} {ano}', num(r[c]), cal)
    MAP = {'Doenças infecciosas e parasitárias, gravidez, parto e puerpério':'infecciosas_gravidez','Algumas afecções originadas no período perinatal':'perinatais','Doenças do aparelho circulatório':'circulatorio','Doenças do aparelho digestivo':'digestivo','Doenças endócrinas, nutricionais e metabólicas':'endocrinas_nutricionais','Causas externas':'causas_externas','Neoplasias malignas':'neoplasias','Doenças do aparelho respiratório':'respiratorio','Causas mal definidas':'mal_definidas','Outras causas':'demais_causas'}
    SUBM = {'dos quais: agressões':'agressoes','dos quais: acidentes de transporte':'transporte','dos quais: demais causas externas':'externas_demais'}
    def checa_decomp(titulo, med):
        t = tabela(titulo); sx = None
        for r in t[2:]:
            if r[0] in ('Homens','Mulheres'): sx = 'homens' if r[0]=='Homens' else 'mulheres'; continue
            nm = r[0].replace('&nbsp;','').strip(); base = dcs(sx, med)
            for j, un in enumerate(ORD):
                cel = r[1+j]
                if cel in ('–',''): continue
                if nm in MAP: cal = base.loc[MAP[nm], un]
                elif nm in SUBM: cal = (pe0 if med=='e0' else ped).loc[SUBM[nm], un]
                elif nm == 'Todas as causas': cal = base[un].sum()
                else: continue
                chk(f'{titulo[:8]} {sx} {nm[:26]} {un}', num(cel), cal, 0.0051)
    checa_decomp('TABELA 2', 'e0'); checa_decomp('TABELA 3', 'e_dagger')

print(f"\n{len(falhas)} falha(s)")
for f in falhas: print('  -', f)
sys.exit(1 if falhas else 0)
