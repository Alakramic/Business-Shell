"""Pruebas unitarias para Etapa 4 (Atribucion) y Casuistica Dual (TECH vs CATERING)."""

from __future__ import annotations

import pytest

from src.domain.engine import run_simulation
from src.domain.profiles import PRESET_ALERTS
from src.domain.schemas import ExternalAlert, SimulationRequest, TimeSeriesRow
from src.numerics.attribution import compute_risk_attribution, normalize_component


def test_normalization_bounds() -> None:
    """La transformacion exponencial acotada mapea [0, inf) -> [0, 100)."""
    assert normalize_component(0.0, 1.8) == 0.0
    assert normalize_component(-5.0, 1.8) == 0.0
    val = normalize_component(0.5, 1.8)
    assert 0.0 < val < 100.0
    assert normalize_component(100.0, 1.8) <= 100.0


def test_attribution_exact_identities() -> None:
    """Suma de aportes en puntos == R_Total y suma de porcentajes == 100.00000%."""
    res = compute_risk_attribution(
        u_values=[0.22, 0.35, 0.12, 0.40],
        flags=[1, 1, 1, 1],
        weights=[0.30, 0.25, 0.20, 0.25],
    )
    assert res.status == "OK"
    assert sum(res.points_attribution) == pytest.approx(res.r_total, abs=1e-12)
    assert sum(res.pct_share_attribution) == pytest.approx(100.0, abs=1e-10)


def test_all_flags_disabled_returns_no_active_sources() -> None:
    """Con f1=f2=f3=f4=0 no hay division por cero y emite NO_ACTIVE_SOURCES."""
    res = compute_risk_attribution(
        u_values=[0.30, 0.25, 0.15, 0.50],
        flags=[0, 0, 0, 0],
        weights=[0.30, 0.25, 0.20, 0.25],
    )
    assert res.status == "NO_ACTIVE_SOURCES"
    assert res.w_active == 0.0
    assert res.r_total == 0.0
    assert res.points_attribution == [0.0, 0.0, 0.0, 0.0]
    assert res.pct_share_attribution == [0.0, 0.0, 0.0, 0.0]


def test_dual_sector_isolation_nvidia_tech_alert() -> None:
    """Misma alerta NVIDIA TECH: dispara riesgo en TECH_IMPORT, pero es 0.00000 en CATERING_LOCAL."""
    nvidia_alert = ExternalAlert(**PRESET_ALERTS[0])  # sector="TECH"

    tech_base = run_simulation(SimulationRequest(profile_id="TECH_IMPORT"))
    tech_alert = run_simulation(
        SimulationRequest(profile_id="TECH_IMPORT", active_alert=nvidia_alert)
    )
    cat_base = run_simulation(SimulationRequest(profile_id="CATERING_LOCAL"))
    cat_alert = run_simulation(
        SimulationRequest(profile_id="CATERING_LOCAL", active_alert=nvidia_alert)
    )

    # TECH_IMPORT acepta la alerta TECH y eleva significativamente el riesgo de corto plazo
    assert tech_alert.alert_status.alert_applied is True
    assert tech_alert.alert_status.effective_volatility_multiplier == 1.80
    assert tech_alert.horizons["30"].r_components[3] > 40.0
    assert tech_alert.horizons["30"].r_total > tech_base.horizons["30"].r_total + 10.0

    # CATERING_LOCAL filtra completamente la alerta TECH: 0.00000 impacto
    assert cat_alert.alert_status.alert_applied is False
    assert (
        cat_alert.alert_status.alert_filter_reason
        == "Sector no aplicable al ambito seleccionado"
    )
    assert cat_alert.alert_status.effective_volatility_multiplier == 1.0
    for h_key in ("30", "90", "365"):
        assert cat_alert.horizons[h_key].r_components[3] == 0.0
        assert cat_alert.horizons[h_key].r_total == pytest.approx(
            cat_base.horizons[h_key].r_total, abs=1e-12
        )


def test_dual_sector_isolation_local_food_alert() -> None:
    """Alerta LOCAL_FOOD aplica a CATERING_LOCAL y se filtra en TECH_IMPORT."""
    local_alert = ExternalAlert(**PRESET_ALERTS[2])  # sector="LOCAL_FOOD"

    cat_base = run_simulation(SimulationRequest(profile_id="CATERING_LOCAL"))
    cat_alert = run_simulation(
        SimulationRequest(profile_id="CATERING_LOCAL", active_alert=local_alert)
    )
    tech_alert = run_simulation(
        SimulationRequest(profile_id="TECH_IMPORT", active_alert=local_alert)
    )

    assert cat_alert.alert_status.alert_applied is True
    assert cat_alert.horizons["30"].r_components[3] > 30.0
    assert cat_alert.horizons["30"].r_total > cat_base.horizons["30"].r_total

    assert tech_alert.alert_status.alert_applied is False
    assert tech_alert.horizons["30"].r_components[3] == 0.0


def test_constant_custom_csv_through_full_engine() -> None:
    """El motor completo soporta una serie constante (sigma_d=0) sin caidas."""
    rows = [TimeSeriesRow(date=f"2026-01-{d:02d}", value=100.0) for d in range(1, 26)]
    sim = run_simulation(
        SimulationRequest(profile_id="CATERING_LOCAL", custom_csv_rows=rows)
    )
    assert sim.stage1.sigma_d == 0.0
    assert sim.horizons["30"].r_total == 0.0
    assert sim.horizons["30"].simpson.is_degenerate is True
