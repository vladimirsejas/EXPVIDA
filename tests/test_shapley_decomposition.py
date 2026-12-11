import numpy as np
import pytest

from shapley_decomposition import shapley_decompose


def test_additive_function_recovers_exact_group_effects():
    x0 = np.array([1.0, 2.0, 3.0, 4.0])
    x1 = np.array([2.0, 4.0, 2.0, 8.0])
    weights = np.array([2.0, 3.0, -1.0, 0.5])
    groups = [[0, 1], [2], [3]]
    result = shapley_decompose(x0, x1, lambda x: float(weights @ x), groups)
    expected = np.array([
        weights[:2] @ (x1[:2] - x0[:2]),
        weights[2] * (x1[2] - x0[2]),
        weights[3] * (x1[3] - x0[3]),
    ])
    np.testing.assert_allclose(result.contributions, expected, atol=1e-12)
    assert abs(result.closure_error) < 1e-12
    assert result.coalitions_evaluated == 8


def test_interaction_is_averaged_over_all_orders():
    x0 = np.array([0.0, 0.0])
    x1 = np.array([1.0, 1.0])
    result = shapley_decompose(x0, x1, lambda x: float(x[0] * x[1]), [[0], [1]])
    np.testing.assert_allclose(result.contributions, [0.5, 0.5], atol=1e-12)


def test_groups_must_partition_the_vector():
    with pytest.raises(ValueError):
        shapley_decompose(np.array([0.0, 0.0]), np.array([1.0, 1.0]),
                          lambda x: float(x.sum()), [[0], [0, 1]])


def test_negative_rates_fail():
    with pytest.raises(ValueError):
        shapley_decompose(np.array([-0.1]), np.array([0.2]), lambda x: float(x.sum()), [[0]])
