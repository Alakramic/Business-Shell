"""Exportador de libro Excel (.xlsx) auditable de 4 hojas con formulas vivas.

Genera un archivo openpyxl estilizado con formato numerico uniforme a 5 decimales
(`0.00000`) y formulas nativas de Excel (`=SUMPRODUCT(...)`, `=IF(...)`, `=EXP(...)`)
para auditoria inmediata en sustentacion.
"""

from __future__ import annotations

from datetime import datetime, timezone
from io import BytesIO
from typing import Sequence

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from ..domain.schemas import SimulationResponse


FMT_5DEC = "0.00000"
FMT_SCI = "0.00000E+00"
FMT_INT = "0"

NAVY_FILL = PatternFill(start_color="0F2942", end_color="0F2942", fill_type="solid")
SUBHEADER_FILL = PatternFill(start_color="1E4266", end_color="1E4266", fill_type="solid")
ZEBRA_FILL = PatternFill(start_color="F4F7FA", end_color="F4F7FA", fill_type="solid")
ACCENT_FILL = PatternFill(start_color="E6F0FA", end_color="E6F0FA", fill_type="solid")
TOTAL_FILL = PatternFill(start_color="D9E6F2", end_color="D9E6F2", fill_type="solid")

FONT_TITLE = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
FONT_SECTION = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
FONT_HEADER = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
FONT_BOLD = Font(name="Calibri", size=10, bold=True, color="0F2942")
FONT_BODY = Font(name="Calibri", size=10, color="1A202C")

THIN_SIDE = Side(border_style="thin", color="CBD5E1")
BORDER_CELL = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)


def _style_banner(ws: Worksheet, cell_range: str, title: str) -> None:
    ws.merge_cells(cell_range)
    top_left = cell_range.split(":")[0]
    cell = ws[top_left]
    cell.value = title
    cell.font = FONT_TITLE
    cell.fill = NAVY_FILL
    cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[cell.row].height = 28


def _style_table_header(ws: Worksheet, row_idx: int, headers: Sequence[str]) -> None:
    ws.row_dimensions[row_idx].height = 22
    for col_idx, text in enumerate(headers, start=1):
        c = ws.cell(row=row_idx, column=col_idx, value=text)
        c.font = FONT_HEADER
        c.fill = SUBHEADER_FILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER_CELL


def _auto_fit_columns(ws: Worksheet, min_width: int = 12, max_width: int = 38) -> None:
    for col_cells in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col_cells[0].column)
        for cell in col_cells:
            val = cell.value
            if val is None:
                continue
            text = str(val)
            if text.startswith("="):
                # Estimar ancho para formulas numericas
                max_len = max(max_len, 14)
            else:
                max_len = max(max_len, len(text))
        ws.column_dimensions[col_letter].width = max(min_width, min(max_width, max_len + 3))


