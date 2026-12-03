# Business Shell — Simulador de Riesgo Financiero

**Simulador de Riesgo Financiero Multi-Ámbito y Multi-Horizonte**  
*Trabajo Final de Laboratorio (Práctica N° 11 — Versión D) · Métodos Numéricos · Escuela Profesional de Ingeniería de Sistemas — UNSA*  
*Estudiante: Emil Keyser Vizcarra Arana*

**Business Shell** demuestra de forma práctica por qué implementar métodos numéricos desde cero (`float64`, reporte consistente a **5 decimales**) es indispensable para estimar el riesgo financiero en horizontes de **30, 90 y 365 días** sobre un único motor parametrizado para dos negocios opuestos (`TECH_IMPORT` y `CATERING_LOCAL`).

---

## Métodos Numéricos Implementados desde Cero (`backend/src/numerics/`)

Sin uso de cajas negra (`scipy`, `numpy`, `sklearn`, `statsmodels` prohibidos y auditados por AST):

1. **Etapa 1 — Regresión por Mínimos Cuadrados (`least_squares.py`):** Ecuaciones normales resueltas mediante Eliminación Gaussiana con Pivoteo Parcial (`|pivote| > 1e-12`), ajuste estructural global ($d \in \{1, 2\}$) y ventana local de 21 días ($d=1$) para detectar aceleraciones de corto plazo.
2. **Etapa 2 — Series de Taylor O1 y O2 (`taylor.py`):** Expansión de la función no lineal de erosión de margen $V(S) = C_0(2 - \exp(\eta\Delta S/S_0))$ con cuantificación auditable de errores de truncamiento $E_{\text{trunc},1}$ y $E_{\text{trunc},2}$.
3. **Etapa 3 — Integración por Simpson 1/3 Compuesto (`simpson.py`):** Cálculo de probabilidad de cola normal $P_{\text{cola}}$, *Expected Shortfall* (CVaR), estudio de convergencia ($n \in \{10, 50, 100, 500\}$ vs $n_{\text{ref}} = 2000$) e integral de decaimiento exponencial de alertas sectoriales $g(t)$.
4. **Etapa 4 — Normalización, Feature Flags y Atribución (`attribution.py`):** Escala homogénea $[0\%, 100\%)$, manejo seguro de `NO_ACTIVE_SOURCES` ($W_{\text{activo}} = 0$) y desglose exacto $\sum A_i^{\text{pts}} = R_{\text{Total}}$.

---

## Estructura del Repositorio

```text
.
├── backend/
│   ├── data/                   # Datasets deterministas offline (240 días hábiles c/u)
│   ├── src/
│   │   ├── numerics/           # Algoritmos puros desde cero (solo math + stdlib)
│   │   ├── domain/             # Perfiles TECH_IMPORT / CATERING_LOCAL, schemas y motor
│   │   ├── exporters/          # Exportador MATLAB/Octave (.m) y Excel (.xlsx vivo)
│   │   └── api/main.py         # API REST FastAPI
│   └── tests/                  # Suite QA (30 pruebas unitarias, API, AST y casos borde)
├── frontend/                   # Dashboard interactivo Next.js 14 + TS + Tailwind + Recharts
└── docs/
    ├── FINRISK_NUM_MASTER_DIRECTIVE.md
    ├── ANTIGRAVITY_CONTROL_TRACKER.md
    ├── DELIVERABLE_1_SRS.html
    ├── DELIVERABLE_2_QA_REPORT.html
    ├── DELIVERABLE_3_IEEE_PAPER.html
    └── DELIVERABLE_4_PRESENTACION.html
```

---

## Ejecución Local Rápida

### Opción recomendada: Script de gestión automática (`finrisk.sh`)
```bash
./finrisk.sh start            # Enciende backend (:8000) y frontend (:3000) en modo dev
./finrisk.sh start --prod     # Modo producción (más rápido, ideal para la defensa)
./finrisk.sh start --prod --mock  # Incluye Spark Mock API (:8001) para alertas en vivo
./finrisk.sh status           # Verifica PID y estado HTTP de los servicios
./finrisk.sh logs           # Muestra logs en tiempo real (o: logs backend / logs frontend)
./finrisk.sh test           # Ejecuta pytest + verificación TypeScript
./finrisk.sh stop           # Apaga ambos servicios limpiamente
```

### Opción manual
#### 1. Backend (FastAPI en puerto `8000`)
```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn src.api.main:app --reload --host 127.0.0.1 --port 8000
```

### 2. Pruebas y Auditoría QA (`pytest`)
```bash
cd backend
.venv/bin/pytest -v
```

### 3. Frontend (Next.js en puerto `3000`)
```bash
cd frontend
npm install
npm run dev
```
Abrir `http://127.0.0.1:3000` en el navegador.

---

## Exportaciones Auditables y Entregables

- **MATLAB / GNU Octave (`.m`):** Descargable desde la barra superior (`POST /api/export/matlab`). Script 100% autocontenido con funciones numéricas puras, salida `fprintf('%.5f')` y figura `subplot(2,2,...)`.
- **Excel (`.xlsx`):** Descargable desde la barra superior (`POST /api/export/excel`). 4 hojas (`1_Resumen_Ejecutivo`, `2_Datos_y_Regresion`, `3_Taylor_Sensibilidad`, `4_Simpson_Convergencia`) con fórmulas vivas (`=SUMPRODUCT`, `=IF`, `=EXP`) y formato `0.00000`.
- **Entregables Académicos listos para imprimir a PDF:** Abrir los archivos `docs/DELIVERABLE_1_SRS.html`, `docs/DELIVERABLE_2_QA_REPORT.html`, `docs/DELIVERABLE_3_IEEE_PAPER.html` y `docs/DELIVERABLE_4_PRESENTACION.html` (tecla `G` muestra el guion oral) en cualquier navegador y elegir *Imprimir -> Guardar como PDF*.
