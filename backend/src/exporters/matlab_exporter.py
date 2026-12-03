"""Exportador dinamico de script MATLAB / GNU Octave (.m) 100% autocontenido.

Genera codigo puro sin toolboxes de pago que reproduce exactamente a 5 decimales
los calculos de Minimos Cuadrados, Series de Taylor O1/O2, Simpson 1/3 y
Atribucion Ponderada, ademas de una figura subplot(2,2,...) de 4 paneles.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import List

from ..domain.schemas import SimulationResponse


def _matlab_escape(text: str) -> str:
    """Escapa comillas simples para literales de texto de MATLAB/Octave."""
    return text.replace("'", "''")


def _format_matlab_vector(values: List[float], per_line: int = 6) -> str:
    """Formatea un vector numerico de Python como vector columna (m x 1) de MATLAB.

    Usa punto y coma (;) entre cada elemento para preservar el orden cronologico
    exacto en cualquier longitud m (evitando matrices 2D reordenadas por S(:)).
    """
    chunks: List[str] = []
    for i in range(0, len(values), per_line):
        row = "; ".join(f"{v:.10f}" for v in values[i : i + per_line])
        chunks.append(f"    {row}")
    return "[\n" + "; ...\n".join(chunks) + "\n]"


def generate_matlab_script(sim: SimulationResponse) -> str:
    """Construye un script .m autocontenido y reproducible a partir de SimulationResponse."""
    meta = sim.metadata
    alert_st = sim.alert_status
    alert = alert_st.active_alert
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    s_values = [pt.observed for pt in sim.stage1.series]
    s_vec_literal = _format_matlab_vector(s_values, per_line=6)

    flags_literal = f"[{', '.join(str(f) for f in meta.flags)}]"
    weights_literal = f"[{', '.join(f'{w:.10f}' for w in meta.weights)}]"
    k_literal = f"[{', '.join(f'{k:.10f}' for k in meta.calibration_k)}]"

    if alert_st.alert_applied and alert is not None:
        alert_applied_num = 1
        alert_id_str = _matlab_escape(alert.alert_id)
        alert_sector_str = _matlab_escape(alert.sector)
        alert_label_str = _matlab_escape(alert.label)
        alert_sev = alert.severity
        alert_vol_mult = alert.volatility_multiplier
        alert_shock_pct = alert.expected_shock_pct
        alert_half_life = alert.half_life_days
    else:
        alert_applied_num = 0
        alert_id_str = _matlab_escape(alert.alert_id) if alert else "NINGUNA"
        alert_sector_str = _matlab_escape(alert.sector) if alert else "N/A"
        alert_label_str = _matlab_escape(alert.label) if alert else "Sin alerta aplicada"
        alert_sev = 0.0
        alert_vol_mult = 1.0
        alert_shock_pct = 0.0
        alert_half_life = 1.0

    filter_reason_str = _matlab_escape(alert_st.alert_filter_reason)
    profile_name_str = _matlab_escape(meta.profile_name)
    profile_id_str = _matlab_escape(meta.profile_id)
    sector_str = _matlab_escape(meta.sector)
    data_source_str = _matlab_escape(meta.data_source)

    script = f"""function business_shell_export()
% =========================================================================
% Business Shell - Script Auditable y Autocontenido para MATLAB / GNU Octave
% =========================================================================
% Generado automaticamente : {generated_at}
% Perfil de Ambito         : {profile_id_str} ({profile_name_str})
% Sector Economico         : {sector_str}
% Fuente de Datos          : {data_source_str} ({sim.stage1.sample_size} observaciones)
% Capital Operativo (C0)   : {meta.capital:.5f}
% Apalancamiento (eta)     : {meta.eta:.5f}
% Confianza (alpha)        : {meta.confidence:.5f} (z_alpha = {meta.z_alpha:.5f})
% Subintervalos Simpson n  : {meta.simpson_n}
% Grado Polinomial Global  : {meta.poly_degree}
% Feature Flags [f1..f4]   : {flags_literal}
% Pesos [w1..w4]           : [{', '.join(f'{w:.5f}' for w in meta.weights)}]
% Alerta Aplicada          : {alert_applied_num} ({alert_id_str} | Sector: {alert_sector_str})
% Estado Filtrado Alerta   : {filter_reason_str}
% =========================================================================
% Ejecutable sin toolboxes pagos. Todos los metodos numericos estan
% implementados desde cero (Regresion por Minimos Cuadrados,
% Series de Taylor O1/O2 e Integracion por Simpson 1/3 Compuesto).
% =========================================================================

