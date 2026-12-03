export type ProfileId = "TECH_IMPORT" | "CATERING_LOCAL";

export interface TimeSeriesRow {
  date: string;
  value: number;
}

export interface ExternalAlert {
  alert_id: string;
  sector: string;
  label: string;
  severity: number;
  volatility_multiplier: number;
  expected_shock_pct: number;
  half_life_days: number;
  timestamp: string;
}

export interface SimulationRequest {
  profile_id: ProfileId;
  capital: number;
  eta?: number;
  confidence: number;
  simpson_n: number;
  poly_degree: 1 | 2;
  flags: [number, number, number, number];
  weights: [number, number, number, number];
  active_alert: ExternalAlert | null;
  custom_csv_rows?: TimeSeriesRow[] | null;
}

export interface ComponentAttributionItem {
  index: number;
  key: string;
  label: string;
  method_source: string;
  flag: number;
  weight: number;
  calibration_k: number;
  u_raw: number;
  r_normalized: number;
  points_contribution: number;
  pct_share: number;
}

export interface TaylorHorizonSummary {
  delta_s: number;
  delta_rel: number;
  value_at_shock: number;
  loss_exact: number;
  loss_o1: number;
  delta_loss_o2: number;
  loss_o2: number;
  truncation_error_o1: number;
  truncation_error_o2: number;
  error_reduction_pct: number;
  u2: number;
  u3: number;
}

export interface SimpsonHorizonSummary {
  mu_t: number;
  sigma_t_base: number;
  sigma_t_eff: number;
  x_alpha_base: number;
  x_alpha_eff: number;
  x_max_eff: number;
  step_h_eff: number;
  tail_probability_base: number;
  tail_probability_eff: number;
  cvar_base: number;
  cvar_eff: number;
  avg_alert_decay_integral: number;
  cvar_increment: number;
  u4: number;
  is_degenerate: boolean;
}

export interface HorizonEvaluation {
  horizon_days: number;
  label: string;
  status: "OK" | "NO_ACTIVE_SOURCES";
  r_total: number;
  w_active: number;
  u_raw: number[];
  r_components: number[];
  points_attribution: number[];
  pct_share_attribution: number[];
  components: ComponentAttributionItem[];
  taylor: TaylorHorizonSummary;
  simpson: SimpsonHorizonSummary;
}

export interface ConvergenceTableRow {
  n_subintervals: number;
  step_h: number;
  tail_probability: number;
  cvar_relative: number;
  rel_error_tail_prob: number;
  rel_error_cvar: number;
  abs_error_vs_one_minus_alpha: number;
}

export interface RegressionSeriesPoint {
  t_index: number;
  date: string;
  observed: number;
  global_predicted: number;
  residual: number;
  local_predicted: number | null;
  daily_return: number | null;
}

export interface TaylorChartPoint {
  delta_rel: number;
  delta_s: number;
  loss_exact: number;
  loss_o1: number;
  delta_loss_o2: number;
  loss_o2: number;
  truncation_error_o1: number;
  truncation_error_o2: number;
  error_reduction_pct: number;
}

export interface NormalBellPoint {
  x_return: number;
  pdf_base: number;
  pdf_eff: number;
  tail_base: number | null;
  tail_eff: number | null;
}

export interface EvolutionCurvePoint {
  horizon_days: number;
  r_total: number;
  r1_structural: number;
  r2_taylor_o1: number;
  r3_taylor_o2: number;
  r4_alert: number;
  alert_instant_intensity: number;
}

export interface Stage1Payload {
  sample_size: number;
  s0: number;
  poly_degree: number;
  local_window_size: number;
  coefficients_global: number[];
  coefficients_local: number[];
  r_squared: number;
  sse: number;
  sst: number;
  rmse: number;
  max_abs_residual: number;
  mean_residual: number;
  mu_d: number;
  sigma_d: number;
  m_struct: number;
  m_local: number;
  series: RegressionSeriesPoint[];
}

export interface AlertEvaluationStatus {
  active_alert: ExternalAlert | null;
  alert_applied: boolean;
  alert_filter_reason: string;
  effective_volatility_multiplier: number;
}

export interface SimulationMetadata {
  profile_id: ProfileId;
  profile_name: string;
  sector: string;
  accepted_alert_sectors: string[];
  cost_driver_label: string;
  monitored_variables: string[];
  currency_label: string;
  data_source: string;
  capital: number;
  eta: number;
  confidence: number;
  z_alpha: number;
  simpson_n: number;
  poly_degree: 1 | 2;
  flags: number[];
  weights: number[];
  calibration_k: number[];
}

