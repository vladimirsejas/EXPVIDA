r"""OBSOLETO — NAO USAR. Este bootstrap recalcula a taxa nacional de referencia dentro de cada
replica (erro metodologico apontado na auditoria). A versao correta, com referencia nacional fixa,
esta em analises_h10/bootstrap_referencia_fixa/ (bootstrap_ref_fixa.py). Os arquivos
H10_BOOTSTRAP_UF_*.csv gerados por este script tambem sao obsoletos e nao devem ser citados.
A execucao foi bloqueada; o arquivo fica so como registro historico (e para o teste de comparacao).

Bootstrap pareado por blocos de UF das contribuicoes Shapley ABSOLUTAS do H10.

Projeto EXPVIDA (C:\EXPVIDA), estudo H10. Abra no VS Code e clique em Run Python File,
ou no terminal:  python bootstrap_h10.py
Le os mesmos dados de rodar_h10.py e NAO altera nenhum arquivo existente.

Estimando: o mesmo de rodar_h10.py -> variancia territorial (pesos iguais) de e1-80,
agrupamento "violencia_detalhada" (12 grupos), causas V2, fracao de intencao indeterminada = 0,
idade_inicial=1. Contribuicoes guardadas COM SINAL (podem ser negativas), em anos^2.

Reamostragem (blocos de UF, multiplicidade preservada):
  1. Cada microrregiao pertence a UF dada pelos 2 primeiros digitos do codigo (27 UFs).
  2. Em cada replica b sorteiam-se 27 UFs COM reposicao (numpy default_rng, semente 20261205).
  3. O indice da replica e a concatenacao das microrregioes de cada UF sorteada, na ordem do sorteio.
     Uma UF sorteada duas vezes entra duas vezes: suas linhas de obitos e pessoas-ano aparecem
     repetidas, entram duas vezes nas somas da taxa nacional contrafactual (recalculada dentro de
     shapley_variance a cada chamada) e contam duas vezes na variancia entre territorios.
  4. O MESMO indice e aplicado a todos os periodos e aos dois sexos (sorteio pareado).
  5. Contraste pareado entre periodos A e B: Delta_b = phi_B(b) - phi_A(b) na mesma replica;
     IC95% = percentis 2,5 e 97,5 de Delta_b. Estimativa pontual = phi_B - phi_A nos dados completos.

Saidas (na pasta do projeto, com prefixo H10_BOOTSTRAP_UF_; nenhuma pasta nova):
  H10_BOOTSTRAP_UF_SORTEIOS.csv     UFs sorteadas em cada replica (permite auditar a multiplicidade)
  H10_BOOTSTRAP_UF_REPLICAS.csv     phi, %, V e erro de fechamento de cada grupo em cada replica
  H10_BOOTSTRAP_UF_PHI_IC95.csv     phi pontual e IC95% por periodo, sexo e grupo
  H10_BOOTSTRAP_UF_CONTRASTES.csv   contrastes pareados pre-especificados com IC95%
Os sorteios sao identicos aos do bootstrap percentual ja existente (analises_auditoria.a7);
se ENTREGA_H10\TABELAS_FIGURAS\T_A7_bootstrap_UF_intervalos.csv existir, o script confere os IC percentuais.
"""
from __future__ import annotations

import argparse
import os
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from h10_shapley import load_period_sex, shapley_variance

RAIZ = Path(__file__).resolve().parent
PERIODOS = ("2000-2004", "2005-2009", "2010-2014", "2015-2019", "2020-2021 pandemia", "2022-2024")
SEXOS = (1, 2)
NOME_SEXO = {1: "homens", 2: "mulheres"}
SEMENTE = 20261205
B_PADRAO = 200
# Contrastes escolhidos antes de olhar os resultados do bootstrap.
CONTRASTES = (("2000-2004", "2022-2024"), ("2010-2014", "2015-2019"), ("2015-2019", "2022-2024"))
PREFIXO = "H10_BOOTSTRAP_UF_"


# ------------------------------------------------------------------ reamostragem
def blocos_por_uf(codigos):
    """Lista ordenada de UFs e, para cada UF, as posicoes (linhas) das suas microrregioes."""
    ufs = np.array([str(c)[:2] for c in codigos])
    lista = sorted(set(ufs))
    return lista, {u: np.nonzero(ufs == u)[0] for u in lista}