clc;

%% 1. Parametros y Serie Historica Exacta
profile_id   = '{profile_id_str}';
profile_name = '{profile_name_str}';
C0           = {meta.capital:.10f};
eta          = {meta.eta:.10f};
alpha_conf   = {meta.confidence:.10f};
z_alpha      = {meta.z_alpha:.10f};
simpson_n    = {meta.simpson_n};
poly_deg     = {meta.poly_degree};
flags        = {flags_literal};
weights      = {weights_literal};
k_cal        = {k_literal};

alert_applied    = {alert_applied_num};
alert_label      = '{alert_label_str}';
alert_reason     = '{filter_reason_str}';
alert_severity   = {alert_sev:.10f};
alert_vol_mult   = {alert_vol_mult:.10f};
alert_shock_pct  = {alert_shock_pct:.10f};
alert_half_life  = {alert_half_life:.10f};

S = {s_vec_literal};
S = S(:);
m = length(S);
t_global = (1:m)';
S0 = S(end);

%% 2. Etapa 1: Regresion por Minimos Cuadrados (Global y Ventana Local 21d)
returns = (S(2:end) - S(1:end-1)) ./ S(1:end-1);
mu_d = sum(returns) / (m - 1);
sigma_d = sqrt(sum((returns - mu_d).^2) / (m - 2));

[c_global, S_hat_global, R2_global, deriv_end] = poly_lsq_pure(t_global, S, poly_deg);
m_struct = deriv_end / S0;

w_local = min(21, m);
S_local = S(m - w_local + 1 : m);
u_local = (1:w_local)';
[c_local, S_hat_local, ~, ~] = poly_lsq_pure(u_local, S_local, 1);
m_local = c_local(2) / S0;
t_local_idx = (m - w_local + 1 : m)';

fprintf('===========================================================================\\n');
fprintf('  BUSINESS SHELL | REPORTE NUMERICO AUDITABLE (PRECISION: 5 DECIMALES)\\n');
fprintf('===========================================================================\\n');
fprintf('Perfil      : %s (%s)\\n', profile_id, profile_name);
fprintf('Alerta      : %s | Aplicada=%d (%s)\\n', alert_label, alert_applied, alert_reason);
fprintf('---------------------------------------------------------------------------\\n');
fprintf('ETAPA 1 - MINIMOS CUADRADOS (d = %d, W_local = %d dias)\\n', poly_deg, w_local);
fprintf('  S0 (actual) = %12.5f | R^2      = %.5f\\n', S0, R2_global);
fprintf('  mu_d        = %12.5f | sigma_d  = %.5f\\n', mu_d, sigma_d);
fprintf('  m_struct    = %12.5f | m_local  = %.5f\\n', m_struct, m_local);

%% 3. Evaluacion Multi-Horizonte (30, 90 y 365 dias)
horizons = [30, 90, 365];
horizon_names = {{'1 Mes (30d)', '3 Meses (90d)', '1 Ano (365d)'}};
comp_names = {{'Base Estructural (LSQ)', 'Taylor Orden 1 (Lin)', 'Taylor Orden 2 (Conv)', 'Alerta Externa (Simp)'}};

fprintf('---------------------------------------------------------------------------\\n');
fprintf('RESUMEN MULTI-HORIZONTE (R_Total, Taylor O1/O2 y Simpson 1/3)\\n');
fprintf('%-14s | %-10s | %-12s | %-12s | %-9s | %-9s | %-10s\\n', ...
    'Horizonte', 'R_Total(%)', 'E_trunc_O1', 'E_trunc_O2', 'P_cola', 'CVaR_eff', 'Estado');
fprintf('---------------------------------------------------------------------------\\n');

R_totals = zeros(1, 3);
pts_matrix = zeros(4, 3);
pct_matrix = zeros(4, 3);
R_comp_matrix = zeros(4, 3);
delta_s_max = 0.0;

