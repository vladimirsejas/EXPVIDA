from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd
from scipy.stats import rankdata

EXPVIDA = Path(r"C:\EXPVIDA")
MOSAICO = Path(r"C:\mosaico-sus")
sys.path.insert(0, str(EXPVIDA))

import analise_homicidios_e1_80 as base

INICIO, FIM = base.INICIO, base.FIM
BOOT, SEED = 2000, 20261209
ARQ_HOMICIDIOS = MOSAICO / "taxa_homicidios.csv"
ARQ_SAIDA = MOSAICO / "sensibilidade_homicidios_e1_80.csv"

# Nomes aceitos para a taxa padronizada no arquivo do Mosaico-SUS.
PADRONIZADAS = (
    "taxa_padronizada", "taxa_padronizada_100mil",
    "taxa_padronizada_100_mil", "taxa_homicidios_padronizada",
    "taxa_ajustada", "taxa_ajustada_100mil",
)


def primeiro_nome_coluna(colunas, candidatos):
    mapa = {str(c).strip().lower(): c for c in colunas}
    for nome in candidatos:
        if nome in mapa:
            return mapa[nome]
    return None


def postos(x):
    return rankdata(np.asarray(x, dtype=float), method="average")


def rho_parcial_postos(y, x, controles):
    """Correlação parcial de Spearman: correlação dos resíduos de postos."""
    y, x = np.asarray(y, float), np.asarray(x, float)
    z = np.asarray(controles, float)
    if z.ndim == 1:
        z = z[:, None]
    ok = np.isfinite(y) & np.isfinite(x) & np.all(np.isfinite(z), axis=1)
    y, x, z = y[ok], x[ok], z[ok]
    if len(y) < 5:
        return np.nan
    yr, xr = postos(y), postos(x)
    zr = np.column_stack([postos(z[:, j]) for j in range(z.shape[1])])
    design = np.column_stack([np.ones(len(yr)), zr])
    ry = yr - design @ np.linalg.lstsq(design, yr, rcond=None)[0]
    rx = xr - design @ np.linalg.lstsq(design, xr, rcond=None)[0]
    if np.std(ry) == 0 or np.std(rx) == 0:
        return np.nan
    return float(np.corrcoef(ry, rx)[0, 1])


def carregar_homicidios():
    h = pd.read_csv(ARQ_HOMICIDIOS, sep=";", dtype={"codigo": str},
                    low_memory=False)
    pad_col = primeiro_nome_coluna(h.columns, PADRONIZADAS)
    if pad_col is None:
        candidatas = [c for c in h.columns
                      if "padron" in str(c).lower() or "ajust" in str(c).lower()]
        raise ValueError(
            "Não encontrei a coluna da taxa padronizada. "
            f"Colunas disponíveis: {list(h.columns)}. "
            f"Colunas possivelmente relacionadas: {candidatas}"
        )
    obrig = {"codigo", "periodo", "sexo", "causa", "taxa_bruta",
             "suprimido_por", "pessoas_ano"}
    faltam = obrig - set(h.columns)
    if faltam:
        raise ValueError(f"Colunas ausentes em taxa_homicidios.csv: {sorted(faltam)}")

    h["codigo"] = h.codigo.map(base.cod)
    h["sexo"] = pd.to_numeric(h.sexo, errors="coerce")
    h["taxa_bruta"] = pd.to_numeric(h.taxa_bruta, errors="coerce")
    h["taxa_padronizada"] = pd.to_numeric(h[pad_col], errors="coerce")
    h["pessoas_ano"] = pd.to_numeric(h.pessoas_ano, errors="coerce")
    h["suprimido_por"] = h.suprimido_por.fillna("").astype(str).str.strip()
    h = h[(h.causa == "homicidios") &
          h.periodo.isin([INICIO, FIM]) &
          h.sexo.isin([1, 2])].copy()
    return h, pad_col