def _build_sheet1_executive(wb: Workbook, sim: SimulationResponse) -> None:
    ws = wb.active
    ws.title = "1_Resumen_Ejecutivo"
    meta = sim.metadata
    alert_st = sim.alert_status
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    _style_banner(
        ws,
        "A1:K1",
        f"BUSINESS SHELL | RESUMEN EJECUTIVO Y FORMULAS AUDITABLES — {meta.profile_id}",
    )

    # Bloque de metadatos (Filas 3..11)
    meta_left = [
        ("Perfil de Ambito", meta.profile_name),
        ("Sector Economico", meta.sector),
        ("Fuente Historica", f"{meta.data_source} (m = {sim.stage1.sample_size})"),
        ("Capital Operativo C0", meta.capital),
        ("Apalancamiento eta", meta.eta),
        ("Nivel de Confianza alpha", meta.confidence),
        ("Cuantil Normal z_alpha", meta.z_alpha),
        ("Subintervalos Simpson n", meta.simpson_n),
        ("Grado Polinomial d", meta.poly_degree),
    ]
    alert_label = alert_st.active_alert.label if alert_st.active_alert else "Sin alerta activa"
    alert_sector = alert_st.active_alert.sector if alert_st.active_alert else "N/A"
    meta_right = [
        ("Generado (UTC)", generated_at),
        ("Estado Alerta", "APLICADA" if alert_st.alert_applied else "NO APLICADA / FILTRADA"),
        ("Sector Alerta", alert_sector),
        ("Detalle Alerta", alert_label),
        ("Motivo Filtro", alert_st.alert_filter_reason),
        ("Mult. Volatilidad Ef.", alert_st.effective_volatility_multiplier),
        ("Precio Actual S0", sim.stage1.s0),
        ("Pendiente Struct m_s", sim.stage1.m_struct),
        ("Pendiente Local m_l", sim.stage1.m_local),
    ]

    for offset, ((k_l, v_l), (k_r, v_r)) in enumerate(zip(meta_left, meta_right), start=3):
        c_kl = ws.cell(row=offset, column=1, value=k_l)
        c_vl = ws.cell(row=offset, column=2, value=v_l)
        c_kr = ws.cell(row=offset, column=6, value=k_r)
        c_vr = ws.cell(row=offset, column=7, value=v_r)
        for kc in (c_kl, c_kr):
            kc.font = FONT_BOLD
            kc.fill = ACCENT_FILL
            kc.border = BORDER_CELL
        for vc in (c_vl, c_vr):
            vc.font = FONT_BODY
            vc.border = BORDER_CELL
            if isinstance(vc.value, float):
                vc.number_format = FMT_5DEC
            elif isinstance(vc.value, int):
                vc.number_format = FMT_INT
        ws.merge_cells(start_row=offset, start_column=2, end_row=offset, end_column=4)
        ws.merge_cells(start_row=offset, start_column=7, end_row=offset, end_column=11)

    # Tabla principal con formulas vivas (Fila 14 encabezado, filas 15..18 componentes, fila 19 total)
    ws.cell(row=13, column=1, value="MATRIZ DE NORMALIZACION Y PONDERACION (FORMULAS VIVAS)").font = FONT_BOLD
    headers = [
        "Componente de Riesgo",
        "Flag (f_i)",
        "Peso (w_i)",
        "Peso Activo (f_i*w_i)",
        "Calib. (k_i)",
        "u_i (30d)",
        "R_i (30d) %",
        "u_i (90d)",
        "R_i (90d) %",
        "u_i (365d)",
        "R_i (365d) %",
    ]
    _style_table_header(ws, 14, headers)

    h30 = sim.horizons["30"]
    h90 = sim.horizons["90"]
    h365 = sim.horizons["365"]

    for i in range(4):
        r = 15 + i
        comp = h30.components[i]
        row_values = [
            comp.label,
            int(meta.flags[i]),
            float(meta.weights[i]),
            f"=B{r}*C{r}",
            float(meta.calibration_k[i]),
            float(h30.u_raw[i]),
            f"=100*(1-EXP(-$E{r}*MAX(0,F{r})))",
            float(h90.u_raw[i]),
            f"=100*(1-EXP(-$E{r}*MAX(0,H{r})))",
            float(h365.u_raw[i]),
            f"=100*(1-EXP(-$E{r}*MAX(0,J{r})))",
        ]
        for col_idx, val in enumerate(row_values, start=1):
            cell = ws.cell(row=r, column=col_idx, value=val)
            cell.font = FONT_BODY
            cell.border = BORDER_CELL
            if i % 2 == 1:
                cell.fill = ZEBRA_FILL
            if col_idx == 2:
                cell.number_format = FMT_INT
                cell.alignment = Alignment(horizontal="center")
            elif col_idx >= 3:
                cell.number_format = FMT_5DEC

    # Fila 19: Totales e Indice R_Total con =SUMPRODUCT y =IF
    r_tot = 19
    ws.cell(row=r_tot, column=1, value="INDICE TOTAL DE RIESGO R_Total(T) [%]").font = FONT_BOLD
    ws.cell(row=r_tot, column=2, value="=SUM(B15:B18)").number_format = FMT_INT
    ws.cell(row=r_tot, column=3, value="=SUM(C15:C18)").number_format = FMT_5DEC
    ws.cell(row=r_tot, column=4, value="=SUMPRODUCT(B15:B18,C15:C18)").number_format = FMT_5DEC
    ws.cell(row=r_tot, column=5, value="-").alignment = Alignment(horizontal="center")
    ws.cell(row=r_tot, column=6, value="R_Total 1M ->").alignment = Alignment(horizontal="right")
    ws.cell(
        row=r_tot,
        column=7,
        value="=IF($D$19>0,SUMPRODUCT($B$15:$B$18,$C$15:$C$18,G15:G18)/$D$19,0)",
    ).number_format = FMT_5DEC
    ws.cell(row=r_tot, column=8, value="R_Total 3M ->").alignment = Alignment(horizontal="right")
    ws.cell(
        row=r_tot,
        column=9,
        value="=IF($D$19>0,SUMPRODUCT($B$15:$B$18,$C$15:$C$18,I15:I18)/$D$19,0)",
    ).number_format = FMT_5DEC
    ws.cell(row=r_tot, column=10, value="R_Total 1A ->").alignment = Alignment(horizontal="right")
    ws.cell(
        row=r_tot,
        column=11,
        value="=IF($D$19>0,SUMPRODUCT($B$15:$B$18,$C$15:$C$18,K15:K18)/$D$19,0)",
    ).number_format = FMT_5DEC

    for col_idx in range(1, 12):
        cell = ws.cell(row=r_tot, column=col_idx)
        cell.font = FONT_BOLD
        cell.fill = TOTAL_FILL
        cell.border = BORDER_CELL

    # Fila 20: Estado operativo
    ws.cell(row=20, column=1, value="ESTADO DE FUENTES ACTIVAS").font = FONT_BOLD
    c_st = ws.cell(row=20, column=2, value='=IF($D$19>0,"OK","NO_ACTIVE_SOURCES")')
    c_st.font = FONT_BOLD
    c_st.fill = ACCENT_FILL
    c_st.border = BORDER_CELL
    ws.merge_cells("B20:D20")

    # Tabla 2: Desglose de Atribucion Exacta (Filas 22..27)
    ws.cell(row=22, column=1, value="DESGLOSE DE ATRIBUCION EXACTA (FORMULAS VIVAS)").font = FONT_BOLD
    attr_headers = [
        "Componente",
        "A_i pts (30d)",
        "A_i % (30d)",
        "A_i pts (90d)",
        "A_i % (90d)",
        "A_i pts (365d)",
        "A_i % (365d)",
    ]
    _style_table_header(ws, 23, attr_headers)

    for i in range(4):
        src_r = 15 + i
        dst_r = 24 + i
        ws.cell(row=dst_r, column=1, value=h30.components[i].label)
        ws.cell(row=dst_r, column=2, value=f"=IF($D$19>0,($B${src_r}*$C${src_r}*G{src_r})/$D$19,0)")
        ws.cell(row=dst_r, column=3, value=f"=IF($G$19>0,(B{dst_r}/$G$19)*100,0)")
        ws.cell(row=dst_r, column=4, value=f"=IF($D$19>0,($B${src_r}*$C${src_r}*I{src_r})/$D$19,0)")
        ws.cell(row=dst_r, column=5, value=f"=IF($I$19>0,(D{dst_r}/$I$19)*100,0)")
        ws.cell(row=dst_r, column=6, value=f"=IF($D$19>0,($B${src_r}*$C${src_r}*K{src_r})/$D$19,0)")
        ws.cell(row=dst_r, column=7, value=f"=IF($K$19>0,(F{dst_r}/$K$19)*100,0)")
        for c_i in range(1, 8):
            cell = ws.cell(row=dst_r, column=c_i)
            cell.font = FONT_BODY
            cell.border = BORDER_CELL
            if i % 2 == 1:
                cell.fill = ZEBRA_FILL
            if c_i >= 2:
                cell.number_format = FMT_5DEC

    # Fila suma de control de atribucion (Fila 28)
    ws.cell(row=28, column=1, value="SUMA DE VERIFICACION")
    for c_i, col_l in enumerate(["B", "C", "D", "E", "F", "G"], start=2):
        cell = ws.cell(row=28, column=c_i, value=f"=SUM({col_l}24:{col_l}27)")
        cell.number_format = FMT_5DEC
    for c_i in range(1, 8):
        cell = ws.cell(row=28, column=c_i)
        cell.font = FONT_BOLD
        cell.fill = TOTAL_FILL
        cell.border = BORDER_CELL

    ws.freeze_panes = "A15"
    _auto_fit_columns(ws)