for idx = 1:3
    T = horizons(idx);
    u1 = compute_u1_pure(T, sigma_d, m_struct, m_local);
    delta_s = S0 * (max(0.0, mu_d) * T + z_alpha * sigma_d * sqrt(T));
    if delta_s > delta_s_max
        delta_s_max = delta_s;
    end
    tay = taylor_margin_pure(C0, eta, delta_s, S0);
    cvar_base = var_cvar_simpson_pure(mu_d, sigma_d, T, z_alpha, simpson_n, 1.0);

    if alert_applied == 1
        cvar_eff = var_cvar_simpson_pure(mu_d, sigma_d, T, z_alpha, simpson_n, alert_vol_mult);
        u4 = alert_u4_simpson_pure(T, simpson_n, alert_severity, alert_shock_pct, ...
            alert_half_life, m_local, cvar_eff.cvar, cvar_base.cvar);
    else
        cvar_eff = cvar_base;
        u4 = 0.0;
    end

    attr = attribution_pure([u1, tay.u2, tay.u3, u4], flags, weights, k_cal);
    R_totals(idx) = attr.r_total;
    R_comp_matrix(:, idx) = attr.r_comp(:);
    pts_matrix(:, idx) = attr.pts(:);
    pct_matrix(:, idx) = attr.pct(:);

    fprintf('%-14s | %10.5f | %12.5f | %12.5f | %9.5f | %9.5f | %-10s\\n', ...
        horizon_names{{idx}}, attr.r_total, tay.e_trunc1, tay.e_trunc2, ...
        cvar_eff.p_tail, cvar_eff.cvar, attr.status);
end

%% 4. Tabla de Atribucion Exacta
fprintf('---------------------------------------------------------------------------\\n');
fprintf('TABLA DE ATRIBUCION EXACTA (Aportes en puntos porcentuales y participacion %%)\\n');
for idx = 1:3
    fprintf('  >> %s (R_Total = %.5f%%)\\n', horizon_names{{idx}}, R_totals(idx));
    for c = 1:4
        fprintf('     %-24s | R_%d=%8.5f%% | A_%d(pts)=%8.5f | A_%d(%%)=%8.5f%%\\n', ...
            comp_names{{c}}, c, R_comp_matrix(c, idx), c, pts_matrix(c, idx), c, pct_matrix(c, idx));
    end
end

%% 5. Estudio de Convergencia de Simpson 1/3 (Horizonte T = 90 dias)
fprintf('---------------------------------------------------------------------------\\n');
fprintf('CONVERGENCIA DE SIMPSON 1/3 COMPUESTO (T = 90d vs n_ref = 2000)\\n');
fprintf('%-6s | %-10s | %-10s | %-10s | %-12s | %-12s\\n', ...
    'n', 'Paso h', 'P_cola', 'CVaR', 'ErrRel_P', 'ErrRel_CVaR');
eff_mult = 1.0;
if alert_applied == 1
    eff_mult = alert_vol_mult;
end
ref_90 = var_cvar_simpson_pure(mu_d, sigma_d, 90, z_alpha, 2000, eff_mult);
n_grid = [10, 50, 100, 500];
for k_n = 1:length(n_grid)
    nv = n_grid(k_n);
    rv = var_cvar_simpson_pure(mu_d, sigma_d, 90, z_alpha, nv, eff_mult);
    if abs(ref_90.p_tail) > 1e-18
        err_p = abs(rv.p_tail - ref_90.p_tail) / abs(ref_90.p_tail);
    else
        err_p = 0.0;
    end
    if abs(ref_90.cvar) > 1e-18
        err_c = abs(rv.cvar - ref_90.cvar) / abs(ref_90.cvar);
    else
        err_c = 0.0;
    end
    fprintf('%-6d | %10.5f | %10.5f | %10.5f | %12.5e | %12.5e\\n', ...
        nv, rv.h, rv.p_tail, rv.cvar, err_p, err_c);
end
fprintf('===========================================================================\\n');

%% 6. Figura de 4 Paneles: subplot(2,2,...)
fig = figure('Name', ['Business Shell: ' profile_id], 'Color', 'w', 'Position', [80, 80, 1200, 760]);
try
    if isprop(fig, 'Theme')
        fig.Theme = 'light';
    end
catch
end

% Panel 1: Serie Historica + Regresion Global y Local
ax1 = subplot(2, 2, 1);
plot(t_global, S, 'Color', [0.35, 0.45, 0.58], 'LineWidth', 1.2); hold on;
plot(t_global, S_hat_global, 'Color', [0.06, 0.25, 0.48], 'LineWidth', 1.9);
plot(t_local_idx, S_hat_local, 'Color', [0.80, 0.18, 0.18], 'LineWidth', 2.3);
grid on;
title(sprintf('1. Minimos Cuadrados (R^2=%.5f)', R2_global));
xlabel('Dia habil (t_k)'); ylabel('Indice de Costo S_t');
lg1 = legend('Observado S_t', sprintf('Global (d=%d)', poly_deg), 'Local (21d)', 'Location', 'northwest');
style_light_axes(ax1, lg1);

