"""Simulador de Alertas Externas (Monitor de Noticias de Prueba — Puerto 8001).

Simula un servicio externo en puerto 8001 que detecta eventos de mercado/noticias
y envia alertas JSON estructuradas via HTTP POST a Business Shell (:8000/api/alerts/inject).
Incluye un panel web minimo en GET / y endpoints REST en /docs para pruebas y demos.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Dict, List

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from .domain.profiles import PRESET_ALERTS
from .domain.schemas import ExternalAlert


FINRISK_API_URL = os.getenv("FINRISK_API_URL", "http://127.0.0.1:8000").rstrip("/")

mock_app = FastAPI(
    title="Business Shell — Simulador de Alertas Externas",
    description="Servicio externo controlable para enviar alertas JSON de prueba a Business Shell",
    version="1.0.0",
)

EXTRA_MOCK_EVENTS: List[Dict[str, object]] = [
    {
        "alert_id": "SPARK-MOCK-005",
        "sector": "GLOBAL_MACRO",
        "label": "Arancel global de 15% a importacion de servidores y memorias",
        "severity": 0.92,
        "volatility_multiplier": 2.10,
        "expected_shock_pct": 0.120,
        "half_life_days": 30,
        "timestamp": "2026-11-27T14:00:00Z",
    },
    {
        "alert_id": "SPARK-MOCK-006",
        "sector": "LOCAL_LOGISTICS",
        "label": "Bloqueo temporal en carretera central afecta abastecimiento local",
        "severity": 0.80,
        "volatility_multiplier": 1.70,
        "expected_shock_pct": 0.080,
        "half_life_days": 10,
        "timestamp": "2026-11-27T14:05:00Z",
    },
]


def get_all_mock_events() -> List[ExternalAlert]:
    """Combina los escenarios preset del dominio con eventos extra del mock."""
    return [ExternalAlert(**item) for item in (*PRESET_ALERTS, *EXTRA_MOCK_EVENTS)]


async def _dispatch_to_finrisk(alert: ExternalAlert) -> Dict[str, object]:
    """Envia la alerta al backend principal de Business Shell."""
    payload = alert.model_dump()
    payload["timestamp"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.post(f"{FINRISK_API_URL}/api/alerts/inject", json=payload)
            resp.raise_for_status()
            return resp.json()
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"No se pudo entregar la alerta a Business Shell ({FINRISK_API_URL}): {exc}",
        ) from exc


@mock_app.get("/mock/events", response_model=List[ExternalAlert])
async def list_mock_events() -> List[ExternalAlert]:
    """Lista los eventos simulados listos para disparar."""
    return get_all_mock_events()


@mock_app.post("/mock/trigger/{alert_id}")
async def trigger_preset_event(alert_id: str) -> Dict[str, object]:
    """Dispara un evento preset hacia Business Shell POST /api/alerts/inject."""
    events = {e.alert_id: e for e in get_all_mock_events()}
    if alert_id not in events:
        raise HTTPException(status_code=404, detail=f"Evento '{alert_id}' no existe en el mock.")
    result = await _dispatch_to_finrisk(events[alert_id])
    return {"mock_status": "dispatched", "finrisk_response": result}


@mock_app.post("/mock/dispatch")
async def dispatch_custom_event(alert: ExternalAlert) -> Dict[str, object]:
    """Dispara una alerta personalizada hacia Business Shell POST /api/alerts/inject."""
    result = await _dispatch_to_finrisk(alert)
    return {"mock_status": "dispatched", "finrisk_response": result}


@mock_app.post("/mock/clear")
async def clear_finrisk_alert() -> Dict[str, object]:
    """Limpia la alerta activa en Business Shell via DELETE /api/alerts/inject."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.delete(f"{FINRISK_API_URL}/api/alerts/inject")
            resp.raise_for_status()
            return {"mock_status": "cleared", "finrisk_response": resp.json()}
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"No se pudo limpiar la alerta en Business Shell ({FINRISK_API_URL}): {exc}",
        ) from exc


