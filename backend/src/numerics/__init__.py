"""Nucleo numerico puro desde cero para Business Shell.

Contiene unicamente implementaciones propias usando la biblioteca estandar `math`
de Python, sin dependencias de caja negra (scipy, numpy, sklearn, statsmodels).
"""

from .attribution import (
    CALIBRATION_K,
    AttributionResult,
    compute_risk_attribution,
    normalize_component,
)
from .least_squares import (
    LeastSquaresFit,
    SingularMatrixError,
    Stage1Analysis,
    analyze_stage1_least_squares,
    build_normal_equations,
    compute_daily_returns_stats,
    compute_u1,
    gaussian_elimination_partial_pivot,
    polynomial_least_squares,
)
from .simpson import (
    AlertExposureResult,
    ConvergenceRow,
    SimpsonVarCvarResult,
    alert_decay_exposure,
    compute_var_cvar_simpson,
    normal_pdf,
    simpson_convergence_study,
    simpson_one_third,
)
from .taylor import (
    TaylorAnalysisResult,
    TaylorSweepPoint,
    expected_cost_shock,
    margin_erosion_value,
    normal_quantile,
    taylor_margin_analysis,
    taylor_sensitivity_sweep,
)

__all__ = [
    "CALIBRATION_K",
    "AttributionResult",
    "compute_risk_attribution",
    "normalize_component",
    "LeastSquaresFit",
    "SingularMatrixError",
    "Stage1Analysis",
    "analyze_stage1_least_squares",
    "build_normal_equations",
    "compute_daily_returns_stats",
    "compute_u1",
    "gaussian_elimination_partial_pivot",
    "polynomial_least_squares",
    "AlertExposureResult",
    "ConvergenceRow",
    "SimpsonVarCvarResult",
    "alert_decay_exposure",
    "compute_var_cvar_simpson",
    "normal_pdf",
    "simpson_convergence_study",
    "simpson_one_third",
    "TaylorAnalysisResult",
    "TaylorSweepPoint",
    "expected_cost_shock",
    "margin_erosion_value",
    "normal_quantile",
    "taylor_margin_analysis",
    "taylor_sensitivity_sweep",
]
