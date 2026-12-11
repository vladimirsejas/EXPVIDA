import numpy as np
import pytest

from gerar_tabelas_artigo2_horiuchi import (
    AGE_STARTS, CAUSES, _append_table2_rows, _append_table3_rows,
    _group_cause_contributions,
)


def test_table2_has_separate_nax_component_and_official_total():
    rows = []
    grouped = {
        "circulatorias": 0.42,
        "causas_externas": -0.08,
        "outras": 0.03,
    }
    _append_table2_rows(rows, "Sul", "homens", grouped, 0.0123, 2.66)
    by_group = {r["grupo"]: r["contribuicao_anos"] for r in rows}
    assert by_group["parametro_nAx"] == 0.0123
    assert by_group["todas_as_causas"] == 2.66
    assert sum(v for k, v in by_group.items() if k != "todas_as_causas") == pytest.approx(0.3823)


def test_table3_contains_cause_groups_and_total_without_nax():
    rows = []
    grouped = {"circulatorias": -0.12, "causas_externas": -0.08}
    _append_table3_rows(rows, "Nordeste", "mulheres", grouped, -0.76)
    by_group = {r["grupo"]: r["contribuicao_anos"] for r in rows}
    assert by_group["todas_as_causas"] == -0.76
    assert "parametro_nAx" not in by_group


def test_external_causes_are_aggregated_as_one_main_table_group():
    matrix = np.zeros((len(CAUSES), len(AGE_STARTS)))
    matrix[CAUSES.index("agressoes"), :] = 0.01
    matrix[CAUSES.index("transporte"), :] = 0.02
    matrix[CAUSES.index("externas_demais"), :] = 0.03
    grouped, by_cause = _group_cause_contributions(matrix)
    assert grouped["causas_externas"] == pytest.approx(20 * 0.06)
    assert by_cause[CAUSES.index("agressoes")] == pytest.approx(20 * 0.01)
