import numpy as np
import pytest

from life_table_measures import AGE_LABELS, life_table_e0_with_ax, life_table_measures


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


def test_age_structure_has_twenty_groups_and_open_90_plus():
    assert len(AGE_LABELS) == 20
    assert AGE_LABELS[0] == "0"
    assert AGE_LABELS[-1] == "90+"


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

def test_e0_with_nmx_nax_reproduces_ibge_2024_brazil_men_2008():
    mx = np.array([
        0.018881397414699, 0.00072994793122557, 0.000345273468080037,
        0.000440687794210159, 0.00188738881321826, 0.0028100261459071,
        0.00284335793844081, 0.00305838935226016, 0.00363637129784429,
        0.00475711451252659, 0.00643373122694438, 0.00918115296341299,
        0.0127264047231215, 0.0179912799430533, 0.0269663390047275,
        0.0380389357716761, 0.0595610333626787, 0.0932517952020356,
        0.138258100486046, 0.207490880490352,
    ])
    ax = np.array([
        0.0958728793510851, 1.59704887300062, 2.38861477470138,
        2.85295956883307, 2.88202885492714, 2.57951899405222,
        2.51172105305001, 2.54487847255968, 2.58445607389314,
        2.60895775431921, 2.62357795625708, 2.6229818257181,
        2.61363965703857, 2.61895784127184, 2.59980409953619,
        2.58583808649967, 2.56272556572539, 2.4811672337674,
        2.3785839738678,
    ])
    assert life_table_e0_with_ax(mx, ax) == pytest.approx(70.2593999979259, abs=1e-8)
