# ANTIGRAVITY CONTROL TRACKER — FinRisk-Num
**Proyecto:** FinRisk-Num (Práctica N° 11 — Métodos Numéricos, UNSA)  
**Última actualización:** 2026-11-26  
**Estado Global:** EN EJECUCIÓN (Fase 5 — Backend validado, Tag `v0.9-beta` en progreso)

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
- [ ] Proyecto Next.js inicializado con TypeScript estricto y Tailwind CSS
- [ ] `lib/api.ts`, `TopBar.tsx`, `ControlPanel.tsx`, `HorizonKPIs.tsx`, `ChartsTabs.tsx`, `MathValidationTab.tsx`, `page.tsx`
- [ ] Verificación `npx tsc --noEmit` y `npm run build` sin errores

### Fase 6: Verificación Integrada y Reproducibilidad Cruzada a 5 Decimales
- [ ] Prueba end-to-end contra servidor FastAPI real (Case A + Alerta TECH, Case B + Alerta TECH filtrada, Case B + Alerta LOCAL_FOOD)
- [ ] Verificación de paridad exacta a 5 decimales: Python API vs Excel (fórmulas vivas evaluadas) vs Script MATLAB (`.m`)

### Fase 7: Entregables Académicos (`docs/`), `README.md` y Tag `v1.0-release`
- [ ] `docs/DELIVERABLE_1_SRS.html` (con declaración GAIDeT)
- [ ] `docs/DELIVERABLE_2_QA_REPORT.html` (con resultados reales de pytest, convergencia y GAIDeT)
- [ ] `docs/DELIVERABLE_3_IEEE_PAPER.html` (formato IEEE 2 columnas, 6-8 págs, tablas reproducibles y GAIDeT)
- [ ] `README.md` completo
- [ ] Commit final y tag Git `v1.0-release`

---

## Registro de Verificaciones Empíricas
- **2026-11-26 — Gate 2 (AST + Smoke Numérico):** `AST audit PASSED: 0 warnings, 0 forbidden imports, 100% public functions documented with Complexity O(...)`.
  - `TECH_BASE`: $R_{\text{Total}}(30\text{d})=12.33718\%$, $R_{\text{Total}}(90\text{d})=24.31313\%$, $R_{\text{Total}}(365\text{d})=54.81757\%$.
  - `TECH_NVIDIA_ALERT`: $R_{\text{Total}}(30\text{d})=27.84442\%$, $R_{\text{Total}}(90\text{d})=35.40024\%$, $R_{\text{Total}}(365\text{d})=64.15180\%$.
  - `CATERING_BASE`: $R_{\text{Total}}(30\text{d})=7.30018\%$, $R_{\text{Total}}(90\text{d})=13.00508\%$, $R_{\text{Total}}(365\text{d})=27.54555\%$ (invariante frente a alerta `TECH`).
- **2026-11-26 — Gate 4 (`backend/.venv/bin/pytest -v`):** `30 passed, 1 warning in 0.61s`. Todas las validaciones matemáticas, casos borde, API REST y exportadores Excel/MATLAB aprobados.

---

## Registro de Bugs y Decisiones Técnicas
1. **DEC-001 (2026-11-26):** Estructura raíz del monorepo ubicada directamente en `/home/alakramic/metodosNum` (`backend/`, `frontend/`, `docs/`, `README.md`) para integración directa con el workspace activo.
2. **DEC-002 (2026-11-26):** Para cuantiles normales en Etapa 2/3, se fijan exactamente los valores normativos $z_{0.95} = 1.64485$ y $z_{0.99} = 2.32635$; para otros niveles $\alpha \in (0.5, 0.999)$ se aplica bisección pura sobre `math.erf` (tolerancia $< 10^{-12}$).
3. **DEC-003 (2026-11-26):** En el ajuste de ventana local ($W_{\text{local}} = 21$ días, $d=1$), se utiliza el índice relativo $u \in \{1, \dots, 21\}$ para condicionar óptimamente la matriz normal $2\times 2$ manteniendo la pendiente $c_{1,\text{local}}$ matemáticamente idéntica.
4. **BUG-001 (Resuelto — 2026-11-26):** `SyntaxWarning` por secuencia `\%` en docstring de `attribution.py` y falta de prefijo privado en `_g_func` de `simpson.py`. Corregidos antes de cerrar Gate 2.
5. **BUG-002 (Resuelto — 2026-11-26):** Llaves `{Total}` sin escapar en plantilla f-string de `matlab_exporter.py` (`R_{Total}(T)` -> `R_{{Total}}(T)`). Detectado por `test_export_matlab_script_structure_and_purity` y corregido inmediatamente.
