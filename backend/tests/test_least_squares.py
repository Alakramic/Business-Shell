"""Pruebas unitarias para Etapa 1: Minimos Cuadrados y Eliminacion Gaussiana."""

from __future__ import annotations

import math
import pytest

from src.numerics.least_squares import (
    SingularMatrixError,
    analyze_stage1_least_squares,
    compute_daily_returns_stats,
    compute_u1,
    gaussian_elimination_partial_pivot,
    polynomial_least_squares,
)


def test_gaussian_elimination_requires_partial_pivoting() -> None:
    """Verifica que el pivoteo parcial resuelva sistemas con a[0][0] == 0."""
    matrix_a = [
        [0.0, 2.0, 1.0],
        [1.0, -2.0, -3.0],
        [-1.0, 1.0, 2.0],
    ]
    vector_b = [-8.0, 0.0, 3.0]
    sol = gaussian_elimination_partial_pivot(matrix_a, vector_b)
    # Solucion exacta: x = [-4, -5, 2]
    assert sol[0] == pytest.approx(-4.0, abs=1e-10)
    assert sol[1] == pytest.approx(-5.0, abs=1e-10)
    assert sol[2] == pytest.approx(2.0, abs=1e-10)


def test_gaussian_elimination_singular_matrix_raises() -> None:
    """Verifica deteccion controlada de matriz singular (|pivote| <= 1e-12)."""
    singular_a = [
        [1.0, 2.0, 3.0],
        [2.0, 4.0, 6.0],
        [1.0, 1.0, 1.0],
    ]
    with pytest.raises(SingularMatrixError):
        gaussian_elimination_partial_pivot(singular_a, [1.0, 2.0, 3.0])


def test_polynomial_least_squares_exact_linear_and_quadratic() -> None:
    """Recupera exactamente coeficientes de series lineales y cuadraticas sin ruido."""
    t_vals = [float(k) for k in range(1, 51)]

    # Serie lineal exacta: S(t) = 100 + 2.5*t
    s_lin = [100.0 + 2.5 * t for t in t_vals]
    fit_lin = polynomial_least_squares(t_vals, s_lin, degree=1)
    assert fit_lin.coefficients[0] == pytest.approx(100.0, abs=1e-9)
    assert fit_lin.coefficients[1] == pytest.approx(2.5, abs=1e-9)
    assert fit_lin.r_squared == pytest.approx(1.0, abs=1e-12)
    assert fit_lin.derivative_at_end == pytest.approx(2.5, abs=1e-9)

    # Serie cuadratica exacta: S(t) = 50 - 0.8*t + 0.12*t^2
    s_quad = [50.0 - 0.8 * t + 0.12 * (t ** 2) for t in t_vals]
    fit_quad = polynomial_least_squares(t_vals, s_quad, degree=2)
    assert fit_quad.coefficients[0] == pytest.approx(50.0, abs=1e-7)
    assert fit_quad.coefficients[1] == pytest.approx(-0.8, abs=1e-7)
    assert fit_quad.coefficients[2] == pytest.approx(0.12, abs=1e-7)
    assert fit_quad.r_squared == pytest.approx(1.0, abs=1e-12)
    # Derivada en t = 50: -0.8 + 2 * 0.12 * 50 = 11.2
    assert fit_quad.derivative_at_end == pytest.approx(11.2, abs=1e-7)


def test_constant_series_zero_volatility_safe() -> None:
    """Una serie constante (sigma_d = 0) no debe provocar division por cero."""
    s_const = [125.0] * 40
    st1 = analyze_stage1_least_squares(s_const, degree=1)
    assert st1.sigma_d == pytest.approx(0.0, abs=1e-15)
    assert st1.mu_d == pytest.approx(0.0, abs=1e-15)
    assert st1.global_fit.r_squared == pytest.approx(1.0, abs=1e-12)
    assert st1.m_struct == pytest.approx(0.0, abs=1e-12)
    assert st1.m_local == pytest.approx(0.0, abs=1e-12)
    assert compute_u1(30, st1.sigma_d, st1.m_struct, st1.m_local) == pytest.approx(0.0, abs=1e-12)


def test_local_slope_breakout_detection() -> None:
    """Detecta aceleracion local (m_local > m_struct) en los ultimos 21 dias."""
    series = [100.0 + 0.05 * k for k in range(100)]
    last_val = series[-1]
    for j in range(1, 22):
        series.append(last_val + 1.5 * j)

    st1 = analyze_stage1_least_squares(series, degree=1, local_window=21)
    assert st1.m_local > st1.m_struct * 5.0
    u1_30 = compute_u1(30, st1.sigma_d, st1.m_struct, st1.m_local)
    u1_no_local = st1.sigma_d * math.sqrt(30.0) + max(0.0, st1.m_struct) * 30.0
    assert u1_30 > u1_no_local


def test_invalid_series_rejected() -> None:
    """Rechaza series con menos de 3 observaciones o precios no positivos."""
    with pytest.raises(ValueError):
        compute_daily_returns_stats([100.0, 102.0])
    with pytest.raises(ValueError):
        compute_daily_returns_stats([100.0, 0.0, 105.0])
    with pytest.raises(ValueError):
        compute_daily_returns_stats([100.0, -5.0, 105.0])
    with pytest.raises(ValueError):
        analyze_stage1_least_squares([100.0, 101.0, 102.0], degree=3)
