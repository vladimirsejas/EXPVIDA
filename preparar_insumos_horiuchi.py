from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
POP_FILE = ROOT / "projecoes_2024_tab1_idade_simples.xlsx"
LIFE_FILE = ROOT / "projecoes_2024_tab5_tabuas_mortalidade.xlsx"
OUT = ROOT / "IBGE2024_TAXAS_POPULACAO_2008_2018.csv"
AUDIT = ROOT / "IBGE2024_AUDITORIA_2008_2018.csv"
AX_OUT = ROOT / "IBGE2024_AX_2008_2018.csv"
E0_OUT = ROOT / "IBGE2024_E0_2008_2018.csv"
AGG_AUDIT = ROOT / "IBGE2024_CONFERENCIA_AGREGACAO_UF_REGIAO.csv"
YEARS = (2008, 2018)
SEX_MAP = {"Homens": "homens", "Mulheres": "mulheres"}
UFS = {
    "RO", "AC", "AM", "RR", "PA", "AP", "TO", "MA", "PI", "CE", "RN", "PB", "PE", "AL", "SE", "BA",
    "MG", "ES", "RJ", "SP", "PR", "SC", "RS", "MS", "MT", "GO", "DF",
}
REGION_CODES = {"NO": "Norte", "ND": "Nordeste", "SD": "Sudeste",
                "SU": "Sul", "CO": "Centro-Oeste", "BR": "Brasil"}
UF_TO_REGION = {
    "RO": "Norte", "AC": "Norte", "AM": "Norte", "RR": "Norte", "PA": "Norte", "AP": "Norte", "TO": "Norte",
    "MA": "Nordeste", "PI": "Nordeste", "CE": "Nordeste", "RN": "Nordeste", "PB": "Nordeste",
    "PE": "Nordeste", "AL": "Nordeste", "SE": "Nordeste", "BA": "Nordeste",
    "MG": "Sudeste", "ES": "Sudeste", "RJ": "Sudeste", "SP": "Sudeste",
    "PR": "Sul", "SC": "Sul", "RS": "Sul",
    "MS": "Centro-Oeste", "MT": "Centro-Oeste", "GO": "Centro-Oeste", "DF": "Centro-Oeste",
}
AGE20 = {0, 1, *range(5, 90, 5), 90}
AGE18_CLOSED = {0, 1, *range(5, 90, 5)}


