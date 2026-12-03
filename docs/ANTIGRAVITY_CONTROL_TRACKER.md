# ANTIGRAVITY CONTROL TRACKER — FinRisk-Num
**Proyecto:** FinRisk-Num (Práctica N° 11 — Métodos Numéricos, UNSA)  
**Última actualización:** 2026-11-26  
**Estado Global:** COMPLETADO — Release `v1.0-release` verificado al 100%

---

## Compuertas de Calidad (Quality Gates)

### Fase 1: Inicialización, Documentación Base y Datasets Deterministas
- [x] COMPLETADO — Estructura del monorepo (`backend/`, `frontend/`, `docs/`, `.gitignore`) y repositorio Git inicializado
- [x] COMPLETADO — Directiva maestra registrada en `docs/FINRISK_NUM_MASTER_DIRECTIVE.md`
- [x] COMPLETADO — Entorno virtual Python (`backend/.venv`) con dependencias instaladas (`fastapi 0.115.6`, `pydantic 2.10.4`, `openpyxl 3.1.5`, `pytest 8.3.4`, `httpx 0.28.1`)
- [x] COMPLETADO — Datasets deterministas de 240 días hábiles:
  - `backend/data/tech_hardware_usd_pen.csv` ($m=240$, $S_0=5316.59263$, $\mu_d=0.00097$, $\sigma_d=0.00770$)
  - `backend/data/catering_insumos_pen.csv` ($m=240$, $S_0=47.91562$, $\mu_d=0.00008$, $\sigma_d=0.00703$)

### Fase 2: Núcleo Numérico Puro desde Cero (`backend/src/numerics/`)
- [x] COMPLETADO — `least_squares.py`: Ecuaciones normales + Eliminación Gaussiana con pivoteo parcial (`|piv| > 1e-12`), ajuste global ($d \in \{1,2\}$) y ventana local ($W=21, d=1$)
- [x] COMPLETADO — `taylor.py`: Erosión no lineal $V(S)$, pérdida exacta, Taylor O1, Taylor O2, errores de truncamiento $E_{\text{trunc}, 1}$ y $E_{\text{trunc}, 2}$
- [x] COMPLETADO — `simpson.py`: Simpson 1/3 compuesto ($n$ par $\ge 2$), $P_{\text{cola}}$, CVaR, estudio de convergencia ($n \in \{10, 50, 100, 500\}$ vs $n_{\text{ref}}=2000$), integral de decaimiento de alerta $g(t)$
- [x] COMPLETADO — `attribution.py`: Normalización exponencial ($k_1..k_4$), feature flags $f_i$, pesos contextuales $w_i$, `NO_ACTIVE_SOURCES`, atribución exacta $A_i^{\text{pts}}$ y $A_i^{\%}$
- [x] COMPLETADO — Auditoría AST: cero importaciones prohibidas (`scipy`, `numpy`, `sklearn`, `statsmodels`) y 100% funciones públicas documentadas con complejidad $O(\cdot)$

### Fase 3: Dominio, API REST y Exportadores Auditables
- [x] COMPLETADO — `domain/profiles.py`, `domain/schemas.py`, `domain/engine.py`
- [x] COMPLETADO — `exporters/matlab_exporter.py` (`.m` autocontenido con funciones puras y `subplot(2,2,...)`)
- [x] COMPLETADO — `exporters/excel_exporter.py` (`.xlsx` de 4 hojas con fórmulas vivas `=SUMPRODUCT(...)` / `=IF(...)`)
- [x] COMPLETADO — `api/main.py` (`health`, `profiles`, `simulate`, `upload-csv`, `alerts/inject`, `export/matlab`, `export/excel`)

### Fase 4: Pruebas Unitarias, QA y Tag `v0.9-beta`
- [x] COMPLETADO — `tests/test_least_squares.py` (6 pruebas)
- [x] COMPLETADO — `tests/test_taylor.py` (5 pruebas)
- [x] COMPLETADO — `tests/test_simpson.py` (7 pruebas)
- [x] COMPLETADO — `tests/test_attribution_and_cases.py` (6 pruebas)
- [x] COMPLETADO — `tests/test_exporters_and_api.py` (6 pruebas)
- [x] COMPLETADO — `pytest -v`: **30 passed in 0.61s**
- [x] COMPLETADO — Commit y tag Git `v0.9-beta`

### Fase 5: Frontend Web Next.js (App Router + TypeScript + Tailwind + Recharts)
- [x] COMPLETADO — Proyecto Next.js 14.2.23 inicializado con TypeScript estricto, Tailwind CSS y Recharts
- [x] COMPLETADO — `lib/api.ts`, `TopBar.tsx`, `ControlPanel.tsx`, `HorizonKPIs.tsx`, `ChartsTabs.tsx`, `MathValidationTab.tsx`, `page.tsx`
- [x] COMPLETADO — Verificación `npx tsc --noEmit` y `npm run build`: **0 errores, 4/4 páginas generadas**