def sortear_indices(codigos, n_replicas, semente=SEMENTE):
    """Sorteia UFs com reposicao e devolve (lista_ufs, sorteios[b, 27], indices por replica).

    O indice de cada replica concatena as linhas de cada UF sorteada, na ordem do sorteio, de modo
    que uma UF sorteada m vezes contribui m copias de cada uma de suas microrregioes.
    """
    lista, pos = blocos_por_uf(codigos)
    rng = np.random.default_rng(semente)
    sorteios = np.array([rng.integers(0, len(lista), size=len(lista)) for _ in range(n_replicas)])
    indices = [np.concatenate([pos[lista[j]] for j in s]) for s in sorteios]
    return lista, sorteios, indices


def decompor(deaths, py, sexo, grupos, idx=None):
    """Shapley exato (idade_inicial=1) nos dados completos (idx=None) ou na replica idx."""
    if idx is not None:
        deaths, py = deaths[idx], py[idx]
    r = shapley_variance(deaths, py, sexo, list(grupos), idade_inicial=1)
    return (np.asarray(r["contributions"], float), float(r["variance_observed"]),
            float(r["variance_reduction"]), float(r["closure_error"]))


# ------------------------------------------------------------------ resumo
def ic95_phi(replicas, pontos):
    """IC95% percentil de phi por periodo, sexo e grupo, junto da estimativa pontual."""
    q = (replicas.groupby(["periodo", "sexo", "grupo"]).phi_anos2.quantile([0.025, 0.975])
         .unstack().reset_index().rename(columns={0.025: "phi_ic95_inf", 0.975: "phi_ic95_sup"}))
    out = pontos.merge(q, on=["periodo", "sexo", "grupo"], how="left")
    out["B"] = replicas.rep.nunique()
    return out


def contrastes_pareados(replicas, pontos, pares=CONTRASTES):
    """Delta_b = phi_B(b) - phi_A(b) na MESMA replica; IC = percentis de Delta_b (nao diferenca de percentis)."""
    linhas = []
    for a, b in pares:
        ra = replicas[replicas.periodo == a].set_index(["sexo", "grupo", "rep"]).phi_anos2
        rb = replicas[replicas.periodo == b].set_index(["sexo", "grupo", "rep"]).phi_anos2
        dif = (rb - ra.reindex(rb.index)).dropna()
        pa = pontos[pontos.periodo == a].set_index(["sexo", "grupo"]).phi_ponto
        pb = pontos[pontos.periodo == b].set_index(["sexo", "grupo"]).phi_ponto
        for (sexo, grupo), d in dif.groupby(level=["sexo", "grupo"]):
            v = d.to_numpy()
            linhas.append({
                "sexo": sexo, "grupo": grupo, "periodo_A": a, "periodo_B": b,
                "phi_A": float(pa[(sexo, grupo)]), "phi_B": float(pb[(sexo, grupo)]),
                "dif_B_menos_A": float(pb[(sexo, grupo)] - pa[(sexo, grupo)]),
                "dif_ic95_inf": float(np.quantile(v, 0.025)), "dif_ic95_sup": float(np.quantile(v, 0.975)),
                "fracao_replicas_dif_maior_ou_igual_0": float(np.mean(v >= 0)), "B": len(v),
            })
    return pd.DataFrame(linhas)


# ------------------------------------------------------------------ execucao paralela
_DADOS, _IDXS = None, None


def _iniciar(dados, idxs):
    global _DADOS, _IDXS
    _DADOS, _IDXS = dados, idxs


def _tarefa(args):
    chave, b = args
    deaths, py, grupos = _DADOS[chave]
    return chave, b, decompor(deaths, py, chave[1], grupos, _IDXS[b])


def carregar(periodos):
    dados, codigos = {}, None
    import divergencia_modelo as dm
    codigos = [str(c) for c in dm.carregar()[2]]
    for p in periodos:
        for s in SEXOS:
            deaths, py, grupos, _ = load_period_sex(RAIZ, p, s, agrupamento="violencia_detalhada",
                                                    versao_causas="v2", fracao_indeterminada_agressao=0.0)
            dados[(p, s)] = (deaths, py, grupos)
    return dados, codigos


