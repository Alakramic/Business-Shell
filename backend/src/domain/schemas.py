"""Esquemas Pydantic v2 para solicitudes, respuestas, alertas y carga de CSV."""

from __future__ import annotations

import math
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator


class TimeSeriesRow(BaseModel):
    """Observacion individual (fecha, valor) de una serie historica."""

    date: str = Field(..., min_length=1, description="Fecha ISO o etiqueta temporal")
    value: float = Field(..., gt=0.0, description="Precio o costo estrictamente positivo")

    @field_validator("value")
    @classmethod
    def check_finite_value(cls, v: float) -> float:
        if not math.isfinite(v) or v <= 0.0:
            raise ValueError("El valor de la serie debe ser finito y estrictamente positivo.")
        return v


class ExternalAlert(BaseModel):
    """Contrato JSON estricto de alerta externa desacoplada (Seccion 4.3)."""

    alert_id: str = Field(..., min_length=1, max_length=64)
    sector: str = Field(..., min_length=1, max_length=32)
    label: str = Field(..., min_length=1, max_length=240)
    severity: float = Field(..., ge=0.0, le=1.0)
    volatility_multiplier: float = Field(..., gt=0.0, le=10.0)
    expected_shock_pct: float = Field(..., ge=0.0, le=5.0)
    half_life_days: float = Field(..., gt=0.0, le=3650.0)
    timestamp: str = Field(..., min_length=1, max_length=64)

    @field_validator("sector")
    @classmethod
    def normalize_sector(cls, v: str) -> str:
        return v.strip().upper()


class SimulationRequest(BaseModel):
    """Payload de entrada para ejecucion del motor Business Shell y exportadores."""

    profile_id: Literal["TECH_IMPORT", "CATERING_LOCAL"] = "TECH_IMPORT"
    capital: float = Field(default=100000.0, gt=0.0, description="Capital operativo C_0 > 0")
    eta: Optional[float] = Field(
        default=None,
        gt=0.0,
        le=10.0,
        description="Exponente sectorial de apalancamiento (usa el del perfil si se omite)",
    )
    confidence: float = Field(
        default=0.95,
        gt=0.5,
        lt=0.999,
        description="Nivel de confianza alpha en (0.5, 0.999)",
    )
    simpson_n: int = Field(
        default=100,
        ge=2,
        le=4000,
        description="Numero par de subintervalos para Simpson 1/3 compuesto",
    )
    poly_degree: Literal[1, 2] = Field(
        default=1,
        description="Grado polinomial global de Minimos Cuadrados (1 o 2)",
    )
    flags: List[int] = Field(
        default_factory=lambda: [1, 1, 1, 1],
        min_length=4,
        max_length=4,
        description="Feature flags binarios [f1, f2, f3, f4]",
    )
    weights: Optional[List[float]] = Field(
        default=None,
        min_length=4,
        max_length=4,
        description="Pesos contextuales [w1, w2, w3, w4] (usa los del perfil si se omite)",
    )
    active_alert: Optional[ExternalAlert] = Field(
        default=None,
        description="Alerta externa opcional ya estructurada",
    )
    custom_csv_rows: Optional[List[TimeSeriesRow]] = Field(
        default=None,
        description="Serie historica personalizada cargada via CSV (minimo 3 filas)",
    )

    @field_validator("simpson_n")
    @classmethod
    def check_even_simpson_n(cls, v: int) -> int:
        if v < 2 or (v % 2 != 0):
            raise ValueError("simpson_n debe ser un entero par >= 2 (regla de Simpson 1/3).")
        return v

    @field_validator("flags")
    @classmethod
    def check_binary_flags(cls, v: List[int]) -> List[int]:
        if len(v) != 4 or any(f not in (0, 1) for f in v):
            raise ValueError("flags debe contener exactamente 4 valores binarios (0 o 1).")
        return v

    @field_validator("weights")
    @classmethod
    def check_non_negative_weights(cls, v: Optional[List[float]]) -> Optional[List[float]]:
        if v is None:
            return None
        if len(v) != 4 or any((not math.isfinite(w)) or w < 0.0 for w in v):
            raise ValueError("weights debe contener exactamente 4 valores finitos >= 0.")
        return v

    @field_validator("custom_csv_rows")
    @classmethod
    def check_custom_rows(cls, v: Optional[List[TimeSeriesRow]]) -> Optional[List[TimeSeriesRow]]:
        if v is not None and len(v) < 3:
            raise ValueError("Una serie CSV personalizada requiere al menos 3 observaciones.")
        return v


class ComponentAttributionItem(BaseModel):
    """Detalle por componente de la Etapa 4."""

    index: int
    key: str
    label: str
    method_source: str
    flag: int
    weight: float
    calibration_k: float
    u_raw: float
    r_normalized: float
    points_contribution: float
    pct_share: float


class TaylorHorizonSummary(BaseModel):
    """Metricas de Series de Taylor para un horizonte T."""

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


