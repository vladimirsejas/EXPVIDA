"""
Reimplementacao INDEPENDENTE da decomposicao H10 (Shapley da variancia territorial da esperanca de vida
temporaria), escrita a partir da especificacao, sem copiar o codigo de C:\\EXPVIDA\\h10_shapley.py.

Uso: validar (a) a tabua de vida, (b) o valor de Shapley, (c) o carregamento/agrupamento dos dados e
(d) reproduzir os resultados V2. Este arquivo NAO altera nenhum arquivo original: apenas le.

Convencoes (iguais as declaradas na especificacao H10):
  - 18 faixas etarias: 0, 1-4, 5-9, ..., 75-79, 80+; tabuas usam as 17 primeiras (80+ nao entra).
  - taxa central m = obitos/pessoas-ano; q a partir de m com a(x) por idade:
      0 a 1 ano: Coale-Demeny-like por sexo (limiar m0 = 0,107); 1-4: a1 por sexo; 5+: a = 2,5.
  - e0-80 usa as faixas 0..16; e1-80 usa as faixas 1..16 e radix 1 aos 1 ano, com a = n/2.
  - V(S) = variancia (ddof=0, pesos iguais) de e entre territorios, com as taxas das causas em S
    substituidas pela taxa nacional (soma de obitos / soma de pessoas-ano) da mesma idade/sexo/periodo.
  - phi_c = soma_{S sem c} |S|!(K-|S|-1)!/K! [V(S) - V(S u {c})]  (positivo = equalizar reduz a variancia).
"""
import itertools
import math
import os
import sys

import numpy as np
import pandas as pd

RAIZ = r"C:\EXPVIDA"
IDADES = [0, 1] + list(range(5, 85, 5))
PERIODOS = ["2000-2004", "2005-2009", "2010-2014", "2015-2019", "2020-2021 pandemia", "2022-2024"]

# 19 categorias originais -> 12 grupos (agrupamento "violencia_detalhada"), declarado aqui de forma literal
MAPA_12 = {
    "agressoes": "agressoes_intervencao_legal", "intervencao_legal": "agressoes_intervencao_legal",
    "intencao_indeterminada": "intencao_indeterminada", "suicidio": "suicidio", "transporte": "transporte",
    "acidentes_outros": "externas_demais", "externas_outras": "externas_demais", "covid19": "covid19",
    "infecciosas": "infecciosas_sem_covid", "neoplasias": "neoplasias", "circulatorias": "circulatorias",
    "respiratorias": "respiratorias", "mal_definidas": "mal_definidas_sem_causa",
    "sem_causa": "mal_definidas_sem_causa", "endocrinas_nutricionais": "demais_doencas",
    "digestivas": "demais_doencas", "perinatais": "demais_doencas", "congenitas": "demais_doencas",
    "outras_doencas": "demais_doencas",
}
GRUPOS_12 = ["agressoes_intervencao_legal", "intencao_indeterminada", "suicidio", "transporte", "externas_demais",
             "covid19", "infecciosas_sem_covid", "neoplasias", "circulatorias", "respiratorias",
             "mal_definidas_sem_causa", "demais_doencas"]


# ------------------------------------------------------------------ tabuas de vida
def _a01(m0, sexo):
    """a(0) e a(1-4): formulas por sexo, com valores fixos acima do limiar m0 >= 0,107."""
    alto = m0 >= 0.107
    if sexo == 1:
        return np.where(alto, 0.330, 0.045 + 2.684 * m0), np.where(alto, 1.352, 1.651 - 2.816 * m0)
    if sexo == 2:
        return np.where(alto, 0.350, 0.053 + 2.800 * m0), np.where(alto, 1.361, 1.522 - 1.518 * m0)
    raise ValueError("sexo deve ser 1 ou 2")


