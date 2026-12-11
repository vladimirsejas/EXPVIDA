"""Horiuchi, Wilmoth & Pletcher (2008): continuous-change decomposition.

The input vector contains cause-by-age mortality rates at two endpoints.
A caller-supplied scalar measure maps each vector to e0, e-dagger, or another
life-table statistic. Contributions integrate partial derivatives along the
straight-line path between endpoint vectors using midpoint finite differences.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Callable
import numpy as np


@dataclass(frozen=True)
class HoriuchiResult:
    contributions: np.ndarray
    start_value: float
    end_value: float
    observed_change: float
    sum_contributions: float
    closure_error: float
    steps: int


def horiuchi_decompose(
    x_start: np.ndarray,
    x_end: np.ndarray,
    measure: Callable[[np.ndarray], float],
    steps: int = 50,
) -> HoriuchiResult:
    """Decompose measure(x_end)-measure(x_start) by vector component.

    For each of the equally spaced points along the linear path, the partial
    derivative for component i is approximated by a centered finite
    difference whose width is that component's increment for the path step.
    Contributions are summed over all steps. Unchanged components receive
    exactly zero contribution.
    """
    a = np.asarray(x_start, dtype=float)
    b = np.asarray(x_end, dtype=float)
    if a.shape != b.shape or a.ndim != 1:
        raise ValueError("x_start e x_end devem ser vetores 1D de mesmo tamanho")
    if a.size == 0:
        raise ValueError("vetor de taxas vazio")
    if not np.all(np.isfinite(a)) or not np.all(np.isfinite(b)):
        raise ValueError("as taxas devem ser finitas")
    if np.any(a < 0) or np.any(b < 0):
        raise ValueError("as taxas de mortalidade não podem ser negativas")
    if not isinstance(steps, int) or steps < 1:
        raise ValueError("steps deve ser inteiro positivo")

    f0 = float(measure(a.copy()))
    f1 = float(measure(b.copy()))
    if not np.isfinite(f0) or not np.isfinite(f1):
        raise ValueError("a medida retornou valor não finito nos extremos")

    delta = (b - a) / float(steps)
    active = np.flatnonzero(delta)
    contributions = np.zeros_like(a, dtype=float)

    for k in range(steps):
        midpoint = a + (k + 0.5) * delta
        for i in active:
            half = 0.5 * delta[i]
            plus = midpoint.copy()
            minus = midpoint.copy()
            plus[i] += half
            minus[i] -= half
            fp = float(measure(plus))
            fm = float(measure(minus))
            if not np.isfinite(fp) or not np.isfinite(fm):
                raise ValueError("a medida retornou valor não finito no caminho")
            contributions[i] += fp - fm

    observed = f1 - f0
    summed = float(contributions.sum())
    return HoriuchiResult(
        contributions=contributions,
        start_value=f0,
        end_value=f1,
        observed_change=observed,
        sum_contributions=summed,
        closure_error=summed - observed,
        steps=steps,
    )
