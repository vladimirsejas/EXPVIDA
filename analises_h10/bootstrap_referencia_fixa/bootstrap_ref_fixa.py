r"""Bootstrap pareado por blocos de UF do H10 com REFERÊNCIA NACIONAL FIXA (EXPVIDA).

Correção do bootstrap anterior (bootstrap_h10.py, branch bootstrap-h10-pareado): lá a taxa nacional de
referência era recalculada, dentro de shapley_variance, a partir das microrregiões sorteadas em cada
réplica. Aqui a referência nacional é calculada UMA vez, com os dados completos, e fica congelada em
todas as réplicas. Só o conjunto de territórios (blocos de UF) é reamostrado.

Estimando (idêntico a rodar_h10.py): V = Var(e1-80) entre microrregiões, pesos iguais, divisor N;
12 grupos "violencia_detalhada", causas V2, fração de intenção indeterminada = 0. Shapley exato
sobre 2^12 = 4.096 cenários; contribuições com sinal; soma das contribuições = V (V(todas) = 0).

Uso (na raiz do repositório C:\EXPVIDA):
    python analises_h10\bootstrap_referencia_fixa\bootstrap_ref_fixa.py --replicas 200
    python analises_h10\bootstrap_referencia_fixa\bootstrap_ref_fixa.py --replicas 10000 --referencias completa

Desempenho: o cálculo é limitado pela memória. Neste notebook (6 núcleos físicos) o melhor é usar ~6 processos;
com 11 processos a vazão cai pela metade. O BLAS é fixado em 1 thread por processo.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from math import factorial
from multiprocessing import Pool
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")         # antes de importar numpy: evita disputa de threads entre processos

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
_PASTA = Path(__file__).resolve().parent
sys.path.insert(0, str(_PASTA))
sys.path.insert(1, str(_PASTA.parent.parent))

import parametros as P  # noqa: E402
import h10_shapley as hs  # noqa: E402
import divergencia_modelo as dm  # noqa: E402


# =================================================================== dados
def carregar_celula(periodo, sexo, raiz=P.RAIZ):
    """Óbitos [558, 18, 12] e pessoas-ano [558, 18] pela mesma função validada do H10."""
    deaths, py, grupos, diag = hs.load_period_sex(
        raiz, periodo, sexo, agrupamento=P.AGRUPAMENTO, versao_causas=P.VERSAO_CAUSAS,
        fracao_indeterminada_agressao=P.FRACAO_INDETERMINADA_AGRESSAO)
    return deaths, py, list(grupos), diag


def ler_causas(raiz=P.RAIZ):
    """Lê as duas tabelas de causas V2 exatamente como load_period_sex as lê."""
    a1, a2 = hs.arquivos_causas(P.VERSAO_CAUSAS)
    d1 = pd.read_csv(Path(raiz) / a1, sep=";", dtype={"microrregiao": str})
    d1.insert(0, "periodo", "2015-2019")
    d2 = pd.read_csv(Path(raiz) / a2, sep=";", dtype={"microrregiao": str})
    return pd.concat([d1, d2], ignore_index=True)


def obitos_nao_atribuidos(causas, codigos, periodo, sexo, grupos):
    """Óbitos [18, 12] com código fora das 558 microrregiões (código de UF sem município, xx000).

    Devolve também a lista de códigos encontrados, para diagnóstico. Qualquer código fora das 558 que
    NÃO seja do tipo xx000 interrompe a execução: não se presume o que ele é.
    """
    parte = causas[(causas.periodo == periodo) & (causas.sexo.astype(int) == int(sexo))]
    fora = parte[~parte.microrregiao.astype(str).isin(set(map(str, codigos)))]
    estranhos = sorted(c for c in fora.microrregiao.astype(str).unique() if not c.endswith("000"))
    if estranhos:
        raise ValueError(f"Códigos fora das 558 que não são UF sem município: {estranhos}")
    u = np.zeros((len(dm.IDADES), len(grupos)))
    if len(fora):
        agg = hs.agrupar_categorias_causa(fora.copy(), P.AGRUPAMENTO)
        gi = {g: j for j, g in enumerate(grupos)}
        ai = {int(a): i for i, a in enumerate(dm.IDADES)}
        for r in agg.itertuples(index=False):
            u[ai[int(r.idade_inicio)], gi[r.grupo_h10]] += float(r.obitos)
    if P.FRACAO_INDETERMINADA_AGRESSAO != 0.0:
        u = hs._redistribuir_indeterminadas(u[None], grupos, P.AGRUPAMENTO, P.FRACAO_INDETERMINADA_AGRESSAO)[0]
    return u, sorted(fora.microrregiao.astype(str).unique())


def referencia_nacional(deaths, py, nao_atribuidos=None):
    """Taxa nacional [18, k]: (Σ óbitos das microrregiões + óbitos sem microrregião) / Σ pessoas-ano.

    Os óbitos sem microrregião entram SÓ aqui (numerador nacional); não formam território e não entram
    na variância. As pessoas-ano são as das 558 microrregiões (toda a população está atribuída).
    """
    num = np.asarray(deaths, float).sum(axis=0)
    if nao_atribuidos is not None:
        num = num + np.asarray(nao_atribuidos, float)
    return num / np.asarray(py, float).sum(axis=0)[:, None]


# =================================================================== Shapley com referência externa
_BITS_CACHE = {}


def _bits(k):
    if k not in _BITS_CACHE:
        m = np.arange(1 << k)
        _BITS_CACHE[k] = ((m[:, None] >> np.arange(k)[None, :]) & 1).astype(float)
    return _BITS_CACHE[k]


def valores_cenarios(deaths, py, ref, sexo, idade_inicial=P.IDADE_INICIAL, bloco=256):
    """V(S) para os 2^k cenários; no cenário S as causas de S recebem a taxa de referência `ref`."""
    d = np.asarray(deaths, float)
    p = np.asarray(py, float)
    if d.ndim != 3 or p.shape != d.shape[:2] or d.shape[1] != 18:
        raise ValueError("Dimensões esperadas: óbitos [n, 18, k] e pessoas-ano [n, 18]")
    if np.any(~np.isfinite(d)) or np.any(~np.isfinite(p)) or np.any(~np.isfinite(ref)):
        raise ValueError("Valores não finitos (NaN/inf) nos dados ou na referência")
    if np.any(d < 0) or np.any(p <= 0):
        raise ValueError("Óbitos devem ser não negativos e pessoas-ano positivas")
    k = d.shape[2]
    if idade_inicial == 1:
        idades, vida = slice(1, 17), _e1_80_rapido
    elif idade_inicial == 0:
        idades, vida = slice(0, 17), (lambda m: hs._life_e0_80(m, sexo))
    else:
        raise ValueError("idade_inicial deve ser 0 ou 1")
    local = (d / p[:, :, None])[:, idades, :]                 # (n, A, k)
    delta = np.asarray(ref, float)[None, idades, :] - local    # (n, A, k)
    base = local.sum(axis=2)                                   # (n, A)
    n, A = base.shape
    bits = _bits(k)
    M = bits.shape[0]
    if idade_inicial == 1:
        # Caminho rápido: idade a idade, todos os 2^k cenários de uma vez (vetores longos e contíguos).
        dA = np.ascontiguousarray(delta.transpose(1, 2, 0))    # (A, k, n)
        return _var_e1_80_cenarios(base, dA, bits)
    vals = np.empty(M)
    deltaT = np.ascontiguousarray(delta.reshape(n * A, k).T)  # (k, n*A)
    for ini in range(0, M, bloco):
        b = bits[ini:ini + bloco]                              # (c, k)
        tot = (b @ deltaT).reshape(len(b), n, A)               # (c, n, A)
        tot += base[None]
        e = vida(tot.reshape(-1, A)).reshape(len(b), n)
        vals[ini:ini + len(b)] = e.var(axis=1)                 # ddof = 0
    return vals


_N_E1 = np.array([4.0] + [5.0] * 15)


def _e1_80_rapido(m):
    """Mesma tábua de h10_shapley._life_e1_80 (nax = n/2), reescrita com cumprod; testada contra a original."""
    q = _N_E1 * m / (1.0 + (_N_E1 / 2.0) * m)
    np.minimum(q, 1.0, out=q)
    np.subtract(1.0, q, out=q)
    l = np.cumprod(q, axis=1)                                  # l(5), l(10), ..., l(80), com l(1) = 1
    e = 2.0 * (1.0 + l[:, 0])                                  # faixa 1-4: L = 4/2 (l1 + l5)
    e += 2.5 * (l[:, :-1] + l[:, 1:]).sum(axis=1)              # 5-9 ... 75-79: L = 5/2 (lx + lx+5)
    return e


def _var_e1_80_cenarios(base, dA, bits, bloco=64):
    """Var(e1-80) entre territórios para cada cenário; base (n, A), dA (A, k, n), bits (2^k, k).

    Mesma tábua de h10_shapley._life_e1_80: q = n m / (1 + n/2 m) truncado em 1, L = n/2 (lx + lx+n).
    Blocos de 64 cenários e buffers pré-alocados (sem alocação dentro do laço): cabe no cache e escala
    bem com vários processos.
    """
    M = bits.shape[0]
    A, _, n = dA.shape
    baseT = np.ascontiguousarray(base.T)                       # (A, n)
    out = np.empty(M)
    m, q, l, lp, e, tmp = (np.empty((bloco, n)) for _ in range(6))
    for i in range(0, M, bloco):
        b = bits[i:i + bloco]
        c = b.shape[0]
        mm, qq, ll, ln, ee, tt = m[:c], q[:c], l[:c], lp[:c], e[:c], tmp[:c]
        ll.fill(1.0)
        ee.fill(0.0)
        for a in range(A):
            w = _N_E1[a]
            np.matmul(b, dA[a], out=mm)
            mm += baseT[a]                                     # taxa total no cenário
            np.multiply(mm, w / 2.0, out=tt)
            tt += 1.0
            np.multiply(mm, w, out=qq)
            qq /= tt                                           # q = n m / (1 + n/2 m)
            np.minimum(qq, 1.0, out=qq)
            np.subtract(1.0, qq, out=qq)
            np.multiply(ll, qq, out=ln)                        # l(x+n)
            np.add(ll, ln, out=tt)
            tt *= w / 2.0
            ee += tt                                           # L = n/2 (lx + lx+n)
            ll, ln = ln, ll
        out[i:i + c] = ee.var(axis=1)                          # ddof = 0
    return out


_PESOS_CACHE = {}


def shapley_de_valores(vals, k):
    """φ_j = Σ_{S ∌ j} |S|!(k-|S|-1)!/k! [V(S) - V(S ∪ {j})]  (positivo = equalizar reduz V)."""
    if k not in _PESOS_CACHE:
        masks = np.arange(1 << k)
        tam = np.array([int(m).bit_count() for m in masks])
        idx = []
        for j in range(k):
            sem = masks[(masks & (1 << j)) == 0]
            w = np.array([factorial(t) * factorial(k - t - 1) / factorial(k) for t in tam[sem]])
            idx.append((sem, sem | (1 << j), w))
        _PESOS_CACHE[k] = idx
    return np.array([np.dot(w, vals[a] - vals[b]) for a, b, w in _PESOS_CACHE[k]])


def decompor(deaths, py, ref, sexo, idade_inicial=P.IDADE_INICIAL):
    """Devolve φ [k], V observado, V com todas equalizadas e erro de fechamento Σφ - (V(∅) - V(C))."""
    vals = valores_cenarios(deaths, py, ref, sexo, idade_inicial)
    k = np.asarray(deaths).shape[2]
    phi = shapley_de_valores(vals, k)
    return phi, float(vals[0]), float(vals[-1]), float(phi.sum() - (vals[0] - vals[-1]))


# =================================================================== reamostragem
def blocos_por_uf(codigos):
    ufs = np.array([str(c)[:2] for c in codigos])
    lista = sorted(set(ufs))
    return lista, {u: np.nonzero(ufs == u)[0] for u in lista}


def sortear(codigos, n_replicas, semente=P.SEMENTE):
    """UFs sorteadas com reposição: matriz [B, 27] de índices na lista de UFs.

    Mesma regra do bootstrap antigo (rng.integers(0, 27, 27) a cada réplica, em sequência), de modo que a
    réplica b daqui usa exatamente as UFs da réplica b de lá, e as B primeiras réplicas de uma execução
    maior são idênticas às de uma execução menor com a mesma semente.
    """
    lista, _ = blocos_por_uf(codigos)
    rng = np.random.default_rng(semente)
    return lista, np.array([rng.integers(0, len(lista), size=len(lista)) for _ in range(n_replicas)])


def indice_replica(sorteio, lista, pos):
    """Concatena as linhas de cada UF sorteada, na ordem do sorteio (UF repetida = linhas repetidas)."""
    return np.concatenate([pos[lista[j]] for j in sorteio])


# =================================================================== execução em paralelo
_D = None


def _iniciar(dados):
    global _D
    _D = dados


def _replica(args):
    """Uma réplica: o MESMO índice de territórios para todos os períodos, sexos e referências."""
    b, idx = args
    out = []
    for (periodo, sexo), cel in _D.items():
        d, p = cel["deaths"][idx], cel["py"][idx]
        for nome_ref, ref in cel["refs"].items():
            phi, V, Vc, err = decompor(d, p, ref, sexo)
            out.append((periodo, sexo, nome_ref, b, phi, V, Vc, err))
    return out


# =================================================================== resumos
def _q(v, nivel=P.NIVEL_IC):
    a = (1 - nivel) / 2
    return float(np.quantile(v, a)), float(np.quantile(v, 1 - a))


def resumir(rep, pontos, B=None):
    """IC95% percentil e EP bootstrap de φ, % de V e V, por referência, período, sexo e grupo."""
    if B is not None:
        rep = rep[rep.rep < B]
    linhas = []
    for (ref, per, sx, g), r in rep.groupby(["referencia", "periodo", "sexo", "grupo"], sort=False):
        pt = pontos[(pontos.referencia == ref) & (pontos.periodo == per) & (pontos.sexo == sx) & (pontos.grupo == g)].iloc[0]
        li = {"referencia": ref, "periodo": per, "sexo": sx, "grupo": g, "B": len(r),
              "V_ponto": pt.V, "phi_ponto": pt.phi, "pct_ponto": pt.pct}
        for col, nome in (("phi", "phi"), ("pct", "pct"), ("V", "V")):
            lo, hi = _q(r[col].to_numpy())
            li[f"{nome}_ic95_inf"], li[f"{nome}_ic95_sup"] = lo, hi
            li[f"{nome}_ep_boot"] = float(r[col].std(ddof=1))
        linhas.append(li)
    return pd.DataFrame(linhas)


def contrastes(rep, pontos, B=None):
    """Contrastes pareados DENTRO de cada réplica: períodos (B − A) e sexos (homens − mulheres).

    IC95% = percentis da distribuição das diferenças réplica a réplica (não diferença de percentis).
    Medidas: φ (anos²), % de V e V.
    """
    if B is not None:
        rep = rep[rep.rep < B]
    linhas = []
    idx = ["referencia", "sexo", "grupo", "rep"]

    def bloco(tipo, rotA, rotB, ra, rb, pa, pb, chaves):
        dif = rb.join(ra, lsuffix="_B", rsuffix="_A", how="inner")
        for key, d in dif.groupby(level=chaves):
            ka = dict(zip(chaves, key))
            pA = pa.loc[key]
            pB = pb.loc[key]
            for med in ("phi", "pct", "V"):
                v = (d[f"{med}_B"] - d[f"{med}_A"]).to_numpy()
                lo, hi = _q(v)
                linhas.append({"tipo": tipo, **ka, "A": rotA, "B_": rotB, "medida": med,
                               "valor_A": float(pA[med]), "valor_B": float(pB[med]),
                               "dif_B_menos_A": float(pB[med] - pA[med]),
                               "dif_ic95_inf": lo, "dif_ic95_sup": hi, "dif_ep_boot": float(np.std(v, ddof=1)),
                               "fracao_replicas_dif_maior_que_0": float(np.mean(v > 0)), "n_replicas": len(v)})

    for a, b in P.CONTRASTES_PERIODOS:
        ra = rep[rep.periodo == a].set_index(idx)[["phi", "pct", "V"]]
        rb = rep[rep.periodo == b].set_index(idx)[["phi", "pct", "V"]]
        pa = pontos[pontos.periodo == a].set_index(["referencia", "sexo", "grupo"])
        pb = pontos[pontos.periodo == b].set_index(["referencia", "sexo", "grupo"])
        bloco("periodo", a, b, ra, rb, pa, pb, ["referencia", "sexo", "grupo"])
    idx2 = ["referencia", "periodo", "grupo", "rep"]
    for per in P.PERIODOS:
        rm = rep[(rep.periodo == per) & (rep.sexo == "mulheres")].set_index(idx2)[["phi", "pct", "V"]]
        rh = rep[(rep.periodo == per) & (rep.sexo == "homens")].set_index(idx2)[["phi", "pct", "V"]]
        pm = pontos[(pontos.periodo == per) & (pontos.sexo == "mulheres")].set_index(["referencia", "periodo", "grupo"])
        ph = pontos[(pontos.periodo == per) & (pontos.sexo == "homens")].set_index(["referencia", "periodo", "grupo"])
        bloco("sexo", "mulheres", "homens", rm, rh, pm, ph, ["referencia", "periodo", "grupo"])
    out = pd.DataFrame(linhas).rename(columns={"B_": "B"})
    cols = ["tipo", "referencia", "periodo", "sexo", "grupo", "A", "B", "medida", "valor_A", "valor_B",
            "dif_B_menos_A", "dif_ic95_inf", "dif_ic95_sup", "dif_ep_boot", "fracao_replicas_dif_maior_que_0",
            "n_replicas"]
    return out.reindex(columns=cols)


# =================================================================== proveniência
def sha256(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def sha256_lf(caminho):
    """sha256 do texto com fim de linha normalizado (LF), comparável a `git show <commit>:<arquivo>`."""
    return hashlib.sha256(Path(caminho).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def git_commit():
    try:
        c = subprocess.run(["git", "rev-parse", "HEAD"], cwd=P.RAIZ, capture_output=True, text=True, check=True)
        # só arquivos de código versionados (as saídas em resultados/ não contam)
        s = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no", "--",
                            "analises_h10/bootstrap_referencia_fixa/*.py", "h10_shapley.py", "divergencia_modelo.py"],
                           cwd=P.RAIZ, capture_output=True, text=True, check=True)
        return c.stdout.strip(), bool(s.stdout.strip())
    except Exception:  # pragma: no cover
        return "desconhecido", None


def preparar(periodos=P.PERIODOS, sexos=P.SEXOS, referencias=P.REFERENCIAS):
    """Carrega os dados, calcula as referências fixas e as estimativas pontuais."""
    causas = ler_causas()
    codigos = [str(c) for c in dm.carregar()[2]]
    dados, pontos, diag = {}, [], []
    for per in periodos:
        for sx in sexos:
            deaths, py, grupos, d0 = carregar_celula(per, sx)
            u, cods_u = obitos_nao_atribuidos(causas, codigos, per, sx, grupos)
            refs = {"completa": referencia_nacional(deaths, py, u), "558": referencia_nacional(deaths, py)}
            refs = {k: refs[k] for k in referencias}
            for r in refs.values():
                r.setflags(write=False)                       # referência congelada
            dados[(per, sx)] = {"deaths": deaths, "py": py, "grupos": grupos, "refs": refs}
            for nome_ref, ref in refs.items():
                phi, V, Vc, err = decompor(deaths, py, ref, sx)
                for g, f in zip(grupos, phi):
                    pontos.append({"referencia": nome_ref, "periodo": per, "sexo": P.NOME_SEXO[sx], "grupo": g,
                                   "phi": f, "pct": 100 * f / V, "V": V, "V_todas_equalizadas": Vc,
                                   "erro_fechamento": err})
            diag.append({"periodo": per, "sexo": P.NOME_SEXO[sx], "microrregioes": deaths.shape[0],
                         "obitos_558_causas": float(deaths.sum()), "obitos_sem_microrregiao": float(u.sum()),
                         "pct_sem_microrregiao": 100 * float(u.sum()) / float(deaths.sum() + u.sum()),
                         "codigos_sem_microrregiao": len(cods_u),
                         "max_dif_relativa_ref_completa_vs_558_idades_1_79": float(np.nanmax(np.abs(
                             referencia_nacional(deaths, py, u)[1:17].sum(1) /
                             referencia_nacional(deaths, py)[1:17].sum(1) - 1))),
                         **{f"fechamento_{k}": v for k, v in d0.items() if k != "territories"}})
    return dados, codigos, pd.DataFrame(pontos), pd.DataFrame(diag)


def _manifesto(saida, t0, args, grupos, extra=None):
    commit, sujo = git_commit()
    entradas = ["BRASIL_taxas_por_idade.csv", *hs.arquivos_causas(P.VERSAO_CAUSAS), "h10_shapley.py",
                "divergencia_modelo.py"]
    m = {
        "analise": "H10 bootstrap pareado por UF com referência nacional fixa",
        "inicio_utc": dt.datetime.fromtimestamp(t0, dt.timezone.utc).isoformat(),
        "duracao_min": round((time.time() - t0) / 60, 2),
        "B": args.replicas, "semente": args.semente, "processos": args.processos,
        "estimando": {"idade_inicial": P.IDADE_INICIAL, "agrupamento": P.AGRUPAMENTO, "versao_causas": P.VERSAO_CAUSAS,
                      "fracao_indeterminada_agressao": P.FRACAO_INDETERMINADA_AGRESSAO, "pesos": "iguais",
                      "variancia": "ddof=0", "grupos": grupos, "periodos": list(P.PERIODOS)},
        "referencias": list(args.referencias), "referencia_principal": P.REFERENCIA_PRINCIPAL,
        "git_commit": commit, "codigo_com_alteracoes_nao_commitadas": sujo,
        "python": sys.version, "numpy": np.__version__, "pandas": pd.__version__, "plataforma": platform.platform(),
        "sha256_entradas": {f: sha256(P.RAIZ / f) for f in entradas},
        "sha256_codigo": {f: sha256(_PASTA / f) for f in ("bootstrap_ref_fixa.py", "parametros.py")},
        "sha256_codigo_lf": {f: sha256_lf(_PASTA / f) for f in ("bootstrap_ref_fixa.py", "parametros.py")},
        **(extra or {}),
    }
    m["sha256_saidas"] = {f.name: sha256(f) for f in sorted(saida.iterdir()) if f.is_file()}
    (saida / "MANIFESTO.json").write_text(json.dumps(m, indent=2, ensure_ascii=False), encoding="utf-8")


def _ordenar(rep):
    ordem = {p: i for i, p in enumerate(P.PERIODOS)}
    return rep.sort_values(["referencia", "sexo", "periodo", "rep", "grupo"],
                           key=lambda s: s.map(ordem) if s.name == "periodo" else s).reset_index(drop=True)


def _resumos_finais(saida, rep, pontos, diag, sorteios_df):
    """Grava REPLICAS, IC95, CONTRASTES e DIAGNOSTICOS de uma execução completa (0 .. B-1)."""
    rep = _ordenar(rep)
    rep.to_csv(saida / "REPLICAS.csv.gz", sep=";", index=False, float_format="%.10g", compression="gzip")
    resumir(rep, pontos).to_csv(saida / "IC95.csv", sep=";", index=False)
    contrastes(rep, pontos).to_csv(saida / "CONTRASTES.csv", sep=";", index=False)
    mult = sorteios_df.groupby(["rep", "uf"]).size().groupby("rep").max()
    diag = diag.copy()
    diag["erro_fechamento_max_pontos"] = float(pontos.erro_fechamento.abs().max())
    diag["erro_fechamento_max_replicas"] = float(rep.erro_fechamento.abs().max())
    diag["V_todas_equalizadas_max_abs_replicas"] = float(rep.V_todas_equalizadas.abs().max())
    diag["replicas_com_uf_repetida"] = int((mult > 1).sum())
    diag["B"] = int(rep.rep.nunique())
    diag.to_csv(saida / "DIAGNOSTICOS.csv", sep=";", index=False)
    print(f"Fechamento: máx |erro| pontos {diag.erro_fechamento_max_pontos.iloc[0]:.2e}, "
          f"réplicas {diag.erro_fechamento_max_replicas.iloc[0]:.2e}")


def consolidar(pasta_segmentos, B, saida=None):
    """Junta os segmentos 0..B-1 de uma execução segmentada numa pasta resultados/B<B>_semente<s>/.

    Exige cobertura contígua desde a réplica 0, pontos idênticos em todos os segmentos e os mesmos sorteios.
    """
    t0 = time.time()
    pasta_segmentos = Path(pasta_segmentos)
    segs = sorted(p for p in pasta_segmentos.iterdir() if p.is_dir() and p.name.startswith("segmento_"))
    reps, sort, pontos, diag, man0 = [], [], None, None, None
    cobertos = 0
    for s in segs:
        ini, fim = (int(x) for x in s.name.split("_")[1:3])
        if not (s / "MANIFESTO.json").exists():
            continue                                         # segmento ainda em execução
        if ini != cobertos:
            break
        man = json.loads((s / "MANIFESTO.json").read_text(encoding="utf-8"))
        man0 = man0 or man
        if (man["semente"], man["B"], man["referencias"]) != (man0["semente"], man0["B"], man0["referencias"]):
            raise ValueError(f"Segmento {s.name} com parâmetros diferentes")
        p = pd.read_csv(s / "PONTOS.csv", sep=";", float_precision="round_trip")
        if pontos is None:
            pontos, diag = p, pd.read_csv(s / "DIAGNOSTICOS.csv", sep=";", float_precision="round_trip")
        elif not p.equals(pontos):
            raise ValueError(f"Pontos diferentes no segmento {s.name}")
        reps.append(pd.read_csv(s / "REPLICAS.csv.gz", sep=";", float_precision="round_trip"))
        sort.append(pd.read_csv(s / "SORTEIOS.csv", sep=";", float_precision="round_trip"))
        cobertos = fim
        if cobertos >= B:
            break
    if cobertos < B:
        raise SystemExit(f"Só há réplicas contíguas 0..{cobertos - 1}; pedido B={B}.")
    rep = pd.concat(reps, ignore_index=True)
    rep = rep[rep.rep < B]
    sorteios_df = pd.concat(sort, ignore_index=True)
    sorteios_df = sorteios_df[sorteios_df.rep < B]
    saida = Path(saida) if saida else P.RESULTADOS / f"B{B}_semente{man0['semente']}"
    saida.mkdir(parents=True, exist_ok=True)
    if any(saida.iterdir()):
        raise SystemExit(f"{saida} não está vazia: não sobrescrevo resultados.")
    sorteios_df.to_csv(saida / "SORTEIOS.csv", sep=";", index=False)
    pontos.to_csv(saida / "PONTOS.csv", sep=";", index=False)
    _resumos_finais(saida, rep, pontos, diag, sorteios_df)
    args = argparse.Namespace(replicas=B, semente=man0["semente"], processos=man0["processos"],
                              referencias=man0["referencias"])
    _manifesto(saida, t0, args, man0["estimando"]["grupos"], extra={
        "consolidado_de": str(pasta_segmentos.relative_to(P.RAIZ)) if pasta_segmentos.is_relative_to(P.RAIZ) else str(pasta_segmentos),
        "B_da_execucao_segmentada": man0["B"],
        "segmentos": [s.name for s in segs if int(s.name.split("_")[1]) < B],
        "commits_dos_segmentos": sorted({json.loads((s / "MANIFESTO.json").read_text(encoding="utf-8"))["git_commit"]
                                         for s in segs if (s / "MANIFESTO.json").exists() and int(s.name.split("_")[1]) < B}),
        "duracao_total_segmentos_min": round(sum(json.loads((s / "MANIFESTO.json").read_text(encoding="utf-8"))["duracao_min"]
                                                 for s in segs if (s / "MANIFESTO.json").exists() and int(s.name.split("_")[1]) < B), 2),
    })
    print(f"Consolidado B={B} em {saida}")
    return saida


def principal(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--replicas", type=int, default=P.B_VALIDACAO, help="B total da execução (define os sorteios)")
    ap.add_argument("--semente", type=int, default=P.SEMENTE)
    ap.add_argument("--processos", type=int, default=max(1, min(6, (os.cpu_count() or 2) // 2)))
    ap.add_argument("--referencias", nargs="+", default=list(P.REFERENCIAS), choices=list(P.REFERENCIAS),
                    help="referências a reamostrar (padrão: completa e 558)")
    ap.add_argument("--inicio", type=int, default=0, help="primeira réplica do segmento (execução segmentada)")
    ap.add_argument("--fim", type=int, default=None, help="réplica final, exclusiva (padrão: --replicas)")
    ap.add_argument("--consolidar", type=int, default=None, metavar="B",
                    help="não calcula: junta os segmentos 0..B-1 de resultados/segmentos_B<replicas>_semente<s>")
    ap.add_argument("--saida", type=str, default=None, help="pasta de saída")
    args = ap.parse_args(argv)
    pasta_seg = P.RESULTADOS / f"segmentos_B{args.replicas}_semente{args.semente}"
    if args.consolidar is not None:
        return consolidar(pasta_seg, args.consolidar, args.saida)

    t0 = time.time()
    fim = args.replicas if args.fim is None else args.fim
    if not 0 <= args.inicio < fim <= args.replicas:
        raise SystemExit("Exige 0 <= --inicio < --fim <= --replicas")
    segmentado = (args.inicio, fim) != (0, args.replicas)
    if args.saida:
        saida = Path(args.saida)
    elif segmentado:
        saida = pasta_seg / f"segmento_{args.inicio:05d}_{fim:05d}"
    else:
        saida = P.RESULTADOS / f"B{args.replicas}_semente{args.semente}"
    saida.mkdir(parents=True, exist_ok=True)
    if any(saida.iterdir()):
        raise SystemExit(f"{saida} não está vazia: não sobrescrevo resultados. Apague ou use --saida.")

    dados, codigos, pontos, diag = preparar(referencias=tuple(args.referencias))
    lista, sorteios = sortear(codigos, args.replicas, args.semente)   # todos os B sorteios, depois o recorte
    _, pos = blocos_por_uf(codigos)
    print(f"{len(codigos)} microrregiões, {len(lista)} UFs, B={args.replicas}, réplicas {args.inicio}..{fim - 1}, "
          f"{args.processos} processos", flush=True)

    faixa = range(args.inicio, fim)
    sorteios_df = pd.DataFrame([{"rep": b, "posicao": i, "uf": lista[j]} for b in faixa for i, j in enumerate(sorteios[b])])
    sorteios_df.to_csv(saida / "SORTEIOS.csv", sep=";", index=False)
    pontos.to_csv(saida / "PONTOS.csv", sep=";", index=False)

    grupos = dados[next(iter(dados))]["grupos"]
    tarefas = [(b, indice_replica(sorteios[b], lista, pos)) for b in faixa]
    linhas = []
    with Pool(args.processos, initializer=_iniciar, initargs=(dados,)) as pool:
        for n, res in enumerate(pool.imap_unordered(_replica, tarefas, chunksize=4), 1):
            for per, sx, ref, b, phi, V, Vc, err in res:
                for g, f in zip(grupos, phi):
                    linhas.append((ref, per, P.NOME_SEXO[sx], b, g, f, 100 * f / V, V, Vc, err))
            if n % max(1, len(tarefas) // 20) == 0 or n == len(tarefas):
                print(f"  {n}/{len(tarefas)} réplicas; {(time.time() - t0) / 60:.1f} min", flush=True)
    rep = pd.DataFrame(linhas, columns=["referencia", "periodo", "sexo", "rep", "grupo", "phi", "pct", "V",
                                        "V_todas_equalizadas", "erro_fechamento"])
    if segmentado:
        _ordenar(rep).to_csv(saida / "REPLICAS.csv.gz", sep=";", index=False, float_format="%.10g", compression="gzip")
        diag.to_csv(saida / "DIAGNOSTICOS.csv", sep=";", index=False)
        print(f"Fechamento: máx |erro| réplicas {rep.erro_fechamento.abs().max():.2e}")
    else:
        _resumos_finais(saida, rep, pontos, diag, sorteios_df)
    _manifesto(saida, t0, args, grupos, extra={"replicas_inicio": args.inicio, "replicas_fim_exclusivo": fim})
    print(f"Concluído em {(time.time() - t0) / 60:.1f} min. Saída: {saida}")
    return saida


if __name__ == "__main__":
    principal()