def e0_80(m, sexo):
    """m: [n, 17] taxas centrais das faixas 0..75-79. Retorna e0-80 por linha. Versao vetorizada (cumprod)."""
    m = np.asarray(m, float)
    a0, a1 = _a01(m[:, 0], sexo)
    q = np.empty_like(m)
    q[:, 0] = np.minimum(1, m[:, 0] / (1 + (1 - a0) * m[:, 0]))
    q[:, 1] = np.minimum(1, 4 * m[:, 1] / (1 + (4 - a1) * m[:, 1]))
    q[:, 2:] = np.minimum(1, 5 * m[:, 2:] / (1 + 2.5 * m[:, 2:]))
    l = np.concatenate([np.ones((m.shape[0], 1)), np.cumprod(1 - q, axis=1)], axis=1)   # l0..l80
    L = np.empty_like(m)
    L[:, 0] = l[:, 1] + a0 * (l[:, 0] - l[:, 1])
    L[:, 1] = 4 * l[:, 2] + a1 * (l[:, 1] - l[:, 2])
    L[:, 2:] = 5 * l[:, 3:] + 2.5 * (l[:, 2:-1] - l[:, 3:])
    return L.sum(axis=1)


def e1_80(m):
    """m: [n, 16] taxas das faixas 1-4..75-79. Retorna e1-80 (radix 1 aos 1 ano)."""
    m = np.asarray(m, float)
    n = np.array([4.0] + [5.0] * 15)
    q = np.minimum(1, n * m / (1 + (n / 2) * m))
    l = np.concatenate([np.ones((m.shape[0], 1)), np.cumprod(1 - q, axis=1)], axis=1)
    return (n * l[:, 1:] + (n / 2) * (l[:, :-1] - l[:, 1:])).sum(axis=1)


def e0_80_escalar(m, sexo):
    """Versao com lacos, para um unico territorio (checagem cruzada da versao vetorizada)."""
    a0, a1 = [float(x[0]) for x in _a01(np.array([m[0]]), sexo)]
    n = [1.0, 4.0] + [5.0] * 15
    a = [a0, a1] + [2.5] * 15
    l, e = 1.0, 0.0
    for j in range(17):
        q = min(1.0, n[j] * m[j] / (1 + (n[j] - a[j]) * m[j]))
        l_next = l * (1 - q)
        e += n[j] * l_next + a[j] * (l - l_next)
        l = l_next
    return e


def e1_80_escalar(m):
    n = [4.0] + [5.0] * 15
    l, e = 1.0, 0.0
    for j in range(16):
        q = min(1.0, n[j] * m[j] / (1 + (n[j] / 2) * m[j]))
        l_next = l * (1 - q)
        e += n[j] * l_next + (n[j] / 2) * (l - l_next)
        l = l_next
    return e


def esperanca(total_rates, sexo, inicio):
    if inicio == 0:
        return e0_80(total_rates[:, :17], sexo)
    if inicio == 1:
        return e1_80(total_rates[:, 1:17])
    raise ValueError("inicio deve ser 0 ou 1")


# ------------------------------------------------------------------ Shapley
def pesos_shapley(k):
    return [math.factorial(s) * math.factorial(k - s - 1) / math.factorial(k) for s in range(k)]


def shapley_de_valores(valores, k):
    """valores[mask] = V(S). Retorna phi_c = sum_S w(|S|)[V(S) - V(S u c)] para cada c. Formula por subconjuntos."""
    w = pesos_shapley(k)
    phi = np.zeros(k)
    for c in range(k):
        bit = 1 << c
        for mask in range(1 << k):
            if not mask & bit:
                phi[c] += w[bin(mask).count("1")] * (valores[mask] - valores[mask | bit])
    return phi


def shapley_permutacoes(valores, k):
    """Media das contribuicoes marginais sobre TODAS as k! ordens (so para k <= 8). Definicao original."""
    phi = np.zeros(k)
    n = 0
    for ordem in itertools.permutations(range(k)):
        mask = 0
        for c in ordem:
            phi[c] += valores[mask] - valores[mask | (1 << c)]
            mask |= 1 << c
        n += 1
    return phi / n


def shapley_monte_carlo(valores, k, n_perm, semente=20261205):
    rng = np.random.default_rng(semente)
    phi = np.zeros(k)
    for _ in range(n_perm):
        ordem = rng.permutation(k)
        mask = 0
        for c in ordem:
            phi[c] += valores[mask] - valores[mask | (1 << c)]
            mask |= 1 << c
    return phi / n_perm