### Fase 6: Verificación Integrada y Reproducibilidad Cruzada a 5 Decimales
- [x] COMPLETADO — Prueba live HTTP contra Uvicorn (`127.0.0.1:8000`) y Next.js (`127.0.0.1:3000`): HTTP 200 verificado
- [x] COMPLETADO — Verificación de paridad exacta a 5 decimales: Python API vs Excel (fórmulas vivas evaluadas) vs Script MATLAB (`.m`) aprobada en los **7 escenarios experimentales**

### Fase 7: Entregables Académicos (`docs/`), `README.md` y Tag `v1.0-release`
- [x] COMPLETADO — `docs/DELIVERABLE_1_SRS.html` (Perfil de proyecto / SRS individual — Emil Keyser Vizcarra Arana + declaración GAIDeT)
- [x] COMPLETADO — `docs/DELIVERABLE_2_QA_REPORT.html` (Reporte QA con 31 pruebas pytest + Spark Mock + convergencia + GAIDeT)
- [x] COMPLETADO — `docs/DELIVERABLE_3_IEEE_PAPER.html` (Paper IEEE 2 columnas ampliado a 6–8 págs + 5 tablas + 4 figuras SVG + GAIDeT)
- [x] COMPLETADO — `docs/DELIVERABLE_4_PRESENTACION.html` (Anexo C: 10 diapositivas 16:9 imprimibles a PDF + guion oral interactivo)
- [x] COMPLETADO — `README.md` completo
- [x] COMPLETADO — Commit final y tag Git `v1.0-release`

---

## Registro de Verificaciones Empíricas
- **2026-11-26 — Gate 2 (AST + Smoke Numérico):** `AST audit PASSED: 0 warnings, 0 forbidden imports, 100% public functions documented with Complexity O(...)`.
- **2026-11-26 — Gate 4 (`backend/.venv/bin/pytest -v`):** `30 passed, 1 warning in 0.61s`. Tag `v0.9-beta` creado en commit `607ef0b`.
- **2026-11-26 — Gate 5 (`npx tsc --noEmit && npm run build`):** `Compiled successfully`, `Linting and checking validity of types`, `Generating static pages (4/4)`, bundle `/` = 121 kB (First Load JS 208 kB).
- **2026-11-26 — Gate 6 (Reproducibilidad Cruzada Python / Excel / MATLAB a 5 decimales):**
  - `TECH_BASE`: `30d=12.33718%`, `90d=24.31313%`, `365d=54.81757%` (`alert_applied=False`) — **EXACTO 5 DEC**
  - `TECH_NVIDIA_ALERT`: `30d=27.84442%`, `90d=35.40024%`, `365d=64.15180%` (`alert_applied=True`) — **EXACTO 5 DEC**
  - `TECH_QUAD_99`: `30d=30.29767%`, `90d=39.92390%`, `365d=68.89210%` (`alert_applied=True`) — **EXACTO 5 DEC**
  - `CATERING_BASE`: `30d=7.30018%`, `90d=13.00508%`, `365d=27.54555%` (`alert_applied=False`) — **EXACTO 5 DEC**
  - `CATERING_NVIDIA_FILTERED`: `30d=7.30018%`, `90d=13.00508%`, `365d=27.54555%` (`alert_applied=False`) — **EXACTO 5 DEC**
  - `CATERING_LOCAL_STRIKE`: `30d=9.92853%`, `90d=14.71578%`, `365d=28.99052%` (`alert_applied=True`) — **EXACTO 5 DEC**
  - `ZERO_FLAGS_EDGE`: `30d=0.00000%`, `90d=0.00000%`, `365d=0.00000%` (`NO_ACTIVE_SOURCES`) — **EXACTO 5 DEC**

---

## Registro de Bugs y Decisiones Técnicas
1. **DEC-001 (2026-11-26):** Estructura raíz del monorepo ubicada directamente en `/home/alakramic/metodosNum` (`backend/`, `frontend/`, `docs/`, `README.md`) para integración directa con el workspace activo.
2. **DEC-002 (2026-11-26):** Para cuantiles normales en Etapa 2/3, se fijan exactamente los valores normativos $z_{0.95} = 1.64485$ y $z_{0.99} = 2.32635$; para otros niveles $\alpha \in (0.5, 0.999)$ se aplica bisección pura sobre `math.erf` (tolerancia $< 10^{-12}$).
3. **DEC-003 (2026-11-26):** En el ajuste de ventana local ($W_{\text{local}} = 21$ días, $d=1$), se utiliza el índice relativo $u \in \{1, \dots, 21\}$ para condicionar óptimamente la matriz normal $2\times 2$ manteniendo la pendiente $c_{1,\text{local}}$ matemáticamente idéntica.
4. **BUG-001 (Resuelto — 2026-11-26):** `SyntaxWarning` por secuencia `\%` en docstring de `attribution.py` y falta de prefijo privado en `_g_func` de `simpson.py`. Corregidos antes de cerrar Gate 2.
5. **BUG-002 (Resuelto — 2026-11-26):** Llaves `{Total}` sin escapar en plantilla f-string de `matlab_exporter.py` (`R_{Total}(T)` -> `R_{{Total}}(T)`). Detectado por `test_export_matlab_script_structure_and_purity` y corregido inmediatamente.
