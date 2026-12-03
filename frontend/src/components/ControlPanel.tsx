"use client";

import React from "react";
import {
  BellRing,
  CheckCircle2,
  RotateCcw,
  ShieldOff,
  Sliders,
  XCircle,
} from "lucide-react";
import type {
  AlertEvaluationStatus,
  ExternalAlert,
  ProfileInfo,
} from "@/lib/api";
import { fmt5 } from "@/lib/api";

interface ControlPanelProps {
  profile: ProfileInfo | undefined;
  capital: number;
  eta: number;
  confidence: number;
  simpsonN: number;
  polyDegree: 1 | 2;
  flags: [number, number, number, number];
  weights: [number, number, number, number];
  presetAlerts: ExternalAlert[];
  activeAlert: ExternalAlert | null;
  alertStatus: AlertEvaluationStatus | undefined;
  onChangeCapital: (val: number) => void;
  onChangeEta: (val: number) => void;
  onChangeConfidence: (val: number) => void;
  onChangeSimpsonN: (val: number) => void;
  onChangePolyDegree: (val: 1 | 2) => void;
  onToggleFlag: (index: number) => void;
  onDisableAllFlags: () => void;
  onEnableAllFlags: () => void;
  onChangeWeight: (index: number, val: number) => void;
  onResetProfileDefaults: () => void;
  onSelectAlert: (alert: ExternalAlert | null) => void;
  onUpdateAlertField: <K extends keyof ExternalAlert>(
    field: K,
    value: ExternalAlert[K]
  ) => void;
  layout?: "stack" | "grid";
}

const FLAG_META = [
  { label: "Tendencia del costo unitario", method: "Mínimos Cuadrados" },
  { label: "Erosión lineal del margen", method: "Taylor Orden 1" },
  { label: "Aceleración de pérdida", method: "Taylor Orden 2" },
  { label: "Riesgo por eventos del sector", method: "Simpson 1/3" },
];

