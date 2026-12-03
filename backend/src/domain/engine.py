"""Orquestador del pipeline numerico completo Business Shell (Etapas 1 a 4).

Integra Minimos Cuadrados, Series de Taylor O1/O2, Simpson 1/3 Compuesto y
Atribucion Ponderada Contextual bajo un unico motor parametrizado por ambito.
"""

from __future__ import annotations

import math
from typing import Dict, List, Tuple

from ..numerics.attribution import CALIBRATION_K, COMPONENT_LABELS, compute_risk_attribution
from ..numerics.least_squares import analyze_stage1_least_squares, compute_u1
from ..numerics.simpson import (
    alert_decay_exposure,
    compute_var_cvar_simpson,
    normal_pdf,
    simpson_convergence_study,
)
from ..numerics.taylor import (
    expected_cost_shock,
    normal_quantile,
    taylor_margin_analysis,
    taylor_sensitivity_sweep,
)
from .profiles import (
    evaluate_alert_applicability,
    get_profile,
    load_profile_dataset,
)
from .schemas import (
    AlertEvaluationStatus,
    ComponentAttributionItem,
    ConvergenceTableRow,
    EvolutionCurvePoint,
    HorizonEvaluation,
    NormalBellPoint,
    RegressionSeriesPoint,
    SimpsonHorizonSummary,
    SimulationMetadata,
    SimulationRequest,
    SimulationResponse,
    Stage1Payload,
    TaylorChartPoint,
    TaylorHorizonSummary,
)


PRIMARY_HORIZONS: Tuple[Tuple[int, str], ...] = (
    (30, "1 Mes (30 dias)"),
    (90, "3 Meses (90 dias)"),
    (365, "1 Ano (365 dias)"),
)

EVOLUTION_GRID: Tuple[int, ...] = (
    1,
    5,
    10,
    15,
    20,
    30,
    45,
    60,
    75,
    90,
    120,
    150,
    180,
    210,
    240,
    270,
    300,
    330,
    365,
)

COMPONENT_META: Tuple[Tuple[str, str], ...] = (
    ("structural_base", "Minimos Cuadrados (Etapa 1)"),
    ("taylor_o1", "Serie de Taylor Orden 1 (Etapa 2)"),
    ("taylor_o2", "Serie de Taylor Orden 2 (Etapa 2)"),
    ("external_alert", "Simpson 1/3 Compuesto (Etapa 3)"),
)


def _build_normal_bell_points(
    mu_t: float,
    sigma_t_base: float,
    sigma_t_eff: float,
    x_alpha_base: float,
    x_alpha_eff: float,
    points_count: int = 81,
) -> List[NormalBellPoint]:
    """Construye la malla de densidad normal base y ajustada para visualizacion."""
    sigma_ref = max(sigma_t_base, sigma_t_eff)
    if sigma_ref <= 1e-15:
        return [
            NormalBellPoint(
                x_return=mu_t,
                pdf_base=0.0,
                pdf_eff=0.0,
                tail_base=None,
                tail_eff=None,
            )
        ]

    x_min = mu_t - 4.0 * sigma_ref
    x_max = mu_t + 5.0 * sigma_ref
    step = (x_max - x_min) / float(points_count - 1)

    grid: List[NormalBellPoint] = []
    for i in range(points_count):
        x = x_min + float(i) * step
        p_base = normal_pdf(x, mu_t, sigma_t_base) if sigma_t_base > 1e-15 else 0.0
        p_eff = normal_pdf(x, mu_t, sigma_t_eff) if sigma_t_eff > 1e-15 else 0.0
        grid.append(
            NormalBellPoint(
                x_return=x,
                pdf_base=p_base,
                pdf_eff=p_eff,
                tail_base=p_base if x >= x_alpha_base else None,
                tail_eff=p_eff if x >= x_alpha_eff else None,
            )
        )
    return grid


