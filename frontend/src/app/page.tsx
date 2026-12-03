"use client";

import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  AlertCircle,
  BarChart3,
  LayoutDashboard,
  LayoutGrid,
  Loader2,
  Sliders,
} from "lucide-react";
import ChartsTabs from "@/components/ChartsTabs";
import ControlPanel from "@/components/ControlPanel";
import ExecutiveSummary from "@/components/ExecutiveSummary";
import HorizonKPIs from "@/components/HorizonKPIs";
import TopBar from "@/components/TopBar";
import type {
  ExternalAlert,
  ProfileId,
  ProfileInfo,
  SimulationRequest,
  SimulationResponse,
  TimeSeriesRow,
} from "@/lib/api";
import {
  downloadExcelApi,
  downloadMatlabApi,
  fetchLatestInjectedAlert,
  fetchProfiles,
  injectAlertApi,
  runSimulationApi,
  uploadCsvApi,
} from "@/lib/api";

export default function DashboardPage() {
  const [profiles, setProfiles] = useState<ProfileInfo[]>([]);
  const [presetAlerts, setPresetAlerts] = useState<ExternalAlert[]>([]);

  // Estado del formulario / motor
  const [profileId, setProfileId] = useState<ProfileId>("TECH_IMPORT");
  const [capital, setCapital] = useState<number>(100000);
  const [eta, setEta] = useState<number>(1.8);
  const [confidence, setConfidence] = useState<number>(0.95);
  const [simpsonN, setSimpsonN] = useState<number>(100);
  const [polyDegree, setPolyDegree] = useState<1 | 2>(1);
  const [flags, setFlags] = useState<[number, number, number, number]>([1, 1, 1, 1]);
  const [weights, setWeights] = useState<[number, number, number, number]>([
    0.3, 0.25, 0.2, 0.25,
  ]);
  const [activeAlert, setActiveAlert] = useState<ExternalAlert | null>(null);
  const [customCsvRows, setCustomCsvRows] = useState<TimeSeriesRow[] | null>(null);
  const [customCsvName, setCustomCsvName] = useState<string | null>(null);

  // Estado de respuesta y UI
  const [activeView, setActiveView] = useState<"summary" | "charts" | "config" | "full">("summary");
  const [simulation, setSimulation] = useState<SimulationResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [isExportingMatlab, setIsExportingMatlab] = useState<boolean>(false);
  const [isExportingExcel, setIsExportingExcel] = useState<boolean>(false);
  const lastAlertRevisionRef = useRef<number | null>(null);

  const selectedProfile = useMemo(
    () => profiles.find((p) => p.profile_id === profileId),
    [profiles, profileId]
  );

  // Carga inicial de catalogo de perfiles y alertas preset
  useEffect(() => {
    let mounted = true;
    fetchProfiles()
      .then((catalog) => {
        if (!mounted) return;
        setProfiles(catalog.profiles);
        setPresetAlerts(catalog.preset_alerts);
        const initial = catalog.profiles.find((p) => p.profile_id === "TECH_IMPORT");
        if (initial) {
          setCapital(initial.default_capital);
          setEta(initial.default_eta);
          setWeights([...initial.default_weights] as [number, number, number, number]);
        }
        if (catalog.injected_alert) {
          setActiveAlert(catalog.injected_alert);
        }
      })
      .catch((err: unknown) => {
        if (!mounted) return;
        setErrorMsg(
          err instanceof Error
            ? `No se pudo conectar al backend FastAPI: ${err.message}`
            : "Error al cargar perfiles del backend."
        );
      });
    const controlPanelNode = (
    <ControlPanel
      profile={selectedProfile}
      capital={capital}
      eta={eta}
      confidence={confidence}
      simpsonN={simpsonN}
      polyDegree={polyDegree}
      flags={flags}
      weights={weights}
      presetAlerts={presetAlerts}
      activeAlert={activeAlert}
      alertStatus={simulation?.alert_status}
      onChangeCapital={setCapital}
      onChangeEta={setEta}
      onChangeConfidence={setConfidence}
      onChangeSimpsonN={setSimpsonN}
      onChangePolyDegree={setPolyDegree}
      onToggleFlag={handleToggleFlag}
      onDisableAllFlags={() => setFlags([0, 0, 0, 0])}
      onEnableAllFlags={() => setFlags([1, 1, 1, 1])}
      onChangeWeight={handleChangeWeight}
      onResetProfileDefaults={handleResetProfileDefaults}
      onSelectAlert={handleSelectAlert}
      onUpdateAlertField={handleUpdateAlertField}
    />
  );

  return () => {
      mounted = false;
    };
  }, []);

  // Sincronizacion en vivo con alertas externas (ej. Mock Spark API -> POST /api/alerts/inject)
  useEffect(() => {
    let stopped = false;
    const poll = async () => {
      try {
        const latest = await fetchLatestInjectedAlert();
        if (stopped) return;
        if (lastAlertRevisionRef.current === null) {
          lastAlertRevisionRef.current = latest.revision;
          return;
        }
        if (latest.revision !== lastAlertRevisionRef.current) {
          lastAlertRevisionRef.current = latest.revision;
          setActiveAlert(latest.injected_alert);
        }
      } catch {
        // Ignorar errores transitorios de red durante polling
      }
    };
    const intervalId = setInterval(poll, 2500);
    const controlPanelNode = (
    <ControlPanel
      profile={selectedProfile}
      capital={capital}
      eta={eta}
      confidence={confidence}
      simpsonN={simpsonN}
      polyDegree={polyDegree}
      flags={flags}
      weights={weights}
      presetAlerts={presetAlerts}
      activeAlert={activeAlert}
      alertStatus={simulation?.alert_status}
      onChangeCapital={setCapital}
      onChangeEta={setEta}
      onChangeConfidence={setConfidence}
      onChangeSimpsonN={setSimpsonN}
      onChangePolyDegree={setPolyDegree}
      onToggleFlag={handleToggleFlag}
      onDisableAllFlags={() => setFlags([0, 0, 0, 0])}
      onEnableAllFlags={() => setFlags([1, 1, 1, 1])}
      onChangeWeight={handleChangeWeight}
      onResetProfileDefaults={handleResetProfileDefaults}
      onSelectAlert={handleSelectAlert}
      onUpdateAlertField={handleUpdateAlertField}
    />
  );

  return () => {
      stopped = true;
      clearInterval(intervalId);
    };
  }, []);

  const currentRequest: SimulationRequest = useMemo(
    () => ({
      profile_id: profileId,
      capital,
      eta,
      confidence,
      simpson_n: simpsonN,
      poly_degree: polyDegree,
      flags,
      weights,
      active_alert: activeAlert,
      custom_csv_rows: customCsvRows,
    }),
    [
      profileId,
      capital,
      eta,
      confidence,
      simpsonN,
      polyDegree,
      flags,
      weights,
      activeAlert,
      customCsvRows,
    ]
  );

  // Ejecucion reactiva debounced de POST /api/simulate
  useEffect(() => {
    let cancelled = false;
    const timer = setTimeout(() => {
      setIsLoading(true);
      runSimulationApi(currentRequest)
        .then((res) => {
          if (cancelled) return;
          setSimulation(res);
          setErrorMsg(null);
        })
        .catch((err: unknown) => {
          if (cancelled) return;
          setErrorMsg(err instanceof Error ? err.message : "Error en simulación");
        })
        .finally(() => {
          if (!cancelled) setIsLoading(false);
        });
    }, 120);

    const controlPanelNode = (
    <ControlPanel
      profile={selectedProfile}
      capital={capital}
      eta={eta}
      confidence={confidence}
      simpsonN={simpsonN}
      polyDegree={polyDegree}
      flags={flags}
      weights={weights}
      presetAlerts={presetAlerts}
      activeAlert={activeAlert}
      alertStatus={simulation?.alert_status}
      onChangeCapital={setCapital}
      onChangeEta={setEta}
      onChangeConfidence={setConfidence}
      onChangeSimpsonN={setSimpsonN}
      onChangePolyDegree={setPolyDegree}
      onToggleFlag={handleToggleFlag}
      onDisableAllFlags={() => setFlags([0, 0, 0, 0])}
      onEnableAllFlags={() => setFlags([1, 1, 1, 1])}
      onChangeWeight={handleChangeWeight}
      onResetProfileDefaults={handleResetProfileDefaults}
      onSelectAlert={handleSelectAlert}
      onUpdateAlertField={handleUpdateAlertField}
    />
  );

  return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [currentRequest]);

  const handleSelectProfile = useCallback(
    (nextId: ProfileId) => {
      setProfileId(nextId);
      setCustomCsvRows(null);
      setCustomCsvName(null);
      const prof = profiles.find((p) => p.profile_id === nextId);
      if (prof) {
        setEta(prof.default_eta);
        setCapital(prof.default_capital);
        setWeights([...prof.default_weights] as [number, number, number, number]);
      }
      // Mantiene activeAlert deliberadamente para demostrar en vivo el filtrado sectorial
    },
    [profiles]
  );

  const handleResetProfileDefaults = useCallback(() => {
    if (!selectedProfile) return;
    setCapital(selectedProfile.default_capital);
    setEta(selectedProfile.default_eta);
    setConfidence(0.95);
    setSimpsonN(100);
    setPolyDegree(1);
    setFlags([1, 1, 1, 1]);
    setWeights([...selectedProfile.default_weights] as [number, number, number, number]);
  }, [selectedProfile]);

  const handleToggleFlag = useCallback((index: number) => {
    setFlags((prev) => {
      const next = [...prev] as [number, number, number, number];
      next[index] = next[index] === 1 ? 0 : 1;
      return next;
    });
  }, []);

  const handleChangeWeight = useCallback((index: number, val: number) => {
    setWeights((prev) => {
      const next = [...prev] as [number, number, number, number];
      next[index] = val;
      return next;
    });
  }, []);

  const handleSelectAlert = useCallback((alert: ExternalAlert | null) => {
    setActiveAlert(alert);
    if (alert) {
      injectAlertApi(alert).catch(() => {
        // La simulacion igual envia active_alert en el payload
      });
    }
  }, []);

  const handleUpdateAlertField = useCallback(
    <K extends keyof ExternalAlert>(field: K, value: ExternalAlert[K]) => {
      setActiveAlert((prev) => (prev ? { ...prev, [field]: value } : null));
    },
    []
  );

  const handleUploadCsv = useCallback(async (file: File) => {
    setErrorMsg(null);
    try {
      const res = await uploadCsvApi(file);
      setCustomCsvRows(res.rows);
      setCustomCsvName(res.filename);
    } catch (err: unknown) {
      setErrorMsg(
        err instanceof Error ? `Error al cargar CSV: ${err.message}` : "CSV inválido."
      );
    }
  }, []);

  const handleExportMatlab = useCallback(async () => {
    setIsExportingMatlab(true);
    setErrorMsg(null);
    try {
      await downloadMatlabApi(currentRequest);
    } catch (err: unknown) {
      setErrorMsg(
        err instanceof Error
          ? `Error al exportar MATLAB (.m): ${err.message}`
          : "Error exportando MATLAB."
      );
    } finally {
      setIsExportingMatlab(false);
    }
  }, [currentRequest]);

  const handleExportExcel = useCallback(async () => {
    setIsExportingExcel(true);
    setErrorMsg(null);
    try {
      await downloadExcelApi(currentRequest);
    } catch (err: unknown) {
      setErrorMsg(
        err instanceof Error
          ? `Error al exportar Excel (.xlsx): ${err.message}`
          : "Error exportando Excel."
      );
    } finally {
      setIsExportingExcel(false);
    }
  }, [currentRequest]);

  const controlPanelNode = (
    <ControlPanel
      profile={selectedProfile}
      capital={capital}
      eta={eta}
      confidence={confidence}
      simpsonN={simpsonN}
      polyDegree={polyDegree}
      flags={flags}
      weights={weights}
      presetAlerts={presetAlerts}
      activeAlert={activeAlert}
      alertStatus={simulation?.alert_status}
      onChangeCapital={setCapital}
      onChangeEta={setEta}
      onChangeConfidence={setConfidence}
      onChangeSimpsonN={setSimpsonN}
      onChangePolyDegree={setPolyDegree}
      onToggleFlag={handleToggleFlag}
      onDisableAllFlags={() => setFlags([0, 0, 0, 0])}
      onEnableAllFlags={() => setFlags([1, 1, 1, 1])}
      onChangeWeight={handleChangeWeight}
      onResetProfileDefaults={handleResetProfileDefaults}
      onSelectAlert={handleSelectAlert}
      onUpdateAlertField={handleUpdateAlertField}
    />
  );

  return (
    <div className="min-h-screen bg-slate-50">
      <TopBar
        profiles={profiles}
        selectedProfileId={profileId}
        onSelectProfile={handleSelectProfile}
        customCsvName={customCsvName}
        customCsvCount={customCsvRows ? customCsvRows.length : null}
        onUploadCsv={handleUploadCsv}
        onClearCustomCsv={() => {
          setCustomCsvRows(null);
          setCustomCsvName(null);
        }}
        onExportMatlab={handleExportMatlab}
        onExportExcel={handleExportExcel}
        isExportingMatlab={isExportingMatlab}
        isExportingExcel={isExportingExcel}
        isLoading={isLoading}
      />

      <main className="mx-auto max-w-[1600px] px-4 py-3 sm:px-6">
        {/* Navegación por secciones */}
        <nav
          aria-label="Secciones del dashboard"
          className="mb-3 flex flex-wrap items-center justify-between gap-2 rounded-lg border border-slate-200 bg-white p-1 shadow-sm"
        >
          <div className="flex flex-wrap items-center gap-1">
            {(
              [
                {
                  key: "summary",
                  label: "Resumen Ejecutivo",
                  icon: <LayoutDashboard className="h-3.5 w-3.5" />,
                },
                {
                  key: "charts",
                  label: "Gráficas y Tendencias",
                  icon: <BarChart3 className="h-3.5 w-3.5" />,
                },
                {
                  key: "config",
                  label: "Configuración y Fuentes",
                  icon: <Sliders className="h-3.5 w-3.5" />,
                },
                {
                  key: "full",
                  label: "Ver Dashboard Completo",
                  icon: <LayoutGrid className="h-3.5 w-3.5" />,
                },
              ] as const
            ).map((item) => {
              const isActive = activeView === item.key;
              const controlPanelNode = (
    <ControlPanel
      profile={selectedProfile}
      capital={capital}
      eta={eta}
      confidence={confidence}
      simpsonN={simpsonN}
      polyDegree={polyDegree}
      flags={flags}
      weights={weights}
      presetAlerts={presetAlerts}
      activeAlert={activeAlert}
      alertStatus={simulation?.alert_status}
      onChangeCapital={setCapital}
      onChangeEta={setEta}
      onChangeConfidence={setConfidence}
      onChangeSimpsonN={setSimpsonN}
      onChangePolyDegree={setPolyDegree}
      onToggleFlag={handleToggleFlag}
      onDisableAllFlags={() => setFlags([0, 0, 0, 0])}
      onEnableAllFlags={() => setFlags([1, 1, 1, 1])}
      onChangeWeight={handleChangeWeight}
      onResetProfileDefaults={handleResetProfileDefaults}
      onSelectAlert={handleSelectAlert}
      onUpdateAlertField={handleUpdateAlertField}
    />
  );

  return (
                <button
                  key={item.key}
                  type="button"
                  onClick={() => setActiveView(item.key)}
                  className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-semibold transition-colors ${
                    isActive
                      ? "bg-navy-800 text-white shadow-sm"
                      : "text-slate-600 hover:bg-slate-100 hover:text-navy-900"
                  }`}
                >
                  {item.icon}
                  <span>{item.label}</span>
                </button>
              );
            })}
          </div>
          <span className="hidden px-2 font-mono text-[11px] text-slate-400 md:inline">
            {activeView === "summary" && "Vista rápida de decisión"}
            {activeView === "charts" && "Análisis visual y auditoría"}
            {activeView === "config" && "Parámetros, pesos y alertas"}
            {activeView === "full" && "Todas las secciones desplegadas"}
          </span>
        </nav>

        {errorMsg && (
          <div className="mb-4 flex items-center gap-2 rounded-lg border border-rose-300 bg-rose-50 px-4 py-3 text-xs text-rose-900">
            <AlertCircle className="h-4 w-4 shrink-0 text-rose-700" />
            <span>{errorMsg}</span>
          </div>
        )}

        {!simulation ? (
          <div className="flex h-80 items-center justify-center rounded-lg border border-slate-200 bg-white">
            <div className="flex items-center gap-2 text-sm text-slate-500">
              <Loader2 className="h-5 w-5 animate-spin text-navy-700" />
              <span>Calculando modelo numérico FinRisk-Num...</span>
            </div>
          </div>
        ) : activeView === "summary" ? (
          <ExecutiveSummary
            sim={simulation}
            presetAlerts={presetAlerts}
            activeAlert={activeAlert}
            onSelectAlert={handleSelectAlert}
            onNavigateView={setActiveView}
          />
        ) : activeView === "charts" ? (
          <div className="space-y-4">
            <ChartsTabs sim={simulation} />
          </div>
        ) : activeView === "config" ? (
          <div className="space-y-4">
            <ControlPanel
              layout="grid"
              profile={selectedProfile}
              capital={capital}
              eta={eta}
              confidence={confidence}
              simpsonN={simpsonN}
              polyDegree={polyDegree}
              flags={flags}
              weights={weights}
              presetAlerts={presetAlerts}
              activeAlert={activeAlert}
              alertStatus={simulation.alert_status}
              onChangeCapital={setCapital}
              onChangeEta={setEta}
              onChangeConfidence={setConfidence}
              onChangeSimpsonN={setSimpsonN}
              onChangePolyDegree={setPolyDegree}
              onToggleFlag={handleToggleFlag}
              onDisableAllFlags={() => setFlags([0, 0, 0, 0])}
              onEnableAllFlags={() => setFlags([1, 1, 1, 1])}
              onChangeWeight={handleChangeWeight}
              onResetProfileDefaults={handleResetProfileDefaults}
              onSelectAlert={handleSelectAlert}
              onUpdateAlertField={handleUpdateAlertField}
            />
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
            {/* Panel lateral izquierdo con scroll independiente en desktop */}
            <div className="lg:col-span-4 xl:col-span-3 lg:max-h-[calc(100vh-135px)] lg:overflow-y-auto lg:pr-1">
              {controlPanelNode}
            </div>

            {/* Espacio analitico principal con scroll independiente en desktop */}
            <div className="space-y-4 lg:col-span-8 xl:col-span-9 lg:max-h-[calc(100vh-135px)] lg:overflow-y-auto lg:pr-1">
              <HorizonKPIs
                horizons={simulation.horizons}
                alertStatus={simulation.alert_status}
                metadata={simulation.metadata}
                currentCostValue={simulation.stage1.s0}
                sampleSize={simulation.stage1.sample_size}
              />
              <ChartsTabs sim={simulation} />
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
