"""Utilidades estadisticas pequenas, sin depender de SciPy."""

from __future__ import annotations

import math
import statistics
from collections.abc import Iterable


# Cuantiles t de Student bilaterales para un intervalo del 95 %.
# La campana usa pocas semillas, por lo que no conviene aproximarlos con 1.96.
_T_CRITICAL_95 = {
    1: 12.706,
    2: 4.303,
    3: 3.182,
    4: 2.776,
    5: 2.571,
    6: 2.447,
    7: 2.365,
    8: 2.306,
    9: 2.262,
    10: 2.228,
    11: 2.201,
    12: 2.179,
    13: 2.160,
    14: 2.145,
    15: 2.131,
    16: 2.120,
    17: 2.110,
    18: 2.101,
    19: 2.093,
    20: 2.086,
    21: 2.080,
    22: 2.074,
    23: 2.069,
    24: 2.064,
    25: 2.060,
    26: 2.056,
    27: 2.052,
    28: 2.048,
    29: 2.045,
    30: 2.042,
}


def t_critical_95(sample_count: int) -> float:
    """Devuelve t_(0.975,n-1); para n grande usa la aproximacion normal."""

    if sample_count < 2:
        return 0.0
    return _T_CRITICAL_95.get(sample_count - 1, 1.96)


def describe_mean(
    values: Iterable[float],
    *,
    lower_bound: float | None = 0.0,
    upper_bound: float | None = None,
) -> dict[str, float]:
    """Calcula media, desviacion e IC95 t de Student para una muestra."""

    sample = [float(value) for value in values]
    if not sample:
        raise ValueError("La muestra no puede estar vacia")

    mean = statistics.fmean(sample)
    std = statistics.stdev(sample) if len(sample) > 1 else 0.0
    half_width = t_critical_95(len(sample)) * std / math.sqrt(len(sample))
    low = mean - half_width
    high = mean + half_width
    if lower_bound is not None:
        low = max(lower_bound, low)
    if upper_bound is not None:
        high = min(upper_bound, high)
    return {
        "mean": mean,
        "std": std,
        "ci95_half_width": half_width,
        "ci95_low": low,
        "ci95_high": high,
    }
