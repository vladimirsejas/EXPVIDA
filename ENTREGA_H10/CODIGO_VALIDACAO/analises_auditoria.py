"""
Analises de auditoria da H10 (leitura dos originais; escreve somente em ENTREGA_H10\\TABELAS_FIGURAS).

    cd C:\\EXPVIDA\\ENTREGA_H10\\CODIGO_VALIDACAO
    C:\\Python314\\python.exe -B analises_auditoria.py [--bootstrap B]

Produz as tabelas T_A1..T_A9 e as figuras F_A1..F_A3. Semente global 20261205.
Para os calculos em lote usa o modulo ORIGINAL (h10_shapley.shapley_variance), cuja equivalencia com a
reimplementacao independente foi demonstrada em testes_h10_auditoria.py (diferenca maxima 4,4e-16).
"""
import argparse
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, r"C:\EXPVIDA")
import h10_independente as ind      # noqa: E402
import h10_shapley as orig          # noqa: E402

SAIDA = os.path.join(os.path.dirname(AQUI), "TABELAS_FIGURAS")
SEMENTE = 20261205
COMBOS = [(p, s) for s in (1, 2) for p in ind.PERIODOS]
NOME_SEXO = {1: "homens", 2: "mulheres"}


def gravar(df, nome):
    df.to_csv(os.path.join(SAIDA, nome), sep=";", index=False, encoding="utf-8")
    print("  gravado %s (%d linhas)" % (nome, len(df)), flush=True)


def preparar():
    base, codigos = ind.carregar_base()
    causas = ind.carregar_causas("v2")
    dados = {}
    for per, sx in COMBOS:
        dados[(per, sx)] = ind.tensor_causas(causas, base, codigos, per, sx)
    return base, codigos, causas, dados


def rodar(d, py, sx, inicio=1, pesos=None):
    if pesos is None:
        r = orig.shapley_variance(d, py, sx, list(ind.GRUPOS_12[:d.shape[2]]) if d.shape[2] == 12 else None, idade_inicial=inicio)
        return r["contributions"], r["variance_observed"], r["variance_reduction"], r["closure_error"]
    r = ind.decompor(d, py, sx, inicio, pesos)
    return r["phi"], r["V0"], r["reducao"], r["erro_fechamento"]


# ------------------------------------------------------------------ A1, A2
def a1_a2(dados):
    h10 = pd.read_csv(r"C:\EXPVIDA\H10_RESULTADOS_V2.csv", sep=";")
    h10 = h10[h10.fracao_indeterminada == 0.0]
    l1, l2, l5 = [], [], []
    for (per, sx), (d, py) in dados.items():
        phi1, v1, red1, err1 = rodar(d, py, sx, 1)
        phi0, v0, red0, err0 = rodar(d, py, sx, 0)
        o = h10[(h10.periodo == per) & (h10.sexo == sx)].set_index("grupo").loc[ind.GRUPOS_12]
        l1.append({"periodo": per, "sexo": NOME_SEXO[sx], "V_original_csv": o.variancia_observada.iloc[0],
                   "V_recalculada_e1_80": v1, "max_dif_abs_contribuicao": float(np.max(np.abs(o.contribuicao.to_numpy() - phi1))),
                   "erro_fechamento_shapley": err1, "V_todas_equalizadas": o.variancia_todas_equalizadas.iloc[0]})
        for k, g in enumerate(ind.GRUPOS_12):
            l2.append({"periodo": per, "sexo": NOME_SEXO[sx], "grupo": g,
                       "pct_e1_80_(codigo_V2)": 100 * phi1[k] / red1, "pct_e0_80": 100 * phi0[k] / red0,
                       "diferenca_pp": 100 * phi0[k] / red0 - 100 * phi1[k] / red1,
                       "V_e1_80": v1, "V_e0_80": v0})
    gravar(pd.DataFrame(l1), "T_A1_reproducao_resultados_V2.csv")
    t2 = pd.DataFrame(l2)
    gravar(t2, "T_A2_e0_80_versus_e1_80.csv")
    return t2


