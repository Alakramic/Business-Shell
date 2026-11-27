"use client";

import React from "react";
import { AlertTriangle, Layers, ShieldCheck } from "lucide-react";
import type {
  AlertEvaluationStatus,
  HorizonEvaluation,
  SimulationMetadata,
} from "@/lib/api";
import { fmt5, fmtPct5 } from "@/lib/api";

interface HorizonKPIsProps {
  horizons: Record<string, HorizonEvaluation>;
  alertStatus: AlertEvaluationStatus;
  metadata: SimulationMetadata;
  currentCostValue: number;
  sampleSize: number;
}

const SEGMENT_COLORS = [
  "bg-[#0f2942]", // Base Estructural (Minimos Cuadrados)
  "bg-[#2563eb]", // Taylor O1
  "bg-[#7c3aed]", // Taylor O2
  "bg-[#dc2626]", // Alerta Externa (Simpson 1/3)
];

const SEGMENT_DOTS = [
  "bg-[#0f2942]",
  "bg-[#2563eb]",
  "bg-[#7c3aed]",
  "bg-[#dc2626]",
];

const SHORT_NAMES = [
  "Tendencia del costo (Mín. Cuadr.)",
  "Erosión lineal (Taylor O1)",
  "Aceleración (Taylor O2)",
  "Alerta sectorial (Simpson 1/3)",
];

function classifyRisk(rTotal: number): {
  label: string;
  badgeClass: string;
  valueClass: string;
} {
  if (rTotal < 15) {
    return {
      label: "BAJO",
      badgeClass: "bg-emerald-50 text-emerald-800 border-emerald-200",
      valueClass: "text-emerald-800",
    };
  }
  if (rTotal < 35) {
    return {
      label: "MODERADO",
      badgeClass: "bg-amber-50 text-amber-800 border-amber-200",
      valueClass: "text-amber-700",
    };
  }
  if (rTotal < 60) {
    return {
      label: "ELEVADO",
      badgeClass: "bg-orange-50 text-orange-800 border-orange-200",
      valueClass: "text-orange-700",
    };
  }
  return {
    label: "CRÍTICO",
    badgeClass: "bg-rose-50 text-rose-800 border-rose-200",
    valueClass: "text-rose-700",
  };
}

