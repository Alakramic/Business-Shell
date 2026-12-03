"""Aplicacion FastAPI principal de Business Shell.

Expone endpoints REST deterministas para consulta de perfiles, inyeccion de alertas
desacopladas, simulacion multi-horizonte, carga de CSV validada y exportaciones
auditables a MATLAB (.m) y Excel (.xlsx).
"""

from __future__ import annotations

import csv
import io
import math
from datetime import datetime, timezone
from typing import Dict, List, Optional

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

from ..domain.engine import run_simulation
from ..domain.profiles import (
    PRESET_ALERTS,
    PROFILES,
    evaluate_alert_applicability,
)
from ..domain.schemas import (
    ExternalAlert,
    ProfileInfoResponse,
    ProfilesCatalogResponse,
    SimulationRequest,
    SimulationResponse,
    TimeSeriesRow,
    UploadCsvResponse,
)
from ..exporters.excel_exporter import generate_excel_workbook_bytes
from ..exporters.matlab_exporter import generate_matlab_script
from ..numerics.least_squares import SingularMatrixError


app = FastAPI(
    title="Business Shell API",
    description=(
        "Simulador de Riesgo Financiero Multi-Ámbito y Multi-Horizonte "
        "con Métodos Numéricos implementados desde cero."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)

# Buffer en memoria para alertas inyectadas via POST /api/alerts/inject
_LAST_INJECTED_ALERT: Optional[ExternalAlert] = None
_ALERT_REVISION: int = 0


@app.exception_handler(SingularMatrixError)
async def singular_matrix_handler(
    _request: Request, exc: SingularMatrixError
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": f"Error numerico en regresion (datos degenerados): {exc}"},
    )


@app.exception_handler(ValueError)
async def value_error_handler(_request: Request, exc: ValueError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": f"Parametro invalido: {exc}"},
    )


@app.exception_handler(KeyError)
async def key_error_handler(_request: Request, exc: KeyError) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"detail": f"Recurso no encontrado: {exc}"},
    )


@app.get("/api/health")
async def health_check() -> Dict[str, str]:
    """Verificacion de salud del motor Business Shell."""
    return {
        "status": "ok",
        "service": "Business Shell",
        "version": "1.0.0",
        "precision": "float64 (5 decimales de reporte)",
    }


@app.get("/api/profiles", response_model=ProfilesCatalogResponse)
async def list_profiles() -> ProfilesCatalogResponse:
    """Retorna los perfiles de ambito, alertas preset y ultima alerta inyectada."""
    profile_list = [
        ProfileInfoResponse(
            profile_id=p.profile_id,
            name=p.name,
            short_name=p.short_name,
            sector=p.sector,
            description=p.description,
            cost_driver_label=p.cost_driver_label,
            monitored_variables=list(p.monitored_variables),
            currency_label=p.currency_label,
            accepted_alert_sectors=list(p.accepted_alert_sectors),
            default_eta=p.default_eta,
            default_capital=p.default_capital,
            default_weights=list(p.default_weights),
            dataset_filename=p.dataset_filename,
        )
        for p in PROFILES.values()
    ]
    presets = [ExternalAlert(**item) for item in PRESET_ALERTS]
    return ProfilesCatalogResponse(
        profiles=profile_list,
        preset_alerts=presets,
        injected_alert=_LAST_INJECTED_ALERT,
    )


@app.post("/api/alerts/inject")
async def inject_external_alert(alert: ExternalAlert) -> Dict[str, object]:
    """Recibe una alerta JSON desacoplada y reporta su aplicabilidad por ambito."""
    global _LAST_INJECTED_ALERT, _ALERT_REVISION
    _LAST_INJECTED_ALERT = alert
    _ALERT_REVISION += 1

    profile_effects: Dict[str, Dict[str, object]] = {}
    for pid, prof in PROFILES.items():
        applied, reason = evaluate_alert_applicability(prof, alert.sector)
        profile_effects[pid] = {
            "alert_applied": applied,
            "alert_filter_reason": reason,
        }

    return {
        "status": "injected",
        "revision": _ALERT_REVISION,
        "alert": alert.model_dump(),
        "applicability_by_profile": profile_effects,
    }


@app.get("/api/alerts/latest")
async def get_latest_injected_alert() -> Dict[str, object]:
    """Retorna la ultima alerta inyectada y su numero de revision para sincronizacion en vivo."""
    return {
        "revision": _ALERT_REVISION,
        "injected_alert": _LAST_INJECTED_ALERT.model_dump()
        if _LAST_INJECTED_ALERT is not None
        else None,
    }