def valores_cenarios(d, py, sexo, inicio=1, pesos_territorio=None):
    """V(mask) para todos os 2^K cenarios, reconstruindo as taxas a cada cenario (sem atualizacao incremental)."""
    n, a, k = d.shape
    nac = d.sum(0) / py.sum(0)[:, None]          # [18, K]
    loc = d / py[:, :, None]
    vals = np.empty(1 << k)
    for mask in range(1 << k):
        taxas = loc.copy()
        for c in range(k):
            if mask >> c & 1:
                taxas[:, :, c] = nac[None, :, c]
        e = esperanca(taxas.sum(axis=2), sexo, inicio)
        if pesos_territorio is None:
            vals[mask] = np.var(e)
        else:
            w = pesos_territorio / pesos_territorio.sum()
            mu = (w * e).sum()
            vals[mask] = (w * (e - mu) ** 2).sum()
    return vals


def decompor(d, py, sexo, inicio=1, pesos_territorio=None):
    k = d.shape[2]
    v = valores_cenarios(d, py, sexo, inicio, pesos_territorio)
    phi = shapley_de_valores(v, k)
    return {"valores": v, "phi": phi, "V0": v[0], "Vtodas": v[-1], "reducao": v[0] - v[-1],
            "erro_fechamento": float(phi.sum() - (v[0] - v[-1]))}


# ------------------------------------------------------------------ dados
def carregar_base():
    t = pd.read_csv(os.path.join(RAIZ, "BRASIL_taxas_por_idade.csv"), sep=";", dtype={"codigo": str})
    t = t[t.nivel == "microrregiao"]
    codigos = sorted(t.codigo.unique())
    out = {}
    for (per, sx), g in t.groupby(["periodo", "sexo"]):
        d = g.pivot(index="codigo", columns="idade_inicio", values="obitos").reindex(index=codigos, columns=IDADES)
        p = g.pivot(index="codigo", columns="idade_inicio", values="pessoas_ano").reindex(index=codigos, columns=IDADES)
        out[(per, int(sx))] = (d.to_numpy(float), p.to_numpy(float))
    return out, codigos


def carregar_causas(versao="v2"):
    sufixo = "_V2" if versao == "v2" else ""
    a = pd.read_csv(os.path.join(RAIZ, "CAUSAS_OBITOS_2015_2019%s.csv" % sufixo), sep=";", dtype={"microrregiao": str})
    a.insert(0, "periodo", "2015-2019")
    b = pd.read_csv(os.path.join(RAIZ, "CAUSAS_OBITOS_OUTROS_PERIODOS%s.csv" % sufixo), sep=";", dtype={"microrregiao": str})
    return pd.concat([a, b], ignore_index=True)


def tensor_causas(causas, base, codigos, periodo, sexo, mapa=MAPA_12, grupos=GRUPOS_12, fracao_indet=0.0):
    p = causas[(causas.periodo == periodo) & (causas.sexo.astype(int) == sexo)].copy()
    desconhecidas = sorted(set(p.causa) - set(mapa))
    if desconhecidas:
        raise ValueError("causas sem mapeamento: %s" % desconhecidas)
    p["grupo"] = p.causa.map(mapa)
    ag = p.groupby(["microrregiao", "idade_inicio", "grupo"], as_index=False).obitos.sum()
    ci = {c: i for i, c in enumerate(codigos)}
    ai = {a: i for i, a in enumerate(IDADES)}
    gi = {g: i for i, g in enumerate(grupos)}
    d = np.zeros((len(codigos), 18, len(grupos)))
    for r in ag.itertuples(index=False):
        if r.microrregiao in ci and int(r.idade_inicio) in ai:
            d[ci[r.microrregiao], ai[int(r.idade_inicio)], gi[r.grupo]] += r.obitos
    if fracao_indet:
        ia, ii = gi["agressoes_intervencao_legal"], gi["intencao_indeterminada"]
        mov = d[:, :, ii] * fracao_indet
        d[:, :, ia] += mov
        d[:, :, ii] -= mov
    return d, base[(periodo, sexo)][1]
