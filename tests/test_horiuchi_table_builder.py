import pandas as pd
import pytest

from gerar_tabelas_artigo2_horiuchi import CAUSES, UF_REGION, _aggregate_region
from life_table_measures import AGE_STARTS


def test_regional_rates_are_population_weighted():
    rates_rows, cause_rows = [], []
    for uf, pop, mx in [("SP", 100.0, 0.01), ("RJ", 300.0, 0.02)]:
        for age in AGE_STARTS:
            rates_rows.append({
                "uf": uf, "regiao": UF_REGION[uf], "sexo": "homens", "ano": 2008,
                "idade_inicio": int(age), "mx": mx, "pop": pop,
            })
            for cause in CAUSES:
                cause_rows.append({
                    "uf": uf, "regiao": UF_REGION[uf], "sexo": "homens", "ano": 2008,
                    "idade_inicio": int(age), "causa": cause,
                    "obitos": 1 if cause == "outras" else 0,
                })
    rates, causes = pd.DataFrame(rates_rows), pd.DataFrame(cause_rows)
    vector, mx_total = _aggregate_region(rates, causes, "Sudeste", "homens", 2008)
    assert mx_total[0] == pytest.approx((100 * 0.01 + 300 * 0.02) / 400)
    assert vector.reshape(len(CAUSES), len(AGE_STARTS)).sum(axis=0)[0] == pytest.approx(mx_total[0])
