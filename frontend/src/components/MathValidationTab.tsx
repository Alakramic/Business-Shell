"use client";

import React, { useState } from "react";
import { CheckCircle2, Sigma } from "lucide-react";
import type { SimulationResponse } from "@/lib/api";
import { fmt5, fmtPct5, fmtSci5 } from "@/lib/api";

interface MathValidationTabProps {
  sim: SimulationResponse;
}

export default function MathValidationTab({ sim }: MathValidationTabProps) {
  const [selectedHorizon, setSelectedHorizon] = useState<"30" | "90" | "365">("90");
  const st1 = sim.stage1;
  const convRows = sim.simpson_convergence[selectedHorizon] || [];
  const activeHorizon = sim.horizons[selectedHorizon];

  return (
    <div className="space-y-6">
      {/* 1. Diagnostico Etapa 1: Minimos Cuadrados */}
      <div className="rounded-lg border border-slate-200 bg-slate-50/60 p-4">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Sigma className="h-4 w-4 text-navy-800" />
            <h4 className="text-xs font-bold uppercase tracking-wider text-navy-900">
              Etapa 1 · Auditoría de Mínimos Cuadrados y Eliminación Gaussiana (Pivoteo Parcial)
            </h4>
          </div>
          <span className="rounded bg-emerald-50 px-2 py-0.5 font-mono text-[11px] font-semibold text-emerald-800">
            Complejidad O(d³ + m·d²) · |pivote| &gt; 1e-12
          </span>
        </div>

        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div className="rounded border border-slate-200 bg-white p-2.5">
            <div className="text-[11px] text-slate-500">Coef. Determinación (R²)</div>
            <div className="mt-0.5 font-mono text-sm font-bold text-navy-900 tabular-nums">
              {fmt5(st1.r_squared)}
            </div>
          </div>
          <div className="rounded border border-slate-200 bg-white p-2.5">
            <div className="text-[11px] text-slate-500">Error Cuadrático Medio (RMSE)</div>
            <div className="mt-0.5 font-mono text-sm font-bold text-navy-900 tabular-nums">
              {fmt5(st1.rmse)}
            </div>
          </div>
          <div className="rounded border border-slate-200 bg-white p-2.5">
            <div className="text-[11px] text-slate-500">Pendiente Estructural (m_struct)</div>
            <div className="mt-0.5 font-mono text-sm font-bold text-navy-900 tabular-nums">
              {fmt5(st1.m_struct)}
            </div>
          </div>
          <div className="rounded border border-slate-200 bg-white p-2.5">
            <div className="text-[11px] text-slate-500">Pendiente Local 21d (m_local)</div>
            <div className="mt-0.5 font-mono text-sm font-bold text-rose-700 tabular-nums">
              {fmt5(st1.m_local)}
            </div>
          </div>
        </div>

        <div className="mt-3 grid grid-cols-1 gap-2 font-mono text-[11px] text-slate-700 md:grid-cols-2">
          <div className="rounded border border-slate-200 bg-white px-3 py-2">
            <span className="font-semibold text-slate-500">
              Coeficientes Globales (d={st1.poly_degree}):{" "}
            </span>
            [{st1.coefficients_global.map((c) => fmt5(c)).join(", ")}]
          </div>
          <div className="rounded border border-slate-200 bg-white px-3 py-2">
            <span className="font-semibold text-slate-500">
              Residuos (SSE / Max |eₖ| / Media):{" "}
            </span>
            {fmt5(st1.sse)} / {fmt5(st1.max_abs_residual)} / {fmtSci5(st1.mean_residual)}
          </div>
        </div>
      </div>

      {/* 2. Auditoria Etapa 2: Errores de Truncamiento de Taylor */}
      <div>
        <h4 className="mb-2 text-xs font-bold uppercase tracking-wider text-navy-900">
          Etapa 2 · Errores de Truncamiento de Series de Taylor (Orden 1 vs Orden 2)
        </h4>
        <div className="overflow-x-auto rounded-lg border border-slate-200">
          <table className="w-full border-collapse text-left text-xs">
            <thead className="bg-navy-800 text-[11px] text-white">
              <tr>
                <th className="px-3 py-2 font-semibold">Horizonte</th>
                <th className="px-3 py-2 text-right font-semibold">Choque ΔS/S₀</th>
                <th className="px-3 py-2 text-right font-semibold">Pérdida Exacta</th>
                <th className="px-3 py-2 text-right font-semibold">Taylor O1 (Lin)</th>
                <th className="px-3 py-2 text-right font-semibold">Taylor O2 (Total)</th>
                <th className="px-3 py-2 text-right font-semibold">E_trunc,1</th>
                <th className="px-3 py-2 text-right font-semibold">E_trunc,2</th>
                <th className="px-3 py-2 text-right font-semibold">Reducción Err.</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 bg-white font-mono tabular-nums">
              {(["30", "90", "365"] as const).map((hKey) => {
                const h = sim.horizons[hKey];
                const t = h.taylor;
                return (
                  <tr key={hKey} className="hover:bg-slate-50">
                    <td className="px-3 py-2 font-sans font-semibold text-slate-800">
                      {h.label}
                    </td>
                    <td className="px-3 py-2 text-right">{fmtPct5(t.delta_rel * 100)}</td>
                    <td className="px-3 py-2 text-right font-semibold text-slate-900">
                      {fmt5(t.loss_exact)}
                    </td>
                    <td className="px-3 py-2 text-right text-slate-700">
                      {fmt5(t.loss_o1)}
                    </td>
                    <td className="px-3 py-2 text-right text-navy-800">
                      {fmt5(t.loss_o2)}
                    </td>
                    <td className="px-3 py-2 text-right text-rose-700">
                      {fmt5(t.truncation_error_o1)}
                    </td>
                    <td className="px-3 py-2 text-right text-emerald-700">
                      {fmt5(t.truncation_error_o2)}
                    </td>
                    <td className="px-3 py-2 text-right font-bold text-emerald-700">
                      {fmtPct5(t.error_reduction_pct)}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* 3. Estudio de Convergencia Etapa 3: Simpson 1/3 Compuesto */}
      <div>
        <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
          <h4 className="text-xs font-bold uppercase tracking-wider text-navy-900">
            Etapa 3 · Estudio de Convergencia Simpson 1/3 Compuesto (vs n_ref = 2000)
          </h4>
          <div className="flex items-center gap-1 rounded-md border border-slate-200 bg-slate-100 p-0.5 text-[11px]">
            {(["30", "90", "365"] as const).map((hKey) => (
              <button
                key={hKey}
                type="button"
                onClick={() => setSelectedHorizon(hKey)}
                className={`rounded px-2 py-0.5 font-mono font-semibold ${
                  selectedHorizon === hKey
                    ? "bg-navy-800 text-white"
                    : "text-slate-600 hover:bg-white"
                }`}
              >
                T = {hKey}d
              </button>
            ))}
          </div>
        </div>

        <div className="overflow-x-auto rounded-lg border border-slate-200">
          <table className="w-full border-collapse text-left text-xs">
            <thead className="bg-navy-800 text-[11px] text-white">
              <tr>
                <th className="px-3 py-2 font-semibold">Subintervalos n</th>
                <th className="px-3 py-2 text-right font-semibold">Paso h</th>
                <th className="px-3 py-2 text-right font-semibold">Prob. Cola (P_cola)</th>
                <th className="px-3 py-2 text-right font-semibold">CVaR Relativo</th>
                <th className="px-3 py-2 text-right font-semibold">Err. Rel. P_cola</th>
                <th className="px-3 py-2 text-right font-semibold">Err. Rel. CVaR</th>
                <th className="px-3 py-2 text-right font-semibold">|P_cola - (1 - α)|</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 bg-white font-mono tabular-nums">
              {convRows.map((row) => (
                <tr key={row.n_subintervals} className="hover:bg-slate-50">
                  <td className="px-3 py-2 font-bold text-navy-900">
                    n = {row.n_subintervals}
                  </td>
                  <td className="px-3 py-2 text-right">{fmt5(row.step_h)}</td>
                  <td className="px-3 py-2 text-right font-semibold text-slate-900">
                    {fmt5(row.tail_probability)}
                  </td>
                  <td className="px-3 py-2 text-right">{fmt5(row.cvar_relative)}</td>
                  <td className="px-3 py-2 text-right text-slate-700">
                    {fmtSci5(row.rel_error_tail_prob)}
                  </td>
                  <td className="px-3 py-2 text-right text-slate-700">
                    {fmtSci5(row.rel_error_cvar)}
                  </td>
                  <td className="px-3 py-2 text-right text-emerald-700">
                    {fmtSci5(row.abs_error_vs_one_minus_alpha)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Resumen de Identidad de Atribucion */}
        {activeHorizon && (
          <div className="mt-3 flex flex-wrap items-center justify-between gap-2 rounded-md border border-emerald-200 bg-emerald-50/70 px-3 py-2 text-xs text-emerald-900">
            <div className="flex items-center gap-1.5 font-semibold">
              <CheckCircle2 className="h-4 w-4 text-emerald-700" />
              <span>Verificación de Identidad de Atribución (T = {selectedHorizon}d):</span>
            </div>
            <span className="font-mono">
              Σ Aᵢ(pts) = {fmt5(activeHorizon.points_attribution.reduce((a, b) => a + b, 0))} = R_Total (
              {fmt5(activeHorizon.r_total)}) · Σ Aᵢ(%) ={" "}
              {fmtPct5(activeHorizon.pct_share_attribution.reduce((a, b) => a + b, 0))}
            </span>
          </div>
        )}
      </div>
    </div>
  );
}
