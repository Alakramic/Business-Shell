"use client";

import React, { useMemo, useState } from "react";
import {
  Area,
  CartesianGrid,
  ComposedChart,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { BarChart3, CheckSquare, LineChart as LineIcon, Sigma, TrendingUp } from "lucide-react";
import type { SimulationResponse } from "@/lib/api";
import { fmt5, fmtPct5 } from "@/lib/api";
import MathValidationTab from "./MathValidationTab";

interface ChartsTabsProps {
  sim: SimulationResponse;
}

type TabKey = "regression" | "taylor" | "simpson" | "evolution" | "validation";

export default function ChartsTabs({ sim }: ChartsTabsProps) {
  const [activeTab, setActiveTab] = useState<TabKey>("regression");
  const [simpsonHorizon, setSimpsonHorizon] = useState<"30" | "90" | "365">("90");

  const taylorChartData = useMemo(
    () =>
      sim.taylor_sweep.map((pt) => ({
        shockPct: Number((pt.delta_rel * 100).toFixed(3)),
        lossExact: pt.loss_exact,
        lossO1: pt.loss_o1,
        lossO2: pt.loss_o2,
        eTrunc1: pt.truncation_error_o1,
        eTrunc2: pt.truncation_error_o2,
      })),
    [sim.taylor_sweep]
  );

  const bellChartData = useMemo(() => {
    const raw = sim.normal_bells[simpsonHorizon] || [];
    return raw.map((pt) => ({
      xPct: Number((pt.x_return * 100).toFixed(3)),
      pdfBase: pt.pdf_base,
      pdfEff: pt.pdf_eff,
      tailEff: pt.tail_eff,
    }));
  }, [sim.normal_bells, simpsonHorizon]);

  const currentSimpson = sim.horizons[simpsonHorizon]?.simpson;

  const tabs: { key: TabKey; label: string; icon: React.ReactNode }[] = [
    {
      key: "regression",
      label: "1. Tendencia Histórica (Mín. Cuadrados)",
      icon: <TrendingUp className="h-3.5 w-3.5" />,
    },
    {
      key: "taylor",
      label: "2. Impacto en Capital (Taylor)",
      icon: <LineIcon className="h-3.5 w-3.5" />,
    },
    {
      key: "simpson",
      label: "3. Riesgo Extremo (Simpson 1/3)",
      icon: <BarChart3 className="h-3.5 w-3.5" />,
    },
    {
      key: "evolution",
      label: "4. Proyección Temporal",
      icon: <Sigma className="h-3.5 w-3.5" />,
    },
    {
      key: "validation",
      label: "5. Auditoría Matemática",
      icon: <CheckSquare className="h-3.5 w-3.5" />,
    },
  ];

  return (
    <section className="rounded-lg border border-slate-200 bg-white shadow-sm">
      {/* Barra de pestañas */}
      <div className="flex flex-wrap items-center gap-1 border-b border-slate-200 bg-slate-50 px-3 pt-2.5">
        {tabs.map((tab) => {
          const isActive = activeTab === tab.key;
          return (
            <button
              key={tab.key}
              type="button"
              onClick={() => setActiveTab(tab.key)}
              className={`inline-flex items-center gap-1.5 rounded-t-md border-x border-t px-3 py-2 text-xs font-semibold transition-colors ${
                isActive
                  ? "border-slate-200 bg-white text-navy-900 -mb-px"
                  : "border-transparent text-slate-600 hover:bg-slate-100 hover:text-slate-900"
              }`}
            >
              {tab.icon}
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* Contenido de pestaña */}
      <div className="p-4 sm:p-5">
        {/* TAB 1: REGRESION */}
        {activeTab === "regression" && (
          <div>
            <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
              <div>
                <h3 className="text-sm font-bold text-navy-900">
                  Tendencia Histórica vs Comportamiento Reciente (21 días)
                </h3>
                <p className="text-xs text-slate-500">
                  {sim.metadata.cost_driver_label} · Mínimos Cuadrados ({sim.stage1.sample_size} días)
                </p>
              </div>
              <div className="flex flex-wrap gap-2 font-mono text-[11px]">
                <span className="rounded bg-slate-100 px-2 py-1 text-slate-700">
                  Ajuste R² = <strong>{fmt5(sim.stage1.r_squared)}</strong>
                </span>
                <span className="rounded bg-navy-50 px-2 py-1 text-navy-800">
                  Tend. global = <strong>{fmt5(sim.stage1.m_struct)}</strong>
                </span>
                <span className="rounded bg-rose-50 px-2 py-1 text-rose-800">
                  Tend. 21d = <strong>{fmt5(sim.stage1.m_local)}</strong>
                </span>
                <span className="rounded bg-slate-100 px-2 py-1 text-slate-700">
                  Volatilidad = <strong>{fmt5(sim.stage1.sigma_d)}</strong>
                </span>
              </div>
            </div>

            <div className="h-[270px] sm:h-[310px] lg:h-[calc(100vh-300px)] lg:min-h-[260px] lg:max-h-[420px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <ComposedChart
                  data={sim.stage1.series}
                  margin={{ top: 10, right: 20, left: 10, bottom: 10 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis
                    dataKey="date"
                    tick={{ fontSize: 11, fill: "#475569" }}
                    minTickGap={35}
                  />
                  <YAxis
                    tick={{ fontSize: 11, fill: "#475569" }}
                    domain={["auto", "auto"]}
                    tickFormatter={(v: number) => v.toFixed(1)}
                  />
                  <Tooltip
                    formatter={(val: unknown, name: string) => [
                      typeof val === "number" ? fmt5(val) : String(val),
                      name,
                    ]}
                    contentStyle={{
                      fontSize: "12px",
                      borderColor: "#cbd5e1",
                      borderRadius: "6px",
                    }}
                  />
                  <Legend wrapperStyle={{ fontSize: "12px" }} />
                  <Line
                    type="monotone"
                    dataKey="observed"
                    name="Serie Observada S_t"
                    stroke="#64748b"
                    strokeWidth={1.4}
                    dot={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="global_predicted"
                    name={`Ajuste Global (d=${sim.stage1.poly_degree})`}
                    stroke="#0f2942"
                    strokeWidth={2.2}
                    dot={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="local_predicted"
                    name="Pendiente Local (últimos 21 días)"
                    stroke="#dc2626"
                    strokeWidth={2.8}
                    dot={false}
                    connectNulls={false}
                  />
                </ComposedChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {/* TAB 2: TAYLOR O1 vs O2 */}
        {activeTab === "taylor" && (
          <div>
            <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
              <div>
                <h3 className="text-sm font-bold text-navy-900">
                  Impacto Estimado en Capital ante Alzas de Costos
                </h3>
                <p className="text-xs text-slate-500">
                  Comparación entre pérdida real y aproximaciones por Series de Taylor (Capital: {fmt5(sim.metadata.capital)} PEN)
                </p>
              </div>
              <div className="flex gap-2 font-mono text-[11px]">
                <span className="rounded bg-rose-50 px-2 py-1 text-rose-800">
                  Error Lineal O1 (90d) ={" "}
                  <strong>{fmt5(sim.horizons["90"].taylor.truncation_error_o1)}</strong>
                </span>
                <span className="rounded bg-emerald-50 px-2 py-1 text-emerald-800">
                  Error Taylor O2 (90d) ={" "}
                  <strong>{fmt5(sim.horizons["90"].taylor.truncation_error_o2)}</strong>
                </span>
              </div>
            </div>

            <div className="h-[270px] sm:h-[310px] lg:h-[calc(100vh-300px)] lg:min-h-[260px] lg:max-h-[420px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart
                  data={taylorChartData}
                  margin={{ top: 10, right: 20, left: 15, bottom: 10 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis
                    dataKey="shockPct"
                    tick={{ fontSize: 11, fill: "#475569" }}
                    tickFormatter={(v: number) => `${v}%`}
                    label={{
                      value: "Choque Relativo de Costo ΔS / S₀ (%)",
                      position: "insideBottom",
                      offset: -5,
                      fontSize: 11,
                      fill: "#475569",
                    }}
                  />
                  <YAxis
                    tick={{ fontSize: 11, fill: "#475569" }}
                    tickFormatter={(v: number) => v.toFixed(0)}
                  />
                  <Tooltip
                    labelFormatter={(lbl) => `Choque ΔS/S₀ = ${lbl}%`}
                    formatter={(val: unknown, name: string) => [
                      typeof val === "number" ? fmt5(val) : String(val),
                      name,
                    ]}
                    contentStyle={{
                      fontSize: "12px",
                      borderColor: "#cbd5e1",
                      borderRadius: "6px",
                    }}
                  />
                  <Legend wrapperStyle={{ fontSize: "12px" }} />
                  <Line
                    type="monotone"
                    dataKey="lossExact"
                    name="Pérdida Exacta L_exacta"
                    stroke="#0f172a"
                    strokeWidth={2.5}
                    dot={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="lossO2"
                    name="Aproximación Taylor Orden 2 (O1 + Convexidad)"
                    stroke="#7c3aed"
                    strokeWidth={2.2}
                    strokeDasharray="6 3"
                    dot={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="lossO1"
                    name="Aproximación Lineal Taylor Orden 1"
                    stroke="#dc2626"
                    strokeWidth={2.0}
                    strokeDasharray="3 3"
                    dot={false}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {/* TAB 3: SIMPSON 1/3 VaR / CVaR */}
        {activeTab === "simpson" && (
          <div>
            <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
              <div>
                <h3 className="text-sm font-bold text-navy-900">
                  Distribución de Escenarios y Riesgo Extremo (VaR / CVaR)
                </h3>
                <p className="text-xs text-slate-500">
                  Área de cola calculada mediante Simpson 1/3 Compuesto (n = {sim.metadata.simpson_n}{" "}
                  subintervalos)
                </p>
              </div>
              <div className="flex items-center gap-1 rounded-md border border-slate-200 bg-slate-100 p-0.5 text-xs">
                {(["30", "90", "365"] as const).map((hKey) => (
                  <button
                    key={hKey}
                    type="button"
                    onClick={() => setSimpsonHorizon(hKey)}
                    className={`rounded px-2.5 py-1 font-mono text-[11px] font-semibold ${
                      simpsonHorizon === hKey
                        ? "bg-navy-800 text-white"
                        : "text-slate-600 hover:bg-white"
                    }`}
                  >
                    T = {hKey}d
                  </button>
                ))}
              </div>
            </div>

            {currentSimpson && (
              <div className="mb-3 grid grid-cols-2 gap-2 sm:grid-cols-4 font-mono text-[11px]">
                <div className="rounded border border-slate-200 bg-slate-50 px-2.5 py-1.5">
                  <div className="text-[10px] text-slate-500">Prob. Escenario Extremo</div>
                  <div className="font-bold text-navy-900">
                    {fmt5(currentSimpson.tail_probability_eff)}
                  </div>
                </div>
                <div className="rounded border border-slate-200 bg-slate-50 px-2.5 py-1.5">
                  <div className="text-[10px] text-slate-500">Umbral Crítico (VaR)</div>
                  <div className="font-bold text-navy-900">
                    {fmtPct5(currentSimpson.x_alpha_eff * 100)}
                  </div>
                </div>
                <div className="rounded border border-slate-200 bg-slate-50 px-2.5 py-1.5">
                  <div className="text-[10px] text-slate-500">Pérdida Extrema (CVaR)</div>
                  <div className="font-bold text-rose-700">
                    {fmtPct5(currentSimpson.cvar_eff * 100)}
                  </div>
                </div>
                <div className="rounded border border-slate-200 bg-slate-50 px-2.5 py-1.5">
                  <div className="text-[10px] text-slate-500">Precisión de Paso (h)</div>
                  <div className="font-bold text-slate-800">
                    {fmt5(currentSimpson.step_h_eff)}
                  </div>
                </div>
              </div>
            )}

            <div className="h-[250px] sm:h-[290px] lg:h-[calc(100vh-320px)] lg:min-h-[240px] lg:max-h-[400px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <ComposedChart
                  data={bellChartData}
                  margin={{ top: 10, right: 20, left: 10, bottom: 10 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis
                    dataKey="xPct"
                    tick={{ fontSize: 11, fill: "#475569" }}
                    tickFormatter={(v: number) => `${v}%`}
                    minTickGap={30}
                  />
                  <YAxis tick={{ fontSize: 11, fill: "#475569" }} />
                  <Tooltip
                    labelFormatter={(lbl) => `Retorno x = ${lbl}%`}
                    formatter={(val: unknown, name: string) => [
                      typeof val === "number" ? fmt5(val) : String(val),
                      name,
                    ]}
                    contentStyle={{
                      fontSize: "12px",
                      borderColor: "#cbd5e1",
                      borderRadius: "6px",
                    }}
                  />
                  <Legend wrapperStyle={{ fontSize: "12px" }} />
                  {currentSimpson && !currentSimpson.is_degenerate && (
                    <ReferenceLine
                      x={Number((currentSimpson.x_alpha_eff * 100).toFixed(3))}
                      stroke="#dc2626"
                      strokeDasharray="4 4"
                      label={{
                        value: "VaR",
                        position: "top",
                        fill: "#dc2626",
                        fontSize: 11,
                      }}
                    />
                  )}
                  <Area
                    type="monotone"
                    dataKey="tailEff"
                    name="Área de Cola VaR / CVaR (Simpson 1/3)"
                    fill="#fecaca"
                    stroke="#dc2626"
                    fillOpacity={0.75}
                    connectNulls={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="pdfBase"
                    name="Densidad Base (λ_σ = 1.0)"
                    stroke="#64748b"
                    strokeWidth={1.6}
                    strokeDasharray="4 4"
                    dot={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="pdfEff"
                    name="Densidad Efectiva (con Alerta)"
                    stroke="#0f2942"
                    strokeWidth={2.2}
                    dot={false}
                  />
                </ComposedChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {/* TAB 4: EVOLUCION R(t) */}
        {activeTab === "evolution" && (
          <div>
            <div className="mb-3">
              <h3 className="text-sm font-bold text-navy-900">
                Evolución del Riesgo de 1 a 365 Días
              </h3>
              <p className="text-xs text-slate-500">
                Proyección multi-horizonte y disipación temporal de alertas externas (escala 0%–100%)
              </p>
            </div>

            <div className="h-[270px] sm:h-[310px] lg:h-[calc(100vh-300px)] lg:min-h-[260px] lg:max-h-[420px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart
                  data={sim.evolution_curve}
                  margin={{ top: 10, right: 20, left: 10, bottom: 10 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis
                    dataKey="horizon_days"
                    tick={{ fontSize: 11, fill: "#475569" }}
                    tickFormatter={(v: number) => `${v}d`}
                  />
                  <YAxis
                    domain={[0, 100]}
                    tick={{ fontSize: 11, fill: "#475569" }}
                    tickFormatter={(v: number) => `${v}%`}
                  />
                  <Tooltip
                    labelFormatter={(lbl) => `Horizonte T = ${lbl} días`}
                    formatter={(val: unknown, name: string) => [
                      typeof val === "number" ? fmtPct5(val) : String(val),
                      name,
                    ]}
                    contentStyle={{
                      fontSize: "12px",
                      borderColor: "#cbd5e1",
                      borderRadius: "6px",
                    }}
                  />
                  <Legend wrapperStyle={{ fontSize: "12px" }} />
                  <Line
                    type="monotone"
                    dataKey="r_total"
                    name="Riesgo Total"
                    stroke="#0f2942"
                    strokeWidth={2.8}
                    dot={{ r: 2.5 }}
                  />
                  <Line
                    type="monotone"
                    dataKey="r1_structural"
                    name="Tendencia Base (Mín. Cuadrados)"
                    stroke="#475569"
                    strokeWidth={1.6}
                    dot={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="r2_taylor_o1"
                    name="Impacto Lineal (Taylor O1)"
                    stroke="#2563eb"
                    strokeWidth={1.6}
                    dot={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="r3_taylor_o2"
                    name="Efecto No Lineal (Taylor O2)"
                    stroke="#7c3aed"
                    strokeWidth={1.6}
                    dot={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="r4_alert"
                    name="Alerta Externa (Simpson 1/3)"
                    stroke="#dc2626"
                    strokeWidth={2.0}
                    strokeDasharray="5 3"
                    dot={false}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {/* TAB 5: VALIDACION MATEMATICA */}
        {activeTab === "validation" && <MathValidationTab sim={sim} />}
      </div>
    </section>
  );
}
