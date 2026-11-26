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
}

const FLAG_META = [
  { label: "f1 · Base Estructural", method: "Mínimos Cuadrados" },
  { label: "f2 · Taylor Orden 1", method: "Aproximación Lineal" },
  { label: "f3 · Taylor Orden 2", method: "Curvatura / Convexidad" },
  { label: "f4 · Alerta Externa", method: "Simpson 1/3 Compuesto" },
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
}: ControlPanelProps) {
  const activeWeightSum = flags.reduce((acc, f, idx) => acc + f * weights[idx], 0);

  return (
    <aside className="space-y-4">
      {/* Perfil Activo */}
      {profile && (
        <section className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
          <div className="flex items-start justify-between gap-2">
            <div>
              <span className="inline-block rounded bg-navy-50 px-2 py-0.5 font-mono text-[11px] font-semibold text-navy-800">
                SECTOR: {profile.sector}
              </span>
              <h2 className="mt-1.5 text-sm font-bold text-slate-900">
                {profile.name}
              </h2>
            </div>
            <button
              type="button"
              onClick={onResetProfileDefaults}
              title="Restaurar parámetros por defecto del perfil"
              className="rounded p-1.5 text-slate-500 hover:bg-slate-100 hover:text-navy-800"
            >
              <RotateCcw className="h-3.5 w-3.5" />
            </button>
          </div>
          <p className="mt-1.5 text-xs leading-relaxed text-slate-600">
            {profile.description}
          </p>
          <div className="mt-2.5 border-t border-slate-100 pt-2 text-[11px] text-slate-500">
            <span className="font-semibold text-slate-700">Sectores aceptados: </span>
            <span className="font-mono">{profile.accepted_alert_sectors.join(", ")}</span>
          </div>
        </section>
      )}

      {/* Parámetros Numéricos */}
      <section className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
        <div className="mb-3 flex items-center gap-2 border-b border-slate-100 pb-2">
          <Sliders className="h-4 w-4 text-navy-700" />
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700">
            Parámetros del Motor Numérico
          </h3>
        </div>

        <div className="space-y-3">
          {/* Capital C0 */}
          <div>
            <label className="flex items-center justify-between text-xs font-medium text-slate-700">
              <span>Capital Operativo (C₀)</span>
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
              <span>Exponente No Lineal (η)</span>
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
              Grado Polinomial Global (Mínimos Cuadrados)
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
                  Grado d = {deg} {deg === 1 ? "(Lineal)" : "(Cuadrático)"}
                </button>
              ))}
            </div>
          </div>

          {/* Nivel de Confianza alpha */}
          <div>
            <div className="flex items-center justify-between text-xs font-medium text-slate-700">
              <span>Nivel de Confianza (α)</span>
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
                  α = {alpha.toFixed(2)} ({alpha === 0.95 ? "z=1.64485" : "z=2.32635"})
                </button>
              ))}
            </div>
          </div>

          {/* Subintervalos Simpson n (estrictamente par) */}
          <div>
            <div className="flex items-center justify-between text-xs font-medium text-slate-700">
              <span>Subintervalos Simpson 1/3 (n par)</span>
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
            <div className="mt-1 flex justify-between font-mono text-[10px] text-slate-400">
              <span>10</span>
              <span>50</span>
              <span>100</span>
              <span>250</span>
              <span>500</span>
            </div>
          </div>
        </div>
      </section>

      {/* Feature Flags y Pesos Contextuales */}
      <section className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
        <div className="mb-2 flex items-center justify-between border-b border-slate-100 pb-2">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700">
            Feature Flags y Pesos (wᵢ)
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
          <span className="font-medium text-slate-600">Suma de pesos activos (W_activo):</span>
          <span
            className={`font-mono font-bold ${
              activeWeightSum > 0 ? "text-navy-900" : "text-rose-700"
            }`}
          >
            {fmt5(activeWeightSum)}
          </span>
        </div>
      </section>

      {/* Inyector de Alertas Externas Desacopladas */}
      <section className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
        <div className="mb-3 flex items-center justify-between border-b border-slate-100 pb-2">
          <div className="flex items-center gap-1.5">
            <BellRing className="h-4 w-4 text-navy-700" />
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700">
              Inyector de Alerta Externa (JSON)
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
              λ_σ efectivo = {fmt5(alertStatus.effective_volatility_multiplier)}
            </div>
          </div>
        )}

        {/* Ajuste fino de la alerta activa */}
        {activeAlert && (
          <div className="mt-3 space-y-2 border-t border-slate-100 pt-2.5 text-xs">
            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="text-[11px] text-slate-600">Severidad I₀ [0..1]</label>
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
                <label className="text-[11px] text-slate-600">Mult. Volatilidad λ_σ</label>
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
                <label className="text-[11px] text-slate-600">Choque s_shock</label>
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
                <label className="text-[11px] text-slate-600">Vida media t½ (días)</label>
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
