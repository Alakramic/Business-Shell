"""Etapa 3: Integracion Numerica por Regla de Simpson 1/3 Compuesto.

Implementacion pura desde cero para calculo de probabilidad de cola, Expected Shortfall
(CVaR), estudio de convergencia y exposicion promedio por decaimiento temporal de alerta.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, List, Sequence

from .taylor import normal_quantile


@dataclass(frozen=True)
class SimpsonVarCvarResult:
    """Resultado de la integracion de cola normal mediante Simpson 1/3 compuesto."""

    horizon_days: float
    mu_t: float
    sigma_t_eff: float
    x_alpha: float
    x_max: float
    n_subintervals: int
    step_h: float
    tail_probability: float
    cvar_relative: float
    is_degenerate: bool


@dataclass(frozen=True)
class ConvergenceRow:
    """Fila del estudio de convergencia de Simpson 1/3 frente a n_ref = 2000."""

    n_subintervals: int
    step_h: float
    tail_probability: float
    cvar_relative: float
    rel_error_tail_prob: float
    rel_error_cvar: float
    abs_error_vs_one_minus_alpha: float


@dataclass(frozen=True)
class AlertExposureResult:
    """Resultado de exposicion por alerta externa con decaimiento temporal."""

    u4: float
    avg_decay_integral: float
    cvar_increment: float
    decay_rate_lambda: float


def simpson_one_third(
    func: Callable[[float], float],
    a: float,
    b: float,
    n: int,
) -> float:
    """Integra numericamente f(x) sobre [a, b] mediante la regla de Simpson 1/3 compuesto.

    Formula:
        I = (h / 3) * [f(x_0) + 4 * sum_{i impar} f(x_i) + 2 * sum_{i par} f(x_i) + f(x_n)]
    con h = (b - a) / n, x_i = a + i * h y n estrictamente par (n >= 2).

    Args:
        func (Callable[[float], float]): Funcion integrando escalar f(x).
        a (float): Limite inferior de integracion.
        b (float): Limite superior de integracion.
        n (int): Numero par de subintervalos (n >= 2, n % 2 == 0).

    Returns:
        float: Aproximacion numerica de la integral definida.

    Raises:
        ValueError: Si n no es entero par >= 2 o si los limites no son finitos.

    Complexity:
        Temporal: O(n) evaluaciones de func.
        Espacial: O(1) memoria auxiliar.
    """
    if not isinstance(n, int) or isinstance(n, bool) or n < 2 or (n % 2 != 0):
        raise ValueError(
            f"Simpson 1/3 compuesto requiere un numero par de subintervalos n >= 2 (recibido: {n})."
        )
    a_f = float(a)
    b_f = float(b)
    if not (math.isfinite(a_f) and math.isfinite(b_f)):
        raise ValueError("Los limites de integracion [a, b] deben ser finitos.")
    if a_f == b_f:
        return 0.0

    h = (b_f - a_f) / float(n)
    sum_odd = 0.0
    sum_even = 0.0

    for i in range(1, n):
        x_i = a_f + float(i) * h
        fx = float(func(x_i))
        if i % 2 == 1:
            sum_odd += fx
        else:
            sum_even += fx

    total = float(func(a_f)) + 4.0 * sum_odd + 2.0 * sum_even + float(func(b_f))
    return (h / 3.0) * total


def normal_pdf(x: float, mu: float, sigma: float) -> float:
    """Evalua la densidad de probabilidad normal N(mu, sigma^2) en x.

    Formula:
        p(x) = (1 / (sigma * sqrt(2 * pi))) * exp(-0.5 * ((x - mu) / sigma)^2)

    Args:
        x (float): Punto de evaluacion.
        mu (float): Media de la distribucion.
        sigma (float): Desviacion estandar estrictamente positiva.

    Returns:
        float: Densidad p(x) >= 0.

    Complexity:
        Temporal: O(1).
        Espacial: O(1).
    """
    if sigma <= 0.0:
        raise ValueError("La desviacion estandar sigma debe ser estrictamente positiva.")
    z = (x - mu) / sigma
    return math.exp(-0.5 * z * z) / (sigma * math.sqrt(2.0 * math.pi))


def compute_var_cvar_simpson(
    mu_d: float,
    sigma_d: float,
    horizon_days: float,
    confidence: float,
    n: int,
    volatility_multiplier: float = 1.0,
) -> SimpsonVarCvarResult:
    """Calcula probabilidad de cola P_cola y Expected Shortfall (CVaR) por Simpson 1/3.

    Usa media mu_T = mu_d * T y volatilidad efectiva sigma_{T,eff} = lambda_sigma * sigma_d * sqrt(T),
    integrando sobre [x_alpha, x_max] = [mu_T + z_alpha * sigma_{T,eff}, mu_T + 6 * sigma_{T,eff}].
    Maneja de forma segura series constantes (sigma_{T,eff} == 0) sin division por cero.

    Args:
        mu_d (float): Media de retornos diarios.
        sigma_d (float): Volatilidad diaria muestral >= 0.
        horizon_days (float): Horizonte T > 0 en dias.
        confidence (float): Nivel de confianza alpha en (0.5, 0.999).
        n (int): Numero par de subintervalos para Simpson 1/3 (n >= 2).
        volatility_multiplier (float): Multiplicador de volatilidad por alerta (> 0).

    Returns:
        SimpsonVarCvarResult: Umbral VaR, P_cola, CVaR relativo y parametros de malla.

    Complexity:
        Temporal: O(n) por dos llamadas secuenciales a simpson_one_third.
        Espacial: O(1).
    """
    if horizon_days <= 0.0:
        raise ValueError("El horizonte temporal T debe ser estrictamente positivo.")
    if sigma_d < 0.0:
        raise ValueError("La volatilidad diaria sigma_d no puede ser negativa.")
    if volatility_multiplier <= 0.0:
        raise ValueError("El multiplicador de volatilidad debe ser estrictamente positivo.")
    if not isinstance(n, int) or isinstance(n, bool) or n < 2 or (n % 2 != 0):
        raise ValueError("Simpson 1/3 compuesto requiere n entero par >= 2.")

    z_alpha = normal_quantile(confidence)
    t_f = float(horizon_days)
    mu_t = mu_d * t_f
    sigma_t_eff = volatility_multiplier * sigma_d * math.sqrt(t_f)

    if sigma_t_eff <= 1e-15:
        # Caso borde: serie constante (sigma_d = 0), distribucion degenerada en mu_T
        return SimpsonVarCvarResult(
            horizon_days=t_f,
            mu_t=mu_t,
            sigma_t_eff=0.0,
            x_alpha=mu_t,
            x_max=mu_t,
            n_subintervals=n,
            step_h=0.0,
            tail_probability=0.0,
            cvar_relative=mu_t,
            is_degenerate=True,
        )

    x_alpha = mu_t + z_alpha * sigma_t_eff
    x_max = mu_t + 6.0 * sigma_t_eff
    step_h = (x_max - x_alpha) / float(n)

    p_tail = simpson_one_third(
        lambda x: normal_pdf(x, mu_t, sigma_t_eff),
        x_alpha,
        x_max,
        n,
    )
    weighted_tail = simpson_one_third(
        lambda x: x * normal_pdf(x, mu_t, sigma_t_eff),
        x_alpha,
        x_max,
        n,
    )

    cvar_rel = (weighted_tail / p_tail) if p_tail > 1e-18 else x_alpha

    return SimpsonVarCvarResult(
        horizon_days=t_f,
        mu_t=mu_t,
        sigma_t_eff=sigma_t_eff,
        x_alpha=x_alpha,
        x_max=x_max,
        n_subintervals=n,
        step_h=step_h,
        tail_probability=p_tail,
        cvar_relative=cvar_rel,
        is_degenerate=False,
    )


def simpson_convergence_study(
    mu_d: float,
    sigma_d: float,
    horizon_days: float,
    confidence: float,
    volatility_multiplier: float = 1.0,
    n_values: Sequence[int] = (10, 50, 100, 500),
    n_ref: int = 2000,
) -> List[ConvergenceRow]:
    """Ejecuta el estudio de convergencia de Simpson 1/3 para n in {10, 50, 100, 500}.

    Compara P_cola y CVaR frente a la referencia de alta resolucion n_ref = 2000,
    reportando errores relativos y error absoluto frente a la probabilidad teorica 1 - alpha.

    Args:
        mu_d (float): Media diaria de retornos.
        sigma_d (float): Volatilidad diaria muestral >= 0.
        horizon_days (float): Horizonte T > 0 en dias.
        confidence (float): Nivel de confianza alpha en (0.5, 0.999).
        volatility_multiplier (float): Factor de volatilidad efectiva (> 0).
        n_values (Sequence[int]): Secuencia de valores pares n a evaluar.
        n_ref (int): Numero par de subintervalos de referencia (por defecto 2000).

    Returns:
        List[ConvergenceRow]: Tabla ordenada de convergencia numerica.

    Complexity:
        Temporal: O(n_ref + sum(n_values)).
        Espacial: O(len(n_values)).
    """
    ref = compute_var_cvar_simpson(
        mu_d=mu_d,
        sigma_d=sigma_d,
        horizon_days=horizon_days,
        confidence=confidence,
        n=n_ref,
        volatility_multiplier=volatility_multiplier,
    )
    theoretical_tail = 1.0 - confidence

    rows: List[ConvergenceRow] = []
    for n_val in n_values:
        res = compute_var_cvar_simpson(
            mu_d=mu_d,
            sigma_d=sigma_d,
            horizon_days=horizon_days,
            confidence=confidence,
            n=n_val,
            volatility_multiplier=volatility_multiplier,
        )
        if ref.is_degenerate:
            rel_err_p = 0.0
            rel_err_cvar = 0.0
            abs_err_theo = 0.0
        else:
            rel_err_p = (
                abs(res.tail_probability - ref.tail_probability) / abs(ref.tail_probability)
                if abs(ref.tail_probability) > 1e-18
                else 0.0
            )
            rel_err_cvar = (
                abs(res.cvar_relative - ref.cvar_relative) / abs(ref.cvar_relative)
                if abs(ref.cvar_relative) > 1e-18
                else 0.0
            )
            abs_err_theo = abs(res.tail_probability - theoretical_tail)

        rows.append(
            ConvergenceRow(
                n_subintervals=n_val,
                step_h=res.step_h,
                tail_probability=res.tail_probability,
                cvar_relative=res.cvar_relative,
                rel_error_tail_prob=rel_err_p,
                rel_error_cvar=rel_err_cvar,
                abs_error_vs_one_minus_alpha=abs_err_theo,
            )
        )
    return rows


def alert_decay_exposure(
    horizon_days: float,
    n: int,
    severity: float,
    expected_shock_pct: float,
    half_life_days: float,
    m_local: float,
    cvar_shock: float,
    cvar_base: float,
) -> AlertExposureResult:
    """Calcula la exposicion promedio u_4(T) por alerta externa con decaimiento temporal.

    Formulas:
        lambda = ln(2) / t_{1/2}
        g(t)   = (I_0 + s_shock) * exp(-lambda * t) * (1 + 0.5 * (max(0, m_local) * 30) / (1 + t / 30))
        u_4(T) = (1 / T) * I_Simpson(g, 0, T, n) + max(0, CVaR_shock(T) - CVaR_base(T))

    Args:
        horizon_days (float): Horizonte T > 0 en dias.
        n (int): Numero par de subintervalos para Simpson 1/3 (n >= 2).
        severity (float): Severidad I_0 en [0, 1].
        expected_shock_pct (float): Choque esperado s_shock >= 0.
        half_life_days (float): Vida media de la alerta t_{1/2} > 0 en dias.
        m_local (float): Pendiente local normalizada obtenida en la Etapa 1.
        cvar_shock (float): CVaR relativo bajo volatilidad ajustada por alerta.
        cvar_base (float): CVaR relativo base (sin alerta).

    Returns:
        AlertExposureResult: Componente u_4(T) desglosada en integral media e incremento CVaR.

    Complexity:
        Temporal: O(n) por una llamada a simpson_one_third.
        Espacial: O(1).
    """
    if horizon_days <= 0.0:
        raise ValueError("El horizonte T debe ser estrictamente positivo.")
    if not (0.0 <= severity <= 1.0):
        raise ValueError("La severidad I_0 debe estar en [0, 1].")
    if expected_shock_pct < 0.0:
        raise ValueError("El choque esperado s_shock no puede ser negativo.")
    if half_life_days <= 0.0:
        raise ValueError("La vida media half_life_days debe ser estrictamente positiva.")

    decay_lambda = math.log(2.0) / float(half_life_days)
    amplitude = float(severity) + float(expected_shock_pct)
    local_boost_num = max(0.0, float(m_local)) * 30.0

    def _g_func(t: float) -> float:
        return (
            amplitude
            * math.exp(-decay_lambda * t)
            * (1.0 + 0.5 * (local_boost_num / (1.0 + t / 30.0)))
        )

    integral_val = simpson_one_third(_g_func, 0.0, float(horizon_days), n)
    avg_decay = integral_val / float(horizon_days)
    cvar_inc = max(0.0, float(cvar_shock) - float(cvar_base))
    u4 = avg_decay + cvar_inc

    return AlertExposureResult(
        u4=u4,
        avg_decay_integral=avg_decay,
        cvar_increment=cvar_inc,
        decay_rate_lambda=decay_lambda,
    )
