from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
POP_FILE = ROOT / "projecoes_2024_tab1_idade_simples.xlsx"
LIFE_FILE = ROOT / "projecoes_2024_tab5_tabuas_mortalidade.xlsx"
OUT = ROOT / "IBGE2024_TAXAS_POPULACAO_2008_2018.csv"
AUDIT = ROOT / "IBGE2024_AUDITORIA_2008_2018.csv"
YEARS = (2008, 2018)
SEX_MAP = {"Homens": "homens", "Mulheres": "mulheres"}
UFS = {
    "RO", "AC", "AM", "RR", "PA", "AP", "TO", "MA", "PI", "CE", "RN", "PB", "PE", "AL", "SE", "BA",
    "MG", "ES", "RJ", "SP", "PR", "SC", "RS", "MS", "MT", "GO", "DF",
}


def _age5(age: int) -> int:
    if age == 0:
        return 0
    if age <= 4:
        return 1
    if age >= 90:
        return 90
    return (age // 5) * 5


def _target_age(age_start: int) -> int:
    return 80 if age_start >= 80 else age_start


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
    long = raw.melt(
        id_vars=["SIGLA", "SEXO", "IDADE"],
        value_vars=list(YEARS),
        var_name="ano",
        value_name="pop",
    )
    long["ano"] = long["ano"].astype(int)
    long["pop"] = pd.to_numeric(long["pop"], errors="coerce")
    if long["pop"].isna().any() or (long["pop"] <= 0).any():
        raise ValueError("População IBGE ausente, inválida ou não positiva.")
    long["sexo"] = long["SEXO"].map(SEX_MAP)
    long["uf"] = long["SIGLA"].astype(str).str.strip()
    long["idade_fonte"] = long["IDADE"].map(_age5)
    grouped = long.groupby(["uf", "sexo", "ano", "idade_fonte"], as_index=False)["pop"].sum()
    expected_ages = {0, 1, *range(5, 90, 5), 90}
    counts = grouped.groupby(["uf", "sexo", "ano"])["idade_fonte"].agg(lambda x: set(x))
    bad = counts[counts.map(lambda x: x != expected_ages)]
    if not bad.empty:
        raise ValueError(f"Estrutura etária incompleta na tabela 1: {bad.index.tolist()[:5]}")
    return grouped


def _read_mortality() -> pd.DataFrame:
    raw = pd.read_excel(LIFE_FILE, sheet_name=0, header=5)
    required = {"IDADE", "SEXO", "ANO", "SIGLA", "nMx"}
    missing = required - set(raw.columns)
    if missing:
        raise ValueError(f"Colunas ausentes na tabela 5 do IBGE: {sorted(missing)}")
    raw = raw[raw["SIGLA"].astype(str).str.strip().isin(UFS)].copy()
    raw = raw[raw["SEXO"].isin(SEX_MAP) & raw["ANO"].isin(YEARS)].copy()
    raw["IDADE"] = pd.to_numeric(raw["IDADE"], errors="coerce")
    raw["nMx"] = pd.to_numeric(raw["nMx"], errors="coerce")
    raw = raw.dropna(subset=["IDADE", "nMx"])
    raw["idade_fonte"] = raw["IDADE"].astype(int)
    raw["ano"] = raw["ANO"].astype(int)
    raw["sexo"] = raw["SEXO"].map(SEX_MAP)
    raw["uf"] = raw["SIGLA"].astype(str).str.strip()
    if (raw["nMx"] <= 0).any() or not np.isfinite(raw["nMx"]).all():
        raise ValueError("Há nMx ausente, não finito ou não positivo na tabela 5.")
    expected_ages = {0, 1, *range(5, 90, 5), 90}
    counts = raw.groupby(["uf", "sexo", "ano"])["idade_fonte"].agg(lambda x: set(x))
    bad = counts[counts.map(lambda x: x != expected_ages)]
    if not bad.empty:
        raise ValueError(f"Estrutura de nMx incompleta na tabela 5: {bad.index.tolist()[:5]}")
    return raw[["uf", "sexo", "ano", "idade_fonte", "nMx"]]


def main():
    pop = _read_population()
    mx = _read_mortality()
    joined = mx.merge(pop, on=["uf", "sexo", "ano", "idade_fonte"], how="left", validate="one_to_one")
    if joined["pop"].isna().any():
        bad = joined[joined["pop"].isna()].head(10)
        raise ValueError(f"Há grupos nMx sem população correspondente:\n{bad.to_string(index=False)}")
    joined["idade_inicio"] = joined["idade_fonte"].map(_target_age)
    joined["mx_pop"] = joined["nMx"] * joined["pop"]
    out = joined.groupby(["uf", "sexo", "idade_inicio", "ano"], as_index=False).agg(
        mx_pop=("mx_pop", "sum"), pop=("pop", "sum")
    )
    out["mx"] = out["mx_pop"] / out["pop"]
    out = out[["uf", "sexo", "idade_inicio", "ano", "mx", "pop"]].sort_values(
        ["uf", "sexo", "ano", "idade_inicio"]
    )
    expected_ages = {0, 1, *range(5, 80, 5), 80}
    counts = out.groupby(["uf", "sexo", "ano"])["idade_inicio"].agg(lambda x: set(x))
    bad = counts[counts.map(lambda x: x != expected_ages)]
    if not bad.empty:
        raise ValueError(f"Saída normalizada não tem as 18 faixas: {bad.index.tolist()[:5]}")
    if len(out) != 27 * 2 * 2 * 18:
        raise ValueError(f"Quantidade inesperada de linhas: {len(out)}")

    audit = out.groupby(["uf", "sexo", "ano"], as_index=False).agg(
        populacao_total=("pop", "sum"),
        n_faixas=("idade_inicio", "nunique"),
    )
    upper = out[out["idade_inicio"] == 80][["uf", "sexo", "ano", "pop", "mx"]].rename(
        columns={"pop": "populacao_80_mais", "mx": "mx_80_mais"}
    )
    audit = audit.merge(upper, on=["uf", "sexo", "ano"], validate="one_to_one")
    out.to_csv(OUT, sep=";", index=False, float_format="%.12f")
    audit.to_csv(AUDIT, sep=";", index=False, float_format="%.12f")
    print("IBGE 2024 normalizado:", OUT)
    print("Linhas:", len(out), "UFs:", out.uf.nunique(), "anos:", sorted(out.ano.unique()))
    print("Faixas:", sorted(out.idade_inicio.unique().tolist()))
    print("Auditoria:", AUDIT)
    print(audit.head(8).to_string(index=False))


if __name__ == "__main__":
    main()
