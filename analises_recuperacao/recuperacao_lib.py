"""Funcoes comuns das analises de recuperacao da expectativa de vida (microrregioes).

Le os arquivos do proprio repositorio (pasta acima desta):
  BRASIL_taxas_por_idade.csv
  CAUSAS_OBITOS_2015_2019_V2.csv
  CAUSAS_OBITOS_OUTROS_PERIODOS_V2.csv

Medida: e0-80 = expectativa de vida temporaria ate os 80 anos, da tabua
abreviada do EXPVIDA (mesmas regras de ax de piloto_expectativa.py).
"""
from pathlib import Path
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
LARG = np.array([1, 4] + [5] * 15 + [0.0])   # 0, 1-4, 5-9, ..., 75-79, 80+
A = 18
IDADES = [0, 1] + list(range(5, 85, 5))
PER_PRE, PER_PAND, PER_POS = "2015-2019", "2020-2021 pandemia", "2022-2024"
MIN_OBITOS = 100   # microrregiao "estavel": >= 100 obitos por sexo em cada um dos 3 periodos

GRUPO = {
    "covid19": "covid19", "agressoes": "agressoes", "transporte": "transporte",
    "acidentes_outros": "outras_externas", "suicidio": "outras_externas",
    "externas_outras": "outras_externas", "intencao_indeterminada": "outras_externas",
    "intervencao_legal": "outras_externas",
    "circulatorias": "circulatorias", "neoplasias": "neoplasias",
    "respiratorias": "respiratorias", "infecciosas": "infecciosas",
    "perinatais": "perinatais_congenitas", "congenitas": "perinatais_congenitas",
    "endocrinas_nutricionais": "outras_doencas", "digestivas": "outras_doencas",
    "outras_doencas": "outras_doencas", "mal_definidas": "outras_doencas",
}
GRUPOS = ["covid19", "agressoes", "transporte", "outras_externas", "circulatorias",
          "neoplasias", "respiratorias", "infecciosas", "perinatais_congenitas", "outras_doencas"]


def tabua(m, sexo):
    """l (sobreviventes) e L (anos vividos) por faixa; m com forma (..., 18)."""
    m0 = m[..., 0]
    if sexo == 1:
        a0 = np.where(m0 >= 0.107, 0.330, 0.045 + 2.684 * m0)
        a1 = np.where(m0 >= 0.107, 1.352, 1.651 - 2.816 * m0)
    else:
        a0 = np.where(m0 >= 0.107, 0.350, 0.053 + 2.800 * m0)
        a1 = np.where(m0 >= 0.107, 1.361, 1.522 - 1.518 * m0)
    a = np.broadcast_to(LARG / 2.0, m.shape).copy()
    a[..., 0], a[..., 1] = a0, a1
    q = np.ones_like(m)
    q[..., :-1] = np.minimum(1.0, LARG[:-1] * m[..., :-1] / (1 + (LARG[:-1] - a[..., :-1]) * m[..., :-1]))
    l = np.ones_like(m)
    l[..., 1:] = np.cumprod(1 - q[..., :-1], axis=-1)
    L = np.zeros_like(m)
    L[..., :-1] = LARG[:-1] * l[..., 1:] + a[..., :-1] * (l[..., :-1] - l[..., 1:])
    return l, L


def e080(m, sexo):
    return tabua(m, sexo)[1][..., :-1].sum(-1)


def arriaga_por_causa(D0, D1, P0, P1, sexo):
    """Decomposicao de Arriaga da mudanca em e0-80 entre dois periodos, por causa.
    D: obitos (..., n, 18, G); P: pessoas-ano (..., n, 18). Devolve (..., n, G) e a mudanca total.
    A parcela de cada idade e repartida entre as causas pela diferenca de taxa de cada causa."""
    m0c, m1c = D0 / P0[..., None], D1 / P1[..., None]
    m0, m1 = m0c.sum(-1), m1c.sum(-1)
    l0, L0 = tabua(m0, sexo)
    l1, L1 = tabua(m1, sexo)
    T1 = np.zeros_like(L1)
    T1[..., :-1] = np.cumsum(L1[..., :-1][..., ::-1], axis=-1)[..., ::-1]
    X = slice(0, A - 1)
    with np.errstate(all="ignore"):
        direto = l0[..., X] * (L1[..., X] / l1[..., X] - L0[..., X] / l0[..., X])
        indireto = T1[..., 1:] * (l0[..., X] / l1[..., X] - l0[..., 1:] / l1[..., 1:])
        total = direto + indireto
        dm = (m1 - m0)[..., X]
        parte = np.where(np.abs(dm)[..., None] > 1e-12, (m1c - m0c)[..., X, :] / dm[..., None], 0.0)
    return np.nansum(total[..., None] * parte, axis=-2), L1[..., :-1].sum(-1) - L0[..., :-1].sum(-1)


def carrega_taxas():
    t = pd.read_csv(RAIZ / "BRASIL_taxas_por_idade.csv", sep=";")
    t = t[t.nivel == "microrregiao"].copy()
    t["codigo"] = t.codigo.astype(int)
    return t


def carrega_causas(periodos=(PER_PRE, PER_POS)):
    c1 = pd.read_csv(RAIZ / "CAUSAS_OBITOS_2015_2019_V2.csv", sep=";")
    c1["periodo"] = PER_PRE
    c2 = pd.read_csv(RAIZ / "CAUSAS_OBITOS_OUTROS_PERIODOS_V2.csv", sep=";")
    c = pd.concat([c1, c2])
    c = c[c.periodo.isin(periodos)].copy()
    c["g"] = c.causa.map(GRUPO)
    if c.g.isna().any():
        raise ValueError("causa sem grupo: " + str(c[c.g.isna()].causa.unique()))
    return c.groupby(["periodo", "sexo", "microrregiao", "idade_inicio", "g"]).obitos.sum().reset_index()


def monta(sexo, causas, taxas, periodo, codigos):
    """Obitos por (microrregiao, idade, grupo) e pessoas-ano por (microrregiao, idade)."""
    ix = {c: i for i, c in enumerate(codigos)}
    D = np.zeros((len(codigos), A, len(GRUPOS)))
    g = causas[(causas.periodo == periodo) & (causas.sexo == sexo) & (causas.microrregiao.isin(codigos))]
    for r in g.itertuples():
        D[ix[r.microrregiao], IDADES.index(r.idade_inicio), GRUPOS.index(r.g)] += r.obitos
    tt = taxas[(taxas.sexo == sexo) & (taxas.periodo == periodo) & (taxas.codigo.isin(codigos))]
    P = tt.pivot(index="codigo", columns="idade_inicio", values="pessoas_ano").loc[codigos].values.astype(float)
    return D, P


def microrregioes_estaveis(sexo, periodos=(PER_PRE, PER_PAND, PER_POS)):
    """Microrregioes com >= MIN_OBITOS obitos no sexo em cada um dos periodos dados."""
    c = carrega_causas(tuple(periodos))
    tot = c[c.sexo == sexo].groupby(["microrregiao", "periodo"]).obitos.sum().unstack()
    ok = (tot[list(periodos)] >= MIN_OBITOS).all(axis=1)
    com_populacao = set(carrega_taxas().codigo)   # exclui codigos residuais sem populacao (ex.: 26000)
    return sorted(int(i) for i in ok[ok].index if int(i) in com_populacao)
