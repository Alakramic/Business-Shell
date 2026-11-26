"""Pruebas unitarias para Etapa 2: Series de Taylor O1/O2 y Errores de Truncamiento."""

from __future__ import annotations

import math
import pytest

from src.numerics.taylor import (
    expected_cost_shock,
    margin_erosion_value,
    normal_quantile,
    taylor_margin_analysis,
    taylor_sensitivity_sweep,
)


def test_normal_quantile_normative_constants_and_bounds() -> None:
    """Verifica constantes exactas z_0.95 = 1.64485, z_0.99 = 2.32635 y validacion."""
    assert normal_quantile(0.95) == 1.64485
    assert normal_quantile(0.99) == 2.32635
    # Cuantil intermedio (alpha = 0.90 ~ 1.28155)
    assert normal_quantile(0.90) == pytest.approx(1.2815515655, abs=1e-6)

    for bad_alpha in (0.5, 0.4, 0.999, 1.0, -0.2):
        with pytest.raises(ValueError):
            normal_quantile(bad_alpha)


def test_taylor_o2_reduces_truncation_error_dramatically() -> None:
    """Prueba analitica de que Taylor O2 reduce drasticamente el error de truncamiento."""
    c0 = 100000.0
    eta = 1.80
    s0 = 5000.0
    delta_s = 500.0  # 10% choque de costos

    res = taylor_margin_analysis(capital=c0, eta=eta, delta_s=delta_s, s0=s0)
    x = eta * (delta_s / s0)  # 0.18
    expected_exact = c0 * (math.exp(x) - 1.0)
    expected_o1 = c0 * x
    expected_do2 = 0.5 * c0 * x * x

    assert res.value_at_shock == pytest.approx(margin_erosion_value(c0, eta, delta_s, s0))
    assert res.loss_exact == pytest.approx(expected_exact, rel=1e-12)
    assert res.loss_o1 == pytest.approx(expected_o1, rel=1e-12)
    assert res.delta_loss_o2 == pytest.approx(expected_do2, rel=1e-12)
    assert res.loss_o2 == pytest.approx(expected_o1 + expected_do2, rel=1e-12)
    assert res.truncation_error_o2 < res.truncation_error_o1
    assert res.error_reduction_pct > 90.0
    assert res.u2 == pytest.approx(x, rel=1e-12)
    assert res.u3 == pytest.approx(0.5 * x * x, rel=1e-12)


def test_taylor_asymptotic_order_o2_vs_o3() -> None:
    """Al reducir el choque a la mitad, E_trunc1 baja ~4x (O(h^2)) y E_trunc2 baja ~8x (O(h^3))."""
    r_big = taylor_margin_analysis(100000.0, 1.5, 20.0, 1000.0)
    r_half = taylor_margin_analysis(100000.0, 1.5, 10.0, 1000.0)

    ratio_o1 = r_big.truncation_error_o1 / r_half.truncation_error_o1
    ratio_o2 = r_big.truncation_error_o2 / r_half.truncation_error_o2

    assert 3.9 < ratio_o1 < 4.2
    assert 7.8 < ratio_o2 < 8.4


def test_taylor_zero_shock_and_invalid_inputs() -> None:
    """Maneja choque nulo limpiamente y rechaza capital <= 0 o eta <= 0."""
    res0 = taylor_margin_analysis(100000.0, 1.8, 0.0, 1000.0)
    assert res0.loss_exact == 0.0
    assert res0.truncation_error_o1 == 0.0
    assert res0.truncation_error_o2 == 0.0
    assert res0.error_reduction_pct == 0.0

    with pytest.raises(ValueError):
        taylor_margin_analysis(0.0, 1.8, 50.0, 1000.0)
    with pytest.raises(ValueError):
        taylor_margin_analysis(-100.0, 1.8, 50.0, 1000.0)
    with pytest.raises(ValueError):
        taylor_margin_analysis(100000.0, 0.0, 50.0, 1000.0)
    with pytest.raises(ValueError):
        taylor_margin_analysis(100000.0, 1.8, -1.0, 1000.0)


def test_expected_shock_and_sweep_generation() -> None:
    """Valida formula de choque esperado Delta_S(T) y generacion de curva sweep."""
    ds = expected_cost_shock(s0=5000.0, mu_d=0.001, sigma_d=0.01, horizon_days=30, confidence=0.95)
    expected = 5000.0 * (0.001 * 30.0 + 1.64485 * 0.01 * math.sqrt(30.0))
    assert ds == pytest.approx(expected, rel=1e-12)

    sweep = taylor_sensitivity_sweep(100000.0, 1.8, 5000.0, ds, steps=20)
    assert len(sweep) == 21
    assert sweep[0].delta_s == 0.0
    assert sweep[-1].loss_exact > sweep[-1].loss_o2 > sweep[-1].loss_o1
