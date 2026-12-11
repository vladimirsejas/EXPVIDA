"""Compare Horiuchi-Wilmoth-Pletcher with exact grouped Shapley attributions.

Horiuchi remains the primary method. Shapley is an order-averaged sensitivity
analysis over the same age-specific cause-rate endpoints; for e0, nAx is an
additional factor and is never assigned to a cause.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import gerar_tabelas_artigo2_horiuchi as hp
from shapley_decomposition import shapley_decompose


OUT = hp.OUT / "COMPARACAO_HORIUCI_SHAPLEY.csv"
CAUSE_TO_GROUP = {
    "infecciosas_gravidez": "infecciosas_gravidez",
    "perinatais": "perinatais",
    "circulatorias": "circulatorias",
    "digestivas": "digestivas",
    "endocrinas": "endocrinas",
    "agressoes": "causas_externas",
    "transporte": "causas_externas",
    "externas_demais": "causas_externas",
    "neoplasias": "neoplasias",
    "respiratorias": "respiratorias",
    "mal_definidas": "mal_definidas",
    "outras": "outras",
    "sem_causa": "sem_causa",
}


def _groups_for_causes(include_ax: bool) -> list[np.ndarray]:
    n_age = len(hp.AGE_STARTS)
    groups = []
    for group in hp.CAUSE_GROUPS:
        indices = []
        for cause_index, cause in enumerate(hp.CAUSES):
            if CAUSE_TO_GROUP[cause] == group:
                indices.extend(range(cause_index * n_age, (cause_index + 1) * n_age))
        groups.append(np.asarray(indices, dtype=int))
    if include_ax:
        n_rate = len(hp.CAUSES) * n_age
        groups.append(np.arange(n_rate, n_rate + len(hp.AGE_STARTS) - 1, dtype=int))
    return groups


def run() -> pd.DataFrame:
    rates, causes, ax_df, _ = hp._load_inputs()
    table2 = pd.read_csv(hp.OUT / "TABELA2_HORIUCI_E0.csv", sep=";")
    table3 = pd.read_csv(hp.OUT / "TABELA3_HORIUCI_EDAGGER.csv", sep=";")
    rows = []
    max_closure = 0.0

    for region in hp.REGIONS:
        for sex in hp.SEXES:
            r0, _ = hp._aggregate_region(rates, causes, region, sex, 2008)
            r1, _ = hp._aggregate_region(rates, causes, region, sex, 2018)
            ax0 = hp._ax_vector(ax_df, region, sex, 2008)
            ax1 = hp._ax_vector(ax_df, region, sex, 2018)

            x0_e0 = np.concatenate([r0, ax0])
            x1_e0 = np.concatenate([r1, ax1])
            s0 = shapley_decompose(x0_e0, x1_e0, hp._measure_e0, _groups_for_causes(True))
            max_closure = max(max_closure, abs(s0.closure_error))
            for group, value in zip(hp.TABLE2_GROUPS[:-1], s0.contributions):
                old = table2[(table2.regiao == region) & (table2.sexo == sex) & (table2.grupo == group)]
                h = float(old.iloc[0].contribuicao_anos) if len(old) else 0.0
                rows.append({"medida": "e0", "regiao": region, "sexo": sex, "grupo": group,
                             "horiuchi": h, "shapley": float(value), "diferenca": float(value) - h,
                             "fechamento_shapley": s0.closure_error,
                             "coalicoes": s0.coalitions_evaluated})

            s1 = shapley_decompose(r0, r1, hp._measure_edagger, _groups_for_causes(False))
            max_closure = max(max_closure, abs(s1.closure_error))
            for group, value in zip(hp.CAUSE_GROUPS, s1.contributions):
                old = table3[(table3.regiao == region) & (table3.sexo == sex) & (table3.grupo == group)]
                h = float(old.iloc[0].contribuicao_anos) if len(old) else 0.0
                rows.append({"medida": "e_dagger", "regiao": region, "sexo": sex, "grupo": group,
                             "horiuchi": h, "shapley": float(value), "diferenca": float(value) - h,
                             "fechamento_shapley": s1.closure_error,
                             "coalicoes": s1.coalitions_evaluated})

    result = pd.DataFrame(rows)
    if max_closure > 1e-8:
        raise ValueError(f"Fechamento Shapley excede tolerância: {max_closure:.3e}")
    result.to_csv(OUT, sep=";", index=False, float_format="%.12f")
    print("Comparação Horiuchi vs Shapley:", OUT)
    print("Linhas:", len(result), "maior erro fechamento Shapley:", f"{max_closure:.3e}")
    print("Maior diferença absoluta entre métodos:", f"{result.diferenca.abs().max():.6f}")
    print(result.sort_values("diferenca", key=lambda x: x.abs(), ascending=False).head(12).to_string(index=False))
    return result


if __name__ == "__main__":
    run()