# ------------------------------------------------------------------ A3: fechamento 43016
def a3(dados, base, codigos):
    linhas = []
    i43 = codigos.index("43016")
    for per, sx in COMBOS:
        d, py = dados[(per, sx)]
        dif = d.sum(axis=2) - base[(per, sx)][0]
        if np.count_nonzero(dif) == 0 and per != "2000-2004":
            continue
        ref, v_ref, red_ref, _ = rodar(d, py, sx, 1)
        pct_ref = 100 * ref / red_ref
        # variante 1: reduzir proporcionalmente as causas nas celulas excedentes ate igualar o total geral
        d1 = d.copy()
        for a in np.nonzero(dif[i43])[0]:
            tot = d1[i43, a].sum()
            if tot > 0:
                d1[i43, a] *= (tot - dif[i43, a]) / tot
        # variante 2: excluir a microrregiao
        keep = np.array([c != "43016" for c in codigos])
        v1 = rodar(d1, py, sx, 1)
        v2 = rodar(d[keep], py[keep], sx, 1)
        for nome, (phi, V, red, _) in (("original", (ref, v_ref, red_ref, 0)), ("ajuste_proporcional_43016", v1),
                                       ("exclui_43016", v2)):
            linhas.append({"periodo": per, "sexo": NOME_SEXO[sx], "variante": nome,
                           "obitos_excedentes_nas_causas": float(dif.sum()), "V0": V,
                           "max_dif_pp_vs_original": float(np.max(np.abs(100 * phi / red - pct_ref)))})
    gravar(pd.DataFrame(linhas), "T_A3_impacto_do_fechamento_2000_2004_micro_43016.csv")


# ------------------------------------------------------------------ A4: ruido de Poisson
def a4(dados, R=300, R_nulo=10):
    rng = np.random.default_rng(SEMENTE)
    ln, nulo = [], []
    for (per, sx), (d, py) in dados.items():
        taxa = d.sum(axis=2) / py                                   # [n, 18]
        e_verd = ind.e1_80(taxa[:, 1:17])
        V_verd = np.var(e_verd)
        Vs = np.empty(R)
        for r in range(R):
            dsim = rng.poisson(py[:, 1:17] * taxa[:, 1:17])
            Vs[r] = np.var(ind.e1_80(dsim / py[:, 1:17]))
        ruido = Vs.mean() - V_verd
        # nulo: taxas identicas ao nacional em todas as microrregioes, so ruido de Poisson
        nac = d.sum(axis=0) / py.sum(axis=0)[:, None]               # [18, K]
        phis, v0s = [], []
        for _ in range(R_nulo):
            ds = rng.poisson(py[:, :, None] * nac[None, :, :]).astype(float)
            phi, v0, red, _e = rodar(ds, py, sx, 1)
            phis.append(phi)
            v0s.append(v0)
        phi_nulo = np.mean(phis, axis=0)
        V_obs = np.var(ind.e1_80((d.sum(axis=2) / py)[:, 1:17]))
        ln.append({"periodo": per, "sexo": NOME_SEXO[sx], "V_observada": V_obs, "variancia_por_ruido_poisson": ruido,
                   "fracao_ruido_de_V": ruido / V_obs, "V_corrigida_aprox": V_obs - ruido,
                   "V_nulo_media": float(np.mean(v0s)), "pessoas_ano_medias_micro_idades_1_79": float(py[:, 1:17].sum() / py.shape[0])})
        for k, g in enumerate(ind.GRUPOS_12):
            nulo.append({"periodo": per, "sexo": NOME_SEXO[sx], "grupo": g, "phi_nulo_anos2": phi_nulo[k],
                         "phi_nulo_pct_de_V_observada": 100 * phi_nulo[k] / V_obs})
    gravar(pd.DataFrame(ln), "T_A4_ruido_de_poisson_na_variancia.csv")
    gravar(pd.DataFrame(nulo), "T_A4b_shapley_sob_hipotese_nula_so_ruido.csv")


# ------------------------------------------------------------------ A5: contribuicoes absolutas
def a5(dados):
    linhas = []
    for (per, sx), (d, py) in dados.items():
        phi, V0, red, _ = rodar(d, py, sx, 1)
        for k, g in enumerate(ind.GRUPOS_12):
            linhas.append({"periodo": per, "sexo": NOME_SEXO[sx], "grupo": g, "phi_anos2": phi[k],
                           "pct_da_variancia": 100 * phi[k] / red, "V0_anos2": V0})
    t = pd.DataFrame(linhas)
    gravar(t, "T_A5_contribuicoes_absolutas_e_percentuais.csv")
    return t