% Panel 2: Perdida Exacta vs Taylor O1 vs Taylor O2
ax2 = subplot(2, 2, 2);
upper_ds = max(delta_s_max, 0.25 * S0);
ds_grid = linspace(0, upper_ds, 40);
L_ex = zeros(size(ds_grid));
L_o1 = zeros(size(ds_grid));
L_o2 = zeros(size(ds_grid));
for j = 1:length(ds_grid)
    tr = taylor_margin_pure(C0, eta, ds_grid(j), S0);
    L_ex(j) = tr.loss_exact;
    L_o1(j) = tr.loss_o1;
    L_o2(j) = tr.loss_o2;
end
plot(ds_grid / S0 * 100, L_ex, 'k-', 'LineWidth', 2.1); hold on;
plot(ds_grid / S0 * 100, L_o1, 'r--', 'LineWidth', 1.7);
plot(ds_grid / S0 * 100, L_o2, 'b-.', 'LineWidth', 1.9);
grid on;
title(sprintf('2. Erosion No Lineal vs Taylor (eta=%.2f)', eta));
xlabel('Choque Relativo Delta S / S_0 (%)'); ylabel('Perdida de Capital');
lg2 = legend('Exacta', 'Taylor Orden 1', 'Taylor Orden 2', 'Location', 'northwest');
style_light_axes(ax2, lg2);

% Panel 3: Campana de Distribucion Normal (T = 90d) y Cola VaR (Simpson 1/3)
ax3 = subplot(2, 2, 3);
c90 = var_cvar_simpson_pure(mu_d, sigma_d, 90, z_alpha, simpson_n, eff_mult);
if c90.sigma_eff > 1e-15
    x_bell = linspace(c90.mu_t - 4*c90.sigma_eff, c90.mu_t + 5*c90.sigma_eff, 200);
    p_bell = (1.0 / (c90.sigma_eff * sqrt(2*pi))) * exp(-0.5 * ((x_bell - c90.mu_t) / c90.sigma_eff).^2);
    plot(x_bell * 100, p_bell, 'Color', [0.06, 0.25, 0.48], 'LineWidth', 1.9); hold on;
    mask = x_bell >= c90.x_alpha;
    x_tail = x_bell(mask);
    p_tail_y = p_bell(mask);
    fill([x_tail*100, fliplr(x_tail*100)], [p_tail_y, zeros(size(p_tail_y))], ...
        [0.85, 0.22, 0.22], 'FaceAlpha', 0.35, 'EdgeColor', 'none');
    grid on;
    title(sprintf('3. Simpson 1/3 VaR/CVaR 90d (P=%.5f)', c90.p_tail));
    xlabel('Retorno Acumulado (%)'); ylabel('Densidad p(x)');
    lg3 = legend('Densidad N(mu_T, sigma_{{eff}}^2)', 'Cola VaR / CVaR', 'Location', 'northeast');
    style_light_axes(ax3, lg3);
else
    title('3. Distribucion Degenerada (sigma_d = 0)');
    grid on;
    style_light_axes(ax3, []);
end

% Panel 4: Evolucion Temporal Multi-Horizonte R(t)
ax4 = subplot(2, 2, 4);
t_eval = [1, 5, 10, 15, 20, 30, 45, 60, 75, 90, 120, 150, 180, 210, 240, 270, 300, 330, 365];
rt_curve = zeros(size(t_eval));
r4_curve = zeros(size(t_eval));
for j = 1:length(t_eval)
    Tj = t_eval(j);
    u1j = compute_u1_pure(Tj, sigma_d, m_struct, m_local);
    dsj = S0 * (max(0.0, mu_d) * Tj + z_alpha * sigma_d * sqrt(Tj));
    tj = taylor_margin_pure(C0, eta, dsj, S0);
    if alert_applied == 1
        cbj = var_cvar_simpson_pure(mu_d, sigma_d, Tj, z_alpha, simpson_n, 1.0);
        cej = var_cvar_simpson_pure(mu_d, sigma_d, Tj, z_alpha, simpson_n, alert_vol_mult);
        u4j = alert_u4_simpson_pure(Tj, simpson_n, alert_severity, alert_shock_pct, ...
            alert_half_life, m_local, cej.cvar, cbj.cvar);
    else
        u4j = 0.0;
    end
    aj = attribution_pure([u1j, tj.u2, tj.u3, u4j], flags, weights, k_cal);
    rt_curve(j) = aj.r_total;
    r4_curve(j) = aj.r_comp(4);
