import numpy as np
import pytest

from life_table_measures import AGE_LABELS, life_table_measures


def test_constant_force_gives_same_e0_and_edagger():
    force = 0.02
    result = life_table_measures(np.full(len(AGE_LABELS), force))
    assert result["e0"] == pytest.approx(1 / force, rel=1e-10)
    assert result["e_dagger"] == pytest.approx(1 / force, rel=1e-10)


def test_lower_rates_increase_both_measures():
    a = life_table_measures(np.full(len(AGE_LABELS), 0.03))
    b = life_table_measures(np.full(len(AGE_LABELS), 0.02))
    assert b["e0"] > a["e0"]
    assert b["e_dagger"] > a["e_dagger"]


def test_age_structure_has_eighteen_groups_and_open_80_plus():
    assert len(AGE_LABELS) == 18
    assert AGE_LABELS[0] == "0"
    assert AGE_LABELS[-1] == "80+"


def test_invalid_rates_fail():
    with pytest.raises(ValueError):
        life_table_measures(np.zeros(19))
    bad = np.ones(20)
    bad[0] = -0.1
    with pytest.raises(ValueError):
        life_table_measures(bad)
    bad = np.ones(20)
    bad[-1] = 0
    with pytest.raises(ValueError):
        life_table_measures(bad)