@mock_app.get("/", response_class=HTMLResponse)
async def mock_control_ui() -> str:
    """Interfaz web minimalista para controlar el simulador Spark en vivo."""
    return """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <title>Simulador de Alertas Externas | Business Shell</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #f8fafc; color: #0f172a; max-width: 820px; margin: 28px auto; padding: 0 16px; }
    h1 { font-size: 1.25rem; color: #0f2942; margin-bottom: 4px; }
    p.sub { color: #475569; font-size: 0.85rem; margin-top: 0; }
    .card { background: #fff; border: 1px solid #cbd5e1; border-radius: 8px; padding: 16px; margin-bottom: 16px; }
    .event-row { display: flex; justify-content: space-between; align-items: center; gap: 12px; padding: 10px 0; border-bottom: 1px solid #e2e8f0; }
    .event-row:last-child { border-bottom: none; }
    .badge { display: inline-block; font-family: monospace; font-size: 0.75rem; font-weight: 700; padding: 2px 6px; border-radius: 4px; background: #e2e8f0; color: #0f2942; }
    button { background: #0f2942; color: #fff; border: none; border-radius: 6px; padding: 7px 12px; font-size: 0.8rem; font-weight: 600; cursor: pointer; }
    button:hover { background: #1e4266; }
    button.danger { background: #b91c1c; }
    button.danger:hover { background: #991b1b; }
    .grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin-bottom: 10px; }
    label { display: block; font-size: 0.75rem; font-weight: 600; color: #334155; margin-bottom: 3px; }
    input, select { width: 100%; box-sizing: border-box; padding: 6px 8px; border: 1px solid #cbd5e1; border-radius: 5px; font-size: 0.82rem; }
    pre { background: #0f172a; color: #e2e8f0; padding: 12px; border-radius: 6px; font-size: 0.78rem; overflow-x: auto; min-height: 60px; }
  </style>
</head>
<body>
  <div style="display:flex; justify-content:space-between; align-items:center;">
    <div>
      <h1>Simulador de Alertas Externas (Puerto 8001)</h1>
      <p class="sub">Emisor controlable de eventos de mercado hacia Business Shell (<code>/api/alerts/inject</code>)</p>
    </div>
    <button class="danger" onclick="clearAlert()">Limpiar Alerta Activa</button>
  </div>

  <div class="card">
    <h2 style="font-size:0.95rem; margin-top:0;">1. Eventos de Noticias Simulados (1 clic)</h2>
    <div id="events">Cargando eventos...</div>
  </div>

  <div class="card">
    <h2 style="font-size:0.95rem; margin-top:0;">2. Alerta Personalizada</h2>
    <form onsubmit="sendCustom(event)">
      <div class="grid">
        <div>
          <label>Sector</label>
          <select id="c_sector">
            <option value="TECH">TECH (aplica a Importador Hardware)</option>
            <option value="FX">FX (aplica a Importador Hardware)</option>
            <option value="GLOBAL_MACRO">GLOBAL_MACRO (aplica a Importador Hardware)</option>
            <option value="LOCAL_FOOD">LOCAL_FOOD (aplica a Catering Local)</option>
            <option value="LOCAL_LOGISTICS">LOCAL_LOGISTICS (aplica a Catering Local)</option>
            <option value="MACRO_LOCAL">MACRO_LOCAL (aplica a Catering Local)</option>
          </select>
        </div>
        <div>
          <label>Titular / Descripcion</label>
          <input id="c_label" value="Noticia de prueba enviada desde el Simulador de Alertas" required />
        </div>
        <div>
          <label>Severidad I0 [0..1]</label>
          <input id="c_sev" type="number" step="0.05" min="0" max="1" value="0.80" required />
        </div>
        <div>
          <label>Mult. Volatilidad (&lambda;_&sigma;)</label>
          <input id="c_mult" type="number" step="0.05" min="1" max="5" value="1.75" required />
        </div>
        <div>
          <label>Choque esperado (s_shock)</label>
          <input id="c_shock" type="number" step="0.01" min="0" max="1" value="0.08" required />
        </div>
        <div>
          <label>Vida media (dias)</label>
          <input id="c_half" type="number" step="1" min="1" max="365" value="15" required />
        </div>
      </div>
      <button type="submit">Enviar Alerta Personalizada a Business Shell</button>
    </form>
  </div>

  <div class="card">
    <h2 style="font-size:0.95rem; margin-top:0;">Respuesta de Business Shell</h2>
    <pre id="out">Listo. Haz clic en cualquier evento para inyectarlo en vivo.</pre>
  </div>

  <script>
    async function loadEvents() {
      const res = await fetch('/mock/events');
      const items = await res.json();
      const box = document.getElementById('events');
      box.innerHTML = items.map(ev => `
        <div class="event-row">
          <div>
            <span class="badge">${ev.sector}</span>
            <strong style="font-size:0.85rem; margin-left:6px;">${ev.label}</strong>
            <div style="font-size:0.75rem; color:#64748b; margin-top:2px;">
              ID: ${ev.alert_id} · I0=${ev.severity} · &lambda;=${ev.volatility_multiplier} · shock=${ev.expected_shock_pct} · t1/2=${ev.half_life_days}d
            </div>
          </div>
          <button onclick="trigger('${ev.alert_id}')">Disparar</button>
        </div>
      `).join('');
    }
    async function trigger(id) {
      const res = await fetch('/mock/trigger/' + encodeURIComponent(id), { method: 'POST' });
      document.getElementById('out').textContent = JSON.stringify(await res.json(), null, 2);
    }
    async function clearAlert() {
      const res = await fetch('/mock/clear', { method: 'POST' });
      document.getElementById('out').textContent = JSON.stringify(await res.json(), null, 2);
    }
    async function sendCustom(e) {
      e.preventDefault();
      const payload = {
        alert_id: 'SPARK-CUSTOM-' + Date.now(),
        sector: document.getElementById('c_sector').value,
        label: document.getElementById('c_label').value,
        severity: Number(document.getElementById('c_sev').value),
        volatility_multiplier: Number(document.getElementById('c_mult').value),
        expected_shock_pct: Number(document.getElementById('c_shock').value),
        half_life_days: Number(document.getElementById('c_half').value),
        timestamp: new Date().toISOString()
      };
      const res = await fetch('/mock/dispatch', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      document.getElementById('out').textContent = JSON.stringify(await res.json(), null, 2);
    }
    loadEvents();
  </script>
</body>
</html>"""