export interface SimulationResponse {
  metadata: SimulationMetadata;
  alert_status: AlertEvaluationStatus;
  stage1: Stage1Payload;
  horizons: Record<string, HorizonEvaluation>;
  taylor_sweep: TaylorChartPoint[];
  normal_bells: Record<string, NormalBellPoint[]>;
  evolution_curve: EvolutionCurvePoint[];
  simpson_convergence: Record<string, ConvergenceTableRow[]>;
}

export interface ProfileInfo {
  profile_id: ProfileId;
  name: string;
  short_name: string;
  sector: string;
  description: string;
  cost_driver_label: string;
  monitored_variables: string[];
  currency_label: string;
  accepted_alert_sectors: string[];
  default_eta: number;
  default_capital: number;
  default_weights: [number, number, number, number];
  dataset_filename: string;
}

export interface ProfilesCatalog {
  profiles: ProfileInfo[];
  preset_alerts: ExternalAlert[];
  injected_alert: ExternalAlert | null;
}

export interface UploadCsvResponse {
  filename: string;
  row_count: number;
  date_start: string;
  date_end: string;
  min_value: number;
  max_value: number;
  last_value: number;
  rows: TimeSeriesRow[];
}

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export function fmt5(value: number): string {
  if (!Number.isFinite(value)) return "0.00000";
  return value.toFixed(5);
}

export function fmtPct5(value: number): string {
  return `${fmt5(value)}%`;
}

export function fmtSci5(value: number): string {
  if (!Number.isFinite(value) || value === 0) return "0.00000e+0";
  return value.toExponential(5);
}

async function parseErrorDetail(res: Response): Promise<string> {
  try {
    const data = await res.json();
    if (typeof data?.detail === "string") return data.detail;
    if (Array.isArray(data?.detail) && data.detail[0]?.msg) {
      return `${data.detail[0].loc?.join(".") ?? "param"}: ${data.detail[0].msg}`;
    }
  } catch {
    // fallback below
  }
  return `Error HTTP ${res.status}`;
}

export async function fetchProfiles(): Promise<ProfilesCatalog> {
  const res = await fetch(`${API_BASE_URL}/api/profiles`, { cache: "no-store" });
  if (!res.ok) throw new Error(await parseErrorDetail(res));
  return (await res.json()) as ProfilesCatalog;
}

export async function runSimulationApi(
  payload: SimulationRequest
): Promise<SimulationResponse> {
  const res = await fetch(`${API_BASE_URL}/api/simulate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(await parseErrorDetail(res));
  return (await res.json()) as SimulationResponse;
}

export async function uploadCsvApi(file: File): Promise<UploadCsvResponse> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_BASE_URL}/api/upload-csv`, {
    method: "POST",
    body: form,
  });
  if (!res.ok) throw new Error(await parseErrorDetail(res));
  return (await res.json()) as UploadCsvResponse;
}

export async function injectAlertApi(alert: ExternalAlert): Promise<void> {
  const res = await fetch(`${API_BASE_URL}/api/alerts/inject`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(alert),
  });
  if (!res.ok) throw new Error(await parseErrorDetail(res));
}

export interface LatestInjectedAlertResponse {
  revision: number;
  injected_alert: ExternalAlert | null;
}

export async function fetchLatestInjectedAlert(): Promise<LatestInjectedAlertResponse> {
  const res = await fetch(`${API_BASE_URL}/api/alerts/latest`, {
    cache: "no-store",
  });
  if (!res.ok) throw new Error(await parseErrorDetail(res));
  return (await res.json()) as LatestInjectedAlertResponse;
}

async function triggerBlobDownload(
  endpoint: string,
  payload: SimulationRequest,
  fallbackFilename: string
): Promise<void> {
  const res = await fetch(`${API_BASE_URL}${endpoint}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(await parseErrorDetail(res));

  const disposition = res.headers.get("content-disposition") || "";
  const match = disposition.match(/filename="?([^"]+)"?/i);
  const filename = match ? match[1] : fallbackFilename;

  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  window.URL.revokeObjectURL(url);
}

export async function downloadMatlabApi(payload: SimulationRequest): Promise<void> {
  const now = new Date();
  const stamp = [
    now.getFullYear(),
    String(now.getMonth() + 1).padStart(2, "0"),
    String(now.getDate()).padStart(2, "0"),
    "_",
    String(now.getHours()).padStart(2, "0"),
    String(now.getMinutes()).padStart(2, "0"),
    String(now.getSeconds()).padStart(2, "0"),
  ].join("");
  await triggerBlobDownload(
    "/api/export/matlab",
    payload,
    `business_shell_${payload.profile_id.toLowerCase()}_${stamp}.m`
  );
}

export async function downloadExcelApi(payload: SimulationRequest): Promise<void> {
  await triggerBlobDownload(
    "/api/export/excel",
    payload,
    `business_shell_${payload.profile_id.toLowerCase()}.xlsx`
  );
}
