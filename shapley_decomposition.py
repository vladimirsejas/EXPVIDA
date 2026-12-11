"""Exact Shapley decomposition for grouped mortality-cause contributions.

This is a robustness comparator to the primary Horiuchi-Wilmoth-Pletcher
continuous-change decomposition. Each factor is a complete group of
age-specific cause rates; nAx is an additional factor for e0.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import factorial
from typing import Callable, Sequence

import numpy as np


@dataclass(frozen=True)
class ShapleyResult:
    contributions: np.ndarray
    start_value: float
    end_value: float
    observed_change: float
    sum_contributions: float
    closure_error: float
    coalitions_evaluated: int


def shapley_decompose(
    x_start: np.ndarray,
    x_end: np.ndarray,
    measure: Callable[[np.ndarray], float],
    groups: Sequence[Sequence[int]],
) -> ShapleyResult:
    """Exact Shapley values for a partition of vector coordinates.

    Each group is switched jointly from its start to end values. The
    contribution averages the marginal effect over every possible ordering
    of the groups, avoiding dependence on an arbitrary replacement order.
    """
    a = np.asarray(x_start, dtype=float)
    b = np.asarray(x_end, dtype=float)
    if a.ndim != 1 or a.shape != b.shape or a.size == 0:
        raise ValueError("x_start e x_end devem ser vetores 1D não vazios de mesmo tamanho")
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("os vetores devem conter apenas valores finitos")
    if np.any(a < 0) or np.any(b < 0):
        raise ValueError("as taxas não podem ser negativas")
    if not groups:
        raise ValueError("ao menos um grupo é necessário")

    normalised = [np.asarray(g, dtype=int) for g in groups]
    if any(g.ndim != 1 or g.size == 0 for g in normalised):
        raise ValueError("cada grupo deve conter índices")
    flat = np.concatenate(normalised)
    if np.any(flat < 0) or np.any(flat >= a.size):
        raise ValueError("índice de grupo fora do vetor")
    if len(np.unique(flat)) != flat.size or set(flat.tolist()) != set(range(a.size)):
        raise ValueError("os grupos devem formar uma partição exata do vetor")

    n = len(normalised)
    n_masks = 1 << n
    values = np.empty(n_masks, dtype=float)
    for mask in range(n_masks):
        x = a.copy()
        for i, indices in enumerate(normalised):
            if mask & (1 << i):
                x[indices] = b[indices]
        value = float(measure(x))
        if not np.isfinite(value):
            raise ValueError("a medida retornou valor não finito")
        values[mask] = value

    contributions = np.zeros(n, dtype=float)
    denominator = float(factorial(n))
    for i in range(n):
        bit = 1 << i
        for mask in range(n_masks):
            if mask & bit:
                continue
            size = mask.bit_count()
            weight = factorial(size) * factorial(n - size - 1) / denominator
            contributions[i] += weight * (values[mask | bit] - values[mask])

    observed = float(values[-1] - values[0])
    summed = float(contributions.sum())
    return ShapleyResult(
        contributions=contributions,
        start_value=float(values[0]),
        end_value=float(values[-1]),
        observed_change=observed,
        sum_contributions=summed,
        closure_error=summed - observed,
        coalitions_evaluated=n_masks,
    )
