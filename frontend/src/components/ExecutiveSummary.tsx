"use client";

import React from "react";
import {
  AlertTriangle,
  ArrowRight,
  BarChart3,
  BellRing,
  CheckCircle2,
  Layers,
  LayoutGrid,
  ShieldAlert,
  ShieldCheck,
  Sliders,
} from "lucide-react";
import type { ExternalAlert, SimulationResponse } from "@/lib/api";
import { fmt5, fmtPct5 } from "@/lib/api";

interface ExecutiveSummaryProps {
  sim: SimulationResponse;
  presetAlerts: ExternalAlert[];
  activeAlert: ExternalAlert | null;
  onSelectAlert: (alert: ExternalAlert | null) => void;
  onNavigateView: (view: "summary" | "charts" | "config" | "full") => void;
}

const SEGMENT_COLORS = [
  "bg-[#0f2942]",
  "bg-[#2563eb]",
  "bg-[#7c3aed]",
  "bg-[#dc2626]",
];

function getVerdict(r90: number, r30: number) {
  const ref = Math.max(r30, r90);
  if (ref < 15) {
    return {
      status: "RIESGO BAJO · SITUACIÓN CONTROLADA",
      summary:
        "Las variaciones históricas y choques proyectados se mantienen dentro de márgenes manejables.",
      containerClass: "border-emerald-300 bg-emerald-50/90 text-emerald-950",
      badgeClass: "bg-emerald-700 text-white",
      icon: <ShieldCheck className="h-7 w-7 text-emerald-700" />,
    };
  }
  if (ref < 35) {
    return {
      status: "RIESGO MODERADO · MONITOREAR COSTOS",
      summary:
        "Existe exposición relevante a fluctuaciones de costos. Conviene vigilar precios y márgenes.",
      containerClass: "border-amber-300 bg-amber-50/90 text-amber-950",
      badgeClass: "bg-amber-600 text-white",
      icon: <AlertTriangle className="h-7 w-7 text-amber-600" />,
    };
  }
  if (ref < 60) {
    return {
      status: "RIESGO ELEVADO · REQUIERE COBERTURA",
      summary:
        "Alta probabilidad de erosión de margen. Se recomienda ajustar precios o activar reservas.",
      containerClass: "border-orange-300 bg-orange-50/90 text-orange-950",
      badgeClass: "bg-orange-600 text-white",
      icon: <ShieldAlert className="h-7 w-7 text-orange-600" />,
    };
  }
  return {
    status: "RIESGO CRÍTICO · ACCIÓN INMEDIATA",
    summary:
      "Exposición severa sobre el capital base. El impacto no lineal y la volatilidad amenazan el margen.",
    containerClass: "border-rose-300 bg-rose-50/90 text-rose-950",
    badgeClass: "bg-rose-700 text-white",
    icon: <ShieldAlert className="h-7 w-7 text-rose-700" />,
  };
}

function classifyCard(rTotal: number) {
  if (rTotal < 15) {
    return {
      label: "BAJO",
      badge: "border-emerald-200 bg-emerald-50 text-emerald-800",
      text: "text-emerald-800",
    };
  }
  if (rTotal < 35) {
    return {
      label: "MODERADO",
      badge: "border-amber-200 bg-amber-50 text-amber-800",
      text: "text-amber-700",
    };
  }
  if (rTotal < 60) {
    return {
      label: "ELEVADO",
      badge: "border-orange-200 bg-orange-50 text-orange-800",
      text: "text-orange-700",
    };
  }
  return {
    label: "CRÍTICO",
    badge: "border-rose-200 bg-rose-50 text-rose-800",
    text: "text-rose-700",
  };
}