def principal():
    raise SystemExit("bootstrap_h10.py esta OBSOLETO (referencia nacional recalculada por replica). "
                     "Use analises_h10/bootstrap_referencia_fixa/bootstrap_ref_fixa.py")
    ap = argparse.ArgumentParser()
    ap.add_argument("--replicas", type=int, default=B_PADRAO)
    ap.add_argument("--semente", type=int, default=SEMENTE)
    ap.add_argument("--processos", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    args = ap.parse_args()
    t0 = time.time()
    dados, codigos = carregar(PERIODOS)
    lista, sorteios, idxs = sortear_indices(codigos, args.replicas, args.semente)
    print(f"{len(codigos)} microrregioes, {len(lista)} UFs, {args.replicas} replicas, {args.processos} processos", flush=True)

    pd.DataFrame([{"rep": b, "posicao": i, "uf": lista[j]} for b, s in enumerate(sorteios) for i, j in enumerate(s)]
                 ).to_csv(RAIZ / f"{PREFIXO}SORTEIOS.csv", sep=";", index=False)

    pontos = []
    for (p, s), (deaths, py, grupos) in dados.items():
        phi, V, red, _ = decompor(deaths, py, s, grupos)
        for g, f in zip(grupos, phi):
            pontos.append({"periodo": p, "sexo": NOME_SEXO[s], "grupo": g, "phi_ponto": f,
                           "pct_ponto": 100 * f / red, "V_ponto": V})
    pontos = pd.DataFrame(pontos)

    tarefas = [(k, b) for k in dados for b in range(args.replicas)]
    linhas = []
    with Pool(args.processos, initializer=_iniciar, initargs=(dados, idxs)) as pool:
        for n, (chave, b, (phi, V, red, err)) in enumerate(pool.imap_unordered(_tarefa, tarefas, chunksize=10), 1):
            for g, f in zip(dados[chave][2], phi):
                linhas.append((chave[0], NOME_SEXO[chave[1]], b, g, f, 100 * f / red, V, red, err))
            if n % 200 == 0 or n == len(tarefas):
                print(f"  {n}/{len(tarefas)} decomposicoes; {(time.time() - t0) / 60:.1f} min", flush=True)
    rep = pd.DataFrame(linhas, columns=["periodo", "sexo", "rep", "grupo", "phi_anos2", "pct_de_V", "V",
                                        "reducao", "erro_fechamento"]).sort_values(["sexo", "periodo", "rep", "grupo"])
    rep.to_csv(RAIZ / f"{PREFIXO}REPLICAS.csv", sep=";", index=False)
    ic = ic95_phi(rep, pontos)
    ic.to_csv(RAIZ / f"{PREFIXO}PHI_IC95.csv", sep=";", index=False)
    ct = contrastes_pareados(rep, pontos)
    ct.to_csv(RAIZ / f"{PREFIXO}CONTRASTES.csv", sep=";", index=False)

    print(f"Erro de fechamento maximo nas replicas: {rep.erro_fechamento.abs().max():.2e}")
    ta7 = RAIZ / "ENTREGA_H10" / "TABELAS_FIGURAS" / "T_A7_bootstrap_UF_intervalos.csv"
    if ta7.exists() and args.replicas == B_PADRAO and args.semente == SEMENTE:
        t = pd.read_csv(ta7, sep=";")
        q = rep.groupby(["periodo", "sexo", "grupo"]).pct_de_V.quantile([0.025, 0.975]).unstack().reset_index()
        m = t.merge(q, on=["periodo", "sexo", "grupo"])
        dif = max((m.pct_ic95_inf - m[0.025]).abs().max(), (m.pct_ic95_sup - m[0.975]).abs().max())
        print(f"Conferencia com T_A7 ({len(m)} celulas): diferenca maxima dos IC percentuais = {dif:.2e}")
    a = ct[(ct.sexo == "homens") & (ct.grupo == "agressoes_intervencao_legal")]
    print(a[["periodo_A", "periodo_B", "phi_A", "phi_B", "dif_B_menos_A", "dif_ic95_inf", "dif_ic95_sup"]].to_string(index=False))
    print(f"Concluido em {(time.time() - t0) / 60:.1f} min.")


if __name__ == "__main__":
    principal()
