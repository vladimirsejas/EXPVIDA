"""Gera as decomposições Horiuchi do Artigo 2 a partir de bases anuais auditáveis.

Entradas (CSV UTF-8, separador ';'):
  IBGE2024_TAXAS_POPULACAO_2008_2018.csv
    uf;sexo;idade_inicio;ano;mx;pop
  SIM_CAUSAS_2008_2018.csv
    uf;ano;sexo;idade_inicio;causa;obitos

mx é a taxa central de mortalidade (nMx) da revisão 2024 do IBGE; pop é a
população da mesma revisão, ambos por UF, sexo, idade e ano. obitos são
contagens SIM/DATASUS por causa, redistribuídas para sexo/idade ignorados na
preparação da base. Nenhum valor arredondado do manuscrito é reutilizado.
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

from horiuchi_decomposition import horiuchi_decompose
from life_table_measures import AGE_STARTS, life_table_measures

ROOT = Path(__file__).resolve().parent
INPUT_RATES = ROOT / "IBGE2024_TAXAS_POPULACAO_2008_2018.csv"
INPUT_CAUSES = ROOT / "SIM_CAUSAS_2008_2018.csv"
OUT = ROOT / "SAIDA_HORIUCI_ARTIGO2"
STEPS = 50

UF_REGION = {
    "RO": "Norte", "AC": "Norte", "AM": "Norte", "RR": "Norte", "PA": "Norte", "AP": "Norte", "TO": "Norte",
    "MA": "Nordeste", "PI": "Nordeste", "CE": "Nordeste", "RN": "Nordeste", "PB": "Nordeste", "PE": "Nordeste",
    "AL": "Nordeste", "SE": "Nordeste", "BA": "Nordeste",
    "MG": "Sudeste", "ES": "Sudeste", "RJ": "Sudeste", "SP": "Sudeste",
    "PR": "Sul", "SC": "Sul", "RS": "Sul",
    "MS": "Centro-Oeste", "MT": "Centro-Oeste", "GO": "Centro-Oeste", "DF": "Centro-Oeste",
}
REGIONS = ["Norte", "Nordeste", "Sudeste", "Sul", "Centro-Oeste", "Brasil"]
SEXES = ["homens", "mulheres"]
SEX_CODE = {"1": "homens", "2": "mulheres", "homens": "homens", "mulheres": "mulheres"}
CAUSES = [
    "infecciosas_gravidez", "perinatais", "circulatorias", "digestivas", "endocrinas",
    "agressoes", "transporte", "externas_demais", "neoplasias", "respiratorias",
    "mal_definidas", "outras", "sem_causa",
]
TABLE2_GROUPS = [
    "infecciosas_gravidez", "perinatais", "circulatorias", "digestivas", "endocrinas",
    "causas_externas", "neoplasias", "respiratorias", "mal_definidas", "outras", "sem_causa", "todas_as_causas",
]
CAUSE_LABELS = {
    "infecciosas_gravidez": "Doenças infecciosas e parasitárias, gravidez, parto e puerpério",
    "perinatais": "Algumas afecções originadas no período perinatal",
    "circulatorias": "Doenças do aparelho circulatório",
    "digestivas": "Doenças do aparelho digestivo",
    "endocrinas": "Doenças endócrinas, nutricionais e metabólicas",
    "causas_externas": "Causas externas",
    "neoplasias": "Neoplasias malignas",
    "respiratorias": "Doenças do aparelho respiratório",
    "mal_definidas": "Causas mal definidas",
    "outras": "Outras causas",
    "sem_causa": "Causa básica ausente ou inválida",
    "todas_as_causas": "Todas as causas",
}


def _normalise_sex(value: object) -> str:
    key = str(value).strip().lower()
    if key not in SEX_CODE:
        raise ValueError(f"sexo inválido: {value!r}")
    return SEX_CODE[key]


def _load_inputs() -> tuple[pd.DataFrame, pd.DataFrame]:
    if not INPUT_RATES.exists() or not INPUT_CAUSES.exists():
        raise FileNotFoundError(
            "Faltam as duas bases anuais independentes. Esperados: "
            f"{INPUT_RATES.name} e {INPUT_CAUSES.name}. "
            "Não preencher estas entradas com valores arredondados do manuscrito."
        )
    rates = pd.read_csv(INPUT_RATES, sep=";", dtype={"uf": str, "sexo": str})
    causes = pd.read_csv(INPUT_CAUSES, sep=";", dtype={"uf": str, "sexo": str, "causa": str})
    required_r = {"uf", "sexo", "idade_inicio", "ano", "mx", "pop"}
    required_c = {"uf", "ano", "sexo", "idade_inicio", "causa", "obitos"}
    if not required_r.issubset(rates.columns):
        raise ValueError(f"Colunas ausentes em {INPUT_RATES.name}: {sorted(required_r - set(rates.columns))}")
    if not required_c.issubset(causes.columns):
        raise ValueError(f"Colunas ausentes em {INPUT_CAUSES.name}: {sorted(required_c - set(causes.columns))}")
    rates["sexo"] = rates["sexo"].map(_normalise_sex)
    causes["sexo"] = causes["sexo"].map(_normalise_sex)
    for frame, cols in ((rates, ["idade_inicio", "ano", "mx", "pop"]),
                        (causes, ["idade_inicio", "ano", "obitos"])):
        for col in cols:
            frame[col] = pd.to_numeric(frame[col], errors="raise")
    rates["idade_inicio"] = rates["idade_inicio"].astype(int)
    causes["idade_inicio"] = causes["idade_inicio"].astype(int)
    rates["ano"] = rates["ano"].astype(int)
    causes["ano"] = causes["ano"].astype(int)
    rates["regiao"] = rates["uf"].map(UF_REGION)
    causes["regiao"] = causes["uf"].map(UF_REGION)
    if rates["regiao"].isna().any() or causes["regiao"].isna().any():
        raise ValueError("há UF sem correspondência de Grande Região")
    if set(rates["ano"].unique()) != {2008, 2018} or set(causes["ano"].unique()) != {2008, 2018}:
        raise ValueError("as entradas devem conter somente os anos 2008 e 2018")
    expected_ages = set(int(x) for x in AGE_STARTS)
    if set(rates["idade_inicio"].unique()) != expected_ages:
        raise ValueError(f"faixas de idade IBGE incompatíveis; esperadas {sorted(expected_ages)}")
    if set(causes["idade_inicio"].unique()) != expected_ages:
        raise ValueError(f"faixas de idade SIM incompatíveis; esperadas {sorted(expected_ages)}")
    if (rates["mx"] < 0).any() or (rates["pop"] <= 0).any() or (causes["obitos"] < 0).any():
        raise ValueError("mx e obitos devem ser não negativos; pop deve ser positiva")
    unknown_causes = set(causes["causa"].unique()) - set(CAUSES)
    if unknown_causes:
        raise ValueError(f"grupos de causa desconhecidos: {sorted(unknown_causes)}")
    return rates, causes


def _aggregate_region(rates: pd.DataFrame, causes: pd.DataFrame, region: str, sex: str, year: int):
    rr = rates[(rates["sexo"] == sex) & (rates["ano"] == year)]
    cc = causes[(causes["sexo"] == sex) & (causes["ano"] == year)]
    if region != "Brasil":
        rr = rr[rr["regiao"] == region]
        cc = cc[cc["regiao"] == region]

    pop = rr.groupby("idade_inicio")["pop"].sum().reindex(AGE_STARTS).to_numpy(float)
    expected = (rr.assign(expected=rr["mx"] * rr["pop"])
                .groupby("idade_inicio")["expected"].sum()
                .reindex(AGE_STARTS).to_numpy(float))
    if np.any(~np.isfinite(pop)) or np.any(pop <= 0):
        raise ValueError(f"população IBGE ausente/zero em {region}/{sex}/{year}")
    mx_total = expected / pop

    observed = (cc.groupby(["idade_inicio", "causa"])["obitos"].sum()
                .unstack("causa", fill_value=0)
                .reindex(index=AGE_STARTS, columns=CAUSES, fill_value=0.0)
                .to_numpy(float))
    totals = observed.sum(axis=1)
    if np.any(totals <= 0):
        missing = AGE_STARTS[totals <= 0].tolist()
        raise ValueError(f"sem óbitos observados em {region}/{sex}/{year}, idades {missing}; não imputado")
    shares = observed / totals[:, None]
    return (mx_total[:, None] * shares).T.reshape(-1), mx_total


def _measure(measure_name: str):
    def f(flat: np.ndarray) -> float:
        matrix = np.asarray(flat, dtype=float).reshape(len(CAUSES), len(AGE_STARTS))
        return life_table_measures(matrix.sum(axis=0))[measure_name]
    return f


def _table_rows(result, cmat, region, sex, measure_name, rows_table2, rows_table3, rows_supp_external):
    by_cause = cmat.sum(axis=1)
    grouped = {}
    for cause, value in zip(CAUSES, by_cause):
        group = "causas_externas" if cause in {"agressoes", "transporte", "externas_demais"} else cause
        grouped[group] = grouped.get(group, 0.0) + float(value)

    if measure_name == "e0":
        for group, value in grouped.items():
            rows_table2.append({"regiao": region, "sexo": sex, "grupo": group,
                                "contribuicao_anos": value})
        rows_table2.append({"regiao": region, "sexo": sex, "grupo": "todas_as_causas",
                            "contribuicao_anos": result.observed_change})
        if sex == "homens" and region != "Brasil":
            ext = {cause: float(by_cause[CAUSES.index(cause)])
                   for cause in ("agressoes", "transporte", "externas_demais")}
            rows_supp_external.append({
                "regiao": region, **ext,
                "causas_externas": sum(ext.values()),
                "mudanca_total_e0": result.observed_change,
                "erro_fechamento": result.closure_error,
            })
    else:
        for group, value in grouped.items():
            rows_table3.append({"regiao": region, "sexo": sex, "grupo": group,
                                "contribuicao_anos": value})
        rows_table3.append({"regiao": region, "sexo": sex, "grupo": "todas_as_causas",
                            "contribuicao_anos": result.observed_change})



def _write_markdown_table2(df: pd.DataFrame):
    md = ["# Tabela 2 — contribuição dos grupos de causas para a variação de e₀",
          "", "Valores em anos; 2008–2018; revisão 2024 do IBGE.", "",
          "| Sexo | Grupo de causas | " + " | ".join(REGIONS) + " |",
          "|---|---|" + "---:|" * len(REGIONS)]
    for sex in SEXES:
        part = df[df["sexo"] == sex]
        for group in TABLE2_GROUPS:
            vals = []
            for region in REGIONS:
                found = part[(part["regiao"] == region) & (part["grupo"] == group)]
                vals.append("—" if found.empty else f"{float(found.iloc[0]['contribuicao_anos']):+.4f}")
            md.append(f"| {sex} | {CAUSE_LABELS[group]} | " + " | ".join(vals) + " |")
    (OUT / "TABELA2_HORIUCI.md").write_text("\n".join(md), encoding="utf-8")


def _write_markdown_table3(df: pd.DataFrame):
    md = ["# Tabela 3 — contribuição dos grupos de causas para a variação de e†",
          "", "Valores em anos; 2008–2018; revisão 2024 do IBGE.", "",
          "| Sexo | Grupo de causas | " + " | ".join(REGIONS) + " |",
          "|---|---|" + "---:|" * len(REGIONS)]
    for sex in SEXES:
        part = df[df["sexo"] == sex]
        for group in TABLE2_GROUPS:
            vals = []
            for region in REGIONS:
                found = part[(part["regiao"] == region) & (part["grupo"] == group)]
                vals.append("—" if found.empty else f"{float(found.iloc[0]['contribuicao_anos']):+.4f}")
            md.append(f"| {sex} | {CAUSE_LABELS[group]} | " + " | ".join(vals) + " |")
    (OUT / "TABELA3_HORIUCI.md").write_text("\n".join(md), encoding="utf-8")



def _write_markdown_supp_external(df: pd.DataFrame):
    md = ["# Tabela suplementar — decomposição das causas externas na variação de e₀ dos homens",
          "", "Valores em anos; 2008–2018; revisão 2024 do IBGE.", "",
          "| Região | Agressões | Transporte | Demais externas | Causas externas | Mudança total de e₀ | Erro de fechamento |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for row in df.to_dict("records"):
        md.append("| {regiao} | {agressoes:+.4f} | {transporte:+.4f} | {externas_demais:+.4f} | "
                   "{causas_externas:+.4f} | {mudanca_total_e0:+.4f} | {erro_fechamento:+.2e} |".format(**row))
    (OUT / "TABELA_SUPLEMENTAR_EXTERNAS_HOMENS_E0.md").write_text("\n".join(md), encoding="utf-8")



def run() -> None:
    rates, causes = _load_inputs()
    OUT.mkdir(exist_ok=True)
    rows_age_cause, rows_audit = [], []
    rows_table2, rows_table3, rows_supp_external, endpoint_rows = [], [], [], []

    for region in REGIONS:
        for sex in SEXES:
            x0, mx0 = _aggregate_region(rates, causes, region, sex, 2008)
            x1, mx1 = _aggregate_region(rates, causes, region, sex, 2018)
            for measure_name in ("e0", "e_dagger"):
                result = horiuchi_decompose(x0, x1, _measure(measure_name), steps=STEPS)
                cmat = result.contributions.reshape(len(CAUSES), len(AGE_STARTS))
                for ci, cause in enumerate(CAUSES):
                    for ai, age in enumerate(AGE_STARTS):
                        rows_age_cause.append({
                            "regiao": region, "sexo": sex, "medida": measure_name,
                            "causa": cause, "idade_inicio": int(age),
                            "contribuicao_anos": float(cmat[ci, ai]), "passos": STEPS,
                        })
                rows_audit.append({
                    "regiao": region, "sexo": sex, "medida": measure_name,
                    "valor_2008": result.start_value, "valor_2018": result.end_value,
                    "mudanca_observada": result.observed_change,
                    "soma_contribuicoes": result.sum_contributions,
                    "erro_fechamento": result.closure_error, "passos": STEPS,
                })
                endpoint_rows.extend([
                    {"regiao": region, "sexo": sex, "ano": 2008, **life_table_measures(mx0)},
                    {"regiao": region, "sexo": sex, "ano": 2018, **life_table_measures(mx1)},
                ])
                _table_rows(result, cmat, region, sex, measure_name,
                            rows_table2, rows_table3, rows_supp_external)

    age_df = pd.DataFrame(rows_age_cause)
    audit_df = pd.DataFrame(rows_audit)
    table2_df = (pd.DataFrame(rows_table2)
                 .groupby(["regiao", "sexo", "grupo"], as_index=False)["contribuicao_anos"].sum())
    table3_df = pd.DataFrame(rows_table3)
    supp_external_df = pd.DataFrame(rows_supp_external)
    endpoint_df = pd.DataFrame(endpoint_rows).drop_duplicates()

    age_df.to_csv(OUT / "CONTRIBUICOES_HORIUCI_IDADE_CAUSA.csv", sep=";", index=False, float_format="%.12f")
    audit_df.to_csv(OUT / "AUDITORIA_FECHAMENTO_HORIUCI.csv", sep=";", index=False, float_format="%.12f")
    table2_df.to_csv(OUT / "TABELA2_HORIUCI_E0.csv", sep=";", index=False, float_format="%.12f")
    table3_df.to_csv(OUT / "TABELA3_HORIUCI_EDAGGER.csv", sep=";", index=False, float_format="%.12f")
    supp_external_df.to_csv(OUT / "TABELA_SUPLEMENTAR_EXTERNAS_HOMENS_E0.csv", sep=";", index=False, float_format="%.12f")
    endpoint_df.to_csv(OUT / "MEDIDAS_ENDPOINTES_2008_2018.csv", sep=";", index=False, float_format="%.12f")

    _write_markdown_table2(table2_df)
    _write_markdown_table3(table3_df)
    _write_markdown_supp_external(supp_external_df)

    # Arquivos com os nomes esperados pelo montador do manuscrito.
    (ROOT / "tab2.md").write_text((OUT / "TABELA2_HORIUCI.md").read_text(encoding="utf-8"), encoding="utf-8")
    (ROOT / "tab3.md").write_text((OUT / "TABELA3_HORIUCI.md").read_text(encoding="utf-8"), encoding="utf-8")

    print(f"Arquivos gravados em: {OUT}")
    print("Maior erro absoluto de fechamento:", f"{audit_df['erro_fechamento'].abs().max():.12g}")
    print("Linhas de contribuições idade x causa:", len(age_df))


if __name__ == "__main__":
    run()