def _build_sheet2_regression(wb: Workbook, sim: SimulationResponse) -> None:
    ws = wb.create_sheet(title="2_Datos_y_Regresion")
    st1 = sim.stage1

    _style_banner(
        ws,
        "A1:H1",
        f"ETAPA 1: SERIE HISTORICA Y REGRESION POR MINIMOS CUADRADOS (d = {st1.poly_degree})",
    )

    summary_pairs = [
        ("Observaciones (m)", st1.sample_size, "R^2 Global", st1.r_squared),
        ("Precio Actual (S0)", st1.s0, "SSE (Suma Cuad. Residuos)", st1.sse),
        ("Media Diaria (mu_d)", st1.mu_d, "SST (Suma Cuad. Total)", st1.sst),
        ("Volatilidad Diaria (sigma_d)", st1.sigma_d, "RMSE", st1.rmse),
        ("Pendiente Estructural (m_struct)", st1.m_struct, "Pendiente Local 21d (m_local)", st1.m_local),
        (
            "Coeficientes Globales [c0..cd]",
            ", ".join(f"{c:.5f}" for c in st1.coefficients_global),
            "Coeficientes Locales [c0, c1]",
            ", ".join(f"{c:.5f}" for c in st1.coefficients_local),
        ),
    ]

    for idx, (k1, v1, k2, v2) in enumerate(summary_pairs, start=3):
        for col_k, col_v, k_txt, v_val in ((1, 2, k1, v1), (5, 6, k2, v2)):
            ck = ws.cell(row=idx, column=col_k, value=k_txt)
            cv = ws.cell(row=idx, column=col_v, value=v_val)
            ck.font = FONT_BOLD
            ck.fill = ACCENT_FILL
            ck.border = BORDER_CELL
            cv.font = FONT_BODY
            cv.border = BORDER_CELL
            if isinstance(v_val, float):
                cv.number_format = FMT_5DEC
            elif isinstance(v_val, int):
                cv.number_format = FMT_INT
        ws.merge_cells(start_row=idx, start_column=2, end_row=idx, end_column=4)
        ws.merge_cells(start_row=idx, start_column=6, end_row=idx, end_column=8)

    headers = [
        "t_k",
        "Fecha",
        "S_k Observado",
        "S_hat Global",
        "Residuo e_k",
        "Residuo^2",
        "S_hat Local (21d)",
        "Retorno r_k",
    ]
    _style_table_header(ws, 11, headers)

    for idx, pt in enumerate(st1.series):
        r = 12 + idx
        ws.cell(row=r, column=1, value=pt.t_index).number_format = FMT_INT
        ws.cell(row=r, column=2, value=pt.date)
        ws.cell(row=r, column=3, value=pt.observed).number_format = FMT_5DEC
        ws.cell(row=r, column=4, value=pt.global_predicted).number_format = FMT_5DEC
        ws.cell(row=r, column=5, value=f"=C{r}-D{r}").number_format = FMT_5DEC
        ws.cell(row=r, column=6, value=f"=E{r}^2").number_format = FMT_5DEC
        c_loc = ws.cell(row=r, column=7, value=pt.local_predicted)
        if pt.local_predicted is not None:
            c_loc.number_format = FMT_5DEC
        if idx >= 1:
            ws.cell(row=r, column=8, value=f"=(C{r}-C{r - 1})/C{r - 1}").number_format = FMT_5DEC
        else:
            ws.cell(row=r, column=8, value=None)

        for col_i in range(1, 9):
            cell = ws.cell(row=r, column=col_i)
            cell.font = FONT_BODY
            cell.border = BORDER_CELL
            if idx % 2 == 1:
                cell.fill = ZEBRA_FILL

    ws.freeze_panes = "A12"
    _auto_fit_columns(ws)


