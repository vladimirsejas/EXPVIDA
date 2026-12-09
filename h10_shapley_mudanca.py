"""Projeto EXPVIDA (C:\\EXPVIDA). Decomposição de Shapley da MUDANÇA da variância territorial da e1-80.

Pergunta: entre um período inicial (por exemplo 2000-04) e um final (por exemplo 2022-24), quanto da
variação da variância territorial da esperança de vida entre 1 e 80 anos (e1-80) se atribui a cada
grupo de causa de morte?

Definição. Para cada subconjunto S de causas, a variância do cenário S é a variância territorial da e1-80
calculada com as taxas específicas do período FINAL nas causas de S e as taxas do período INICIAL nas
demais. O cenário vazio reproduz o período inicial e o cenário completo reproduz o período final. A
contribuição de cada causa é o valor de Shapley exato sobre esses 2^K cenários, com pesos iguais entre
territórios (variância populacional, ddof=0). Pela propriedade de eficiência, a soma das contribuições é
exatamente (variância final - variância inicial).

Interpretação. Contribuição negativa = a causa reduziu a variância territorial entre os períodos;
positiva = aumentou. É uma decomposição de contribuições, não uma estimativa de efeito causal.

Este módulo não altera h10_shapley.py: apenas reaproveita a tábua de vida _life_e1_80 de lá.
"""
from __future__ import annotations

from math import factorial

import numpy as np
import pandas as pd

from h10_shapley import _life_e1_80

N_IDADES = 18  # 0, 1-4, 5-9, ..., 80+ (mesma convenção do H10)


def _validar(deaths, person_years, rotulo):
    d = np.asarray(deaths, dtype=float)
    py = np.asarray(person_years, dtype=float)
    if d.ndim != 3 or py.shape != d.shape[:2]:
        raise ValueError(f"{rotulo}: dimensões esperadas: óbitos [território, idade, causa], pessoas-ano [território, idade]")
    if d.shape[1] != N_IDADES:
        raise ValueError(f"{rotulo}: requer {N_IDADES} grupos etários (0, 1-4, ..., 80+)")
    if np.any(d < 0) or not np.all(np.isfinite(d)):
        raise ValueError(f"{rotulo}: óbitos devem ser finitos e não negativos")
    if not np.all(np.isfinite(py)) or np.any(py[:, 1:17] <= 0):
        raise ValueError(f"{rotulo}: pessoas-ano ausentes ou não positivas nas idades 1-4 a 75-79")
    return d, py


def shapley_mudanca_variancia(
    deaths_start,
    person_years_start,
    deaths_end,
    person_years_end,
    group_names=None,
    max_groups=16,
    territorios=None,
):
    """Shapley exato da mudança da variância territorial da e1-80 entre dois períodos.

    deaths_*: óbitos [território, idade (18), causa]; person_years_*: pessoas-ano [território, idade (18)].
    territorios: máscara booleana opcional (True = entra na análise), p. ex. para excluir territórios
    com subregistro. As mesmas linhas são mantidas nos dois períodos.
    """
    d0, py0 = _validar(deaths_start, person_years_start, "período inicial")
    d1, py1 = _validar(deaths_end, person_years_end, "período final")
    if d0.shape != d1.shape:
        raise ValueError("Os dois períodos precisam ter o mesmo número de territórios e de grupos de causa")

    if territorios is not None:
        keep = np.asarray(territorios, dtype=bool)
        if keep.shape != (d0.shape[0],):
            raise ValueError("territorios deve ser uma máscara booleana com um valor por território")
        if keep.sum() < 2:
            raise ValueError("São necessários ao menos 2 territórios para calcular variância")
        d0, py0, d1, py1 = d0[keep], py0[keep], d1[keep], py1[keep]

    n, ages, k = d0.shape
    if k > max_groups:
        raise ValueError(f"{k} grupos excedem o limite exato configurado ({max_groups})")
    if group_names is None:
        group_names = [f"causa_{j + 1}" for j in range(k)]
    if len(group_names) != k:
        raise ValueError("group_names precisa ter um nome por grupo")

    r0 = d0 / py0[:, :, None]
    r1 = d1 / py1[:, :, None]
    base_total = r0.sum(axis=2)
    delta = (r1 - r0).reshape(-1, k)

    n_masks = 1 << k
    values = np.empty(n_masks, dtype=float)
    for mask in range(n_masks):
        bits = np.fromiter(((mask >> j) & 1 for j in range(k)), dtype=float, count=k)
        total = base_total + (delta @ bits).reshape(n, ages)
        e = _life_e1_80(total[:, 1:17])
        values[mask] = np.var(e, ddof=0)

    contributions = np.zeros(k, dtype=float)
    denom = factorial(k)
    for j in range(k):
        bit = 1 << j
        for mask in range(n_masks):
            if mask & bit:
                continue
            size = int(mask.bit_count())
            weight = factorial(size) * factorial(k - size - 1) / denom
            contributions[j] += weight * (values[mask | bit] - values[mask])

    v_start, v_end = float(values[0]), float(values[-1])
    change = v_end - v_start
    return {
        "group_names": list(group_names),
        "n_territorios": int(n),
        "variance_start": v_start,
        "variance_end": v_end,
        "variance_change": change,
        "contributions": contributions,
        "closure_error": float(contributions.sum() - change),
        "scenario_variances": values,
    }


def tabela_contribuicoes(resultado):
    """Tabela por causa: contribuição absoluta e parcela da mudança total (NaN se a mudança for ~0)."""
    contrib = np.asarray(resultado["contributions"], dtype=float)
    change = resultado["variance_change"]
    parcela = contrib / change if abs(change) > 1e-15 else np.full_like(contrib, np.nan)
    return pd.DataFrame({
        "causa": resultado["group_names"],
        "contribuicao": contrib,
        "parcela_da_mudanca": parcela,
    })