end
plot(t_eval, rt_curve, 'Color', [0.06, 0.25, 0.48], 'LineWidth', 2.0); hold on;
plot(t_eval, r4_curve, 'Color', [0.85, 0.33, 0.10], 'LineStyle', '--', 'LineWidth', 1.7);
grid on;
title('4. Evolucion Multi-Horizonte R(t)');
xlabel('Horizonte T (dias)'); ylabel('Indice de Riesgo (%)');
ylim([0, 100]);
lg4 = legend('R_{{Total}}(T)', 'R_4 Alerta Externa(T)', 'Location', 'northwest');
style_light_axes(ax4, lg4);

end

function style_light_axes(ax, lg)
    set(ax, 'Color', 'w', 'XColor', [0.15, 0.18, 0.24], 'YColor', [0.15, 0.18, 0.24], ...
        'GridColor', [0.78, 0.82, 0.88]);
    if isprop(ax, 'GridAlpha')
        set(ax, 'GridAlpha', 0.9);
    end
    set(get(ax, 'Title'), 'Color', [0.06, 0.16, 0.26]);
    set(get(ax, 'XLabel'), 'Color', [0.15, 0.18, 0.24]);
    set(get(ax, 'YLabel'), 'Color', [0.15, 0.18, 0.24]);
    if nargin >= 2 && ~isempty(lg)
        set(lg, 'Color', 'w', 'TextColor', [0.10, 0.14, 0.20], 'EdgeColor', [0.78, 0.82, 0.88]);
    end
end

%% ===================== FUNCIONES NUMERICAS PURAS ===================== %%

function [coeffs, y_hat, r2, deriv_end] = poly_lsq_pure(t_vec, s_vec, deg)
    m = length(t_vec);
    sz = deg + 1;
    p_sums = zeros(2*deg + 1, 1);
    b = zeros(sz, 1);
    for k = 1:m
        tk = t_vec(k);
        sk = s_vec(k);
        tp = 1.0;
        for p = 0:(2*deg)
            p_sums(p + 1) = p_sums(p + 1) + tp;
            if p <= deg
                b(p + 1) = b(p + 1) + sk * tp;
            end
            tp = tp * tk;
        end
    end
    A = zeros(sz, sz);
    for i = 0:deg
        for j = 0:deg
            A(i + 1, j + 1) = p_sums(i + j + 1);
        end
    end
    coeffs = gaussian_elim_partial_pivot(A, b, 1e-12);
    y_hat = zeros(m, 1);
    for k = 1:m
        acc = 0.0;
        for j = sz:-1:1
            acc = acc * t_vec(k) + coeffs(j);
        end
        y_hat(k) = acc;
    end
    s_mean = sum(s_vec) / m;
    sse = sum((s_vec - y_hat).^2);
    sst = sum((s_vec - s_mean).^2);
    if sst <= 1e-18
        if sse <= 1e-18
            r2 = 1.0;
        else
            r2 = 0.0;
        end
    else
        r2 = 1.0 - sse / sst;
    end
    deriv_end = 0.0;
    t_end = t_vec(end);
    for j = deg:-1:1
        deriv_end = deriv_end * t_end + j * coeffs(j + 1);
    end
end

function x = gaussian_elim_partial_pivot(A, b, pivot_tol)
    n = length(b);
    aug = [A, b(:)];
    for k = 1:n
        pivot_row = k;
        max_abs = abs(aug(k, k));
        for r = (k + 1):n
            val = abs(aug(r, k));
            if val > max_abs
                max_abs = val;
                pivot_row = r;
            end
        end
        if max_abs <= pivot_tol
            error('Matriz singular detectada en eliminacion gaussiana.');
        end
        if pivot_row ~= k
            tmp = aug(k, :);
            aug(k, :) = aug(pivot_row, :);
            aug(pivot_row, :) = tmp;
        end
        piv = aug(k, k);
        for i = (k + 1):n
            factor = aug(i, k) / piv;
            aug(i, k) = 0.0;
            aug(i, (k + 1):(n + 1)) = aug(i, (k + 1):(n + 1)) - factor * aug(k, (k + 1):(n + 1));
        end
    end
    x = zeros(n, 1);
    for i = n:-1:1
        rhs = aug(i, n + 1);
        for j = (i + 1):n
            rhs = rhs - aug(i, j) * x(j);
        end
        x(i) = rhs / aug(i, i);
    end