def _build_sheet3_taylor(wb: Workbook, sim: SimulationResponse) -> None:
    ws = wb.create_sheet(title="3_Taylor_Sensibilidad")
    meta = sim.metadata

    _style_banner(
        ws,
        "A1:I1",
        f"ETAPA 2: SERIES DE TAYLOR O1 vs O2 Y ERRORES DE TRUNCAMIENTO (eta = {meta.eta:.5f})",
    )

    ws.cell(row=3, column=1, value="Capital C0").font = FONT_BOLD
    c_cap = ws.cell(row=3, column=2, value=meta.capital)
    c_cap.number_format = FMT_5DEC
    ws.cell(row=3, column=3, value="Exponente eta").font = FONT_BOLD
    c_eta = ws.cell(row=3, column=4, value=meta.eta)
    c_eta.number_format = FMT_5DEC
    ws.cell(row=3, column=5, value="Costo Base S0").font = FONT_BOLD
    c_s0 = ws.cell(row=3, column=6, value=sim.stage1.s0)
    c_s0.number_format = FMT_5DEC
    for col_i in range(1, 7):
        ws.cell(row=3, column=col_i).border = BORDER_CELL

    # Resumen por horizonte primario
    ws.cell(row=5, column=1, value="RESUMEN POR HORIZONTE (30d, 90d, 365d)").font = FONT_BOLD
    h_headers = [
        "Horizonte",
        "Delta S / S0",
        "Delta S",
        "Perdida Exacta",
        "Taylor O1 (Lineal)",
        "Aporte O2 (Curv.)",
        "Taylor O2 Total",
        "E_trunc_1",
        "E_trunc_2",
    ]
    _style_table_header(ws, 6, h_headers)
    for offset, h_key in enumerate(("30", "90", "365"), start=7):
        h_ev = sim.horizons[h_key]
        t = h_ev.taylor
        vals = [
            h_ev.label,
            t.delta_rel,
            t.delta_s,
            f"=$B$3*(EXP($D$3*B{offset})-1)",
            f"=$B$3*$D$3*B{offset}",
            f"=0.5*$B$3*($D$3^2)*(B{offset}^2)",
            f"=E{offset}+F{offset}",
            f"=ABS(D{offset}-E{offset})",
            f"=ABS(D{offset}-G{offset})",
        ]
        for col_i, val in enumerate(vals, start=1):
            c = ws.cell(row=offset, column=col_i, value=val)
            c.font = FONT_BODY
            c.border = BORDER_CELL
            if col_i >= 2:
                c.number_format = FMT_5DEC

    # Tabla de barrido completo con formulas vivas
    ws.cell(row=11, column=1, value="BARRIDO DE SENSIBILIDAD DE CHOQUES (FORMULAS VIVAS)").font = FONT_BOLD
    sweep_headers = [
        "Delta S / S0",
        "Choque Delta S",
        "Perdida Exacta",
        "Taylor O1 (Lineal)",
        "Aporte O2 (dL_O2)",
        "Taylor O2 Total",
        "E_trunc_1",
        "E_trunc_2",
        "Reduccion Error (%)",
    ]
    _style_table_header(ws, 12, sweep_headers)

    for idx, pt in enumerate(sim.taylor_sweep):
        r = 13 + idx
        vals = [
            pt.delta_rel,
            f"=A{r}*$F$3",
            f"=$B$3*(EXP($D$3*A{r})-1)",
            f"=$B$3*$D$3*A{r}",
            f"=0.5*$B$3*($D$3^2)*(A{r}^2)",
            f"=D{r}+E{r}",
            f"=ABS(C{r}-D{r})",
            f"=ABS(C{r}-F{r})",
            f"=IF(G{r}>1E-15,((G{r}-H{r})/G{r})*100,0)",
        ]
        for col_i, val in enumerate(vals, start=1):
            c = ws.cell(row=r, column=col_i, value=val)
            c.font = FONT_BODY
            c.border = BORDER_CELL
            c.number_format = FMT_5DEC
            if idx % 2 == 1:
                c.fill = ZEBRA_FILL

    ws.freeze_panes = "A13"
    _auto_fit_columns(ws)