# ------------------------------------------------------------------ A6: sensibilidades de estimando
def a6(dados):
    linhas = []
    for (per, sx), (d, py) in dados.items():
        phi, V0, red, _ = rodar(d, py, sx, 1)
        pct = 100 * phi / red
        # (i) variancia ponderada pela exposicao de 1 a 79 anos
        w = py[:, 1:17].sum(axis=1)
        phiw, V0w, redw, _ = rodar(d, py, sx, 1, pesos=w)
        pctw = 100 * phiw / redw
        # (ii) mal definidas fundidas em demais doencas (11 grupos)
        i_md, i_dd = ind.GRUPOS_12.index("mal_definidas_sem_causa"), ind.GRUPOS_12.index("demais_doencas")
        d11 = d.copy()
        d11[:, :, i_dd] += d11[:, :, i_md]
        d11 = np.delete(d11, i_md, axis=2)
        nomes11 = [g for g in ind.GRUPOS_12 if g != "mal_definidas_sem_causa"]
        r11 = orig.shapley_variance(d11, py, sx, nomes11, idade_inicial=1)
        pct11 = dict(zip(nomes11, 100 * r11["contributions"] / r11["variance_reduction"]))
        for k, g in enumerate(ind.GRUPOS_12):
            linhas.append({"periodo": per, "sexo": NOME_SEXO[sx], "grupo": g, "pct_principal": pct[k],
                           "pct_ponderado_por_exposicao": pctw[k], "pct_mal_definidas_fundidas": pct11.get(g, np.nan)})
    gravar(pd.DataFrame(linhas), "T_A6_sensibilidade_ponderacao_e_agrupamento.csv")


# ------------------------------------------------------------------ A7: bootstrap por blocos de UF
def _boot_um(args):
    d, py, sx, idx = args
    r = orig.shapley_variance(d[idx], py[idx], sx, None, idade_inicial=1)
    return 100 * r["contributions"] / r["variance_reduction"], r["variance_observed"]


def a7(dados, codigos, B):
    ufs = np.array([c[:2] for c in codigos])
    lista_ufs = sorted(set(ufs))
    pos_uf = {u: np.nonzero(ufs == u)[0] for u in lista_ufs}
    rng = np.random.default_rng(SEMENTE)
    sorteios = [rng.integers(0, len(lista_ufs), size=len(lista_ufs)) for _ in range(B)]   # mesmos UFs entre cenarios
    linhas = []
    with ProcessPoolExecutor(max_workers=6) as pool:
        for (per, sx), (d, py) in dados.items():
            t0 = time.time()
            tarefas = [(d, py, sx, np.concatenate([pos_uf[lista_ufs[j]] for j in s])) for s in sorteios]
            res = list(pool.map(_boot_um, tarefas, chunksize=4))
            P = np.array([r[0] for r in res])
            Vb = np.array([r[1] for r in res])
            phi, V0, red, _ = rodar(d, py, sx, 1)
            for k, g in enumerate(ind.GRUPOS_12):
                linhas.append({"periodo": per, "sexo": NOME_SEXO[sx], "grupo": g, "pct_ponto": 100 * phi[k] / red,
                               "pct_ic95_inf": np.percentile(P[:, k], 2.5), "pct_ic95_sup": np.percentile(P[:, k], 97.5),
                               "B": B})
            linhas.append({"periodo": per, "sexo": NOME_SEXO[sx], "grupo": "V0_variancia_observada", "pct_ponto": V0,
                           "pct_ic95_inf": np.percentile(Vb, 2.5), "pct_ic95_sup": np.percentile(Vb, 97.5), "B": B})
            print("   bootstrap %s %s: %.0fs" % (per, NOME_SEXO[sx], time.time() - t0), flush=True)
    gravar(pd.DataFrame(linhas), "T_A7_bootstrap_UF_intervalos.csv")