end

function u1 = compute_u1_pure(T, sigma_d, m_struct, m_local)
    u1 = sigma_d * sqrt(T) + max(0.0, m_struct) * T + ...
         max(0.0, m_local - m_struct) * (30.0 * T / (T + 30.0));
end

function res = taylor_margin_pure(C0, eta, delta_s, S0)
    d_rel = delta_s / S0;
    x = eta * d_rel;
    res.loss_exact = C0 * (exp(x) - 1.0);
    res.loss_o1 = C0 * x;
    res.delta_o2 = 0.5 * C0 * x * x;
    res.loss_o2 = res.loss_o1 + res.delta_o2;
    res.e_trunc1 = abs(res.loss_exact - res.loss_o1);
    res.e_trunc2 = abs(res.loss_exact - res.loss_o2);
    res.u2 = res.loss_o1 / C0;
    res.u3 = res.delta_o2 / C0;
end

function I = simpson_13_pure(f_handle, a, b, n)
    if n < 2 || mod(n, 2) ~= 0
        error('Simpson 1/3 requiere n par >= 2.');
    end
    h = (b - a) / n;
    s_odd = 0.0;
    s_even = 0.0;
    for i = 1:(n - 1)
        xi = a + i * h;
        if mod(i, 2) == 1
            s_odd = s_odd + f_handle(xi);
        else
            s_even = s_even + f_handle(xi);
        end
    end
    I = (h / 3.0) * (f_handle(a) + 4.0 * s_odd + 2.0 * s_even + f_handle(b));
end

function res = var_cvar_simpson_pure(mu_d, sigma_d, T, z_alpha, n, vol_mult)
    res.mu_t = mu_d * T;
    res.sigma_eff = vol_mult * sigma_d * sqrt(T);
    if res.sigma_eff <= 1e-15
        res.x_alpha = res.mu_t;
        res.x_max = res.mu_t;
        res.h = 0.0;
        res.p_tail = 0.0;
        res.cvar = res.mu_t;
        return;
    end
    res.x_alpha = res.mu_t + z_alpha * res.sigma_eff;
    res.x_max = res.mu_t + 6.0 * res.sigma_eff;
    res.h = (res.x_max - res.x_alpha) / n;
    pdf_fn = @(x) (1.0 / (res.sigma_eff * sqrt(2.0 * pi))) * ...
                  exp(-0.5 * ((x - res.mu_t) / res.sigma_eff)^2);
    res.p_tail = simpson_13_pure(pdf_fn, res.x_alpha, res.x_max, n);
    weighted = simpson_13_pure(@(x) x * pdf_fn(x), res.x_alpha, res.x_max, n);
    res.cvar = weighted / res.p_tail;
end

function u4 = alert_u4_simpson_pure(T, n, sev, shock_pct, half_life, m_local, cvar_shock, cvar_base)
    lam = log(2.0) / half_life;
    amp = sev + shock_pct;
    boost = max(0.0, m_local) * 30.0;
    g_fn = @(t) amp * exp(-lam * t) * (1.0 + 0.5 * (boost / (1.0 + t / 30.0)));
    avg_g = simpson_13_pure(g_fn, 0.0, T, n) / T;
    u4 = avg_g + max(0.0, cvar_shock - cvar_base);
end

function attr = attribution_pure(u_vec, flags, weights, k_vec)
    r_comp = zeros(1, 4);
    for i = 1:4
        r_comp(i) = 100.0 * (1.0 - exp(-k_vec(i) * max(0.0, u_vec(i))));
    end
    w_act = sum(flags .* weights);
    attr.r_comp = r_comp;
    if w_act <= 0.0
        attr.status = 'NO_ACTIVE_SOURCES';
        attr.r_total = 0.0;
        attr.pts = zeros(1, 4);
        attr.pct = zeros(1, 4);
    else
        attr.status = 'OK';
        attr.pts = (flags .* weights .* r_comp) / w_act;
        attr.r_total = sum(attr.pts);
        if attr.r_total > 0.0
            attr.pct = (attr.pts / attr.r_total) * 100.0;
        else
            attr.pct = zeros(1, 4);
        end
    end
end
"""
    return script
