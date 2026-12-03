"""Pruebas de integracion para API REST, exportadores MATLAB/Excel y auditoria AST."""

from __future__ import annotations

import ast
import glob
import io
import math
import pathlib

from fastapi.testclient import TestClient
from openpyxl import load_workbook
import pytest

from src.api.main import app
from src.domain.profiles import PRESET_ALERTS
from src.mock_spark import mock_app


client = TestClient(app)
mock_client = TestClient(mock_app)


def test_ast_audit_zero_forbidden_libraries_and_docstrings() -> None:
    """Garantiza cumplimiento estricto de Seccion 6.1 y 6.2 en backend/src/numerics/."""
    numerics_dir = pathlib.Path(__file__).resolve().parents[1] / "src" / "numerics"
    forbidden = {"scipy", "numpy", "sklearn", "statsmodels"}
    files = sorted(glob.glob(str(numerics_dir / "*.py")))
    assert len(files) >= 5

    for file_path in files:
        tree = ast.parse(pathlib.Path(file_path).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name.split(".")[0] not in forbidden
            elif isinstance(node, ast.ImportFrom) and node.module:
                assert node.module.split(".")[0] not in forbidden
            elif isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
                doc = ast.get_docstring(node) or ""
                assert "Complexity:" in doc and "O(" in doc, (
                    f"Falta docstring con complejidad O(...) en {file_path}:{node.name}"
                )


def test_health_profiles_and_alert_injection() -> None:
    """Verifica endpoints GET /api/health, GET /api/profiles y POST/DELETE /api/alerts/inject."""
    r_health = client.get("/api/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "ok"

    r_prof = client.get("/api/profiles")
    assert r_prof.status_code == 200
    data = r_prof.json()
    ids = {p["profile_id"] for p in data["profiles"]}
    assert ids == {"TECH_IMPORT", "CATERING_LOCAL"}
    assert len(data["preset_alerts"]) >= 3

    r_inj = client.post("/api/alerts/inject", json=PRESET_ALERTS[0])
    assert r_inj.status_code == 200
    inj_body = r_inj.json()
    assert inj_body["applicability_by_profile"]["TECH_IMPORT"]["alert_applied"] is True
    assert inj_body["applicability_by_profile"]["CATERING_LOCAL"]["alert_applied"] is False

    r_latest = client.get("/api/alerts/latest")
    assert r_latest.status_code == 200
    latest_body = r_latest.json()
    assert latest_body["revision"] == inj_body["revision"]
    assert latest_body["injected_alert"]["alert_id"] == PRESET_ALERTS[0]["alert_id"]

    r_clr = client.delete("/api/alerts/inject")
    assert r_clr.status_code == 200
    assert client.get("/api/alerts/latest").json()["injected_alert"] is None


def test_mock_spark_events_catalog_and_ui() -> None:
    """Verifica que el Simulador de Alertas Externas expone su catalogo de eventos y UI."""
    r_ui = mock_client.get("/")
    assert r_ui.status_code == 200
    assert "Simulador de Alertas Externas" in r_ui.text

    r_ev = mock_client.get("/mock/events")
    assert r_ev.status_code == 200
    events = r_ev.json()
    assert len(events) >= 6
    assert any(e["sector"] == "GLOBAL_MACRO" for e in events)


def test_simulate_validation_edge_cases() -> None:
    """Valida HTTP 422 ante parametros invalidos y manejo limpio de NO_ACTIVE_SOURCES."""
    # n impar -> 422
    r_odd = client.post("/api/simulate", json={"profile_id": "TECH_IMPORT", "simpson_n": 15})
    assert r_odd.status_code == 422

    # capital <= 0 -> 422
    r_cap = client.post("/api/simulate", json={"profile_id": "TECH_IMPORT", "capital": -500})
    assert r_cap.status_code == 422

    # confianza fuera de (0.5, 0.999) -> 422
    r_conf = client.post("/api/simulate", json={"profile_id": "TECH_IMPORT", "confidence": 0.9995})
    assert r_conf.status_code == 422

    # todos los flags en 0 -> 200 con NO_ACTIVE_SOURCES
    r_zero = client.post(
        "/api/simulate",
        json={"profile_id": "TECH_IMPORT", "flags": [0, 0, 0, 0]},
    )
    assert r_zero.status_code == 200
    body = r_zero.json()
    assert body["horizons"]["30"]["status"] == "NO_ACTIVE_SOURCES"
    assert body["horizons"]["30"]["r_total"] == 0.0


def test_upload_csv_valid_and_invalid_cases() -> None:
    """Valida carga exitosa y rechazos HTTP 422 descriptivos en POST /api/upload-csv."""
    valid_csv = "date,value\n2026-11-01,100.0\n2026-11-02,102.5\n2026-11-03,101.8\n2026-11-04,104.2\n"
    r_ok = client.post(
        "/api/upload-csv",
        files={"file": ("sample.csv", valid_csv.encode("utf-8"), "text/csv")},
    )
    assert r_ok.status_code == 200
    assert r_ok.json()["row_count"] == 4

    # Columnas incorrectas
    bad_cols = "fecha,precio\n2026-11-01,100\n2026-11-02,101\n2026-11-03,102\n"
    assert (
        client.post(
            "/api/upload-csv",
            files={"file": ("bad.csv", bad_cols.encode("utf-8"), "text/csv")},
        ).status_code
        == 422
    )

    # Valor negativo
    neg_csv = "date,value\n2026-11-01,100\n2026-11-02,-5\n2026-11-03,102\n"
    assert (
        client.post(
            "/api/upload-csv",
            files={"file": ("neg.csv", neg_csv.encode("utf-8"), "text/csv")},
        ).status_code
        == 422
    )

    # Menos de 3 filas
    short_csv = "date,value\n2026-11-01,100\n2026-11-02,101\n"
    assert (
        client.post(
            "/api/upload-csv",
            files={"file": ("short.csv", short_csv.encode("utf-8"), "text/csv")},
        ).status_code
        == 422
    )


def test_export_matlab_script_structure_and_purity() -> None:
    """Valida Content-Type, funciones puras locales, fprintf %.5f y subplot(2,2,...) en .m."""
    payload = {
        "profile_id": "TECH_IMPORT",
        "capital": 100000.0,
        "confidence": 0.95,
        "simpson_n": 100,
        "poly_degree": 2,
        "active_alert": PRESET_ALERTS[0],
    }
    resp = client.post("/api/export/matlab", json=payload)
    assert resp.status_code == 200
    assert "text/x-matlab" in resp.headers["content-type"]

    code = resp.text
    assert "function business_shell_export()" in code
    assert "gaussian_elim_partial_pivot" in code
    assert "simpson_13_pure" in code
    assert "taylor_margin_pure" in code
    assert "fprintf(" in code and "%.5f" in code
    assert "subplot(2, 2, 1)" in code
    assert "subplot(2, 2, 4)" in code
    assert "style_light_axes" in code
    # Verificar que S se exporta como vector columna puro (separado por ';' y nunca por ',')
    s_block = code.split("S = [\n", 1)[1].split("\n];", 1)[0]
    assert "," not in s_block, "S no debe ser matriz 2D (S(:) desordenaria la serie en orden columna-mayor)"
    parsed_s = [float(tok.strip()) for tok in s_block.replace("...", "").split(";") if tok.strip()]
    assert len(parsed_s) == 240
    # Sin llamadas a toolboxes de pago ni polyfit
    for forbidden_fn in ("polyfit(", "normcdf(", "norminv(", "normpdf(", "trapz("):
        assert forbidden_fn not in code


def test_export_excel_sheets_live_formulas_and_5dec_parity() -> None:
    """Audita las 4 hojas, formulas vivas SUMPRODUCT/IF y paridad exacta a 5 decimales."""
    payload = {
        "profile_id": "TECH_IMPORT",
        "capital": 100000.0,
        "confidence": 0.95,
        "simpson_n": 100,
        "poly_degree": 1,
        "flags": [1, 1, 1, 1],
        "active_alert": PRESET_ALERTS[0],
    }
    sim = client.post("/api/simulate", json=payload).json()
    resp = client.post("/api/export/excel", json=payload)
    assert resp.status_code == 200
    assert "spreadsheetml.sheet" in resp.headers["content-type"]

    wb = load_workbook(io.BytesIO(resp.content), data_only=False)
    assert wb.sheetnames == [
        "1_Resumen_Ejecutivo",
        "2_Datos_y_Regresion",
        "3_Taylor_Sensibilidad",
        "4_Simpson_Convergencia",
    ]

    ws1 = wb["1_Resumen_Ejecutivo"]
    assert ws1["D19"].value == "=SUMPRODUCT(B15:B18,C15:C18)"
    assert "SUMPRODUCT" in ws1["G19"].value and "IF" in ws1["G19"].value
    assert "SUMPRODUCT" in ws1["I19"].value and "IF" in ws1["I19"].value
    assert "SUMPRODUCT" in ws1["K19"].value and "IF" in ws1["K19"].value
    assert ws1["B20"].value == '=IF($D$19>0,"OK","NO_ACTIVE_SOURCES")'

    # Evaluar numericamente las formulas de Hoja 1 desde sus celdas fuente y verificar paridad a 5 decimales
    flags = [int(ws1[f"B{r}"].value) for r in range(15, 19)]
    weights = [float(ws1[f"C{r}"].value) for r in range(15, 19)]
    ks = [float(ws1[f"E{r}"].value) for r in range(15, 19)]
    w_act = sum(f * w for f, w in zip(flags, weights))

    for h_key, u_col in (("30", "F"), ("90", "H"), ("365", "J")):
        us = [float(ws1[f"{u_col}{r}"].value) for r in range(15, 19)]
        rs = [100.0 * (1.0 - math.exp(-k * max(0.0, u))) for k, u in zip(ks, us)]
        r_total_excel = sum(f * w * r for f, w, r in zip(flags, weights, rs)) / w_act
        assert f"{r_total_excel:.5f}" == f"{sim['horizons'][h_key]['r_total']:.5f}"