export default function ControlPanel({
  profile,
  capital,
  eta,
  confidence,
  simpsonN,
  polyDegree,
  flags,
  weights,
  presetAlerts,
  activeAlert,
  alertStatus,
  onChangeCapital,
  onChangeEta,
  onChangeConfidence,
  onChangeSimpsonN,
  onChangePolyDegree,
  onToggleFlag,
  onDisableAllFlags,
  onEnableAllFlags,
  onChangeWeight,
  onResetProfileDefaults,
  onSelectAlert,
  onUpdateAlertField,
  layout = "stack",
}: ControlPanelProps) {
  const activeWeightSum = flags.reduce((acc, f, idx) => acc + f * weights[idx], 0);

  const isGrid = layout === "grid";

  return (
    <aside
      className={
        isGrid
          ? "grid grid-cols-1 items-start gap-4 md:grid-cols-2 lg:grid-cols-3"
          : "space-y-3"
      }
    >
      {/* Perfil Activo */}
      {profile && (
        <section
          className={`rounded-lg border border-slate-200 bg-white p-4 shadow-sm ${
            isGrid ? "md:col-span-2 lg:col-span-3" : ""
          }`}
        >
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center gap-2">
                <span className="inline-block rounded bg-navy-50 px-2 py-0.5 font-mono text-[11px] font-semibold text-navy-800">
                  SECTOR: {profile.sector}
                </span>
                <h2 className="text-sm font-bold text-slate-900">
                  {profile.name}
                </h2>
              </div>
              {isGrid && (
                <p className="mt-1 text-xs text-slate-600">
                  {profile.description}
                </p>
              )}
            </div>
            <button
              type="button"
              onClick={onResetProfileDefaults}
              title="Restaurar parámetros por defecto del perfil"
              className="inline-flex items-center gap-1.5 rounded-md border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-[11px] font-semibold text-slate-600 hover:bg-slate-100 hover:text-navy-800"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              {isGrid && <span>Restaurar valores</span>}
            </button>
          </div>
          <div className="mt-2.5 flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-2 text-[11px] text-slate-500">
            <div>
              <span className="font-semibold text-slate-700">Alertas aceptadas: </span>
              <span className="font-mono">{profile.accepted_alert_sectors.join(", ")}</span>
            </div>
            {isGrid && (
              <div>
                <span className="font-semibold text-slate-700">Variable analizada: </span>
                <span>{profile.cost_driver_label}</span>
              </div>
            )}
          </div>
        </section>
      )}

      {/* Parámetros de Análisis */}
      <section className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
        <div className="mb-3 flex items-center gap-2 border-b border-slate-100 pb-2">
          <Sliders className="h-4 w-4 text-navy-700" />
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700">
            Configuración del Análisis
          </h3>
        </div>

        <div className="space-y-3">
          {/* Capital C0 */}
          <div>
            <label className="flex items-center justify-between text-xs font-medium text-slate-700">
              <span>Capital Base Total</span>
              <span className="font-mono text-[11px] text-slate-500">PEN</span>
            </label>
            <input
              type="number"
              min={1000}
              step={5000}
              value={capital}
              onChange={(e) => {
                const parsed = Number(e.target.value);
                if (Number.isFinite(parsed) && parsed > 0) onChangeCapital(parsed);
              }}
              className="mt-1 w-full rounded-md border border-slate-300 px-2.5 py-1.5 font-mono text-xs text-slate-900 focus:border-navy-600 focus:outline-none"
            />
          </div>

          {/* Apalancamiento eta */}
          <div>
            <div className="flex items-center justify-between text-xs font-medium text-slate-700">
              <span>Sensibilidad de Margen (η)</span>
              <span className="font-mono font-semibold text-navy-800">
                {fmt5(eta)}
              </span>
            </div>
            <input
              type="range"
              min={0.5}
              max={3.0}
              step={0.05}
              value={eta}
              onChange={(e) => onChangeEta(Number(e.target.value))}
              className="mt-1 w-full accent-navy-800"
            />
          </div>

          {/* Grado Polinomial */}
          <div>
            <span className="block text-xs font-medium text-slate-700">
              Modelo de Tendencia (Mín. Cuadrados)
            </span>
            <div className="mt-1 grid grid-cols-2 gap-1.5">
              {([1, 2] as const).map((deg) => (
                <button
                  key={deg}
                  type="button"
                  onClick={() => onChangePolyDegree(deg)}
                  className={`rounded-md border px-2.5 py-1.5 text-xs font-semibold ${
                    polyDegree === deg
                      ? "border-navy-800 bg-navy-800 text-white"
                      : "border-slate-200 bg-slate-50 text-slate-700 hover:bg-slate-100"
                  }`}
                >
                  {deg === 1 ? "Lineal (d=1)" : "Curva (d=2)"}
                </button>
              ))}
            </div>
          </div>

          {/* Nivel de Confianza */}
          <div>
            <div className="flex items-center justify-between text-xs font-medium text-slate-700">
              <span>Nivel de Confianza</span>
              <span className="font-mono font-semibold text-navy-800">
                {(confidence * 100).toFixed(1)}%
              </span>
            </div>
            <div className="mt-1 grid grid-cols-2 gap-1.5">
              {[0.95, 0.99].map((alpha) => (
                <button
                  key={alpha}
                  type="button"
                  onClick={() => onChangeConfidence(alpha)}
                  className={`rounded-md border px-2.5 py-1.5 font-mono text-xs font-semibold ${
                    Math.abs(confidence - alpha) < 1e-6
                      ? "border-navy-800 bg-navy-800 text-white"
                      : "border-slate-200 bg-slate-50 text-slate-700 hover:bg-slate-100"
                  }`}
                >
                  {(alpha * 100).toFixed(0)}% Confianza
                </button>
              ))}
            </div>
          </div>

          {/* Subintervalos Simpson n (estrictamente par) */}
          <div>
            <div className="flex items-center justify-between text-xs font-medium text-slate-700">
              <span>Resolución de Simulación (Simpson)</span>
              <span className="font-mono font-semibold text-navy-800">
                n = {simpsonN}
              </span>
            </div>
            <input
              type="range"
              min={10}
              max={500}
              step={10}
              value={simpsonN}
              onChange={(e) => {
                const raw = Number(e.target.value);
                const even = raw % 2 === 0 ? raw : raw + 1;
                onChangeSimpsonN(Math.max(2, even));
              }}
              className="mt-1 w-full accent-navy-800"
            />
          </div>
        </div>
      </section>

      {/* Fuentes de Riesgo y Pesos */}
      <section className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
        <div className="mb-2 flex items-center justify-between border-b border-slate-100 pb-2">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700">
            Fuentes de Riesgo y Pesos
          </h3>
          <div className="flex gap-1">
            <button
              type="button"
              onClick={onEnableAllFlags}
              className="rounded border border-slate-200 px-1.5 py-0.5 text-[10px] font-semibold text-slate-600 hover:bg-slate-100"
            >
              Todos ON
            </button>
            <button
              type="button"
              onClick={onDisableAllFlags}
              className="rounded border border-slate-200 px-1.5 py-0.5 text-[10px] font-semibold text-rose-700 hover:bg-rose-50"
            >
              Todos OFF
            </button>
          </div>
        </div>

        <div className="space-y-2.5">
          {FLAG_META.map((item, idx) => {
            const isOn = flags[idx] === 1;
            return (
              <div
                key={item.label}
                className={`rounded-md border p-2 transition-colors ${
                  isOn
                    ? "border-slate-200 bg-slate-50/70"
                    : "border-slate-100 bg-slate-50/30 opacity-60"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <label className="flex cursor-pointer items-center gap-2">
                    <input
                      type="checkbox"
                      checked={isOn}
                      onChange={() => onToggleFlag(idx)}
                      className="h-3.5 w-3.5 rounded border-slate-300 accent-navy-800"
                    />
                    <div>
                      <div className="text-xs font-semibold text-slate-800">
                        {item.label}
                      </div>
                      <div className="text-[10px] text-slate-500">{item.method}</div>
                    </div>
                  </label>
                  <span className="font-mono text-xs font-semibold text-navy-800">
                    w{idx + 1} = {weights[idx].toFixed(2)}
                  </span>
                </div>
                <input
                  type="range"
                  min={0}
                  max={1}
                  step={0.05}
                  disabled={!isOn}
                  value={weights[idx]}
                  onChange={(e) => onChangeWeight(idx, Number(e.target.value))}
                  className="mt-1.5 w-full accent-navy-700"
                />
              </div>
            );
          })}
        </div>

        <div className="mt-2.5 flex items-center justify-between rounded bg-slate-100 px-2.5 py-1.5 text-xs">
          <span className="font-medium text-slate-600">Peso activo total:</span>
          <span
            className={`font-mono font-bold ${
              activeWeightSum > 0 ? "text-navy-900" : "text-rose-700"
            }`}
          >
            {fmt5(activeWeightSum)}
          </span>
        </div>
      </section>

      {/* Alertas Externas */}
      <section className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
        <div className="mb-3 flex items-center justify-between border-b border-slate-100 pb-2">
          <div className="flex items-center gap-1.5">
            <BellRing className="h-4 w-4 text-navy-700" />
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700">
              Alerta Externa de Mercado
            </h3>
          </div>
          {activeAlert && (
            <button
              type="button"
              onClick={() => onSelectAlert(null)}
              className="inline-flex items-center gap-1 text-[11px] font-semibold text-slate-500 hover:text-rose-700"
            >
              <XCircle className="h-3.5 w-3.5" />
              Limpiar
            </button>
          )}
        </div>

        <div className="space-y-1.5">
          <label className="block text-[11px] font-semibold text-slate-600">
            Escenarios Preset (sin scraping en tiempo real)
          </label>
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
            className="w-full rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-xs text-slate-800 focus:border-navy-600 focus:outline-none"
          >
            <option value="">-- Sin alerta externa activa --</option>
            {presetAlerts.map((a) => (
              <option key={a.alert_id} value={a.alert_id}>
                [{a.sector}] {a.label}
              </option>
            ))}
          </select>
        </div>

        {/* Estado de Filtrado Sectorial */}
        {alertStatus && activeAlert && (
          <div
            className={`mt-3 rounded-md border p-2.5 text-xs ${
              alertStatus.alert_applied
                ? "border-rose-200 bg-rose-50 text-rose-900"
                : "border-amber-200 bg-amber-50 text-amber-900"
            }`}
          >
            <div className="flex items-center gap-1.5 font-bold">
              {alertStatus.alert_applied ? (
                <CheckCircle2 className="h-4 w-4 shrink-0 text-rose-700" />
              ) : (
                <ShieldOff className="h-4 w-4 shrink-0 text-amber-700" />
              )}
              <span>
                {alertStatus.alert_applied
                  ? "ALERTA APLICADA AL SECTOR"
                  : "ALERTA FILTRADA (IMPACTO 0.00000%)"}
              </span>
            </div>
            <p className="mt-1 text-[11px] leading-snug">
              {alertStatus.alert_filter_reason}
            </p>
            <div className="mt-1.5 font-mono text-[11px]">
              Factor de volatilidad: ×{fmt5(alertStatus.effective_volatility_multiplier)}
            </div>
          </div>
        )}

        {/* Ajuste fino de la alerta activa */}
        {activeAlert && (
          <div className="mt-3 space-y-2 border-t border-slate-100 pt-2.5 text-xs">
            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="text-[11px] text-slate-600">Severidad [0..1]</label>
                <input
                  type="number"
                  min={0}
                  max={1}
                  step={0.05}
                  value={activeAlert.severity}
                  onChange={(e) => {
                    const v = Number(e.target.value);
                    if (Number.isFinite(v) && v >= 0 && v <= 1)
                      onUpdateAlertField("severity", v);
                  }}
                  className="mt-0.5 w-full rounded border border-slate-300 px-2 py-1 font-mono text-xs"
                />
              </div>
              <div>
                <label className="text-[11px] text-slate-600">Aumento Volatilidad</label>
                <input
                  type="number"
                  min={1}
                  max={5}
                  step={0.05}
                  value={activeAlert.volatility_multiplier}
                  onChange={(e) => {
                    const v = Number(e.target.value);
                    if (Number.isFinite(v) && v > 0)
                      onUpdateAlertField("volatility_multiplier", v);
                  }}
                  className="mt-0.5 w-full rounded border border-slate-300 px-2 py-1 font-mono text-xs"
                />
              </div>
              <div>
                <label className="text-[11px] text-slate-600">Choque Esperado</label>
                <input
                  type="number"
                  min={0}
                  max={1}
                  step={0.01}
                  value={activeAlert.expected_shock_pct}
                  onChange={(e) => {
                    const v = Number(e.target.value);
                    if (Number.isFinite(v) && v >= 0)
                      onUpdateAlertField("expected_shock_pct", v);
                  }}
                  className="mt-0.5 w-full rounded border border-slate-300 px-2 py-1 font-mono text-xs"
                />
              </div>
              <div>
                <label className="text-[11px] text-slate-600">Duración Media (días)</label>
                <input
                  type="number"
                  min={1}
                  max={365}
                  step={1}
                  value={activeAlert.half_life_days}
                  onChange={(e) => {
                    const v = Number(e.target.value);
                    if (Number.isFinite(v) && v > 0)
                      onUpdateAlertField("half_life_days", v);
                  }}
                  className="mt-0.5 w-full rounded border border-slate-300 px-2 py-1 font-mono text-xs"
                />
              </div>
            </div>
          </div>
        )}
      </section>
    </aside>
  );
}
