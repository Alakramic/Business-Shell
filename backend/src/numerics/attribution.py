"""Etapa 4: Normalizacion Exponencial Acotada, Ponderacion Contextual y Feature Flags.

Implementacion pura desde cero que garantiza invariancia de escala [0%, 100%]
y manejo defensivo del caso borde W_activo = 0 (NO_ACTIVE_SOURCES).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Sequence, Tuple


CALIBRATION_K: Tuple[float, float, float, float] = (1.80, 1.60, 3.20, 1.50)

COMPONENT_LABELS: Tuple[str, str, str, str] = (
    "Base Estructural (Minimos Cuadrados)",
    "Taylor Orden 1 (Lineal)",
    "Taylor Orden 2 (Convexidad)",
    "Alerta Externa (Simpson 1/3)",
)


@dataclass(frozen=True)
class AttributionResult:
    """Resultado normalizado y desglose exacto de atribucion del indice de riesgo."""

    status: str
    u_raw: List[float]
    r_components: List[float]
    flags: List[int]
    weights: List[float]
    w_active: float
    r_total: float
    points_attribution: List[float]
    pct_share_attribution: List[float]


def normalize_component(u_value: float, k_factor: float) -> float:
    """Normaliza una salida bruta u_i >= 0 a la escala porcentual acotada [0, 100].

    Formula:
        R_i = 100 * (1 - exp(-k_i * max(0, u_i)))

    Args:
        u_value (float): Salida bruta u_i(T) proveniente de las etapas 1 a 3.
        k_factor (float): Factor de calibracion positivo k_i > 0.

    Returns:
        float: Componente normalizado R_i(T) en [0.0, 100.0).

    Complexity:
        Temporal: O(1).
        Espacial: O(1).
    """
    if k_factor <= 0.0:
        raise ValueError("El factor de calibracion k_i debe ser estrictamente positivo.")
    if not math.isfinite(u_value):
        raise ValueError("La salida bruta u_i debe ser finita.")

    clamped_u = max(0.0, float(u_value))
    return 100.0 * (-math.expm1(-float(k_factor) * clamped_u))


def compute_risk_attribution(
    u_values: Sequence[float],
    flags: Sequence[int],
    weights: Sequence[float],
    k_factors: Sequence[float] = CALIBRATION_K,
) -> AttributionResult:
    r"""Agrega las 4 componentes de riesgo con feature flags y calcula su atribucion exacta.

    Formulas:
        W_activo    = sum_{i=1}^{4} f_i * w_i
        R_Total     = (sum f_i * w_i * R_i) / W_activo     si W_activo > 0, sino 0.0
        A_i^{pts}   = (f_i * w_i * R_i) / W_activo         (suma exacta = R_Total)
        A_i^{\%}    = (A_i^{pts} / R_Total) * 100          si R_Total > 0, sino 0.0

    Si W_activo == 0 (todos los flags desactivados o pesos activos nulos), retorna
    R_Total = 0.00000 y estado `NO_ACTIVE_SOURCES` sin division por cero.

    Args:
        u_values (Sequence[float]): Vector [u_1, u_2, u_3, u_4].
        flags (Sequence[int]): Vector binario de feature flags [f_1, f_2, f_3, f_4] en {0, 1}.
        weights (Sequence[float]): Pesos contextuales no negativos [w_1, w_2, w_3, w_4].
        k_factors (Sequence[float]): Factores de calibracion [k_1, k_2, k_3, k_4].

    Returns:
        AttributionResult: Indice agregado, aportes en puntos porcentuales y participacion %.

    Complexity:
        Temporal: O(1) (vector de dimension fija 4).
        Espacial: O(1).
    """
    if not (len(u_values) == len(flags) == len(weights) == len(k_factors) == 4):
        raise ValueError("u_values, flags, weights y k_factors deben tener exactamente 4 elementos.")

    clean_u = [float(u) for u in u_values]
    clean_flags: List[int] = []
    for f in flags:
        if isinstance(f, bool):
            clean_flags.append(1 if f else 0)
        elif isinstance(f, int) and f in (0, 1):
            clean_flags.append(f)
        else:
            raise ValueError(f"Cada feature flag f_i debe ser binario (0 o 1), recibido: {f}.")

    clean_weights: List[float] = []
    for w in weights:
        w_f = float(w)
        if not math.isfinite(w_f) or w_f < 0.0:
            raise ValueError(f"Cada peso contextual w_i debe ser finito y >= 0, recibido: {w}.")
        clean_weights.append(w_f)

    r_components = [
        normalize_component(u_val, k_val) for u_val, k_val in zip(clean_u, k_factors)
    ]

    w_active = sum(f * w for f, w in zip(clean_flags, clean_weights))

    if w_active <= 0.0:
        return AttributionResult(
            status="NO_ACTIVE_SOURCES",
            u_raw=clean_u,
            r_components=r_components,
            flags=clean_flags,
            weights=clean_weights,
            w_active=0.0,
            r_total=0.0,
            points_attribution=[0.0, 0.0, 0.0, 0.0],
            pct_share_attribution=[0.0, 0.0, 0.0, 0.0],
        )

    points_attr = [
        (f * w * r) / w_active
        for f, w, r in zip(clean_flags, clean_weights, r_components)
    ]
    r_total = sum(points_attr)

    if r_total > 0.0:
        pct_share = [(pts / r_total) * 100.0 for pts in points_attr]
    else:
        pct_share = [0.0, 0.0, 0.0, 0.0]

    return AttributionResult(
        status="OK",
        u_raw=clean_u,
        r_components=r_components,
        flags=clean_flags,
        weights=clean_weights,
        w_active=w_active,
        r_total=r_total,
        points_attribution=points_attr,
        pct_share_attribution=pct_share,
    )
