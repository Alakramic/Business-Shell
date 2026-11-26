"""Etapa 2: Series de Taylor de 1er y 2do Orden para Erosion No Lineal de Margenes.

Implementacion pura en Python usando exclusivamente la libreria estandar `math`.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List


Z_SCORE_95 = 1.64485
Z_SCORE_99 = 2.32635


@dataclass(frozen=True)
class TaylorAnalysisResult:
    """Resultado completo de la expansion de Taylor y errores de truncamiento."""

    capital: float
    eta: float
    s0: float
    delta_s: float
    delta_rel: float
    value_at_shock: float
    loss_exact: float
    loss_o1: float
    delta_loss_o2: float
    loss_o2: float
    truncation_error_o1: float
    truncation_error_o2: float
    error_reduction_pct: float
    u2: float
    u3: float


@dataclass(frozen=True)
class TaylorSweepPoint:
    """Punto discreto para la curva de sensibilidad y tabla Excel de Taylor."""

    delta_rel: float
    delta_s: float
    loss_exact: float
    loss_o1: float
    delta_loss_o2: float
    loss_o2: float
    truncation_error_o1: float
    truncation_error_o2: float
    error_reduction_pct: float


def normal_quantile(confidence: float) -> float:
    """Obtiene el cuantil normal estandar z_alpha para un nivel de confianza alpha.

    Respeta exactamente las constantes normativas especificadas para alpha = 0.95
    (z = 1.64485) y alpha = 0.99 (z = 2.32635). Para cualquier otro nivel en
    (0.5, 0.999) resuelve Phi(z) = alpha mediante biseccion pura usando `math.erf`.

    Args:
        confidence (float): Nivel de confianza alpha en el intervalo abierto (0.5, 0.999).

    Returns:
        float: Cuantil z_alpha > 0.

    Raises:
        ValueError: Si confidence esta fuera de (0.5, 0.999).

    Complexity:
        Temporal: O(1) para presets 0.95/0.99; O(log(1 / tol)) <= 60 iteraciones en general.
        Espacial: O(1).
    """
    if not math.isfinite(confidence) or not (0.5 < confidence < 0.999):
        raise ValueError("El nivel de confianza alpha debe pertenecer al intervalo (0.5, 0.999).")

    if abs(confidence - 0.95) < 1e-12:
        return Z_SCORE_95
    if abs(confidence - 0.99) < 1e-12:
        return Z_SCORE_99

    low = 0.0
    high = 5.0
    inv_sqrt2 = 1.0 / math.sqrt(2.0)
    for _ in range(60):
        mid = 0.5 * (low + high)
        cdf = 0.5 * (1.0 + math.erf(mid * inv_sqrt2))
        if cdf < confidence:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


def expected_cost_shock(
    s0: float,
    mu_d: float,
    sigma_d: float,
    horizon_days: float,
    confidence: float,
) -> float:
    """Calcula el choque adverso esperado de costos Delta_S(T) para el horizonte T.

    Formula:
        Delta_S(T) = S_0 * (max(0, mu_d) * T + z_alpha * sigma_d * sqrt(T))

    Args:
        s0 (float): Precio/costo actual S_0 > 0.
        mu_d (float): Media diaria de retornos.
        sigma_d (float): Volatilidad diaria muestral >= 0.
        horizon_days (float): Horizonte T > 0 en dias.
        confidence (float): Nivel de confianza alpha en (0.5, 0.999).

    Returns:
        float: Choque esperado absoluto Delta_S(T) >= 0.

    Complexity:
        Temporal: O(1).
        Espacial: O(1).
    """
    if s0 <= 0.0:
        raise ValueError("El costo base S_0 debe ser estrictamente positivo.")
    if horizon_days <= 0.0:
        raise ValueError("El horizonte temporal T debe ser estrictamente positivo.")
    if sigma_d < 0.0:
        raise ValueError("La volatilidad diaria sigma_d no puede ser negativa.")

    z_alpha = normal_quantile(confidence)
    delta_rel = max(0.0, mu_d) * float(horizon_days) + z_alpha * sigma_d * math.sqrt(
        float(horizon_days)
    )
    return s0 * delta_rel


def margin_erosion_value(capital: float, eta: float, delta_s: float, s0: float) -> float:
    """Evalua la funcion analitica no lineal de valor de capital V(S_0 + Delta_S).

    Formula:
        V(S_0 + Delta_S) = C_0 * (2 - exp(eta * Delta_S / S_0))

    Args:
        capital (float): Capital operativo C_0 > 0.
        eta (float): Exponente de apalancamiento/erosion no lineal eta > 0.
        delta_s (float): Choque de costos Delta_S >= 0.
        s0 (float): Precio/costo actual S_0 > 0.

    Returns:
        float: Capital remanente V(S_0 + Delta_S).

    Complexity:
        Temporal: O(1).
        Espacial: O(1).
    """
    if capital <= 0.0:
        raise ValueError("El capital operativo C_0 debe ser estrictamente positivo.")
    if eta <= 0.0:
        raise ValueError("El exponente de apalancamiento eta debe ser estrictamente positivo.")
    if s0 <= 0.0:
        raise ValueError("El costo base S_0 debe ser estrictamente positivo.")
    if delta_s < 0.0:
        raise ValueError("El choque adverso Delta_S no puede ser negativo.")

    delta_rel = delta_s / s0
    return capital * (2.0 - math.exp(eta * delta_rel))


def taylor_margin_analysis(
    capital: float,
    eta: float,
    delta_s: float,
    s0: float,
) -> TaylorAnalysisResult:
    """Evalua la perdida exacta y sus aproximaciones por Series de Taylor O1 y O2.

    Expansion alrededor de S_0 con delta_S = Delta_S / S_0:
        L_exacta = C_0 * (exp(eta * delta_S) - 1)
        L_O1     = C_0 * eta * delta_S
        dL_O2    = 0.5 * C_0 * eta^2 * delta_S^2
        L_O2     = L_O1 + dL_O2
        E_trunc1 = |L_exacta - L_O1|
        E_trunc2 = |L_exacta - L_O2|
        u_2      = L_O1 / C_0
        u_3      = dL_O2 / C_0

    Args:
        capital (float): Capital operativo C_0 > 0.
        eta (float): Exponente sectorial de apalancamiento eta > 0.
        delta_s (float): Choque adverso de costos Delta_S >= 0.
        s0 (float): Precio/costo actual S_0 > 0.

    Returns:
        TaylorAnalysisResult: Perdidas exacta, O1, O2, errores de truncamiento y u_2, u_3.

    Complexity:
        Temporal: O(1).
        Espacial: O(1).
    """
    value_at_shock = margin_erosion_value(capital, eta, delta_s, s0)
    delta_rel = delta_s / s0
    x = eta * delta_rel

    loss_exact = capital * math.expm1(x)
    loss_o1 = capital * x
    delta_loss_o2 = 0.5 * capital * (x * x)
    loss_o2 = loss_o1 + delta_loss_o2

    trunc_1 = abs(loss_exact - loss_o1)
    trunc_2 = abs(loss_exact - loss_o2)

    if trunc_1 > 1e-15:
        error_reduction_pct = ((trunc_1 - trunc_2) / trunc_1) * 100.0
    else:
        error_reduction_pct = 0.0

    u2 = loss_o1 / capital
    u3 = delta_loss_o2 / capital

    return TaylorAnalysisResult(
        capital=capital,
        eta=eta,
        s0=s0,
        delta_s=delta_s,
        delta_rel=delta_rel,
        value_at_shock=value_at_shock,
        loss_exact=loss_exact,
        loss_o1=loss_o1,
        delta_loss_o2=delta_loss_o2,
        loss_o2=loss_o2,
        truncation_error_o1=trunc_1,
        truncation_error_o2=trunc_2,
        error_reduction_pct=error_reduction_pct,
        u2=u2,
        u3=u3,
    )


def taylor_sensitivity_sweep(
    capital: float,
    eta: float,
    s0: float,
    max_delta_s: float,
    steps: int = 20,
) -> List[TaylorSweepPoint]:
    """Genera un barrido uniforme de choques Delta_S para graficos y tabla Excel.

    Args:
        capital (float): Capital operativo C_0 > 0.
        eta (float): Exponente de apalancamiento eta > 0.
        s0 (float): Precio/costo base S_0 > 0.
        max_delta_s (float): Limite superior del choque absoluto Delta_S >= 0.
        steps (int): Numero de intervalos del barrido (>= 2).

    Returns:
        List[TaylorSweepPoint]: Lista de (steps + 1) puntos evaluados con Taylor O1/O2.

    Complexity:
        Temporal: O(steps).
        Espacial: O(steps).
    """
    if steps < 2:
        raise ValueError("El numero de pasos del barrido debe ser >= 2.")
    upper = max(float(max_delta_s), 0.25 * float(s0))

    points: List[TaylorSweepPoint] = []
    for i in range(steps + 1):
        ds = upper * (float(i) / float(steps))
        res = taylor_margin_analysis(capital=capital, eta=eta, delta_s=ds, s0=s0)
        points.append(
            TaylorSweepPoint(
                delta_rel=res.delta_rel,
                delta_s=res.delta_s,
                loss_exact=res.loss_exact,
                loss_o1=res.loss_o1,
                delta_loss_o2=res.delta_loss_o2,
                loss_o2=res.loss_o2,
                truncation_error_o1=res.truncation_error_o1,
                truncation_error_o2=res.truncation_error_o2,
                error_reduction_pct=res.error_reduction_pct,
            )
        )
    return points
