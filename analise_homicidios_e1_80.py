from pathlib import Path
import sys
import warnings
import argparse
import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

MOSAICO = Path(r"C:\mosaico-sus")
EXPVIDA = Path(r"C:\EXPVIDA")
INICIO, FIM = "2000-2004", "2022-2024"
BOOT = 2000
SEED = 20261209

HOMICIDIOS = MOSAICO / "taxa_homicidios.csv"
IMPLAUSIVEIS = MOSAICO / "implausiveis_85_90.csv"
E0_MOSAICO = MOSAICO / "e0_microrregioes_2000_2024.csv"
CAUSAS_2015 = EXPVIDA / "CAUSAS_OBITOS_2015_2019_V2.csv"
CAUSAS_OUTROS = EXPVIDA / "CAUSAS_OBITOS_OUTROS_PERIODOS_V2.csv"
SAIDA = MOSAICO / "resultado_homicidios_e1_80.csv"


def exigir_arquivos():
    paths = [
        HOMICIDIOS, IMPLAUSIVEIS, E0_MOSAICO, CAUSAS_2015,
        CAUSAS_OUTROS, EXPVIDA / "BRASIL_taxas_por_idade.csv",
        EXPVIDA / "h10_shapley.py", EXPVIDA / "divergencia_modelo.py",
    ]
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        raise FileNotFoundError("Arquivos ausentes:\n" + "\n".join(missing))


def read(path):
    return pd.read_csv(path, sep=";", dtype={"codigo": str, "microrregiao": str},
                       low_memory=False)


def cod(x):
    return str(x).strip().split(".")[0].zfill(5)


