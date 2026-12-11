"""Continuous-age life-table measures from grouped central mortality rates.

Within each closed age interval, the central rate is interpreted as a
piecewise-constant force of mortality. The continuous e-dagger integral is
evaluated analytically. The open interval is an exponential tail.

This is an explicit grouped-rate implementation; it does not claim to
reproduce every internal interpolation convention used by IBGE.
"""
from __future__ import annotations
import numpy as np

AGE_STARTS = np.array([0, 1, *range(5, 90, 5), 90], dtype=int)
AGE_WIDTHS = np.array([1, 4, *([5] * 17), np.nan], dtype=float)
AGE_LABELS = ["0", "1-4", *[f"{a}-{a+4}" for a in range(5, 90, 5)], "90+"]


def life_table_e0_with_ax(mx: np.ndarray, ax: np.ndarray) -> float:
    """
    Esperança de vida ao nascer pela tábua abreviada nMx/nAx do IBGE.
    mx contém 20 taxas (0, 1–4, ..., 85–89, 90+); ax contém os 19
    grupos fechados. O grupo aberto 90+ usa L90+ = l90 / m90+.
    """
    m = np.asarray(mx, dtype=float)
    a = np.asarray(ax, dtype=float)
    widths = AGE_WIDTHS[:-1]
    if m.shape != (len(AGE_STARTS),) or a.shape != (len(widths),):
        raise ValueError(f"Dimensões inválidas para nMx/nAx: mx={m.shape}, ax={a.shape}")
    if not np.isfinite(m).all() or (m <= 0).any():
        raise ValueError("nMx deve conter valores finitos e positivos.")
    if not np.isfinite(a).all() or (a < 0).any() or (a > widths).any():
        raise ValueError("nAx deve ser finito e estar dentro da largura da faixa.")
    lx = 1.0
    total_lived = 0.0
    for n, rate, mean_age in zip(widths, m[:-1], a):
        qx = n * rate / (1.0 + (n - mean_age) * rate)
        if not 0.0 <= qx < 1.0:
            raise ValueError(f"Probabilidade qx inválida: {qx}")
        dx = lx * qx
        total_lived += n * lx - (n - mean_age) * dx
        lx -= dx
    total_lived += lx / m[-1]
    return float(total_lived)


def life_table_measures(mx: np.ndarray) -> dict[str, float]:
    """Return e0 and e-dagger from 20 grouped central mortality rates.

    e0 = integral l(a) da / l(0).
    e-dagger = integral d(a)e(a) da, where d(a)=mu(a)l(a) and e(a)=T(a)/l(a).
    """
    m = np.asarray(mx, dtype=float)
    if m.ndim != 1 or m.size != AGE_STARTS.size:
        raise ValueError(f"mx deve ter {AGE_STARTS.size} taxas, uma por faixa etária")
    if not np.all(np.isfinite(m)) or np.any(m < 0):
        raise ValueError("taxas devem ser finitas e não negativas")
    if m[-1] <= 0:
        raise ValueError("a taxa do grupo aberto 90+ deve ser positiva")

    widths = AGE_WIDTHS[:-1]
    forces = m[:-1]
    surv = np.ones(m.size, dtype=float)
    lived = np.zeros(m.size, dtype=float)

    for j, (width, force) in enumerate(zip(widths, forces)):
        if force == 0:
            lived[j] = surv[j] * width
            surv[j + 1] = surv[j]
        else:
            loss = -np.expm1(-force * width)
            lived[j] = surv[j] * loss / force
            surv[j + 1] = surv[j] * np.exp(-force * width)

    lived[-1] = surv[-1] / m[-1]
    total_lived = np.cumsum(lived[::-1])[::-1]
    e0 = float(total_lived[0])

    # For each closed interval, integrate mu*T(a) analytically.
    ed_num = 0.0
    for j, (width, force) in enumerate(zip(widths, forces)):
        if force == 0:
            continue
        e_end = total_lived[j + 1] / surv[j + 1] if surv[j + 1] > 0 else 0.0
        survival_end = np.exp(-force * width)
        ed_num += surv[j] * (
            -np.expm1(-force * width) / force
            - width * survival_end
            + force * width * survival_end * e_end
        )

    # In the open interval, e(a)=1/mu_open and d(a)e(a)=l(a).
    ed_num += surv[-1] / m[-1]
    return {"e0": e0, "e_dagger": float(ed_num)}


def measure_from_cause_rates(flat_rates: np.ndarray, n_causes: int = 13) -> dict[str, float]:
    """Interpret a flattened cause-major vector and calculate e0/e-dagger."""
    x = np.asarray(flat_rates, dtype=float)
    if x.ndim != 1 or x.size % n_causes:
        raise ValueError("vetor de taxas incompatível com n_causes")
    n_ages = x.size // n_causes
    if n_ages != AGE_STARTS.size:
        raise ValueError("número de faixas etárias incompatível")
    return life_table_measures(x.reshape(n_causes, n_ages).sum(axis=0))