def auditoria_perdas(h, resultados):
    print("\nAUDITORIA DE PERDAS NA COMPARAÇÃO")
    for sexo, nome in ((1, "homens"), (2, "mulheres")):
        por_periodo = {}
        for periodo in (INICIO, FIM):
            p = h[(h.sexo == sexo) & (h.periodo == periodo)].copy()
            suprimidos = set(p.loc[p.suprimido_por.ne(""), "codigo"])
            sem_exposicao = set(p.loc[p.pessoas_ano.isna() | (p.pessoas_ano <= 0), "codigo"])
            sem_taxa = set(p.loc[p.taxa_bruta.isna(), "codigo"])
            validos = set(p.loc[
                p.suprimido_por.eq("") & p.pessoas_ano.gt(0) &
                p.taxa_bruta.notna() & p.taxa_padronizada.notna(), "codigo"
            ])
            por_periodo[periodo] = validos
            print(f"\n{nome.upper()} | {periodo}")
            print(f"  registros: {len(p)}")
            print(f"  suprimidos ({len(suprimidos)}): {','.join(sorted(suprimidos)) or '-'}")
            print(f"  pessoas_ano ausente/<=0 ({len(sem_exposicao)}): "
                  f"{','.join(sorted(sem_exposicao)) or '-'}")
            print(f"  taxa bruta ausente ({len(sem_taxa)}): "
                  f"{','.join(sorted(sem_taxa)) or '-'}")

        comum_e = set(resultados[(INICIO, sexo)].codigo) & set(resultados[(FIM, sexo)].codigo)
        comum_h = por_periodo[INICIO] & por_periodo[FIM]
        perdidas_h = comum_e - comum_h
        print(f"\n{nome.upper()} | COMPARAÇÃO DOS DOIS PERÍODOS")
        print(f"  microrregiões com e1-80 nos dois períodos: {len(comum_e)}")
        print(f"  microrregiões com taxas utilizáveis nos dois períodos: {len(comum_h)}")
        print(f"  perdidas por supressão/exposição/taxa ausente ({len(perdidas_h)}): "
              f"{','.join(sorted(perdidas_h)) or '-'}")


def preparar_base(resultados, h, sexo, amostra, excluidos):
    a = resultados[(INICIO, sexo)].copy()
    b = resultados[(FIM, sexo)].copy()
    d = a.merge(b, on="codigo", suffixes=("_ini", "_fim"),
                validate="one_to_one")
    d = d[d.valido_ini & d.valido_fim].copy()
    if amostra == "sem_implausiveis":
        d = d[~d.codigo.isin(excluidos)].copy()

    hs = h[h.sexo == sexo]
    hi = hs[hs.periodo == INICIO].set_index("codigo")
    hf = hs[hs.periodo == FIM].set_index("codigo")
    for periodo, tabela in (("ini", hi), ("fim", hf)):
        d[f"bruta_{periodo}"] = d.codigo.map(tabela.taxa_bruta)
        d[f"pad_{periodo}"] = d.codigo.map(tabela.taxa_padronizada)
        d[f"sup_{periodo}"] = d.codigo.map(tabela.suprimido_por).fillna("")
        d[f"py_{periodo}"] = d.codigo.map(tabela.pessoas_ano)

    d["uf"] = d.codigo.str[:2]
    return d


