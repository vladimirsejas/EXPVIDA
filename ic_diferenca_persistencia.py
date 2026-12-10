"""Intervalo de confiança da persistência territorial da e1-80, com e sem agressões.

Projeto: EXPVIDA (C:\\EXPVIDA). Usa as funções de analise_homicidios_e1_80.py
sem alterá-las. Reamostra as UFs em blocos (bootstrap), recalcula nas microrregiões
sorteadas a persistência original, a persistência sem agressões e a diferença
entre as duas, e grava um CSV em C:\\EXPVIDA.

Como rodar (dentro de C:\\EXPVIDA):  python ic_diferenca_persistencia.py
"""
import warnings

import numpy as np
import pandas as pd

import analise_homicidios_e1_80 as base

SAIDA = base.EXPVIDA / "ic_diferenca_persistencia.csv"
BOOT = 2000
SEED = 20261210


def preparar(results, sex, sample_name, excluded):
    a = results[(base.INICIO, sex)]
    b = results[(base.FIM, sex)]
    d = a.merge(b, on="codigo", suffixes=("_ini", "_fim"), validate="one_to_one")
    d = d[d.valido_ini & d.valido_fim].copy()
    if sample_name == "sem_implausiveis":
        d = d[~d.codigo.isin(excluded)].copy()
    d["uf"] = d.codigo.str[:2]
    return d.reset_index(drop=True)


def estatisticas(d):
    original = base.rho(d.e1_80_ini, d.e1_80_fim)
    sem_agressoes = base.rho(d.e1_80_sem_agressoes_ini, d.e1_80_sem_agressoes_fim)
    return original, sem_agressoes, sem_agressoes - original


def bootstrap(d, seed):
    rng = np.random.default_rng(seed)
    ufs = sorted(d.uf.unique())
    uf_array = d.uf.to_numpy()
    blocos = {uf: np.flatnonzero(uf_array == uf) for uf in ufs}
    original, sem_agr, dif = [], [], []
    for _ in range(BOOT):
        sorteadas = rng.choice(ufs, size=len(ufs), replace=True)
        linhas = np.concatenate([blocos[uf] for uf in sorteadas])
        o, s, v = estatisticas(d.iloc[linhas])
        if np.isfinite(o) and np.isfinite(s) and np.isfinite(v):
            original.append(o)
            sem_agr.append(s)
            dif.append(v)
    return np.array(original), np.array(sem_agr), np.array(dif)


def intervalo(x):
    return np.percentile(x, [2.5, 97.5])


def main():
    base.exigir_arquivos()
    print("EXPVIDA | IC da diferença de persistência (sem agressões menos original)")
    print("Reconstruindo e1-80 a partir dos dados do EXPVIDA...")
    results = base.carregar_e1_80()
    imp = base.read(base.IMPLAUSIVEIS)
    excluded = set(imp.codigo.map(base.cod))

    linhas = []
    for k, (sex, nome) in enumerate(((1, "homens"), (2, "mulheres"))):
        for j, amostra in enumerate(("todos", "sem_implausiveis")):
            d = preparar(results, sex, amostra, excluded)
            o, s, v = estatisticas(d)
            bo, bs, bv = bootstrap(d, SEED + 10 * k + j)
            if len(bv) < 100:
                raise ValueError(f"Poucas réplicas válidas em {nome}/{amostra}: {len(bv)}")
            lo_o, hi_o = intervalo(bo)
            lo_s, hi_s = intervalo(bs)
            lo_v, hi_v = intervalo(bv)
            linha = {
                "sexo": nome, "amostra": amostra,
                "n_microrregioes": len(d), "n_ufs": d.uf.nunique(),
                "bootstrap_validos": len(bv),
                "persistencia_original": o,
                "persistencia_original_ic_inf": lo_o,
                "persistencia_original_ic_sup": hi_o,
                "persistencia_sem_agressoes": s,
                "persistencia_sem_agressoes_ic_inf": lo_s,
                "persistencia_sem_agressoes_ic_sup": hi_s,
                "diferenca": v,
                "diferenca_ic_inf": lo_v,
                "diferenca_ic_sup": hi_v,
                "proporcao_replicas_diferenca_positiva": float(np.mean(bv > 0)),
            }
            linhas.append(linha)
            print(f"\n{nome.upper()} | {amostra} | {len(d)} microrregiões, {d.uf.nunique()} UFs")
            print(f"  persistência original:      {o:.3f}  (IC95% {lo_o:.3f} a {hi_o:.3f})")
            print(f"  persistência sem agressões: {s:.3f}  (IC95% {lo_s:.3f} a {hi_s:.3f})")
            print(f"  diferença:                  {v:.3f}  (IC95% {lo_v:.3f} a {hi_v:.3f})")
            print(f"  réplicas com diferença positiva: {np.mean(bv > 0):.1%}")

    pd.DataFrame(linhas).to_csv(
        SAIDA, sep=";", decimal=",", index=False, encoding="utf-8-sig"
    )
    print(f"\nConcluído. Resultado gravado em: {SAIDA}")
    print("Correlação de postos não demonstra causalidade.")


if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    main()
