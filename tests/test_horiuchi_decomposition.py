import numpy as np
import pytest

from horiuchi_decomposition import horiuchi_decompose


def test_linear_function_closes_exactly():
    x0 = np.array([0.01, 0.02, 0.03])
    x1 = np.array([0.02, 0.01, 0.04])
    weights = np.array([2.0, -3.0, 0.5])
    result = horiuchi_decompose(x0, x1, lambda x: float(weights @ x), steps=50)
    np.testing.assert_allclose(result.contributions, weights * (x1 - x0), atol=1e-12)
    assert abs(result.closure_error) < 1e-12


def test_quadratic_with_interaction_closes():
    x0 = np.array([0.01, 0.02, 0.03])
    x1 = np.array([0.04, 0.015, 0.05])
    def f(x):
        return float(np.sum(x * x) + 2.0 * x[0] * x[1] + 0.7 * x[1] * x[2])
    result = horiuchi_decompose(x0, x1, f, steps=50)
    assert abs(result.closure_error) < 1e-10


def test_unchanged_components_receive_zero():
    x0 = np.array([0.01, 0.02, 0.03])
    x1 = np.array([0.02, 0.02, 0.01])
    result = horiuchi_decompose(x0, x1, lambda x: float(np.sum(x ** 2)), steps=50)
    assert result.contributions[1] == 0.0


def test_life_table_e0_and_edagger_close_with_fifty_steps():
    from life_table_measures import AGE_LABELS, life_table_measures
    n_age, n_cause = len(AGE_LABELS), 4
    x0 = np.tile(np.linspace(0.0002, 0.08, n_age), n_cause) * 0.25
    x1 = x0.copy()
    x1[:n_age] *= 1.25
    x1[n_age:2*n_age] *= 0.80
    x1[2*n_age:3*n_age] *= 1.10
    for name in ("e0", "e_dagger"):
        def measure(flat):
            return life_table_measures(np.asarray(flat).reshape(n_cause, n_age).sum(axis=0))[name]
        result = horiuchi_decompose(x0, x1, measure, steps=50)
        assert abs(result.closure_error) < 1e-4


@pytest.mark.parametrize("bad_steps", [0, -1, 1.5])
def test_invalid_steps_fail(bad_steps):
    with pytest.raises(ValueError):
        horiuchi_decompose(np.array([0.1]), np.array([0.2]), lambda x: float(x.sum()), steps=bad_steps)


def test_negative_rates_fail():
    with pytest.raises(ValueError):
        horiuchi_decompose(np.array([-0.1]), np.array([0.2]), lambda x: float(x.sum()))



def test_fifty_steps_are_stable_against_two_hundred_for_life_table_measures():
    from life_table_measures import AGE_LABELS, AGE_WIDTHS, life_table_e0_with_ax, life_table_measures

    n_age, n_cause = len(AGE_LABELS), 4
    x0 = np.tile(np.linspace(0.0002, 0.08, n_age), n_cause) * 0.25
    x1 = x0.copy()
    x1[:n_age] *= 1.25
    x1[n_age:2*n_age] *= 0.80
    x1[2*n_age:3*n_age] *= 1.10
    ax = AGE_WIDTHS[:-1] / 2

    def measure_e0(flat):
        rates = np.asarray(flat).reshape(n_cause, n_age).sum(axis=0)
        return life_table_e0_with_ax(rates, ax)

    def measure_ed(flat):
        rates = np.asarray(flat).reshape(n_cause, n_age).sum(axis=0)
        return life_table_measures(rates)["e_dagger"]

    for measure in (measure_e0, measure_ed):
        r50 = horiuchi_decompose(x0, x1, measure, steps=50)
        r200 = horiuchi_decompose(x0, x1, measure, steps=200)
        assert abs(r50.closure_error) < 1e-4
        assert abs(r200.closure_error) < 1e-4
        np.testing.assert_allclose(r50.contributions, r200.contributions, atol=1e-4, rtol=1e-5)