def _build_sheet4_simpson(wb: Workbook, sim: SimulationResponse) -> None:
    ws = wb.create_sheet(title="4_Simpson_Convergencia")
    meta = sim.metadata

    _style_banner(
        ws,
        "A1:G1",
        f"ETAPA 3: ESTUDIO DE CONVERGENCIA DE SIMPSON 1/3 COMPUESTO (alpha = {meta.confidence:.5f})",
    )

    headers = [
        "Subintervalos n",
        "Paso h",
        "Prob. Cola P_cola",
        "CVaR Relativo",
        "Error Rel. P_cola (vs n=2000)",
        "Error Rel. CVaR (vs n=2000)",
        "Error Abs. vs (1 - alpha)",
    ]

    current_row = 3
    for h_key in ("30", "90", "365"):
        h_ev = sim.horizons[h_key]
        ws.cell(
            row=current_row,
            column=1,
            value=(
                f"Horizonte: {h_ev.label} | mu_T = {h_ev.simpson.mu_t:.5f} | "
                f"sigma_eff = {h_ev.simpson.sigma_t_eff:.5f} | x_alpha = {h_ev.simpson.x_alpha_eff:.5f}"
            ),
        ).font = FONT_BOLD
        ws.merge_cells(
            start_row=current_row, start_column=1, end_row=current_row, end_column=7
        )
        current_row += 1
        _style_table_header(ws, current_row, headers)
        current_row += 1

        for idx, row in enumerate(sim.simpson_convergence[h_key]):
            vals = [
                row.n_subintervals,
                row.step_h,
                row.tail_probability,
                row.cvar_relative,
                row.rel_error_tail_prob,
                row.rel_error_cvar,
                row.abs_error_vs_one_minus_alpha,
            ]
            for col_i, val in enumerate(vals, start=1):
                c = ws.cell(row=current_row, column=col_i, value=val)
                c.font = FONT_BODY
                c.border = BORDER_CELL
                if idx % 2 == 1:
                    c.fill = ZEBRA_FILL
                if col_i == 1:
                    c.number_format = FMT_INT
                    c.alignment = Alignment(horizontal="center")
                elif col_i in (5, 6):
                    c.number_format = FMT_SCI
                else:
                    c.number_format = FMT_5DEC
            current_row += 1
        current_row += 1

    _auto_fit_columns(ws)


def generate_excel_workbook_bytes(sim: SimulationResponse) -> bytes:
    """Construye el archivo .xlsx multi-hoja en memoria y retorna sus bytes."""
    wb = Workbook()
    _build_sheet1_executive(wb, sim)
    _build_sheet2_regression(wb, sim)
    _build_sheet3_taylor(wb, sim)
    _build_sheet4_simpson(wb, sim)

    buffer = BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
