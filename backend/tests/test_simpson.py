"""Pruebas unitarias para Etapa 3: Integracion por Simpson 1/3 Compuesto."""

from __future__ import annotations

import math
import pytest

from src.numerics.simpson import (
    alert_decay_exposure,
    compute_var_cvar_simpson,
    normal_pdf,
    simpson_convergence_study,
    simpson_one_third,
)


def test_simpson_exact_on_cubic_polynomial() -> None:
    """Simpson 1/3 es analiticamente exacto para polinomios de grado <= 3."""
    # Integral de 3x^3 - 2x^2 + 5x - 7 en [1, 4] = [0.75x^4 - 2/3 x^3 + 2.5x^2 - 7x]_1^4 = 166.5
    poly = lambda x: 3.0 * (x ** 3) - 2.0 * (x ** 2) + 5.0 * x - 7.0
    exact = (
        (0.75 * 256.0 - (2.0 / 3.0) * 64.0 + 2.5 * 16.0 - 28.0)
        - (0.75 - 2.0 / 3.0 + 2.5 - 7.0)
    )
    approx = simpson_one_third(poly, 1.0, 4.0, n=2)
    assert approx == pytest.approx(exact, abs=1e-12)


def test_simpson_fourth_order_convergence_sin() -> None:
    """Verifica convergencia O(h^4) sobre integral de sin(x) en [0, pi] = 2."""
    err_10 = abs(simpson_one_third(math.sin, 0.0, math.pi, n=10) - 2.0)
    err_20 = abs(simpson_one_third(math.sin, 0.0, math.pi, n=20) - 2.0)
    ratio = err_10 / err_20
    # Teoricamente 2^4 = 16
    assert 15.5 < ratio < 16.5


def test_simpson_rejects_odd_or_invalid_n() -> None:
    """Rechaza estrictamente n impar, n < 2 o booleanos."""
    for bad_n in (0, 1, -2, 3, 15, 99, True):
        with pytest.raises(ValueError):
            simpson_one_third(lambda x: x, 0.0, 1.0, n=bad_n)  # type: ignore[arg-type]


def test_var_cvar_converges_to_closed_form_normal() -> None:
    """Verifica P_cola -> 1 - alpha y CVaR coincidente con la formula analitica normal."""
    mu_d = 0.0008
    sigma_d = 0.009
    horizon = 90.0
    alpha = 0.95
    z_95 = 1.64485

    res = compute_var_cvar_simpson(mu_d, sigma_d, horizon, alpha, n=200, volatility_multiplier=1.0)
    assert res.tail_probability == pytest.approx(1.0 - alpha, abs=1e-5)

    # CVaR teorico exacto truncado en [z_95, 6]
    mu_t = mu_d * horizon
    sigma_t = sigma_d * math.sqrt(horizon)
    phi_z = normal_pdf(z_95, 0.0, 1.0)
    phi_6 = normal_pdf(6.0, 0.0, 1.0)
    theoretical_cvar = mu_t + sigma_t * (phi_z - phi_6) / res.tail_probability
    assert res.cvar_relative == pytest.approx(theoretical_cvar, abs=1e-5)


def test_simpson_convergence_study_monotonic() -> None:
    """El error relativo respecto a n_ref=2000 decrece monotonamente para n in {10, 50, 100, 500}."""
    rows = simpson_convergence_study(
        mu_d=0.0009,
        sigma_d=0.008,
        horizon_days=90,
        confidence=0.95,
        n_values=(10, 50, 100, 500),
        n_ref=2000,
    )
    assert [r.n_subintervals for r in rows] == [10, 50, 100, 500]
    for i in range(len(rows) - 1):
        assert rows[i].rel_error_tail_prob >= rows[i + 1].rel_error_tail_prob
    assert rows[-1].rel_error_tail_prob < 1e-8


def test_degenerate_zero_volatility_safe() -> None:
    """Serie constante (sigma_d = 0) retorna resultado degenerado sin NaN ni ZeroDivisionError."""
    res = compute_var_cvar_simpson(0.0, 0.0, 30.0, 0.95, n=100)
    assert res.is_degenerate is True
    assert res.tail_probability == 0.0
    assert res.cvar_relative == 0.0


def test_alert_decay_exposure_fades_with_horizon() -> None:
    """Una alerta de vida media corta (18d) tiene mayor intensidad media a 30d que a 365d."""
    exp_30 = alert_decay_exposure(
        horizon_days=30,
        n=100,
        severity=0.85,
        expected_shock_pct=0.085,
        half_life_days=18.0,
        m_local=0.003,
        cvar_shock=0.18,
        cvar_base=0.10,
    )
    exp_365 = alert_decay_exposure(
        horizon_days=365,
        n=100,
        severity=0.85,
        expected_shock_pct=0.085,
        half_life_days=18.0,
        m_local=0.003,
        cvar_shock=0.18,
        cvar_base=0.10,
    )
    assert exp_30.avg_decay_integral > exp_365.avg_decay_integral
    assert exp_30.u4 > exp_365.u4
