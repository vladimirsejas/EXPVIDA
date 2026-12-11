import pytest

from extrair_sim_causas_horiuchi import age_group_from_sim, classify_cause, is_non_fetal, redistribute_counts


def test_redistribution_preserves_total_and_known_cells():
    valid = {
        ("1", 0, "outras"): 80, ("2", 0, "outras"): 20,
        ("1", 5, "circulatorias"): 30, ("2", 5, "circulatorias"): 70,
    }
    out = redistribute_counts(
        valid,
        {(0, "outras"): 10},
        {("1", "circulatorias"): 5},
        {"outras": 5},
    )
    assert sum(out.values()) == pytest.approx(220)
    assert out[("1", 0, "outras")] >= 80
    assert out[("2", 0, "outras")] >= 20


def test_sim_age_codes_map_to_five_year_groups():
    assert age_group_from_sim(b"000") is None
    assert age_group_from_sim(b"001") == 0
    assert age_group_from_sim(b"103") == 0
    assert age_group_from_sim(b"204") == 0
    assert age_group_from_sim(b"305") == 0
    assert age_group_from_sim(b"400") == 0
    assert age_group_from_sim(b"401") == 1
    assert age_group_from_sim(b"405") == 5
    assert age_group_from_sim(b"480") == 80
    assert age_group_from_sim(b"485") == 85
    assert age_group_from_sim(b"490") == 90
    assert age_group_from_sim(b"999") is None


def test_missing_or_invalid_basic_cause_is_separate():
    assert classify_cause(b"") == "sem_causa"
    assert classify_cause(b"???") == "sem_causa"
    assert classify_cause(b"R99") == "mal_definidas"
    assert classify_cause(b"X85") == "agressoes"



def test_only_non_fetal_deaths_are_used():
    assert is_non_fetal(b"2")
    assert not is_non_fetal(b"1")
    assert not is_non_fetal(b"")