def _age5(age: int) -> int:
    if age == 0:
        return 0
    if age <= 4:
        return 1
    if age >= 90:
        return 90
    return (age // 5) * 5


def _read_population() -> pd.DataFrame:
    raw = pd.read_excel(POP_FILE, sheet_name=0, header=5)
    required = {"IDADE", "SEXO", "SIGLA", 2008, 2018}
    missing = required - set(raw.columns)
    if missing:
        raise ValueError(f"Colunas ausentes na tabela 1 do IBGE: {sorted(missing)}")
    raw = raw[raw["SIGLA"].astype(str).str.strip().isin(UFS)].copy()
    raw = raw[raw["SEXO"].isin(SEX_MAP)].copy()
    raw["IDADE"] = pd.to_numeric(raw["IDADE"], errors="coerce")
    raw = raw.dropna(subset=["IDADE"])
    raw["IDADE"] = raw["IDADE"].astype(int)
    long = raw.melt(id_vars=["SIGLA", "SEXO", "IDADE"],
                    value_vars=list(YEARS), var_name="ano", value_name="pop")
    long["ano"] = long["ano"].astype(int)
    long["pop"] = pd.to_numeric(long["pop"], errors="coerce")
    if long["pop"].isna().any() or (long["pop"] <= 0).any():
        raise ValueError("População IBGE ausente, inválida ou não positiva.")
    long["sexo"] = long["SEXO"].map(SEX_MAP)
    long["uf"] = long["SIGLA"].astype(str).str.strip()
    long["idade_inicio"] = long["IDADE"].map(_age5)
    grouped = long.groupby(["uf", "sexo", "ano", "idade_inicio"], as_index=False)["pop"].sum()
    counts = grouped.groupby(["uf", "sexo", "ano"])["idade_inicio"].agg(lambda x: set(x))
    bad = counts[counts.map(lambda x: x != AGE20)]
    if not bad.empty:
        raise ValueError(f"Estrutura etária incompleta na tabela 1: {bad.index.tolist()[:5]}")
    return grouped


def _read_life_table() -> pd.DataFrame:
    raw = pd.read_excel(LIFE_FILE, sheet_name=0, header=5)
    required = {"IDADE", "SEXO", "ANO", "SIGLA", "nMx", "nAx", "ex"}
    missing = required - set(raw.columns)
    if missing:
        raise ValueError(f"Colunas ausentes na tabela 5 do IBGE: {sorted(missing)}")
    valid_local = UFS | set(REGION_CODES)
    raw = raw[raw["SIGLA"].astype(str).str.strip().isin(valid_local)].copy()
    raw = raw[raw["SEXO"].isin(SEX_MAP) & raw["ANO"].isin(YEARS)].copy()
    for col in ("IDADE", "ANO", "nMx", "nAx", "ex"):
        raw[col] = pd.to_numeric(raw[col], errors="coerce")
    raw = raw.dropna(subset=["IDADE", "ANO", "nMx"])
    raw["IDADE"] = raw["IDADE"].astype(int)
    raw["ANO"] = raw["ANO"].astype(int)
    raw["ano"] = raw["ANO"]
    raw["sexo"] = raw["SEXO"].map(SEX_MAP)
    raw["uf"] = raw["SIGLA"].astype(str).str.strip()
    raw["idade_inicio"] = raw["IDADE"].map(_age5)
    if (raw["nMx"] <= 0).any() or not np.isfinite(raw["nMx"]).all():
        raise ValueError("Há nMx ausente, não finito ou não positivo na tabela 5.")
    return raw


def main():
    pop = _read_population()
    life = _read_life_table()
    mx_uf = life[life["uf"].isin(UFS)].copy()
    joined = mx_uf.merge(pop, on=["uf", "sexo", "ano", "idade_inicio"],
                         how="left", validate="one_to_one")
    if joined["pop"].isna().any():
        bad = joined[joined["pop"].isna()].head(10)
        raise ValueError(f"Há nMx sem população correspondente:\n{bad.to_string(index=False)}")
    rates = joined[["uf", "sexo", "idade_inicio", "ano", "nMx", "pop"]].rename(columns={"nMx": "mx"})
    rates = rates.sort_values(["uf", "sexo", "ano", "idade_inicio"])
    if len(rates) != 27 * 2 * 2 * 20:
        raise ValueError(f"Quantidade inesperada de linhas de taxas: {len(rates)}")
    rates.to_csv(OUT, sep=";", index=False, float_format="%.12f")

    audit = rates.groupby(["uf", "sexo", "ano"], as_index=False).agg(
        populacao_total=("pop", "sum"), n_faixas=("idade_inicio", "nunique")
    )
    upper = rates[rates["idade_inicio"] == 90][["uf", "sexo", "ano", "pop"]].rename(
        columns={"pop": "populacao_90_mais"}
    )
    audit = audit.merge(upper, on=["uf", "sexo", "ano"], validate="one_to_one")
    audit.to_csv(AUDIT, sep=";", index=False, float_format="%.12f")

    regional = life[life["uf"].isin(REGION_CODES)].copy()
    regional["regiao"] = regional["uf"].map(REGION_CODES)
    ax = regional[regional["IDADE"] < 90][["regiao", "sexo", "ANO", "idade_inicio", "nAx"]].rename(
        columns={"ANO": "ano", "nAx": "ax"}
    )
    ax = ax.sort_values(["regiao", "sexo", "ano", "idade_inicio"])
    ax_counts = ax.groupby(["regiao", "sexo", "ano"])["idade_inicio"].agg(lambda x: set(x))
    bad_ax = ax_counts[ax_counts.map(lambda x: x != AGE18_CLOSED)]
    if not bad_ax.empty:
        raise ValueError(f"nAx incompleto para grupos fechados: {bad_ax.index.tolist()[:5]}")
    ax.to_csv(AX_OUT, sep=";", index=False, float_format="%.12f")

    e0 = regional[regional["IDADE"] == 0][["regiao", "sexo", "ANO", "ex"]].rename(
        columns={"ANO": "ano", "ex": "e0_ibge"}
    ).sort_values(["regiao", "sexo", "ano"])
    if len(e0) != 6 * 2 * 2:
        raise ValueError(f"Quantidade inesperada de endpoints e0 IBGE: {len(e0)}")
    e0.to_csv(E0_OUT, sep=";", index=False, float_format="%.12f")

    weighted = joined.copy()
    weighted["regiao"] = weighted["uf"].map(UF_TO_REGION)
    brazil = joined.copy()
    brazil["regiao"] = "Brasil"
    weighted = pd.concat([weighted, brazil], ignore_index=True)
    weighted["mx_pop"] = weighted["nMx"] * weighted["pop"]
    weighted = weighted.groupby(["regiao", "sexo", "ano", "idade_inicio"], as_index=False).agg(
        numerador=("mx_pop", "sum"), denominador=("pop", "sum")
    )
    weighted["mx_uf_ponderado"] = weighted["numerador"] / weighted["denominador"]
    official = regional[["regiao", "sexo", "ANO", "idade_inicio", "nMx"]].rename(
        columns={"ANO": "ano", "nMx": "mx_ibge_regiao"}
    )
    comparison = weighted.merge(official, on=["regiao", "sexo", "ano", "idade_inicio"],
                                how="outer", validate="one_to_one")
    comparison["diferenca_abs"] = comparison["mx_uf_ponderado"] - comparison["mx_ibge_regiao"]
    comparison["diferenca_relativa"] = comparison["diferenca_abs"] / comparison["mx_ibge_regiao"]
    if comparison[["mx_uf_ponderado", "mx_ibge_regiao"]].isna().any().any():
        raise ValueError("Falha ao comparar taxas regionais agregadas com a tabela 5 oficial.")
    comparison.to_csv(AGG_AUDIT, sep=";", index=False, float_format="%.14f")
    max_diff = comparison["diferenca_abs"].abs().max()
    if max_diff > 1e-10:
        raise ValueError(f"Agregação ponderada das UFs não reproduz a taxa regional IBGE: {max_diff}")

    print("IBGE 2024 normalizado:", OUT)
    print("Linhas de taxas:", len(rates), "UFs:", rates.uf.nunique(),
          "anos:", sorted(rates.ano.unique()), "faixas:", sorted(rates.idade_inicio.unique()))
    print("nAx:", len(ax), "e0 oficial:", len(e0))
    print("Auditoria população:", AUDIT)
    print("Conferência UF ponderada vs região oficial:", AGG_AUDIT)
    print("Diferença absoluta máxima nMx:", f"{max_diff:.3e}")
    print("População/UF — primeiras linhas:")
    print(audit.head(8).to_string(index=False))


if __name__ == "__main__":
    main()
