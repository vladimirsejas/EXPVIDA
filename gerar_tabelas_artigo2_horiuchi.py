"""Gera as decomposições Horiuchi do Artigo 2 a partir de bases anuais auditáveis.

Tabela 2: e0, com nMx por causa e nAx do IBGE como componente separado.
Tabela 3: e†, com interpolação exponencial por faixa etária.

Entradas:
  IBGE2024_TAXAS_POPULACAO_2008_2018.csv
  IBGE2024_AX_2008_2018.csv
  IBGE2024_E0_2008_2018.csv
  SIM_CAUSAS_2008_2018.csv
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

from horiuchi_decomposition import horiuchi_decompose
from life_table_measures import (
    AGE_STARTS, life_table_e0_with_ax, life_table_measures,
)

ROOT = Path(__file__).resolve().parent
INPUT_RATES = ROOT / "IBGE2024_TAXAS_POPULACAO_2008_2018.csv"
INPUT_AX = ROOT / "IBGE2024_AX_2008_2018.csv"
INPUT_E0 = ROOT / "IBGE2024_E0_2008_2018.csv"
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
CAUSE_GROUPS = [
    "infecciosas_gravidez", "perinatais", "circulatorias", "digestivas", "endocrinas",
    "causas_externas", "neoplasias", "respiratorias", "mal_definidas", "outras", "sem_causa",
]
TABLE2_GROUPS = CAUSE_GROUPS + ["parametro_nAx", "todas_as_causas"]
TABLE3_GROUPS = CAUSE_GROUPS + ["todas_as_causas"]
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
    "parametro_nAx": "Mudança dos parâmetros intrafaixa da tábua (nAx)",
    "todas_as_causas": "Mudança total de e₀",
}


def _normalise_sex(value: object) -> str:
    key = str(value).strip().lower()
    if key not in SEX_CODE:
        raise ValueError(f"sexo inválido: {value!r}")
    return SEX_CODE[key]


def _load_inputs():
    required_files = (INPUT_RATES, INPUT_AX, INPUT_E0, INPUT_CAUSES)
    missing_files = [p.name for p in required_files if not p.exists()]
    if missing_files:
        raise FileNotFoundError("Faltam entradas: " + ", ".join(missing_files))
    rates = pd.read_csv(INPUT_RATES, sep=";", dtype={"uf": str, "sexo": str})
    ax = pd.read_csv(INPUT_AX, sep=";", dtype={"regiao": str, "sexo": str})
    e0 = pd.read_csv(INPUT_E0, sep=";", dtype={"regiao": str, "sexo": str})
    causes = pd.read_csv(INPUT_CAUSES, sep=";", dtype={"uf": str, "sexo": str, "causa": str})

    required_r = {"uf", "sexo", "idade_inicio", "ano", "mx", "pop"}
    required_ax = {"regiao", "sexo", "ano", "idade_inicio", "ax"}
    required_e0 = {"regiao", "sexo", "ano", "e0_ibge"}
    required_c = {"uf", "ano", "sexo", "idade_inicio", "causa", "obitos"}
    for frame, required, name in (
        (rates, required_r, INPUT_RATES.name), (ax, required_ax, INPUT_AX.name),
        (e0, required_e0, INPUT_E0.name), (causes, required_c, INPUT_CAUSES.name),
    ):
        if not required.issubset(frame.columns):
            raise ValueError(f"Colunas ausentes em {name}: {sorted(required - set(frame.columns))}")

    rates["sexo"] = rates["sexo"].map(_normalise_sex)
    ax["sexo"] = ax["sexo"].map(_normalise_sex)
    e0["sexo"] = e0["sexo"].map(_normalise_sex)
    causes["sexo"] = causes["sexo"].map(_normalise_sex)
    for frame, cols in (
        (rates, ["idade_inicio", "ano", "mx", "pop"]),
        (ax, ["idade_inicio", "ano", "ax"]),
        (e0, ["ano", "e0_ibge"]),
        (causes, ["idade_inicio", "ano", "obitos"]),
    ):
        for col in cols:
            frame[col] = pd.to_numeric(frame[col], errors="raise")
    for frame in (rates, ax, e0, causes):
        if "idade_inicio" in frame:
            frame["idade_inicio"] = frame["idade_inicio"].astype(int)
        frame["ano"] = frame["ano"].astype(int)

    rates["regiao"] = rates["uf"].map(UF_REGION)
    causes["regiao"] = causes["uf"].map(UF_REGION)
    if rates["regiao"].isna().any() or causes["regiao"].isna().any():
        raise ValueError("há UF sem correspondência de Grande Região")
    for frame, name in ((rates, "taxas"), (causes, "SIM")):
        if set(frame["ano"].unique()) != {2008, 2018}:
            raise ValueError(f"{name}: as entradas devem conter somente 2008 e 2018")
        if set(frame["idade_inicio"].unique()) != set(int(x) for x in AGE_STARTS):
            raise ValueError(f"{name}: faixas etárias incompatíveis com {list(AGE_STARTS)}")
    if set(ax["ano"].unique()) != {2008, 2018} or set(e0["ano"].unique()) != {2008, 2018}:
        raise ValueError("nAx/e0 devem conter somente 2008 e 2018")
    if (rates["mx"] < 0).any() or (rates["pop"] <= 0).any() or (causes["obitos"] < 0).any():
        raise ValueError("mx e obitos devem ser não negativos; pop deve ser positiva")
    if (ax["ax"] < 0).any() or not np.isfinite(ax["ax"]).all():
        raise ValueError("nAx inválido")
    if (e0["e0_ibge"] <= 0).any():
        raise ValueError("e0 oficial IBGE inválido")
    unknown_causes = set(causes["causa"].unique()) - set(CAUSES)
    if unknown_causes:
        raise ValueError(f"grupos de causa desconhecidos: {sorted(unknown_causes)}")

    expected_ax_ages = set(int(x) for x in AGE_STARTS[:-1])
    ax_counts = ax.groupby(["regiao", "sexo", "ano"])["idade_inicio"].agg(lambda x: set(x))
    bad_ax = ax_counts[ax_counts.map(lambda x: x != expected_ax_ages)]
    if not bad_ax.empty:
        raise ValueError(f"nAx incompleto: {bad_ax.index.tolist()[:5]}")
    if len(e0) != len(REGIONS) * len(SEXES) * 2:
        raise ValueError("cobertura incompleta dos endpoints e0 IBGE")
    return rates, causes, ax, e0


def _aggregate_region(rates, causes, region, sex, year):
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
    matrix = mx_total[:, None] * shares
    return matrix.T.reshape(-1), mx_total


def _ax_vector(ax_df, region, sex, year):
    part = ax_df[(ax_df["regiao"] == region) & (ax_df["sexo"] == sex) & (ax_df["ano"] == year)]
    part = part.sort_values("idade_inicio")
    return part["ax"].to_numpy(float)


def _official_e0(e0_df, region, sex, year):
    part = e0_df[(e0_df["regiao"] == region) & (e0_df["sexo"] == sex) & (e0_df["ano"] == year)]
    if len(part) != 1:
        raise ValueError(f"endpoint e0 IBGE ausente/duplicado: {region}/{sex}/{year}")
    return float(part.iloc[0]["e0_ibge"])


def _measure_e0(flat):
    n_rate = len(CAUSES) * len(AGE_STARTS)
    matrix = np.asarray(flat[:n_rate], dtype=float).reshape(len(CAUSES), len(AGE_STARTS))
    ax = np.asarray(flat[n_rate:], dtype=float)
    return life_table_e0_with_ax(matrix.sum(axis=0), ax)


def _measure_edagger(flat):
    matrix = np.asarray(flat, dtype=float).reshape(len(CAUSES), len(AGE_STARTS))
    return life_table_measures(matrix.sum(axis=0))["e_dagger"]


def _group_cause_contributions(cmat):
    by_cause = cmat.sum(axis=1)
    grouped = {}
    for cause, value in zip(CAUSES, by_cause):
        if cause == "sem_causa" and abs(float(value)) < 1e-12:
            continue
        group = "causas_externas" if cause in {"agressoes", "transporte", "externas_demais"} else cause
        grouped[group] = grouped.get(group, 0.0) + float(value)
    return grouped, by_cause


def _append_age_rows(rows, region, sex, measure, cmat, ax_contrib=None):
    for ci, cause in enumerate(CAUSES):
        for ai, age in enumerate(AGE_STARTS):
            rows.append({
                "regiao": region, "sexo": sex, "medida": measure,
                "causa": cause, "idade_inicio": int(age),
                "contribuicao_anos": float(cmat[ci, ai]), "passos": STEPS,
            })
    if ax_contrib is not None:
        for age, value in zip(AGE_STARTS[:-1], ax_contrib):
            rows.append({
                "regiao": region, "sexo": sex, "medida": measure,
                "causa": "parametro_nAx", "idade_inicio": int(age),
                "contribuicao_anos": float(value), "passos": STEPS,
            })


def _append_table2_rows(rows, region, sex, grouped, ax_sum, total):
    for group, value in grouped.items():
        rows.append({"regiao": region, "sexo": sex, "grupo": group,
                     "contribuicao_anos": float(value)})
    rows.append({"regiao": region, "sexo": sex, "grupo": "parametro_nAx",
                 "contribuicao_anos": float(ax_sum)})
    rows.append({"regiao": region, "sexo": sex, "grupo": "todas_as_causas",
                 "contribuicao_anos": float(total)})


def _append_table3_rows(rows, region, sex, grouped, total):
    for group, value in grouped.items():
        rows.append({"regiao": region, "sexo": sex, "grupo": group,
                     "contribuicao_anos": float(value)})
    rows.append({"regiao": region, "sexo": sex, "grupo": "todas_as_causas",
                 "contribuicao_anos": float(total)})


def _fmt_pt(value, decimals=4):
    return f"{float(value):+.{decimals}f}".replace(".", ",")


def _write_markdown_table(df, groups, title, filename, measure):
    groups = [group for group in groups if group in set(df["grupo"].unique())]
    md = ["Valores em anos; 2008–2018; revisão 2024 do IBGE; decomposição de Horiuchi, Wilmoth e Pletcher (2008), com 50 passos.", "",
          "| Sexo | Grupo | " + " | ".join(REGIONS) + " |",
          "|---|---|" + "---:|" * len(REGIONS)]
    for sex in SEXES:
        part = df[df["sexo"] == sex]
        for group in groups:
            vals = []
            for region in REGIONS:
                found = part[(part["regiao"] == region) & (part["grupo"] == group)]
                vals.append("—" if found.empty else _fmt_pt(found.iloc[0]["contribuicao_anos"]))
            if group == "todas_as_causas":
                label = "Mudança total de e₀" if measure == "e0" else "Mudança total de e†"
            elif group == "parametro_nAx":
                label = "Parâmetros intrafaixa da tábua (nAx; componente não atribuível a causas)"
            else:
                label = CAUSE_LABELS[group]
            md.append(f"| {sex.capitalize()} | {label} | " + " | ".join(vals) + " |")
    md.append("")
    md.append("Fonte: Ministério da Saúde, Sistema de Informações sobre Mortalidade (SIM/DATASUS), 2008 e 2018; IBGE, Projeções da População, revisão 2024.")
    if measure == "e0":
        md.append("")
        md.append("Nota: a contribuição de nAx é apresentada separadamente por representar a mudança dos parâmetros de distribuição intrafaixa da tábua, e não uma causa de óbito. A soma das contribuições por causa e do componente nAx reproduz a mudança oficial de e₀ do IBGE, com erro inferior a 0,0001 ano.")
    else:
        md.append("")
        md.append("Nota: e† foi calculado como a integral da idade à morte ponderada pela distribuição de óbitos, com força de mortalidade constante em cada faixa e grupo aberto 90+. Contribuição negativa indica redução da dispersão. Os resultados devem ser comparados sob essa mesma convenção de cálculo.")
    (OUT / filename).write_text("\n".join(md), encoding="utf-8")


def _write_markdown_supp_external(df):
    md = ["# Tabela suplementar — decomposição das causas externas na variação de e₀ dos homens",
          "", f"Valores em anos; 2008–2018; decomposição de Horiuchi, Wilmoth e Pletcher (2008), com {STEPS} passos.", "",
          "| Região | Agressões | Transporte | Demais externas | Causas externas | Componente nAx | Mudança total de e₀ | Erro fechamento |",
          "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for row in df.to_dict("records"):
        md.append("| {regiao} | {agressoes} | {transporte} | {externas_demais} | "
                  "{causas_externas} | {parametro_nAx} | {mudanca_total_e0} | {erro_fechamento} |".format(
                      regiao=row["regiao"],
                      agressoes=_fmt_pt(row["agressoes"]),
                      transporte=_fmt_pt(row["transporte"]),
                      externas_demais=_fmt_pt(row["externas_demais"]),
                      causas_externas=_fmt_pt(row["causas_externas"]),
                      parametro_nAx=_fmt_pt(row["parametro_nAx"]),
                      mudanca_total_e0=_fmt_pt(row["mudanca_total_e0"]),
                      erro_fechamento=f'{row["erro_fechamento"]:+.2e}'.replace(".", ","),
                  ))
    md.extend(["", "Fonte: Ministério da Saúde, SIM/DATASUS, 2008 e 2018; IBGE, Projeções da População, revisão 2024.",
               "Nota: o componente nAx é exibido separadamente e não é atribuído às causas externas."])
    (OUT / "TABELA_SUPLEMENTAR_EXTERNAS_HOMENS_E0.md").write_text("\n".join(md), encoding="utf-8")


def run() -> None:
    rates, causes, ax_df, e0_df = _load_inputs()
    OUT.mkdir(exist_ok=True)
    rows_age_cause, rows_audit, endpoint_rows = [], [], []
    rows_table2, rows_table3, rows_supp_external = [], [], []
    n_rate = len(CAUSES) * len(AGE_STARTS)

    for region in REGIONS:
        for sex in SEXES:
            x0_rate, mx0 = _aggregate_region(rates, causes, region, sex, 2008)
            x1_rate, mx1 = _aggregate_region(rates, causes, region, sex, 2018)
            cmat0 = x0_rate.reshape(len(CAUSES), len(AGE_STARTS))
            cmat1 = x1_rate.reshape(len(CAUSES), len(AGE_STARTS))

            ax0 = _ax_vector(ax_df, region, sex, 2008)
            ax1 = _ax_vector(ax_df, region, sex, 2018)
            x0_e0 = np.concatenate([x0_rate, ax0])
            x1_e0 = np.concatenate([x1_rate, ax1])
            result_e0 = horiuchi_decompose(x0_e0, x1_e0, _measure_e0, steps=STEPS)
            cmat_e0 = result_e0.contributions[:n_rate].reshape(len(CAUSES), len(AGE_STARTS))
            ax_contrib = result_e0.contributions[n_rate:]
            ax_sum = float(ax_contrib.sum())
            official0 = _official_e0(e0_df, region, sex, 2008)
            official1 = _official_e0(e0_df, region, sex, 2018)
            model0 = _measure_e0(x0_e0)
            model1 = _measure_e0(x1_e0)
            if abs(model0 - official0) > 1e-8 or abs(model1 - official1) > 1e-8:
                raise ValueError(
                    f"e0 nMx/nAx não reproduz IBGE em {region}/{sex}: "
                    f"2008={model0-official0:.3e}; 2018={model1-official1:.3e}"
                )
            official_change = official1 - official0
            if abs(result_e0.observed_change - official_change) > 1e-8:
                raise ValueError(f"mudança e0 Horiuchi difere do IBGE em {region}/{sex}")
            grouped_e0, by_cause_e0 = _group_cause_contributions(cmat_e0)
            _append_table2_rows(rows_table2, region, sex, grouped_e0, ax_sum, official_change)
            _append_age_rows(rows_age_cause, region, sex, "e0", cmat_e0, ax_contrib)
            rows_audit.append({
                "regiao": region, "sexo": sex, "medida": "e0",
                "valor_2008": official0, "valor_2018": official1,
                "mudanca_observada": official_change,
                "soma_contribuicoes": result_e0.sum_contributions,
                "contribuicao_parametro_nAx": ax_sum,
                "erro_fechamento": result_e0.closure_error,
                "diferenca_endpoint_max": max(abs(model0-official0), abs(model1-official1)),
                "passos": STEPS,
            })
            endpoint_rows.extend([
                {"regiao": region, "sexo": sex, "ano": 2008, "medida": "e0",
                 "valor": official0, "valor_modelo": model0, "diferenca_IBGE": model0-official0},
                {"regiao": region, "sexo": sex, "ano": 2018, "medida": "e0",
                 "valor": official1, "valor_modelo": model1, "diferenca_IBGE": model1-official1},
            ])

            result_d = horiuchi_decompose(x0_rate, x1_rate, _measure_edagger, steps=STEPS)
            cmat_d = result_d.contributions.reshape(len(CAUSES), len(AGE_STARTS))
            grouped_d, _ = _group_cause_contributions(cmat_d)
            _append_table3_rows(rows_table3, region, sex, grouped_d, result_d.observed_change)
            _append_age_rows(rows_age_cause, region, sex, "e_dagger", cmat_d)
            rows_audit.append({
                "regiao": region, "sexo": sex, "medida": "e_dagger",
                "valor_2008": life_table_measures(mx0)["e_dagger"],
                "valor_2018": life_table_measures(mx1)["e_dagger"],
                "mudanca_observada": result_d.observed_change,
                "soma_contribuicoes": result_d.sum_contributions,
                "contribuicao_parametro_nAx": 0.0,
                "erro_fechamento": result_d.closure_error,
                "diferenca_endpoint_max": np.nan,
                "passos": STEPS,
            })
            endpoint_rows.extend([
                {"regiao": region, "sexo": sex, "ano": 2008, "medida": "e_dagger",
                 "valor": life_table_measures(mx0)["e_dagger"], "valor_modelo": life_table_measures(mx0)["e_dagger"],
                 "diferenca_IBGE": np.nan},
                {"regiao": region, "sexo": sex, "ano": 2018, "medida": "e_dagger",
                 "valor": life_table_measures(mx1)["e_dagger"], "valor_modelo": life_table_measures(mx1)["e_dagger"],
                 "diferenca_IBGE": np.nan},
            ])

            if sex == "homens" and region != "Brasil":
                rows_supp_external.append({
                    "regiao": region,
                    "agressoes": float(by_cause_e0[CAUSES.index("agressoes")]),
                    "transporte": float(by_cause_e0[CAUSES.index("transporte")]),
                    "externas_demais": float(by_cause_e0[CAUSES.index("externas_demais")]),
                    "causas_externas": float(sum(by_cause_e0[CAUSES.index(c)]
                                                for c in ("agressoes", "transporte", "externas_demais"))),
                    "parametro_nAx": ax_sum,
                    "mudanca_total_e0": official_change,
                    "erro_fechamento": result_e0.closure_error,
                })

    age_df = pd.DataFrame(rows_age_cause)
    audit_df = pd.DataFrame(rows_audit)
    table2_df = pd.DataFrame(rows_table2)
    table3_df = pd.DataFrame(rows_table3)
    supp_df = pd.DataFrame(rows_supp_external)
    endpoint_df = pd.DataFrame(endpoint_rows)

    max_closure = float(audit_df["erro_fechamento"].abs().max())
    if max_closure >= 1e-4:
        raise ValueError(f"Erro de fechamento Horiuchi excede 0,0001 ano: {max_closure:.12g}")

    age_df.to_csv(OUT / "CONTRIBUICOES_HORIUCI_IDADE_CAUSA.csv", sep=";", index=False, float_format="%.12f")
    audit_df.to_csv(OUT / "AUDITORIA_FECHAMENTO_HORIUCI.csv", sep=";", index=False, float_format="%.12f")
    table2_df.to_csv(OUT / "TABELA2_HORIUCI_E0.csv", sep=";", index=False, float_format="%.12f")
    table3_df.to_csv(OUT / "TABELA3_HORIUCI_EDAGGER.csv", sep=";", index=False, float_format="%.12f")
    supp_df.to_csv(OUT / "TABELA_SUPLEMENTAR_EXTERNAS_HOMENS_E0.csv", sep=";", index=False, float_format="%.12f")
    endpoint_df.to_csv(OUT / "MEDIDAS_ENDPOINTES_2008_2018.csv", sep=";", index=False, float_format="%.12f")

    _write_markdown_table(table2_df, TABLE2_GROUPS,
                          "# Tabela 2 — contribuição das causas e dos parâmetros nAx para a variação de e₀",
                          "TABELA2_HORIUCI.md", "e0")
    _write_markdown_table(table3_df, TABLE3_GROUPS,
                          "# Tabela 3 — contribuição dos grupos de causas para a variação de e†",
                          "TABELA3_HORIUCI.md", "e_dagger")
    _write_markdown_supp_external(supp_df)

    (ROOT / "tab2.md").write_text((OUT / "TABELA2_HORIUCI.md").read_text(encoding="utf-8"), encoding="utf-8")
    (ROOT / "tab3.md").write_text((OUT / "TABELA3_HORIUCI.md").read_text(encoding="utf-8"), encoding="utf-8")

    print(f"Arquivos gravados em: {OUT}")
    print("Maior erro absoluto de fechamento:", f"{audit_df['erro_fechamento'].abs().max():.12g}")
    print("Maior diferença endpoint e0 vs IBGE:", f"{audit_df[audit_df['medida']=='e0']['diferenca_endpoint_max'].max():.12g}")
    print("Linhas de contribuições idade x causa:", len(age_df))


if __name__ == "__main__":
    run()