# ------------------------------------------------------------------ A8: 558 versus 586
def a8(codigos, causas):
    m = pd.read_csv(r"C:\EXPVIDA\MUNICIPIO_MICRORREGIAO.csv", sep=";", dtype=str)
    por_micro = m.groupby("microrregiao").agg(n_municipios=("municipio", "size"), exemplo=("nome", "first"),
                                              uf=("uf", "first")).reset_index()
    por_micro["no_painel_558"] = por_micro.microrregiao.isin(codigos)
    obs = causas.groupby("microrregiao").obitos.sum()
    por_micro["obitos_nos_arquivos_de_causas_2000_2024"] = por_micro.microrregiao.map(obs).fillna(0)

    def motivo(r):
        if r.no_painel_558:
            return "incluida"
        if r.microrregiao == "00000":
            return "codigo 00000: IGNORADO OU EXTERIOR"
        if r.microrregiao.endswith("000"):
            return "codigo xx000: municipio ignorado da UF (sem microrregiao identificavel)"
        return "codigo especial fora do painel (ver exemplo)"
    por_micro["situacao"] = por_micro.apply(motivo, axis=1)
    gravar(por_micro, "T_A8_reconciliacao_558_586.csv")
    resumo = por_micro.groupby("situacao").agg(codigos=("microrregiao", "size"), obitos=("obitos_nos_arquivos_de_causas_2000_2024", "sum"))
    print(resumo.to_string())
    return por_micro


# ------------------------------------------------------------------ A9: mal definidas
def a9(dados):
    linhas = []
    imd = ind.GRUPOS_12.index("mal_definidas_sem_causa")
    for (per, sx), (d, py) in dados.items():
        tot = d[:, 1:17, :].sum()
        md = d[:, 1:17, imd].sum()
        taxa_tot = d.sum(axis=2) / py
        e = ind.e1_80(taxa_tot[:, 1:17])
        taxa_md = (d[:, :, imd] / py)[:, 1:17] @ np.array([4.0] + [5.0] * 15)      # taxa acumulada 1-79 por pessoa
        taxa_outras = ((d.sum(axis=2) - d[:, :, imd]) / py)[:, 1:17] @ np.array([4.0] + [5.0] * 15)
        from scipy.stats import spearmanr
        r1 = spearmanr(taxa_md, e)[0]
        r2 = spearmanr(taxa_md, taxa_outras)[0]
        linhas.append({"periodo": per, "sexo": NOME_SEXO[sx], "pct_obitos_mal_definidos_1a79": 100 * md / tot,
                       "spearman_taxa_mal_definidas_vs_e1_80": r1,
                       "spearman_taxa_mal_definidas_vs_taxa_demais_causas": r2})
    gravar(pd.DataFrame(linhas), "T_A9_mal_definidas_qualidade_e_associacao.csv")


def figuras(t5):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rot = {"agressoes_intervencao_legal": "Agressões/int. legal", "transporte": "Transporte", "circulatorias": "Circulatórias",
           "neoplasias": "Neoplasias", "demais_doencas": "Demais doenças", "respiratorias": "Respiratórias",
           "mal_definidas_sem_causa": "Mal definidas/sem causa", "covid19": "COVID-19"}
    per_rot = [p.replace(" pandemia", "").replace("-", "–") for p in ind.PERIODOS]
    for sx in ("homens", "mulheres"):
        fig, ax = plt.subplots(figsize=(10, 5.6))
        for g, nome in rot.items():
            s = t5[(t5.sexo == sx) & (t5.grupo == g)].set_index("periodo").reindex(ind.PERIODOS)
            ax.plot(range(6), s.phi_anos2, marker="o", label=nome)
        v0 = t5[(t5.sexo == sx) & (t5.grupo == "demais_doencas")].set_index("periodo").reindex(ind.PERIODOS).V0_anos2
        ax.plot(range(6), v0, "k--", label="Variância observada total")
        ax.axhline(0, color="gray", lw=0.6)
        ax.set_xticks(range(6), per_rot)
        ax.set_ylabel("Contribuição (anos²) para a variância territorial de e1-80")
        ax.set_title("Contribuições Shapley em valores absolutos — %s" % sx)
        ax.legend(fontsize=8, ncol=2)
        fig.tight_layout()
        fig.savefig(os.path.join(SAIDA, "F_A1_contribuicoes_absolutas_%s.png" % sx), dpi=200)
        plt.close(fig)
    print("  figuras F_A1 gravadas", flush=True)


def principal():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bootstrap", type=int, default=200)
    a = ap.parse_args()
    os.makedirs(SAIDA, exist_ok=True)
    t0 = time.time()
    base, codigos, causas, dados = preparar()
    print("dados carregados (%d microrregioes)" % len(codigos), flush=True)
    a1_a2(dados)
    a3(dados, base, codigos)
    t5 = a5(dados)
    figuras(t5)
    a6(dados)
    a8(codigos, causas)
    a9(dados)
    a4(dados)
    a7(dados, codigos, a.bootstrap)
    print("concluido em %.0f s" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    principal()