def rho(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 3 or np.unique(x[ok]).size < 2 or np.unique(y[ok]).size < 2:
        return np.nan
    return float(spearmanr(x[ok], y[ok]).statistic)


def posto(e):
    # Posto 1 = maior e1-80; aumento do posto = piora relativa.
    return rankdata(-np.asarray(e, float), method="average")


def carregar_e1_80():
    import divergencia_modelo as dm
    from h10_shapley import _life_e1_80

    c1, c2 = read(CAUSAS_2015), read(CAUSAS_OUTROS)
    if "periodo" not in c1:
        c1["periodo"] = "2015-2019"
    causas = pd.concat([c1, c2], ignore_index=True)
    required = {"periodo", "microrregiao", "sexo", "idade_inicio", "causa", "obitos"}
    if not required.issubset(causas.columns):
        raise ValueError(f"Colunas ausentes nas causas: {required - set(causas.columns)}")

    causas["microrregiao"] = causas["microrregiao"].map(cod)
    causas["sexo"] = causas["sexo"].astype(int)
    causas["idade_inicio"] = causas["idade_inicio"].astype(int)
    causas["obitos"] = pd.to_numeric(causas["obitos"], errors="coerce").fillna(0)

    D, PY, codes_raw = dm.carregar()
    codes = [cod(x) for x in codes_raw]
    idx = {x: i for i, x in enumerate(codes)}
    out = {}

    for period in (INICIO, FIM):
        for sex in (1, 2):
            key = (period, sex)
            if key not in D or key not in PY:
                raise ValueError(f"Periodo/sexo ausente na base geral: {key}")
            deaths = np.asarray(D[key], float)
            py = np.asarray(PY[key], float)
            aggression = np.zeros_like(deaths)

            part = causas[
                (causas.periodo == period) &
                (causas.sexo == sex) &
                (causas.causa == "agressoes")
            ]
            for row in part.itertuples(index=False):
                i = idx.get(cod(row.microrregiao))
                age = int(row.idade_inicio)
                if i is not None and age in dm.IDADES:
                    aggression[i, dm.IDADES.index(age)] += float(row.obitos)

            if np.any(aggression > deaths + 1e-8):
                raise ValueError(f"Óbitos por agressões maiores que óbitos totais em {key}.")

            no_aggression = np.maximum(deaths - aggression, 0)
            exposure = py[:, 1:17]
            d_all, d_no = deaths[:, 1:17], no_aggression[:, 1:17]
            valid = (
                np.all(np.isfinite(exposure), axis=1) &
                np.all(exposure > 0, axis=1) &
                np.all(np.isfinite(d_all), axis=1) &
                np.all(np.isfinite(d_no), axis=1)
            )
            e_all = np.full(len(codes), np.nan)
            e_no = np.full(len(codes), np.nan)
            e_all[valid] = _life_e1_80(d_all[valid] / exposure[valid])
            e_no[valid] = _life_e1_80(d_no[valid] / exposure[valid])
            out[key] = pd.DataFrame({
                "codigo": codes, "e1_80": e_all,
                "e1_80_sem_agressoes": e_no, "valido": valid
            })
    return out


def carregar_homicidios():
    h = read(HOMICIDIOS)
    required = {"codigo", "periodo", "sexo", "causa", "taxa_bruta", "suprimido_por"}
    if not required.issubset(h.columns):
        raise ValueError(f"Colunas ausentes em taxa_homicidios.csv: {required - set(h.columns)}")
    h["codigo"] = h.codigo.map(cod)
    h["sexo"] = h.sexo.astype(int)
    h["taxa_bruta"] = pd.to_numeric(h.taxa_bruta, errors="coerce")
    h = h[
        (h.causa == "homicidios") &
        h.periodo.isin([INICIO, FIM]) &
        h.sexo.isin([1, 2])
    ].copy()
    h["suprimido_por"] = h.suprimido_por.fillna("").astype(str).str.strip()
    h.loc[h.suprimido_por != "", "taxa_bruta"] = np.nan
    if "pessoas_ano" in h:
        h["pessoas_ano"] = pd.to_numeric(h.pessoas_ano, errors="coerce")
        h.loc[h.pessoas_ano <= 0, "taxa_bruta"] = np.nan
    return h


def bootstrap_uf(data):
    """Bootstrap por UF preservando o universo territorial dos postos.

    Os postos de e1-80 são recalculados em todas as microrregiões válidas
    de cada réplica. A disponibilidade de homicídios restringe somente
    o cálculo da correlação, não a população usada para definir os postos.
    """
    rng = np.random.default_rng(SEED)
    ufs = sorted(data.uf.dropna().unique())
    if len(ufs) < 2:
        return np.nan, np.nan, 0

    blocos = {
        uf: np.flatnonzero(data.uf.to_numpy() == uf)
        for uf in ufs
    }
    estimativas = []

    for _ in range(BOOT):
        ufs_sorteadas = rng.choice(ufs, size=len(ufs), replace=True)
        linhas = np.concatenate([blocos[uf] for uf in ufs_sorteadas])
        amostra = data.iloc[linhas]

        postos_ini = posto(amostra.e_ini.to_numpy(float))
        postos_fim = posto(amostra.e_fim.to_numpy(float))
        delta_posto = postos_fim - postos_ini

        delta_homicidio = amostra.delta_homicidio.to_numpy(float)
        validos = np.isfinite(delta_homicidio)
        if validos.sum() < 3:
            continue

        valor = rho(delta_posto[validos], delta_homicidio[validos])
        if np.isfinite(valor):
            estimativas.append(valor)

    if len(estimativas) < 100:
        return np.nan, np.nan, len(estimativas)

    inferior, superior = np.percentile(estimativas, [2.5, 97.5])
    return float(inferior), float(superior), len(estimativas)


def analisar(sex, sex_name, sample_name, results, homicide, excluded):
    a = results[(INICIO, sex)].copy()
    b = results[(FIM, sex)].copy()
    d = a.merge(b, on="codigo", suffixes=("_ini", "_fim"), validate="one_to_one")
    d = d[d.valido_ini & d.valido_fim].copy()
    if sample_name == "sem_implausiveis":
        d = d[~d.codigo.isin(excluded)].copy()

    persistence = rho(d.e1_80_ini, d.e1_80_fim)
    persistence_no = rho(d.e1_80_sem_agressoes_ini, d.e1_80_sem_agressoes_fim)

    hh = homicide[homicide.sexo == sex]
    hi = hh[hh.periodo == INICIO][["codigo", "taxa_bruta"]].rename(columns={"taxa_bruta": "h_ini"})
    hf = hh[hh.periodo == FIM][["codigo", "taxa_bruta"]].rename(columns={"taxa_bruta": "h_fim"})
    d = d.merge(hi, on="codigo", how="left").merge(hf, on="codigo", how="left")
    d["delta_homicidio"] = d.h_fim - d.h_ini
    d["e_ini"], d["e_fim"] = d.e1_80_ini, d.e1_80_fim
    d["uf"] = d.codigo.str[:2]

    # Define a mudança de posição no universo territorial completo com
    # e1-80 válido (558 ou 520 microrregiões), antes do filtro de homicídios.
    d["delta_rank"] = (
        posto(d.e_fim.to_numpy(float)) - posto(d.e_ini.to_numpy(float))
    )

    # A falta de taxa de homicídios exclui o território apenas da correlação.
    v = d[np.isfinite(d.delta_homicidio)].copy()
    estimate = rho(v.delta_rank, v.delta_homicidio)
    lo, hi, nboot = bootstrap_uf(d)

    return {
        "sexo": sex_name, "amostra": sample_name,
        "n_persistencia": len(d), "n_correlacao": len(v),
        "n_ufs": v.uf.nunique(), "rho_rank_homicidio": estimate,
        "ic95_inferior": lo, "ic95_superior": hi,
        "bootstrap_validos": nboot,
        "persistencia_original": persistence,
        "persistencia_sem_agressoes": persistence_no,
        "diferenca_persistencia": persistence_no - persistence
        if np.isfinite(persistence) and np.isfinite(persistence_no) else np.nan
    }


def main(versao_causas="v2"):
    global CAUSAS_2015, CAUSAS_OUTROS, SAIDA
    if versao_causas not in ("v2", "v3"):
        raise ValueError("versao_causas deve ser v2 ou v3")
    CAUSAS_2015 = EXPVIDA / f"CAUSAS_OBITOS_2015_2019_{versao_causas.upper()}.csv"
    CAUSAS_OUTROS = EXPVIDA / f"CAUSAS_OBITOS_OUTROS_PERIODOS_{versao_causas.upper()}.csv"
    SAIDA = MOSAICO / f"resultado_homicidios_e1_80_{versao_causas.upper()}.csv"
    exigir_arquivos()
    print("EXPVIDA + MOSAICO-SUS | análise de homicídios e e1-80")
    print("Reconstruindo e1-80 a partir dos dados etários do EXPVIDA...")
    results = carregar_e1_80()
    homicide = carregar_homicidios()

    imp = read(IMPLAUSIVEIS)
    if "codigo" not in imp:
        raise ValueError("Coluna 'codigo' ausente em implausiveis_85_90.csv")
    excluded = set(imp.codigo.map(cod))

    exp_codes = set(results[(INICIO, 1)].codigo)
    mosaico_codes = set(homicide.codigo)
    common = exp_codes & mosaico_codes
    if len(common) < 500:
        raise ValueError(
            "Correspondência territorial insuficiente; cálculo interrompido. "
            f"EXPVIDA={len(exp_codes)}, Mosaico={len(mosaico_codes)}, em comum={len(common)}. "
            "Precisamos conferir a codificação das microrregiões."
        )

    print(f"Microrregiões em comum: {len(common)}")
    print(f"Códigos implausíveis identificados: {len(excluded)}")
    print(f"Bootstrap por UF: {BOOT} repetições")
    rows = []
    for sex, name in ((1, "homens"), (2, "mulheres")):
        for sample in ("todos", "sem_implausiveis"):
            r = analisar(sex, name, sample, results, homicide, excluded)
            rows.append(r)
            print(f"\n{name.upper()} | {sample}")
            for k in (
                "n_persistencia", "n_correlacao", "rho_rank_homicidio",
                "ic95_inferior", "ic95_superior", "persistencia_original",
                "persistencia_sem_agressoes"
            ):
                print(f"  {k}: {r[k]}")

    pd.DataFrame(rows).to_csv(
        SAIDA, sep=";", decimal=",", index=False, encoding="utf-8-sig"
    )
    print(f"\nConcluído. Resultado: {SAIDA}")
    print("Correlação não demonstra causalidade.")


if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    parser = argparse.ArgumentParser()
    parser.add_argument("--versao-causas", choices=("v2", "v3"), default="v2")
    main(parser.parse_args().versao_causas)