export default function ExecutiveSummary({
  sim,
  presetAlerts,
  activeAlert,
  onSelectAlert,
  onNavigateView,
}: ExecutiveSummaryProps) {
  const h30 = sim.horizons["30"];
  const h90 = sim.horizons["90"];
  const noActiveSources = h30?.status === "NO_ACTIVE_SOURCES";
  const verdict = getVerdict(h90?.r_total ?? 0, h30?.r_total ?? 0);

  return (
    <div className="space-y-3">
      {/* 1. Veredicto Inmediato (Semáforo de Riesgo) */}
      {noActiveSources ? (
        <div className="rounded-xl border-2 border-amber-300 bg-amber-50 p-4 shadow-sm">
          <div className="flex items-center gap-3">
            <AlertTriangle className="h-6 w-6 text-amber-700" />
            <div>
              <span className="rounded bg-amber-700 px-2 py-0.5 font-mono text-[11px] font-bold text-white">
                NO_ACTIVE_SOURCES
              </span>
              <h2 className="mt-1 text-base font-bold text-amber-950">
                Sin fuentes de riesgo activas
              </h2>
              <p className="text-xs text-amber-900">
                Todas las fuentes están desactivadas en Configuración. Activa al menos una para evaluar el riesgo.
              </p>
            </div>
          </div>
        </div>
      ) : (
        <div className={`rounded-xl border-2 p-3.5 sm:p-4 shadow-sm ${verdict.containerClass}`}>
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-start gap-3">
              <div className="mt-0.5 shrink-0">{verdict.icon}</div>
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <span
                    className={`rounded-md px-2.5 py-0.5 text-[11px] font-bold tracking-wide ${verdict.badgeClass}`}
                  >
                    {verdict.status}
                  </span>
                  <span className="font-mono text-xs font-semibold opacity-80">
                    {sim.metadata.profile_name}
                  </span>
                </div>
                <p className="mt-1 text-xs sm:text-sm font-medium">{verdict.summary}</p>
                <div className="mt-1.5 flex flex-wrap gap-x-4 gap-y-1 font-mono text-[11px]">
                  <span>
                    Capital Base: <strong>{fmt5(sim.metadata.capital)} {sim.metadata.currency_label}</strong>
                  </span>
                  <span>
                    Pérdida est. (30d):{" "}
                    <strong>{fmt5(h30.taylor.loss_exact)} {sim.metadata.currency_label}</strong>
                  </span>
                  <span>
                    Pérdida est. (90d):{" "}
                    <strong>{fmt5(h90.taylor.loss_exact)} {sim.metadata.currency_label}</strong>
                  </span>
                </div>
              </div>
            </div>

            <div className="flex flex-col items-end justify-center rounded-lg bg-white/85 px-4 py-2 text-right shadow-sm">
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Riesgo a 3 Meses
              </span>
              <span className="font-mono text-2xl sm:text-3xl font-extrabold text-slate-900 tabular-nums">
                {fmtPct5(h90.r_total)}
              </span>
            </div>
          </div>

          {/* Estado de alerta si existe */}
          {sim.alert_status.active_alert && (
            <div className="mt-2.5 flex flex-wrap items-center justify-between gap-2 rounded-lg border border-black/10 bg-white/75 px-3 py-1.5 text-xs">
              <div className="flex items-center gap-2">
                {sim.alert_status.alert_applied ? (
                  <AlertTriangle className="h-3.5 w-3.5 shrink-0 text-rose-700" />
                ) : (
                  <CheckCircle2 className="h-3.5 w-3.5 shrink-0 text-emerald-700" />
                )}
                <span>
                  <strong>[{sim.alert_status.active_alert.sector}]</strong>{" "}
                  {sim.alert_status.active_alert.label}
                </span>
              </div>
              <span className="font-mono text-[11px] font-bold">
                {sim.alert_status.alert_applied
                  ? `IMPACTO ACTIVO (Volatilidad ×${fmt5(sim.alert_status.effective_volatility_multiplier)})`
                  : "FILTRADA (0.00000% impacto en este sector)"}
              </span>
            </div>
          )}
        </div>
      )}

      {/* 2. Qué variable se está analizando */}
      <div className="rounded-lg border border-slate-200 bg-white px-4 py-2.5 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Layers className="h-4 w-4 shrink-0 text-navy-700" />
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500">
                Variable Analizada ·{" "}
              </span>
              <span className="text-xs font-bold text-navy-900">
                {sim.metadata.cost_driver_label}
              </span>
            </div>
          </div>
          <div className="flex items-center gap-3 font-mono text-xs">
            <span className="rounded bg-slate-100 px-2 py-0.5 text-slate-800">
              Valor actual: <strong>{fmt5(sim.stage1.s0)} {sim.metadata.currency_label}</strong>
            </span>
            <span className="text-[11px] text-slate-500">
              {sim.stage1.sample_size} días ({sim.metadata.data_source})
            </span>
          </div>
        </div>
        {sim.metadata.monitored_variables.length > 0 && (
          <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
            <span className="text-[11px] font-medium text-slate-500">
              Factores considerados:
            </span>
            {sim.metadata.monitored_variables.map((item) => (
              <span
                key={item}
                className="rounded-full border border-slate-200 bg-slate-50 px-2 py-0.5 text-[11px] text-slate-700"
              >
                {item}
              </span>
            ))}
          </div>
        )}
      </div>

      {/* 3. Tres tarjetas limpias por horizonte (1M / 3M / 1A) */}
      <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
        {(["30", "90", "365"] as const).map((hKey) => {
          const ev = sim.horizons[hKey];
          if (!ev) return null;
          const cls = classifyCard(ev.r_total);
          return (
            <article
              key={hKey}
              className="rounded-lg border border-slate-200 bg-white p-3.5 shadow-sm"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
                  {ev.label}
                </span>
                <span
                  className={`rounded border px-2 py-0.5 font-mono text-[10px] font-bold ${
                    ev.status === "NO_ACTIVE_SOURCES"
                      ? "border-slate-300 bg-slate-100 text-slate-600"
                      : cls.badge
                  }`}
                >
                  {ev.status === "NO_ACTIVE_SOURCES" ? "SIN FUENTES" : cls.label}
                </span>
              </div>

              <div className="mt-1.5 font-mono text-2xl font-bold tabular-nums text-slate-900">
                <span className={ev.status === "NO_ACTIVE_SOURCES" ? "text-slate-400" : cls.text}>
                  {fmtPct5(ev.r_total)}
                </span>
              </div>

              <div className="mt-2">
                <div className="mb-1 flex justify-between text-[11px] text-slate-500">
                  <span>Composición</span>
                  <span className="font-mono">
                    Alza est.: {fmtPct5(ev.taylor.delta_rel * 100)}
                  </span>
                </div>
                <div className="flex h-2 w-full overflow-hidden rounded-full bg-slate-100">
                  {ev.pct_share_attribution.map((share, idx) => (
                    <div
                      key={idx}
                      style={{ width: `${Math.max(0, Math.min(100, share))}%` }}
                      className={`${SEGMENT_COLORS[idx]} transition-all duration-300`}
                    />
                  ))}
                </div>
              </div>

              <div className="mt-2.5 flex items-center justify-between border-t border-slate-100 pt-2 text-xs">
                <span className="text-slate-500">Pérdida estimada:</span>
                <span className="font-mono font-bold text-slate-800">
                  {fmt5(ev.taylor.loss_exact)} {sim.metadata.currency_label}
                </span>
              </div>
            </article>
          );
        })}
      </div>

      {/* 4. Barra inferior de Alerta Rápida y Accesos Directos */}
      <div className="grid grid-cols-1 gap-3 lg:grid-cols-12">
        <div className="flex flex-wrap items-center justify-between gap-2.5 rounded-lg border border-slate-200 bg-white px-3.5 py-2.5 shadow-sm lg:col-span-7">
          <div className="flex items-center gap-2">
            <BellRing className="h-4 w-4 text-navy-700" />
            <span className="text-xs font-bold text-slate-800">
              Probar Alerta Externa:
            </span>
          </div>
          <select
            value={activeAlert ? activeAlert.alert_id : ""}
            onChange={(e) => {
              const id = e.target.value;
              if (!id) {
                onSelectAlert(null);
                return;
              }
              const found = presetAlerts.find((a) => a.alert_id === id);
              if (found) onSelectAlert({ ...found });
            }}
            className="min-w-[240px] flex-1 rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-xs text-slate-800 focus:border-navy-600 focus:outline-none"
          >
            <option value="">-- Sin alerta externa activa --</option>
            {presetAlerts.map((a) => (
              <option key={a.alert_id} value={a.alert_id}>
                [{a.sector}] {a.label}
              </option>
            ))}
          </select>
        </div>

        <div className="flex flex-wrap items-center justify-end gap-2 rounded-lg border border-slate-200 bg-white px-3.5 py-2.5 shadow-sm lg:col-span-5">
          <button
            type="button"
            onClick={() => onNavigateView("charts")}
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
          >
            <BarChart3 className="h-3.5 w-3.5 text-navy-700" />
            <span>Ver Gráficas</span>
          </button>
          <button
            type="button"
            onClick={() => onNavigateView("config")}
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
          >
            <Sliders className="h-3.5 w-3.5 text-navy-700" />
            <span>Ajustar Parámetros</span>
          </button>
          <button
            type="button"
            onClick={() => onNavigateView("full")}
            className="inline-flex items-center gap-1.5 rounded-md bg-navy-800 px-3 py-1.5 text-xs font-semibold text-white hover:bg-navy-900"
          >
            <LayoutGrid className="h-3.5 w-3.5" />
            <span>Ver Dashboard Completo</span>
            <ArrowRight className="h-3.5 w-3.5" />
          </button>
        </div>
      </div>
    </div>
  );
}
