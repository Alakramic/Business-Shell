"use client";

import React, { useRef } from "react";
import {
  Activity,
  FileCode2,
  FileSpreadsheet,
  RotateCcw,
  Upload,
} from "lucide-react";
import type { ProfileId, ProfileInfo } from "@/lib/api";

interface TopBarProps {
  profiles: ProfileInfo[];
  selectedProfileId: ProfileId;
  onSelectProfile: (profileId: ProfileId) => void;
  customCsvName: string | null;
  customCsvCount: number | null;
  onUploadCsv: (file: File) => void;
  onClearCustomCsv: () => void;
  onExportMatlab: () => void;
  onExportExcel: () => void;
  isExportingMatlab: boolean;
  isExportingExcel: boolean;
  isLoading: boolean;
}

export default function TopBar({
  profiles,
  selectedProfileId,
  onSelectProfile,
  customCsvName,
  customCsvCount,
  onUploadCsv,
  onClearCustomCsv,
  onExportMatlab,
  onExportExcel,
  isExportingMatlab,
  isExportingExcel,
  isLoading,
}: TopBarProps) {
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      onUploadCsv(file);
      e.target.value = "";
    }
  };

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-[1600px] flex-wrap items-center justify-between gap-3 px-4 py-3 sm:px-6">
        {/* Identidad */}
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-md bg-navy-800 text-white">
            <Activity className="h-5 w-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-base font-bold tracking-tight text-navy-900">
                FinRisk-Num
              </h1>
              <span className="rounded bg-slate-100 px-1.5 py-0.5 font-mono text-[11px] font-medium text-slate-600">
                v1.0 · float64 · 5 dec
              </span>
            </div>
            <p className="text-xs text-slate-500">
              Motor Cuantitativo Multi-Ámbito y Multi-Horizonte · Métodos Numéricos UNSA
            </p>
          </div>
        </div>

        {/* Selector de Perfil de Ambito */}
        <div className="flex items-center rounded-lg border border-slate-200 bg-slate-100 p-1">
          {profiles.map((prof) => {
            const active = prof.profile_id === selectedProfileId;
            return (
              <button
                key={prof.profile_id}
                type="button"
                onClick={() => onSelectProfile(prof.profile_id)}
                className={`rounded-md px-3 py-1.5 text-xs font-semibold transition-colors ${
                  active
                    ? "bg-navy-800 text-white shadow-sm"
                    : "text-slate-600 hover:bg-white hover:text-navy-900"
                }`}
              >
                <span>{prof.short_name}</span>
              </button>
            );
          })}
        </div>

        {/* Acciones de CSV y Exportadores */}
        <div className="flex flex-wrap items-center gap-2">
          <input
            ref={fileInputRef}
            type="file"
            accept=".csv,text/csv"
            onChange={handleFileChange}
            className="hidden"
          />

          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
          >
            <Upload className="h-3.5 w-3.5 text-navy-700" />
            <span>Cargar CSV</span>
          </button>

          {customCsvName && (
            <div className="inline-flex items-center gap-1.5 rounded-md border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-xs text-emerald-800">
              <span className="max-w-[140px] truncate font-medium">
                {customCsvName} ({customCsvCount})
              </span>
              <button
                type="button"
                onClick={onClearCustomCsv}
                title="Restaurar dataset base"
                className="rounded p-0.5 hover:bg-emerald-100"
              >
                <RotateCcw className="h-3 w-3" />
              </button>
            </div>
          )}

          <div className="h-5 w-px bg-slate-200" />

          <button
            type="button"
            disabled={isExportingMatlab || isLoading}
            onClick={onExportMatlab}
            className="inline-flex items-center gap-1.5 rounded-md border border-navy-200 bg-navy-50 px-3 py-1.5 text-xs font-semibold text-navy-800 hover:bg-navy-100 disabled:opacity-50"
          >
            <FileCode2 className="h-3.5 w-3.5" />
            <span>{isExportingMatlab ? "Generando .m..." : "Exportar MATLAB (.m)"}</span>
          </button>

          <button
            type="button"
            disabled={isExportingExcel || isLoading}
            onClick={onExportExcel}
            className="inline-flex items-center gap-1.5 rounded-md bg-emerald-700 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-800 disabled:opacity-50"
          >
            <FileSpreadsheet className="h-3.5 w-3.5" />
            <span>{isExportingExcel ? "Generando .xlsx..." : "Exportar Excel (.xlsx)"}</span>
          </button>
        </div>
      </div>
    </header>
  );
}