export default function HorizonKPIs({
  horizons,
  alertStatus,
  metadata,
  currentCostValue,
  sampleSize,
}: HorizonKPIsProps) {
  const orderedKeys = ["30", "90", "365"];
  const firstHorizon = horizons["30"];
  const noActiveSources = firstHorizon?.status === "NO_ACTIVE_SOURCES";

  return (
    <div className="space-y-3">
      {/* Contexto de negocio: qué variable se está midiendo */}
      <div className="rounded-lg border border-slate-200 bg-white px-4 py-3 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Layers className="h-4 w-4 shrink-0 text-navy-700" />
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500">
                Variable Analizada ·{" "}
              </span>
              <span className="text-xs font-bold text-navy-900">
                {metadata.cost_driver_label}
              </span>
            </div>
          </div>
          <div className="flex items-center gap-3 font-mono text-xs">
            <span className="rounded bg-slate-100 px-2 py-0.5 text-slate-700">
              Valor actual: <strong>{fmt5(currentCostValue)} {metadata.currency_label}</strong>
            </span>
            <span className="text-[11px] text-slate-500">
              {sampleSize} días ({metadata.data_source})
            </span>
          </div>
        </div>
        {metadata.monitored_variables.length > 0 && (
          <div className="mt-2 flex flex-wrap items-center gap-1.5">
            <span className="text-[11px] font-medium text-slate-500">
              Factores considerados:
            </span>
            {metadata.monitored_variables.map((item) => (
              <span
                key={item}
                className="rounded-full border border-slate-200 bg-slate-50 px-2.5 py-0.5 text-[11px] text-slate-700"
              >
                {item}
              </span>
            ))}
          </div>
        )}
      </div>
      {/* Banner de Estado NO_ACTIVE_SOURCES */}
      {noActiveSources && (
        <div className="flex items-center gap-2.5 rounded-lg border border-amber-300 bg-amber-50 px-4 py-3 text-xs text-amber-900">
          <AlertTriangle className="h-4 w-4 shrink-0 text-amber-700" />
          <div>
            <span className="font-mono font-bold">NO_ACTIVE_SOURCES: </span>
            Todas las fuentes de riesgo están desactivadas. El índice se mantiene en 0.00000% de forma segura.
          </div>
        </div>
      )}

      {/* Banner de trazabilidad de alerta si existe */}
      {alertStatus.active_alert && (
        <div
          className={`flex flex-wrap items-center justify-between gap-2 rounded-lg border px-4 py-2.5 text-xs ${
            alertStatus.alert_applied
              ? "border-rose-200 bg-rose-50/90 text-rose-900"
              : "border-slate-200 bg-slate-100 text-slate-700"
          }`}
        >
          <div className="flex items-center gap-2">
            {alertStatus.alert_applied ? (
              <AlertTriangle className="h-4 w-4 shrink-0 text-rose-700" />
            ) : (
              <ShieldCheck className="h-4 w-4 shrink-0 text-emerald-700" />
            )}
            <span>
              <strong className="font-mono">
                [{alertStatus.active_alert.sector}]
              </strong>{" "}
              {alertStatus.active_alert.label}
            </span>
          </div>
          <span className="font-mono text-[11px] font-semibold">
            {alertStatus.alert_applied
              ? `APLICADA · Volatilidad ×${fmt5(alertStatus.effective_volatility_multiplier)}`
              : `FILTRADA · ${alertStatus.alert_filter_reason} (0.00000% impacto)`}
          </span>
        </div>
      )}

      {/* Tarjetas 1M / 3M / 1A */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        {orderedKeys.map((hKey) => {
          const ev = horizons[hKey];
          if (!ev) return null;
          const risk = classifyRisk(ev.r_total);

          return (
            <article
              key={hKey}
              className="flex flex-col justify-between rounded-lg border border-slate-200 bg-white p-4 shadow-sm"
            >
              <div>
                {/* Cabecera de tarjeta */}
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
                    {ev.label}
                  </span>
                  <span
                    className={`rounded border px-2 py-0.5 font-mono text-[10px] font-bold ${
                      ev.status === "NO_ACTIVE_SOURCES"
                        ? "border-slate-300 bg-slate-100 text-slate-600"
                        : risk.badgeClass
                    }`}
                  >
                    {ev.status === "NO_ACTIVE_SOURCES"
                      ? "NO_ACTIVE_SOURCES"
                      : risk.label}
                  </span>
                </div>

                {/* Indice R_Total */}
                <div className="mt-2 flex items-baseline justify-between">
                  <div
                    className={`font-mono text-2xl font-bold tabular-nums ${
                      ev.status === "NO_ACTIVE_SOURCES"
                        ? "text-slate-400"
                        : risk.valueClass
                    }`}
                  >
                    {fmtPct5(ev.r_total)}
                  </div>
                  <span className="font-mono text-[11px] text-slate-500">
                    Índice de Riesgo
                  </span>
                </div>

                {/* Barra apilada de atribucion */}
                <div className="mt-3">
                  <div className="mb-1 flex items-center justify-between text-[10px] text-slate-500">
                    <span>Composición del riesgo</span>
                    <span className="font-mono">
                      Pérdida extrema (CVaR): {fmtPct5(ev.simpson.cvar_eff * 100)}
                    </span>
                  </div>
                  <div className="flex h-2.5 w-full overflow-hidden rounded-full bg-slate-100">
                    {ev.pct_share_attribution.map((share, idx) => (
                      <div
                        key={idx}
                        style={{ width: `${Math.max(0, Math.min(100, share))}%` }}
                        className={`${SEGMENT_COLORS[idx]} transition-all duration-300`}
                        title={`${SHORT_NAMES[idx]}: ${fmt5(
                          ev.points_attribution[idx]
                        )} pts (${fmtPct5(share)})`}
                      />
                    ))}
                  </div>
                </div>

                {/* Tabla compacta de atribucion */}
                <div className="mt-3 divide-y divide-slate-100 border-t border-slate-100 text-[11px]">
                  {ev.components.map((comp, idx) => (
                    <div
                      key={comp.key}
                      className={`flex items-center justify-between py-1 ${
                        comp.flag === 0 ? "opacity-45" : ""
                      }`}
                    >
                      <div className="flex items-center gap-1.5 truncate pr-2">
                        <span
                          className={`inline-block h-2 w-2 shrink-0 rounded-full ${SEGMENT_DOTS[idx]}`}
                        />
                        <span className="truncate text-slate-700">
                          {SHORT_NAMES[idx]}
                        </span>
                      </div>
                      <div className="flex shrink-0 items-center gap-2 font-mono tabular-nums">
                        <span className="font-semibold text-slate-900">
                          {fmt5(comp.points_contribution)}
                        </span>
                        <span className="w-16 text-right text-[10px] text-slate-500">
                          ({fmtPct5(comp.pct_share)})
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Pie de auditoria rapida */}
              <div className="mt-2.5 flex items-center justify-between border-t border-slate-100 pt-2 font-mono text-[10px] text-slate-500">
                <span>
                  Alza esperada en costo: {fmtPct5(ev.taylor.delta_rel * 100)}
                </span>
                <span>
                  Mejora O2: -{ev.taylor.error_reduction_pct.toFixed(2)}% error
                </span>
              </div>
            </article>
          );
        })}
      </div>
    </div>
  );
}