def run_simulation(request: SimulationRequest) -> SimulationResponse:
    """Ejecuta el pipeline completo Business Shell para todos los horizontes y vistas."""
    profile = get_profile(request.profile_id)

    eta = float(request.eta) if request.eta is not None else float(profile.default_eta)
    weights = (
        [float(w) for w in request.weights]
        if request.weights is not None
        else [float(w) for w in profile.default_weights]
    )
    flags = [int(f) for f in request.flags]
    capital = float(request.capital)
    confidence = float(request.confidence)
    z_alpha = normal_quantile(confidence)
    simpson_n = int(request.simpson_n)
    poly_degree = int(request.poly_degree)

    if request.custom_csv_rows is not None:
        dates = [row.date for row in request.custom_csv_rows]
        values = [float(row.value) for row in request.custom_csv_rows]
        data_source = "CSV personalizado"
    else:
        dates, values = load_profile_dataset(profile)
        data_source = profile.dataset_filename

    # Etapa 1: Regresion por Minimos Cuadrados (Global + Local)
    stage1 = analyze_stage1_least_squares(values, degree=poly_degree, local_window=21)
    rmse = math.sqrt(stage1.global_fit.sse / float(stage1.sample_size))
    max_abs_res = max(abs(e) for e in stage1.global_fit.residuals)
    mean_res = sum(stage1.global_fit.residuals) / float(stage1.sample_size)

    local_offset = stage1.sample_size - stage1.local_window_size
    series_points: List[RegressionSeriesPoint] = []
    for idx in range(stage1.sample_size):
        local_pred = (
            stage1.local_predicted_on_global[idx - local_offset]
            if idx >= local_offset
            else None
        )
        ret_val = stage1.returns[idx - 1] if idx >= 1 else None
        series_points.append(
            RegressionSeriesPoint(
                t_index=idx + 1,
                date=dates[idx],
                observed=float(values[idx]),
                global_predicted=stage1.global_fit.predicted[idx],
                residual=stage1.global_fit.residuals[idx],
                local_predicted=local_pred,
                daily_return=ret_val,
            )
        )

    stage1_payload = Stage1Payload(
        sample_size=stage1.sample_size,
        s0=stage1.s0,
        poly_degree=poly_degree,
        local_window_size=stage1.local_window_size,
        coefficients_global=list(stage1.global_fit.coefficients),
        coefficients_local=list(stage1.local_fit.coefficients),
        r_squared=stage1.global_fit.r_squared,
        sse=stage1.global_fit.sse,
        sst=stage1.global_fit.sst,
        rmse=rmse,
        max_abs_residual=max_abs_res,
        mean_residual=mean_res,
        mu_d=stage1.mu_d,
        sigma_d=stage1.sigma_d,
        m_struct=stage1.m_struct,
        m_local=stage1.m_local,
        series=series_points,
    )

    # Filtrado estricto de alerta por ambito sectorial
    alert = request.active_alert
    alert_applied, alert_filter_reason = evaluate_alert_applicability(
        profile, alert.sector if alert is not None else None
    )
    eff_vol_mult = (
        float(alert.volatility_multiplier)
        if (alert_applied and alert is not None)
        else 1.0
    )

    alert_status = AlertEvaluationStatus(
        active_alert=alert,
        alert_applied=alert_applied,
        alert_filter_reason=alert_filter_reason,
        effective_volatility_multiplier=eff_vol_mult,
    )

    # Evaluacion de horizontes primarios (30, 90, 365 dias)
    horizons_out: Dict[str, HorizonEvaluation] = {}
    normal_bells: Dict[str, List[NormalBellPoint]] = {}
    simpson_convergence: Dict[str, List[ConvergenceTableRow]] = {}
    max_delta_s_primary = 0.0

    for horizon_days, horizon_label in PRIMARY_HORIZONS:
        h_key = str(horizon_days)

        # Etapa 1: u1(T)
        u1 = compute_u1(horizon_days, stage1.sigma_d, stage1.m_struct, stage1.m_local)

        # Etapa 2: Taylor O1/O2 -> u2(T), u3(T)
        delta_s = expected_cost_shock(
            stage1.s0, stage1.mu_d, stage1.sigma_d, horizon_days, confidence
        )
        max_delta_s_primary = max(max_delta_s_primary, delta_s)
        tay = taylor_margin_analysis(capital=capital, eta=eta, delta_s=delta_s, s0=stage1.s0)

        # Etapa 3: Simpson 1/3 -> VaR/CVaR base y efectivo + u4(T)
        cvar_base = compute_var_cvar_simpson(
            mu_d=stage1.mu_d,
            sigma_d=stage1.sigma_d,
            horizon_days=horizon_days,
            confidence=confidence,
            n=simpson_n,
            volatility_multiplier=1.0,
        )
        if alert_applied and alert is not None:
            cvar_eff = compute_var_cvar_simpson(
                mu_d=stage1.mu_d,
                sigma_d=stage1.sigma_d,
                horizon_days=horizon_days,
                confidence=confidence,
                n=simpson_n,
                volatility_multiplier=eff_vol_mult,
            )
            alert_exp = alert_decay_exposure(
                horizon_days=horizon_days,
                n=simpson_n,
                severity=alert.severity,
                expected_shock_pct=alert.expected_shock_pct,
                half_life_days=alert.half_life_days,
                m_local=stage1.m_local,
                cvar_shock=cvar_eff.cvar_relative,
                cvar_base=cvar_base.cvar_relative,
            )
            u4 = alert_exp.u4
            avg_decay_int = alert_exp.avg_decay_integral
            cvar_inc = alert_exp.cvar_increment
        else:
            cvar_eff = cvar_base
            u4 = 0.0
            avg_decay_int = 0.0
            cvar_inc = 0.0

        # Etapa 4: Normalizacion y atribucion
        attr = compute_risk_attribution(
            u_values=[u1, tay.u2, tay.u3, u4],
            flags=flags,
            weights=weights,
            k_factors=CALIBRATION_K,
        )

        comp_items = [
            ComponentAttributionItem(
                index=i + 1,
                key=COMPONENT_META[i][0],
                label=COMPONENT_LABELS[i],
                method_source=COMPONENT_META[i][1],
                flag=attr.flags[i],
                weight=attr.weights[i],
                calibration_k=CALIBRATION_K[i],
                u_raw=attr.u_raw[i],
                r_normalized=attr.r_components[i],
                points_contribution=attr.points_attribution[i],
                pct_share=attr.pct_share_attribution[i],
            )
            for i in range(4)
        ]

        horizons_out[h_key] = HorizonEvaluation(
            horizon_days=horizon_days,
            label=horizon_label,
            status=attr.status,  # type: ignore[arg-type]
            r_total=attr.r_total,
            w_active=attr.w_active,
            u_raw=attr.u_raw,
            r_components=attr.r_components,
            points_attribution=attr.points_attribution,
            pct_share_attribution=attr.pct_share_attribution,
            components=comp_items,
            taylor=TaylorHorizonSummary(
                delta_s=tay.delta_s,
                delta_rel=tay.delta_rel,
                value_at_shock=tay.value_at_shock,
                loss_exact=tay.loss_exact,
                loss_o1=tay.loss_o1,
                delta_loss_o2=tay.delta_loss_o2,
                loss_o2=tay.loss_o2,
                truncation_error_o1=tay.truncation_error_o1,
                truncation_error_o2=tay.truncation_error_o2,
                error_reduction_pct=tay.error_reduction_pct,
                u2=tay.u2,
                u3=tay.u3,
            ),
            simpson=SimpsonHorizonSummary(
                mu_t=cvar_eff.mu_t,
                sigma_t_base=cvar_base.sigma_t_eff,
                sigma_t_eff=cvar_eff.sigma_t_eff,
                x_alpha_base=cvar_base.x_alpha,
                x_alpha_eff=cvar_eff.x_alpha,
                x_max_eff=cvar_eff.x_max,
                step_h_eff=cvar_eff.step_h,
                tail_probability_base=cvar_base.tail_probability,
                tail_probability_eff=cvar_eff.tail_probability,
                cvar_base=cvar_base.cvar_relative,
                cvar_eff=cvar_eff.cvar_relative,
                avg_alert_decay_integral=avg_decay_int,
                cvar_increment=cvar_inc,
                u4=u4,
                is_degenerate=cvar_eff.is_degenerate,
            ),
        )

        # Campana normal de densidad y area VaR para cada horizonte
        normal_bells[h_key] = _build_normal_bell_points(
            mu_t=cvar_eff.mu_t,
            sigma_t_base=cvar_base.sigma_t_eff,
            sigma_t_eff=cvar_eff.sigma_t_eff,
            x_alpha_base=cvar_base.x_alpha,
            x_alpha_eff=cvar_eff.x_alpha,
        )

        # Estudio de convergencia Simpson 1/3 (n in {10, 50, 100, 500} vs n_ref=2000)
        conv_rows = simpson_convergence_study(
            mu_d=stage1.mu_d,
            sigma_d=stage1.sigma_d,
            horizon_days=horizon_days,
            confidence=confidence,
            volatility_multiplier=eff_vol_mult,
            n_values=(10, 50, 100, 500),
            n_ref=2000,
        )
        simpson_convergence[h_key] = [
            ConvergenceTableRow(
                n_subintervals=row.n_subintervals,
                step_h=row.step_h,
                tail_probability=row.tail_probability,
                cvar_relative=row.cvar_relative,
                rel_error_tail_prob=row.rel_error_tail_prob,
                rel_error_cvar=row.rel_error_cvar,
                abs_error_vs_one_minus_alpha=row.abs_error_vs_one_minus_alpha,
            )
            for row in conv_rows
        ]

    # Barrido de sensibilidad de Taylor (para grafica y Hoja 3 de Excel)
    sweep_raw = taylor_sensitivity_sweep(
        capital=capital,
        eta=eta,
        s0=stage1.s0,
        max_delta_s=max_delta_s_primary,
        steps=20,
    )
    taylor_sweep = [
        TaylorChartPoint(
            delta_rel=pt.delta_rel,
            delta_s=pt.delta_s,
            loss_exact=pt.loss_exact,
            loss_o1=pt.loss_o1,
            delta_loss_o2=pt.delta_loss_o2,
            loss_o2=pt.loss_o2,
            truncation_error_o1=pt.truncation_error_o1,
            truncation_error_o2=pt.truncation_error_o2,
            error_reduction_pct=pt.error_reduction_pct,
        )
        for pt in sweep_raw
    ]

    # Curva continua multi-horizonte R(t) para t in EVOLUTION_GRID
    evolution_curve: List[EvolutionCurvePoint] = []
    decay_lambda = (
        math.log(2.0) / float(alert.half_life_days)
        if (alert_applied and alert is not None)
        else 0.0
    )
    for t_day in EVOLUTION_GRID:
        u1_t = compute_u1(t_day, stage1.sigma_d, stage1.m_struct, stage1.m_local)
        ds_t = expected_cost_shock(
            stage1.s0, stage1.mu_d, stage1.sigma_d, t_day, confidence
        )
        tay_t = taylor_margin_analysis(capital=capital, eta=eta, delta_s=ds_t, s0=stage1.s0)
        if alert_applied and alert is not None:
            cvar_b_t = compute_var_cvar_simpson(
                stage1.mu_d, stage1.sigma_d, t_day, confidence, simpson_n, 1.0
            )
            cvar_e_t = compute_var_cvar_simpson(
                stage1.mu_d, stage1.sigma_d, t_day, confidence, simpson_n, eff_vol_mult
            )
            u4_t = alert_decay_exposure(
                horizon_days=t_day,
                n=simpson_n,
                severity=alert.severity,
                expected_shock_pct=alert.expected_shock_pct,
                half_life_days=alert.half_life_days,
                m_local=stage1.m_local,
                cvar_shock=cvar_e_t.cvar_relative,
                cvar_base=cvar_b_t.cvar_relative,
            ).u4
            g_inst = (
                (alert.severity + alert.expected_shock_pct)
                * math.exp(-decay_lambda * float(t_day))
                * (1.0 + 0.5 * (max(0.0, stage1.m_local) * 30.0) / (1.0 + float(t_day) / 30.0))
            )
        else:
            u4_t = 0.0
            g_inst = 0.0

        attr_t = compute_risk_attribution([u1_t, tay_t.u2, tay_t.u3, u4_t], flags, weights)
        evolution_curve.append(
            EvolutionCurvePoint(
                horizon_days=t_day,
                r_total=attr_t.r_total,
                r1_structural=attr_t.r_components[0],
                r2_taylor_o1=attr_t.r_components[1],
                r3_taylor_o2=attr_t.r_components[2],
                r4_alert=attr_t.r_components[3],
                alert_instant_intensity=g_inst,
            )
        )

    metadata = SimulationMetadata(
        profile_id=profile.profile_id,
        profile_name=profile.name,
        sector=profile.sector,
        accepted_alert_sectors=list(profile.accepted_alert_sectors),
        cost_driver_label=profile.cost_driver_label,
        monitored_variables=list(profile.monitored_variables),
        currency_label=profile.currency_label,
        data_source=data_source,
        capital=capital,
        eta=eta,
        confidence=confidence,
        z_alpha=z_alpha,
        simpson_n=simpson_n,
        poly_degree=poly_degree,
        flags=flags,
        weights=weights,
        calibration_k=list(CALIBRATION_K),
    )

    return SimulationResponse(
        metadata=metadata,
        alert_status=alert_status,
        stage1=stage1_payload,
        horizons=horizons_out,
        taylor_sweep=taylor_sweep,
        normal_bells=normal_bells,
        evolution_curve=evolution_curve,
        simpson_convergence=simpson_convergence,
    )
