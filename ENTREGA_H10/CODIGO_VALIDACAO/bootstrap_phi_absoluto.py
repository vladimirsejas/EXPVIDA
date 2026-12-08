# -*- coding: utf-8 -*-
"""
H10 - Bootstrap por blocos de UF guardando as contribuicoes Shapley ABSOLUTAS (phi, anos2).
Projeto: EXPVIDA (C:\\EXPVIDA). Estudo H10. Nao altera arquivos originais.

Repete o bootstrap de analises_auditoria.a7 (27 UFs, B = 200, semente 20261205, mesmos sorteios
de UF em todos os periodos e sexos) com o modulo original h10_shapley.shapley_variance, e grava:
  T_A11_bootstrap_UF_phi_absoluto_IC.csv        phi pontual e IC95% por periodo, sexo e grupo
  T_A12_contrastes_pareados_phi_absoluto.csv    diferencas pareadas entre periodos com IC95%
  BOOT_UF_PHI_ABSOLUTO_REPLICAS.csv             todas as replicas (2.400 x 12 grupos)
em ENTREGA_H10\\TABELAS_FIGURAS. Os IC percentuais reproduzem a T_A7 (diferenca <= 1e-14).

Execucao (opcional, cerca de 15 min com 2 processos; mais rapido com mais nucleos):
    python ENTREGA_H10\\CODIGO_VALIDACAO\\bootstrap_phi_absoluto.py
"""
import os
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, AQUI)
sys.path.insert(0, RAIZ)
import h10_independente as ind  # noqa: E402
import h10_shapley as orig      # noqa: E402

SAIDA = os.path.join(RAIZ, "ENTREGA_H10", "TABELAS_FIGURAS")
SEMENTE, B = 20261205, 200
COMBOS = [(p, s) for s in (1, 2) for p in ind.PERIODOS]
NOME_SEXO = {1: "homens", 2: "mulheres"}

_base, codigos = ind.carregar_base()
_causas = ind.carregar_causas("v2")
dados = {(p, s): ind.tensor_causas(_causas, _base, codigos, p, s) for p, s in COMBOS}
ufs = np.array([c[:2] for c in codigos])
lista_ufs = sorted(set(ufs))
pos_uf = {u: np.nonzero(ufs == u)[0] for u in lista_ufs}
_rng = np.random.default_rng(SEMENTE)
sorteios = [_rng.integers(0, len(lista_ufs), size=len(lista_ufs)) for _ in range(B)]
idxs = [np.concatenate([pos_uf[lista_ufs[j]] for j in s]) for s in sorteios]


def um(args):
    key, b = args
    d, py = dados[key]
    idx = idxs[b]
    r = orig.shapley_variance(d[idx], py[idx], key[1], None, idade_inicial=1)
    return (key, b, np.asarray(r["contributions"], float), float(r["variance_observed"]),
            float(r["variance_reduction"]), float(r["closure_error"]))


def main():
    tarefas = [(k, b) for k in COMBOS for b in range(B)]
    linhas = []
    with Pool(max(1, (os.cpu_count() or 2) - 1)) as pool:
        for n, (key, b, phi, V0, red, err) in enumerate(pool.imap_unordered(um, tarefas, chunksize=10), 1):
            for k, g in enumerate(ind.GRUPOS_12):
                linhas.append((key[0], NOME_SEXO[key[1]], b, g, phi[k], 100 * phi[k] / red, V0, red, err))
            if n % 200 == 0:
                print(n, "de", len(tarefas), flush=True)
    rep = pd.DataFrame(linhas, columns=["periodo", "sexo", "rep", "grupo", "phi_anos2", "pct_de_V", "V0",
                                        "reducao", "erro_fechamento"]).sort_values(["sexo", "periodo", "rep", "grupo"])
    rep.to_csv(os.path.join(SAIDA, "BOOT_UF_PHI_ABSOLUTO_REPLICAS.csv"), sep=";", index=False, encoding="utf-8")

    pts = []
    for (p, s), (d, py) in dados.items():
        r = orig.shapley_variance(d, py, s, None, idade_inicial=1)
        for k, g in enumerate(ind.GRUPOS_12):
            pts.append((p, NOME_SEXO[s], g, r["contributions"][k],
                        100 * r["contributions"][k] / r["variance_reduction"], r["variance_observed"]))
    pts = pd.DataFrame(pts, columns=["periodo", "sexo", "grupo", "phi_ponto", "pct_ponto", "V0_ponto"])

    ic = (rep.groupby(["periodo", "sexo", "grupo"]).phi_anos2.quantile([.025, .975]).unstack().reset_index()
          .rename(columns={0.025: "phi_ic95_inf", 0.975: "phi_ic95_sup"}))
    t11 = pts.merge(ic, on=["periodo", "sexo", "grupo"])
    t11["B"] = B
    t11.to_csv(os.path.join(SAIDA, "T_A11_bootstrap_UF_phi_absoluto_IC.csv"), sep=";", index=False)

    wide = rep.pivot_table(index=["sexo", "grupo", "rep"], columns="periodo", values="phi_anos2").reset_index()
    wpt = pts.pivot_table(index=["sexo", "grupo"], columns="periodo", values="phi_ponto").reset_index()
    P = ind.PERIODOS
    pares = [(P[0], x) for x in P[1:]] + [(P[2], P[3]), (P[3], P[5])]
    lin = []
    for a, b in pares:
        for (sx, g), w in wide.groupby(["sexo", "grupo"]):
            dif = (w[b] - w[a]).to_numpy()
            pt = wpt[(wpt.sexo == sx) & (wpt.grupo == g)]
            lin.append((sx, g, a, b, float(pt[a].iloc[0]), float(pt[b].iloc[0]), float(pt[b].iloc[0] - pt[a].iloc[0]),
                        np.quantile(dif, .025), np.quantile(dif, .975), np.mean(dif >= 0)))
    pd.DataFrame(lin, columns=["sexo", "grupo", "periodo_A", "periodo_B", "phi_A", "phi_B", "dif_B_menos_A",
                               "dif_ic95_inf", "dif_ic95_sup", "fracao_replicas_dif_maior_ou_igual_0"]).to_csv(
        os.path.join(SAIDA, "T_A12_contrastes_pareados_phi_absoluto.csv"), sep=";", index=False)

    ta7 = pd.read_csv(os.path.join(SAIDA, "T_A7_bootstrap_UF_intervalos.csv"), sep=";")
    q = rep.groupby(["periodo", "sexo", "grupo"]).pct_de_V.quantile([.025, .975]).unstack().reset_index()
    m = ta7.merge(q, on=["periodo", "sexo", "grupo"])
    print("Conferencia com T_A7 (deve ser ~0):", float(max(np.abs(m.pct_ic95_inf - m[0.025]).max(),
                                                          np.abs(m.pct_ic95_sup - m[0.975]).max())))
    print("Erro de fechamento maximo:", float(rep.erro_fechamento.abs().max()))


if __name__ == "__main__":
    main()