@app.delete("/api/alerts/inject")
async def clear_injected_alert() -> Dict[str, object]:
    """Limpia la alerta externa inyectada en memoria."""
    global _LAST_INJECTED_ALERT, _ALERT_REVISION
    _LAST_INJECTED_ALERT = None
    _ALERT_REVISION += 1
    return {"status": "cleared", "revision": _ALERT_REVISION}


@app.post("/api/simulate", response_model=SimulationResponse)
async def simulate_risk(payload: SimulationRequest) -> SimulationResponse:
    """Ejecuta el motor cuantitativo multi-ambito y multi-horizonte."""
    return run_simulation(payload)


@app.post("/api/upload-csv", response_model=UploadCsvResponse)
async def upload_csv_dataset(file: UploadFile = File(...)) -> UploadCsvResponse:
    """Valida y parsea un archivo CSV cargado por el analista (columnas: date,value)."""
    filename = file.filename or "uploaded.csv"
    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=422, detail="El archivo CSV esta vacio.")

    try:
        text = raw_bytes.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(
            status_code=422,
            detail="El archivo CSV debe estar codificado en UTF-8 valido.",
        ) from exc

    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise HTTPException(
            status_code=422,
            detail="El CSV no contiene encabezados. Se requieren exactamente las columnas 'date,value'.",
        )

    normalized_headers = {h.strip().lower(): h for h in reader.fieldnames if h is not None}
    if "date" not in normalized_headers or "value" not in normalized_headers:
        raise HTTPException(
            status_code=422,
            detail=(
                "Columnas invalidas en el CSV. Se requieren 'date' y 'value' "
                f"(recibidas: {', '.join(h for h in reader.fieldnames if h)})."
            ),
        )

    date_col = normalized_headers["date"]
    value_col = normalized_headers["value"]

    rows: List[TimeSeriesRow] = []
    for line_num, raw_row in enumerate(reader, start=2):
        # Ignorar lineas completamente vacias al final del archivo
        if all((v is None or str(v).strip() == "") for v in raw_row.values()):
            continue

        raw_date = (raw_row.get(date_col) or "").strip()
        raw_val = (raw_row.get(value_col) or "").strip()

        if not raw_date:
            raise HTTPException(
                status_code=422,
                detail=f"Fila {line_num}: la columna 'date' esta vacia.",
            )
        if not raw_val:
            raise HTTPException(
                status_code=422,
                detail=f"Fila {line_num}: la columna 'value' esta vacia o es nula.",
            )

        try:
            val_float = float(raw_val)
        except ValueError as exc:
            raise HTTPException(
                status_code=422,
                detail=f"Fila {line_num}: valor numerico invalido '{raw_val}'.",
            ) from exc

        if not math.isfinite(val_float) or val_float <= 0.0:
            raise HTTPException(
                status_code=422,
                detail=(
                    f"Fila {line_num}: el valor '{raw_val}' debe ser finito y "
                    "estrictamente positivo (> 0)."
                ),
            )

        rows.append(TimeSeriesRow(date=raw_date, value=val_float))

    if len(rows) < 3:
        raise HTTPException(
            status_code=422,
            detail=(
                f"El CSV contiene solo {len(rows)} observaciones validas. "
                "Se requieren al menos 3 observaciones para calcular retornos y volatilidad."
            ),
        )

    values = [r.value for r in rows]
    return UploadCsvResponse(
        filename=filename,
        row_count=len(rows),
        date_start=rows[0].date,
        date_end=rows[-1].date,
        min_value=min(values),
        max_value=max(values),
        last_value=values[-1],
        rows=rows,
    )


@app.post("/api/export/matlab")
async def export_matlab(payload: SimulationRequest) -> Response:
    """Genera y devuelve el script MATLAB/Octave (.m) auditable."""
    sim = run_simulation(payload)
    script_text = generate_matlab_script(sim)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"business_shell_{sim.metadata.profile_id.lower()}_{stamp}.m"
    return Response(
        content=script_text.encode("utf-8"),
        media_type="text/x-matlab",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.post("/api/export/excel")
async def export_excel(payload: SimulationRequest) -> Response:
    """Genera y devuelve el libro Excel (.xlsx) de 4 hojas con formulas vivas."""
    sim = run_simulation(payload)
    xlsx_bytes = generate_excel_workbook_bytes(sim)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"business_shell_{sim.metadata.profile_id.lower()}_{stamp}.xlsx"
    return Response(
        content=xlsx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