def estimar(d, variante_e, variante_taxa):
    if variante_e == "com_agressoes":
        e0, e1 = "e1_80_ini", "e1_80_fim"
    else:
        e0, e1 = "e1_80_sem_agressoes_ini", "e1_80_sem_agressoes_fim"

    t0, t1 = (("bruta_ini", "bruta_fim") if variante_taxa == "bruta"
              else ("pad_ini", "pad_fim"))

    v = d.copy()
    v["e_ini"], v["e_fim"] = v[e0], v[e1]
    v["h_ini"], v["h_fim"] = v[t0], v[t1]
    v["delta_posto_e"] = np.nan
    v["delta_h"] = v.h_fim - v.h_ini

    ok = (
        np.isfinite(v.e_ini) & np.isfinite(v.e_fim) &
        np.isfinite(v.h_ini) & np.isfinite(v.h_fim) &
        v.sup_ini.eq("") & v.sup_fim.eq("") &
        v.py_ini.gt(0) & v.py_fim.gt(0)
    )
    v = v[ok].copy()
    if len(v) < 10 or v.uf.nunique() < 2:
        return np.nan, np.nan, np.nan, len(v), int(v.uf.nunique()), 0

    v["delta_posto_e"] = (
        base.posto(v.e_fim.to_numpy()) -
        base.posto(v.e_ini.to_numpy())
    )
    controles = np.column_stack([v.e_ini.to_numpy(), v.h_ini.to_numpy()])
    estimativa = rho_parcial_postos(
        v.delta_posto_e.to_numpy(), v.delta_h.to_numpy(), controles
    )

    rng = np.random.default_rng(SEED)
    ufs = sorted(v.uf.unique())
    blocos = {uf: np.flatnonzero(v.uf.to_numpy() == uf) for uf in ufs}
    boot = []
    for _ in range(BOOT):
        sorteadas = rng.choice(ufs, size=len(ufs), replace=True)
        idx = np.concatenate([blocos[uf] for uf in sorteadas])
        b = v.iloc[idx]
        cont = np.column_stack([b.e_ini.to_numpy(), b.h_ini.to_numpy()])
        r = rho_parcial_postos(
            (base.posto(b.e_fim.to_numpy()) -
             base.posto(b.e_ini.to_numpy())),
            (b.h_fim - b.h_ini).to_numpy(),
            cont
        )
        if np.isfinite(r):
            boot.append(r)
    if len(boot) >= 100:
        lo, hi = np.percentile(boot, [2.5, 97.5])
    else:
        lo, hi = np.nan, np.nan
    return estimativa, float(lo), float(hi), len(v), int(v.uf.nunique()), len(boot)


def main():
    base.exigir_arquivos()
    print("Sensibilidade parcial: homicídios e e1-80 | 2000-2004 vs 2022-2024")
    resultados = base.carregar_e1_80()
    h, coluna_padronizada = carregar_homicidios()
    print(f"Taxa padronizada utilizada: {coluna_padronizada}")

    imp = base.read(base.IMPLAUSIVEIS)
    excluidos = set(imp.codigo.map(base.cod))
    auditoria_perdas(h, resultados)

    linhas = []
    for sexo, nome in ((1, "homens"), (2, "mulheres")):
        for amostra in ("todos", "sem_implausiveis"):
            d = preparar_base(resultados, h, sexo, amostra, excluidos)
            for variante_e in ("com_agressoes", "sem_agressoes"):
                for variante_taxa in ("bruta", "padronizada"):
                    rho, lo, hi, n, n_uf, n_boot = estimar(d, variante_e, variante_taxa)
                    linha = {
                        "sexo": nome, "amostra": amostra,
                        "e1_80": variante_e, "taxa_homicidio": variante_taxa,
                        "n_microrregioes": n, "n_ufs": n_uf,
                        "rho_parcial_spearman": rho,
                        "ic95_inferior_bootstrap_uf": lo,
                        "ic95_superior_bootstrap_uf": hi,
                        "bootstrap_repeticoes_planejadas": BOOT,
                        "bootstrap_validos": n_boot,
                        "semente": SEED,
                    }
                    linhas.append(linha)
                    print(f"\n{nome.upper()} | {amostra} | {variante_e} | {variante_taxa}")
                    print(f"  n={n}; UFs={n_uf}; rho parcial={rho}; IC95%=[{lo}, {hi}]; bootstrap={n_boot}")

    pd.DataFrame(linhas).to_csv(
        ARQ_SAIDA, sep=";", decimal=",", index=False, encoding="utf-8-sig"
    )
    print(f"\nArquivo salvo: {ARQ_SAIDA}")


if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    main()
