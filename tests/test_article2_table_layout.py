import numpy as np

from gerar_tabelas_artigo2_horiuchi import CAUSES, AGE_STARTS, _table_rows


def _matrix():
    return np.arange(1, len(CAUSES) * len(AGE_STARTS) + 1, dtype=float).reshape(
        len(CAUSES), len(AGE_STARTS)
    ) / 10000.0


def test_table2_is_e0_and_external_split_is_supplement():
    rows2, rows3, supp = [], [], []
    matrix = _matrix()
    class Result:
        observed_change = 1.25
        closure_error = 1e-8

    _table_rows(Result(), matrix, "Sul", "homens", "e0", rows2, rows3, supp)

    assert rows2
    assert any(r["grupo"] == "todas_as_causas" and r["contribuicao_anos"] == 1.25 for r in rows2)
    assert rows3 == []
    assert len(supp) == 1
    assert set(("agressoes", "transporte", "externas_demais")).issubset(supp[0])


def test_table3_is_edagger_for_both_sexes_and_regions():
    rows2, rows3, supp = [], [], []
    matrix = _matrix()
    class Result:
        observed_change = -0.75
        closure_error = -1e-8

    _table_rows(Result(), matrix, "Nordeste", "mulheres", "e_dagger", rows2, rows3, supp)

    assert rows2 == []
    assert supp == []
    assert rows3
    assert any(r["grupo"] == "todas_as_causas" and r["contribuicao_anos"] == -0.75 for r in rows3)
    assert all(r["sexo"] == "mulheres" and r["regiao"] == "Nordeste" for r in rows3)