class SimpsonHorizonSummary(BaseModel):
    """Metricas de Simpson 1/3 para un horizonte T."""

    mu_t: float
    sigma_t_base: float
    sigma_t_eff: float
    x_alpha_base: float
    x_alpha_eff: float
    x_max_eff: float
    step_h_eff: float
    tail_probability_base: float
    tail_probability_eff: float
    cvar_base: float
    cvar_eff: float
    avg_alert_decay_integral: float
    cvar_increment: float
    u4: float
    is_degenerate: bool


class HorizonEvaluation(BaseModel):
    """Evaluacion completa de riesgo para un horizonte (30, 90 o 365 dias)."""

    horizon_days: int
    label: str
    status: Literal["OK", "NO_ACTIVE_SOURCES"]
    r_total: float
    w_active: float
    u_raw: List[float]
    r_components: List[float]
    points_attribution: List[float]
    pct_share_attribution: List[float]
    components: List[ComponentAttributionItem]
    taylor: TaylorHorizonSummary
    simpson: SimpsonHorizonSummary


class ConvergenceTableRow(BaseModel):
    """Fila de convergencia de Simpson 1/3."""

    n_subintervals: int
    step_h: float
    tail_probability: float
    cvar_relative: float
    rel_error_tail_prob: float
    rel_error_cvar: float
    abs_error_vs_one_minus_alpha: float


class RegressionSeriesPoint(BaseModel):
    """Punto de la serie historica y ajustes de Minimos Cuadrados."""

    t_index: int
    date: str
    observed: float
    global_predicted: float
    residual: float
    local_predicted: Optional[float] = None
    daily_return: Optional[float] = None


class TaylorChartPoint(BaseModel):
    """Punto de la curva de sensibilidad Exacta vs Taylor O1 vs Taylor O2."""

    delta_rel: float
    delta_s: float
    loss_exact: float
    loss_o1: float
    delta_loss_o2: float
    loss_o2: float
    truncation_error_o1: float
    truncation_error_o2: float
    error_reduction_pct: float


class NormalBellPoint(BaseModel):
    """Punto de la campana normal con marca de cola VaR para visualizacion."""

    x_return: float
    pdf_base: float
    pdf_eff: float
    tail_base: Optional[float] = None
    tail_eff: Optional[float] = None


class EvolutionCurvePoint(BaseModel):
    """Punto de la curva continua multi-horizonte R(t)."""

    horizon_days: int
    r_total: float
    r1_structural: float
    r2_taylor_o1: float
    r3_taylor_o2: float
    r4_alert: float
    alert_instant_intensity: float


class Stage1Payload(BaseModel):
    """Resultados detallados de la Etapa 1 (Minimos Cuadrados)."""

    sample_size: int
    s0: float
    poly_degree: int
    local_window_size: int
    coefficients_global: List[float]
    coefficients_local: List[float]
    r_squared: float
    sse: float
    sst: float
    rmse: float
    max_abs_residual: float
    mean_residual: float
    mu_d: float
    sigma_d: float
    m_struct: float
    m_local: float
    series: List[RegressionSeriesPoint]


class AlertEvaluationStatus(BaseModel):
    """Estado auditable de filtrado y aplicacion de la alerta externa."""

    active_alert: Optional[ExternalAlert]
    alert_applied: bool
    alert_filter_reason: str
    effective_volatility_multiplier: float


class SimulationMetadata(BaseModel):
    """Metadatos de entrada efectivos de la simulacion."""

    profile_id: str
    profile_name: str
    sector: str
    accepted_alert_sectors: List[str]
    cost_driver_label: str
    monitored_variables: List[str] = Field(default_factory=list)
    currency_label: str
    data_source: str
    capital: float
    eta: float
    confidence: float
    z_alpha: float
    simpson_n: int
    poly_degree: int
    flags: List[int]
    weights: List[float]
    calibration_k: List[float]


class SimulationResponse(BaseModel):
    """Respuesta completa de POST /api/simulate."""

    metadata: SimulationMetadata
    alert_status: AlertEvaluationStatus
    stage1: Stage1Payload
    horizons: Dict[str, HorizonEvaluation]
    taylor_sweep: List[TaylorChartPoint]
    normal_bells: Dict[str, List[NormalBellPoint]]
    evolution_curve: List[EvolutionCurvePoint]
    simpson_convergence: Dict[str, List[ConvergenceTableRow]]


class UploadCsvResponse(BaseModel):
    """Respuesta de validacion y carga de archivo CSV."""

    filename: str
    row_count: int
    date_start: str
    date_end: str
    min_value: float
    max_value: float
    last_value: float
    rows: List[TimeSeriesRow]


class ProfileInfoResponse(BaseModel):
    """Informacion publica de un perfil de ambito."""

    profile_id: str
    name: str
    short_name: str
    sector: str
    description: str
    cost_driver_label: str
    monitored_variables: List[str] = Field(default_factory=list)
    currency_label: str
    accepted_alert_sectors: List[str]
    default_eta: float
    default_capital: float
    default_weights: List[float]
    dataset_filename: str


class ProfilesCatalogResponse(BaseModel):
    """Catalogo de perfiles, alertas preset y ultima alerta inyectada."""

    profiles: List[ProfileInfoResponse]
    preset_alerts: List[ExternalAlert]
    injected_alert: Optional[ExternalAlert] = None
