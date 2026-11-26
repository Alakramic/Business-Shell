"""Etapa 1: Regresion por Minimos Cuadrados y Eliminacion Gaussiana con Pivoteo Parcial.

Implementacion pura en Python utilizando exclusivamente `math` y estructuras estandar.
Prohibido el uso de librerias numericas de caja negra.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Sequence, Tuple


class SingularMatrixError(ValueError):
    """Excepcion lanzada cuando el sistema normal es singular o mal condicionado."""


@dataclass(frozen=True)
class LeastSquaresFit:
    """Resultado de un ajuste polinomial por minimos cuadrados ordinarios."""

    degree: int
    coefficients: List[float]
    predicted: List[float]
    residuals: List[float]
    r_squared: float
    sse: float
    sst: float
    derivative_at_end: float


@dataclass(frozen=True)
class Stage1Analysis:
    """Resumen completo de la Etapa 1 (Global + Local + Estadisticas de retornos)."""

    sample_size: int
    s0: float
    returns: List[float]
    mu_d: float
    sigma_d: float
    global_fit: LeastSquaresFit
    local_fit: LeastSquaresFit
    local_window_size: int
    local_t_indices: List[float]
    local_predicted_on_global: List[float]
    m_struct: float
    m_local: float


def build_normal_equations(
    t_values: Sequence[float],
    s_values: Sequence[float],
    degree: int,
) -> Tuple[List[List[float]], List[float]]:
    """Construye el sistema de ecuaciones normales A * c = b para regresion polinomial.

    Formulas:
        A[i][j] = sum_{k=1}^{m} t_k^{i + j}
        b[i]    = sum_{k=1}^{m} S_k * t_k^{i}
    para i, j en {0, 1, ..., degree}.

    Args:
        t_values (Sequence[float]): Vector de abscisas temporales t_k (longitud m).
        s_values (Sequence[float]): Vector de observaciones S_k (longitud m).
        degree (int): Grado polinomial d >= 1.

    Returns:
        Tuple[List[List[float]], List[float]]: Matriz simetrica A de dimension
            (d+1) x (d+1) y vector columna b de dimension (d+1).

    Complexity:
        Temporal: O(m * d^2) al precomputar las sumas de potencias S_p = sum t_k^p.
        Espacial: O(d^2) para almacenar la matriz A y los vectores auxiliares.
    """
    m = len(t_values)
    if m == 0 or m != len(s_values):
        raise ValueError("Las series t_values y s_values deben tener la misma longitud positiva.")
    if not isinstance(degree, int) or isinstance(degree, bool) or degree < 1:
        raise ValueError("El grado polinomial d debe ser un entero >= 1.")
    if m <= degree:
        raise ValueError(
            f"Se requieren al menos {degree + 1} observaciones para ajustar grado {degree}."
        )

    size = degree + 1
    max_power = 2 * degree
    power_sums = [0.0] * (max_power + 1)
    vector_b = [0.0] * size

    for t_val, s_val in zip(t_values, s_values):
        t_f = float(t_val)
        s_f = float(s_val)
        if not (math.isfinite(t_f) and math.isfinite(s_f)):
            raise ValueError("Los datos de entrada contienen valores no finitos (NaN/Inf).")

        t_pow = 1.0
        for p in range(max_power + 1):
            power_sums[p] += t_pow
            if p < size:
                vector_b[p] += s_f * t_pow
            t_pow *= t_f

    matrix_a: List[List[float]] = [
        [power_sums[i + j] for j in range(size)] for i in range(size)
    ]
    return matrix_a, vector_b


def gaussian_elimination_partial_pivot(
    matrix_a: Sequence[Sequence[float]],
    vector_b: Sequence[float],
    pivot_tol: float = 1e-12,
) -> List[float]:
    """Resuelve el sistema lineal A * x = b por Eliminacion Gaussiana con Pivoteo Parcial.

    En cada etapa k se selecciona la fila pivote p >= k que maximiza |a[p][k]|,
    se intercambian filas y se verifica |a[k][k]| > pivot_tol para evitar divisiones
    por cero o sistemas singulares. Luego se aplica sustitucion hacia atras.

    Args:
        matrix_a (Sequence[Sequence[float]]): Matriz cuadrada A de dimension n x n.
        vector_b (Sequence[float]): Vector del lado derecho b de longitud n.
        pivot_tol (float): Umbral minimo de magnitud para el pivote (por defecto 1e-12).

    Returns:
        List[float]: Vector solucion x de longitud n en punto flotante float64.

    Raises:
        ValueError: Si la matriz no es cuadrada o sus dimensiones no coinciden con b.
        SingularMatrixError: Si el pivote maximo absoluto es <= pivot_tol.

    Complexity:
        Temporal: O(n^3) donde n = d + 1.
        Espacial: O(n^2) para la copia de la matriz aumentada.
    """
    n = len(matrix_a)
    if n == 0 or len(vector_b) != n:
        raise ValueError("Dimensiones invalidas para el sistema lineal A * x = b.")
    for row in matrix_a:
        if len(row) != n:
            raise ValueError("La matriz A debe ser estrictamente cuadrada.")

    # Construir copia de la matriz aumentada [A | b]
    aug: List[List[float]] = [
        [float(matrix_a[i][j]) for j in range(n)] + [float(vector_b[i])]
        for i in range(n)
    ]

    # Eliminacion hacia adelante con pivoteo parcial
    for k in range(n):
        pivot_row = k
        max_abs = abs(aug[k][k])
        for r in range(k + 1, n):
            val = abs(aug[r][k])
            if val > max_abs:
                max_abs = val
                pivot_row = r

        if not math.isfinite(max_abs) or max_abs <= pivot_tol:
            raise SingularMatrixError(
                f"Matriz singular o mal condicionada en columna {k}: "
                f"|pivote| = {max_abs:.6e} <= {pivot_tol:.1e}."
            )

        if pivot_row != k:
            aug[k], aug[pivot_row] = aug[pivot_row], aug[k]

        pivot_val = aug[k][k]
        for i in range(k + 1, n):
            factor = aug[i][k] / pivot_val
            aug[i][k] = 0.0
            for j in range(k + 1, n + 1):
                aug[i][j] -= factor * aug[k][j]

    # Sustitucion hacia atras
    solution = [0.0] * n
    for i in range(n - 1, -1, -1):
        rhs = aug[i][n]
        for j in range(i + 1, n):
            rhs -= aug[i][j] * solution[j]
        diag = aug[i][i]
        if not math.isfinite(diag) or abs(diag) <= pivot_tol:
            raise SingularMatrixError(
                f"Pivote diagonal nulo en sustitucion hacia atras (fila {i})."
            )
        solution[i] = rhs / diag

    return solution


def evaluate_polynomial(coefficients: Sequence[float], x: float) -> float:
    """Evalua P(x) = sum_{j=0}^{d} c_j * x^j usando el esquema de Horner.

    Args:
        coefficients (Sequence[float]): Coeficientes [c_0, c_1, ..., c_d].
        x (float): Punto de evaluacion.

    Returns:
        float: Valor escalar P(x).

    Complexity:
        Temporal: O(d) donde d es el grado del polinomio.
        Espacial: O(1).
    """
    acc = 0.0
    for coeff in reversed(coefficients):
        acc = acc * x + coeff
    return acc


def evaluate_polynomial_derivative(coefficients: Sequence[float], x: float) -> float:
    """Evalua la primera derivada P'(x) = sum_{j=1}^{d} j * c_j * x^{j-1}.

    Args:
        coefficients (Sequence[float]): Coeficientes [c_0, c_1, ..., c_d].
        x (float): Punto de evaluacion.

    Returns:
        float: Valor de la derivada P'(x).

    Complexity:
        Temporal: O(d).
        Espacial: O(1).
    """
    d = len(coefficients) - 1
    if d < 1:
        return 0.0
    acc = 0.0
    for j in range(d, 0, -1):
        acc = acc * x + float(j) * coefficients[j]
    return acc


def polynomial_least_squares(
    t_values: Sequence[float],
    s_values: Sequence[float],
    degree: int,
    pivot_tol: float = 1e-12,
) -> LeastSquaresFit:
    """Ejecuta el ajuste polinomial completo por minimos cuadrados ordinarios.

    Construye el sistema normal A * c = b, lo resuelve con eliminacion gaussiana
    con pivoteo parcial y calcula predicciones, residuos, R^2 y derivada terminal.

    Args:
        t_values (Sequence[float]): Instantes de tiempo t_k.
        s_values (Sequence[float]): Serie historica observada S_k.
        degree (int): Grado polinomial d >= 1.
        pivot_tol (float): Umbral minimo de pivote para deteccion de singularidad.

    Returns:
        LeastSquaresFit: Estructura con coeficientes, serie ajustada, residuos,
            R^2, SSE, SST y derivada evaluada en t_m.

    Complexity:
        Temporal: O(d^3 + m * d^2) donde m es el numero de observaciones y d el grado.
        Espacial: O(m + d^2).
    """
    matrix_a, vector_b = build_normal_equations(t_values, s_values, degree)
    coefficients = gaussian_elimination_partial_pivot(matrix_a, vector_b, pivot_tol=pivot_tol)

    m = len(s_values)
    predicted = [evaluate_polynomial(coefficients, float(t)) for t in t_values]
    residuals = [float(s) - s_hat for s, s_hat in zip(s_values, predicted)]
    s_mean = sum(float(s) for s in s_values) / float(m)

    sse = sum(e * e for e in residuals)
    sst = sum((float(s) - s_mean) ** 2 for s in s_values)

    if sst <= 1e-18:
        # Serie constante: ajuste exacto si SSE tambien es cero
        r_squared = 1.0 if sse <= 1e-18 else 0.0
    else:
        r_squared = 1.0 - (sse / sst)

    deriv_end = evaluate_polynomial_derivative(coefficients, float(t_values[-1]))

    return LeastSquaresFit(
        degree=degree,
        coefficients=coefficients,
        predicted=predicted,
        residuals=residuals,
        r_squared=r_squared,
        sse=sse,
        sst=sst,
        derivative_at_end=deriv_end,
    )


def compute_daily_returns_stats(s_values: Sequence[float]) -> Tuple[List[float], float, float]:
    """Calcula los retornos relativos diarios r_k, su media mu_d y volatilidad sigma_d.

    Formulas:
        r_k     = (S_k - S_{k-1}) / S_{k-1}, k = 2..m
        mu_d    = (1 / (m - 1)) * sum_{k=2}^{m} r_k
        sigma_d = sqrt((1 / (m - 2)) * sum_{k=2}^{m} (r_k - mu_d)^2)

    Args:
        s_values (Sequence[float]): Serie historica estrictamente positiva (m >= 3).

    Returns:
        Tuple[List[float], float, float]: (lista de retornos r_k, media mu_d,
            volatilidad muestral diaria sigma_d).

    Complexity:
        Temporal: O(m).
        Espacial: O(m) para almacenar el vector de retornos.
    """
    m = len(s_values)
    if m < 3:
        raise ValueError("Se requieren al menos 3 observaciones para estimar media y volatilidad.")

    returns: List[float] = []
    for k in range(1, m):
        prev_s = float(s_values[k - 1])
        curr_s = float(s_values[k])
        if not (math.isfinite(prev_s) and math.isfinite(curr_s)):
            raise ValueError("La serie contiene valores no finitos (NaN/Inf).")
        if prev_s <= 0.0 or curr_s <= 0.0:
            raise ValueError("Todos los valores de precio/costo S_k deben ser estrictamente positivos.")
        returns.append((curr_s - prev_s) / prev_s)

    n_ret = len(returns)  # m - 1
    mu_d = sum(returns) / float(n_ret)
    variance = sum((r - mu_d) ** 2 for r in returns) / float(n_ret - 1)  # m - 2
    sigma_d = math.sqrt(max(0.0, variance))
    return returns, mu_d, sigma_d


def analyze_stage1_least_squares(
    s_values: Sequence[float],
    degree: int = 1,
    local_window: int = 21,
) -> Stage1Analysis:
    """Ejecuta el analisis completo de la Etapa 1: ajuste global y ventana local.

    Realiza:
      1. Ajuste estructural global sobre toda la serie t_k in {1, ..., m} con grado d in {1, 2}.
      2. Ajuste de ventana local sobre los ultimos min(21, m) dias con grado d = 1.
      3. Estimacion de mu_d, sigma_d, m_struct = S'_global(t_m)/S_0 y m_local = c_{1,local}/S_0.

    Args:
        s_values (Sequence[float]): Serie historica ordenada cronologicamente (m >= 3).
        degree (int): Grado del ajuste global (1 o 2).
        local_window (int): Tamano de la ventana local reciente (por defecto 21 dias).

    Returns:
        Stage1Analysis: Objeto con ambos ajustes y metricas estadisticas normalizadas.

    Complexity:
        Temporal: O(d^3 + m * d^2).
        Espacial: O(m + d^2).
    """
    if degree not in (1, 2):
        raise ValueError("El grado polinomial global permitido es d in {1, 2}.")

    m = len(s_values)
    returns, mu_d, sigma_d = compute_daily_returns_stats(s_values)
    s0 = float(s_values[-1])

    t_global = [float(k) for k in range(1, m + 1)]
    global_fit = polynomial_least_squares(t_global, s_values, degree=degree)

    w = min(local_window, m)
    if w < 2:
        raise ValueError("La ventana local debe tener al menos 2 observaciones.")
    local_s = [float(x) for x in s_values[m - w :]]
    # Coordenada relativa u in {1..w} para condicionamiento optimo; la pendiente c_1 es invariante
    t_local_rel = [float(u) for u in range(1, w + 1)]
    local_fit = polynomial_least_squares(t_local_rel, local_s, degree=1)

    local_t_indices = [float(k) for k in range(m - w + 1, m + 1)]
    m_struct = global_fit.derivative_at_end / s0
    m_local = local_fit.coefficients[1] / s0

    return Stage1Analysis(
        sample_size=m,
        s0=s0,
        returns=returns,
        mu_d=mu_d,
        sigma_d=sigma_d,
        global_fit=global_fit,
        local_fit=local_fit,
        local_window_size=w,
        local_t_indices=local_t_indices,
        local_predicted_on_global=list(local_fit.predicted),
        m_struct=m_struct,
        m_local=m_local,
    )


def compute_u1(
    horizon_days: float,
    sigma_d: float,
    m_struct: float,
    m_local: float,
) -> float:
    """Calcula la salida bruta u_1(T) de la Etapa 1 para el horizonte T dias.

    Formula:
        u_1(T) = sigma_d * sqrt(T)
                 + max(0, m_struct) * T
                 + max(0, m_local - m_struct) * (30 * T) / (T + 30)

    Args:
        horizon_days (float): Horizonte temporal T > 0 en dias.
        sigma_d (float): Volatilidad diaria muestral >= 0.
        m_struct (float): Pendiente estructural normalizada S'_global(t_m) / S_0.
        m_local (float): Pendiente local normalizada c_{1,local} / S_0.

    Returns:
        float: Exposicion estructural y de aceleracion local u_1(T) >= 0.

    Complexity:
        Temporal: O(1).
        Espacial: O(1).
    """
    if horizon_days <= 0.0:
        raise ValueError("El horizonte temporal T debe ser estrictamente positivo.")
    if sigma_d < 0.0:
        raise ValueError("La volatilidad diaria sigma_d no puede ser negativa.")

    t_f = float(horizon_days)
    diffusion = sigma_d * math.sqrt(t_f)
    structural_drift = max(0.0, m_struct) * t_f
    local_acceleration = max(0.0, m_local - m_struct) * ((30.0 * t_f) / (t_f + 30.0))
    return diffusion + structural_drift + local_acceleration
