# DIRECTIVA MAESTRA DE PROYECTO Y ESPECIFICACIÓN TÉCNICA
**Proyecto:** FinRisk-Num — Motor Cuantitativo de Análisis de Riesgo Financiero Multi-Ámbito y Multi-Horizonte  
**Versión de Directiva:** 1.0 (Sprint Único de Ejecución)  
**Emitido por:** Dirección de Proyecto / Arquitectura Técnica  
**Destinatarios:** Equipo de Ingeniería de Software y Agente Autónomo de Desarrollo (**Antigravity**)  
**Fecha de Emisión:** 26 de noviembre de 2026  
**Fecha Límite de Entrega Final:** 3 de diciembre de 2026  

---

## 1. CONTEXTO ACADÉMICO, PROPÓSITO Y CRITERIOS DE ÉXITO

Este proyecto corresponde al **Trabajo Final de Laboratorio (Práctica N° 11 — Versión D: Análisis de Riesgo Financiero)** de la asignatura de **Métodos Numéricos** (VI Semestre, Escuela Profesional de Ingeniería de Sistemas — Universidad Nacional de San Agustín de Arequipa).

### 1.1. Tesis Central del Proyecto
El objetivo pedagógico y técnico fundamental es **demostrar la utilidad indispensable de los métodos numéricos implementados desde cero** en la toma de decisiones financieras reales. El software debe probar empíricamente tres límites de la matemática analítica elemental:
1. Los registros reales son discretos y ruidosos: requieren **Regresión por Mínimos Cuadrados** para separar la tendencia estructural de largo plazo de las pendientes locales explosivas de corto plazo.
2. El deterioro de márgenes ante choques severos es no lineal: requiere **Series de Taylor de 2do Orden** para demostrar el error de truncamiento que produce asumir linealidad (Orden 1).
3. La densidad de probabilidad normal y la exposición acumulada bajo decaimiento temporal carecen de antiderivada elemental cerrada o requieren integración sobre horizontes discretizados: exigen **Integración Numérica por Simpson 1/3 Compuesto** para calcular el *Value at Risk* (VaR), el *Expected Shortfall* (CVaR) y la exposición promedio multi-horizonte.

### 1.2. Matriz de Evaluación Oficial (20 Puntos — 80% del Promedio de Laboratorio)
* **Software Funcional, GUI y Manejo de Errores (40%):** Interfaz web interactiva, estabilidad sin caídas, manejo de casos borde, carga de CSV, filtros dinámicos y exportaciones verificables.
* **Métodos Numéricos, Precisión y Análisis de Error (30%):** Algoritmos programados desde cero (prohibido el uso de librerías de caja negra), precisión reportada a **5 decimales**, estudio de convergencia y cálculo explícito de residuos y errores de truncamiento.
* **Paper Científico IEEE (15%):** Documento académico a dos columnas (6 a 8 páginas) con resultados experimentales reproducibles y Declaración de Uso de IA bajo la taxonomía **GAIDeT**.
* **Defensa Oral y Demo en Vivo (15%):** Exposición de 10 a 15 minutos con demostración operativa en tiempo real de ambos casos de estudio.

### 1.3. Entregables del Ciclo de Vida
1. **Entregable 1 (Planteamiento y Modelado):** Perfil de Proyecto / SRS simplificado, formulación matemática, arquitectura y cronograma.
2. **Entregable 2 (Release Beta — Tag `v0.9-beta`):** Repositorio modular operativo con núcleo numérico completo, API, interfaz inicial y **Reporte de QA** (pruebas unitarias, verificación matemática y casos borde).
3. **Entregable 3 (Entrega Final — Tag `v1.0-release`):** Software web full-stack pulido, exportadores MATLAB (`.m`) y Excel (`.xlsx`) auditados, Paper Científico IEEE y presentación oral.

---

## 2. CASUÍSTICA DE NEGOCIO DUAL (UN SOLO MOTOR, DOS SECTORES OPUESTOS)

El sistema **NO** debe contener lógica numérica duplicada por negocio. Debe operar con un **único motor matemático parametrizado por Perfiles de Ámbito**, demostrando en vivo cómo las mismas ecuaciones y alertas externas producen diagnósticos radicalmente distintos según el sector económico.

### 2.1. Caso A: Importador de Hardware y Tecnología (Sector `TECH`)
* **Descripción:** Empresa importadora de componentes de cómputo de alta demanda (GPUs, módulos de memoria RAM, servidores para IA) con compras en dólares estadounidenses (USD) y venta local en soles (PEN).
* **Driver de Costo Principal ($S_t$):** Índice de costo unitario de importación ($\text{Precio FOB Hardware} \times \text{Tipo de Cambio USD/PEN}$).
* **Dinámica Temporal:** Demanda estructural sostenida (la necesidad de RAM y GPUs difícilmente colapsa en el largo plazo), pero sumamente vulnerable a picos de pendiente local causados por eventos globales (anuncios de CEOs como NVIDIA, restricciones de exportación de semiconductores o saltos cambiarios).
* **Sensibilidad Sectorial:** Exposición alta a alertas de tipo `TECH` y `FX`.
* **Parámetros por Defecto:**
  * Exponente de apalancamiento/erosión no lineal: $\eta = 1.80000$.
  * Vector de pesos por defecto: $w_1 = 0.30$ (Base Estructural), $w_2 = 0.25$ (Taylor O1), $w_3 = 0.20$ (Taylor O2), $w_4 = 0.25$ (Alerta Externa).

### 2.2. Caso B: Negocio de Catering y Eventos Presenciales (Sector `LOCAL_FOOD`)
* **Descripción:** Empresa local de servicios presenciales de catering corporativo y social operando en moneda local (PEN) bajo contratos de precio cerrado por comensal.
* **Driver de Costo Principal ($S_t$):** Índice de costo unitario por plato/comensal (canasta de insumos perecibles: carnes, vegetales, menaje, logística local y personal eventual).
* **Dinámica Temporal:** Fuerte componente estacional y estructural local. Las alzas abruptas (ej. paros de transporte o escasez climática de insumos) elevan el riesgo durante semanas y luego tienden a normalizarse.
* **Sensibilidad Sectorial:** Exposición **nula** ($0.00000$) frente a alertas globales de tipo `TECH` (ej. un anuncio del CEO de NVIDIA no altera el costo del catering aunque la alerta ingrese al sistema). Solo responde a alertas de tipo `LOCAL_FOOD` o `MACRO_LOCAL`.
* **Parámetros por Defecto:**
  * Exponente de apalancamiento/erosión no lineal: $\eta = 1.25000$.
  * Vector de pesos por defecto: $w_1 = 0.55$ (Base Estructural), $w_2 = 0.25$ (Taylor O1), $w_3 = 0.15$ (Taylor O2), $w_4 = 0.05$ (Alerta Externa filtrada por sector).

---

## 3. FORMULACIÓN MATEMÁTICA EXACTA (IMPLEMENTACIÓN DESDE CERO)

**Regla Crítica:** Todos los cálculos internos se ejecutan en punto flotante IEEE 754 de doble precisión (`float64`) y todas las salidas numéricas en UI, tablas, Excel y MATLAB se formatean consistentemente a **5 decimales** (por ejemplo, `47.12540%`).

Dada una serie histórica discreta de $m$ observaciones ordenadas cronológicamente $\{(t_k, S_k)\}_{k=1}^{m}$ con $t_k \in \{1, 2, \dots, m\}$ días y precio/costo actual $S_0 = S_m$, se definen los retornos relativos diarios:

$$r_k = \frac{S_k - S_{k-1}}{S_{k-1}}, \quad k = 2, \dots, m$$

### 3.1. Etapa 1: Regresión por Mínimos Cuadrados (`least_squares.py`)
Para cualquier grado polinómico $d \ge 1$, se construye el sistema de ecuaciones normales $\mathbf{A}\mathbf{c} = \mathbf{b}$ de dimensión $(d+1) \times (d+1)$:

$$A_{ij} = \sum_{k=1}^{m} t_k^{i+j}, \qquad b_i = \sum_{k=1}^{m} S_k \, t_k^{i}, \qquad i, j \in \{0, 1, \dots, d\}$$

El sistema $\mathbf{A}\mathbf{c} = \mathbf{b}$ debe resolverse mediante **Eliminación Gaussiana con Pivoteo Parcial** escrita desde cero, verificando que el pivote máximo en cada columna satisfaga $|a_{\text{piv}}| > 10^{-12}$ (lanzando excepción controlada de matriz singular en caso contrario).

Se ejecutan **dos ajustes complementarios**:
1. **Ajuste Estructural Global ($W_{\text{global}} = \text{toda la serie}$, $d \in \{1, 2\}$):**
   * Obtiene coeficientes $\mathbf{c}_{\text{global}}$, serie predicha $\hat{S}_k$, coeficiente de determinación:
     $$R^2 = 1 - \frac{\sum_{k=1}^{m} (S_k - \hat{S}_k)^2}{\sum_{k=1}^{m} (S_k - \bar{S})^2}$$
   * Obtiene la media de retornos diarios $\mu_d = \frac{1}{m-1}\sum_{k=2}^{m} r_k$ y la volatilidad diaria muestral:
     $$\sigma_d = \sqrt{\frac{1}{m-2} \sum_{k=2}^{m} (r_k - \mu_d)^2}$$
   * Calcula la pendiente estructural normalizada: $m_{\text{struct}} = \frac{\hat{S}'_{\text{global}}(t_m)}{S_0}$.
2. **Ajuste de Ventana Local ($W_{\text{local}} = \text{últimos } 21 \text{ días}$, $d = 1$):**
   * Obtiene la pendiente instantánea normalizada: $m_{\text{local}} = \frac{c_{1,\text{local}}}{S_0}$, permitiendo detectar cuando la pendiente explota a corto plazo frente a la tendencia global.

**Salida bruta de Etapa 1 para horizonte $T$ días ($T \in \{30, 90, 365\}$):**

$$u_1(T) = \sigma_d \sqrt{T} + \max(0, m_{\text{struct}}) \cdot T + \max(0, m_{\text{local}} - m_{\text{struct}}) \cdot \frac{30 \cdot T}{T + 30}$$

### 3.2. Etapa 2: Series de Taylor de 1er y 2do Orden (`taylor.py`)
Para evaluar el deterioro no lineal del capital operativo $C_0$ ante un choque adverso de costos $\Delta S(T) > 0$ al nivel de confianza $\alpha \in \{0.95, 0.99\}$ ($z_{0.95} = 1.64485$, $z_{0.99} = 2.32635$), se define el choque esperado en horizonte $T$:

$$\Delta S(T) = S_0 \cdot \left( \max(0, \mu_d) \cdot T + z_\alpha \cdot \sigma_d \sqrt{T} \right)$$

Se adopta la función analítica no lineal de **Erosión de Margen Financiero** parametrizada por el exponente de apalancamiento sectorial $\eta > 0$:

$$V(S) = C_0 \left( 2 - \exp\left( \eta \frac{S - S_0}{S_0} \right) \right)$$

La pérdida exacta frente al capital base $V(S_0) = C_0$ es:

$$L_{\text{exacta}}(\Delta S) = C_0 - V(S_0 + \Delta S) = C_0 \left( \exp\left( \eta \frac{\Delta S}{S_0} \right) - 1 \right)$$

Expandiendo mediante **Serie de Taylor** alrededor de $S_0$ (definiendo la variación relativa $\delta_S = \frac{\Delta S}{S_0}$):
* **Término de 1er Orden (Aproximación Lineal):**
  $$L_{\text{O1}}(\Delta S) = C_0 \cdot \eta \cdot \delta_S$$
* **Término de 2do Orden (Aporte puro de Curvatura / Convexidad):**
  $$\Delta L_{\text{O2}}(\Delta S) = \frac{1}{2} C_0 \cdot \eta^2 \cdot \delta_S^2$$
* **Aproximación Total de Taylor de 2do Orden:**
  $$L_{\text{O2}}(\Delta S) = L_{\text{O1}}(\Delta S) + \Delta L_{\text{O2}}(\Delta S)$$
* **Errores de Truncamiento Auditables (Requisito de Rigor Numérico):**
  $$E_{\text{trunc}, 1} = \left| L_{\text{exacta}}(\Delta S) - L_{\text{O1}}(\Delta S) \right|, \qquad E_{\text{trunc}, 2} = \left| L_{\text{exacta}}(\Delta S) - L_{\text{O2}}(\Delta S) \right|$$

**Salidas brutas de Etapa 2 (como proporción del capital $C_0$):**

$$u_2(T) = \frac{L_{\text{O1}}(\Delta S(T))}{C_0}, \qquad u_3(T) = \frac{\Delta L_{\text{O2}}(\Delta S(T))}{C_0}$$

### 3.3. Etapa 3: Integración Numérica por Simpson 1/3 Compuesto (`simpson.py`)
Dado un intervalo $[a, b]$ y un número estrictamente **par** de subintervalos $n \ge 2$ ($n \bmod 2 = 0$), con tamaño de paso $h = \frac{b - a}{n}$ y nodos $x_i = a + i h$:

$$I_{\text{Simpson}}(f, a, b, n) = \frac{h}{3} \left[ f(x_0) + 4 \sum_{\substack{i=1 \\ i \text{ impar}}}^{n-1} f(x_i) + 2 \sum_{\substack{i=2 \\ i \text{ par}}}^{n-2} f(x_i) + f(x_n) \right]$$

El integrador ejecuta **tres cálculos obligatorios**:
1. **Cálculo de Probabilidad de Cola y Expected Shortfall (CVaR):**
   Con media $\mu_T = \mu_d T$ y volatilidad efectiva ajustada por alerta $\sigma_{T,\text{eff}} = \lambda_{\sigma,\text{eff}} \cdot \sigma_d \sqrt{T}$, la densidad normal es:
   $$p(x) = \frac{1}{\sigma_{T,\text{eff}} \sqrt{2\pi}} \exp\left( -\frac{(x - \mu_T)^2}{2\sigma_{T,\text{eff}}^2} \right)$$
   Definiendo el umbral VaR relativo $x_\alpha = \mu_T + z_\alpha \sigma_{T,\text{eff}}$ y el límite superior práctico $x_{\max} = \mu_T + 6 \sigma_{T,\text{eff}}$:
   * Probabilidad verificada de cola: $P_{\text{cola}} = I_{\text{Simpson}}(p, x_\alpha, x_{\max}, n)$ (debe converger a $1 - \alpha$).
   * *Expected Shortfall* (CVaR relativo):
     $$\text{CVaR}_{\alpha}(T) = \frac{1}{P_{\text{cola}}} \, I_{\text{Simpson}}(x \cdot p(x), x_\alpha, x_{\max}, n)$$
   * **Estudio de Convergencia:** Evaluar $P_{\text{cola}}$ y $\text{CVaR}_{\alpha}(T)$ para $n \in \{10, 50, 100, 500\}$, registrando el error relativo frente a $n_{\text{ref}} = 2000$ para la pestaña de Validación Matemática y el Reporte QA.

2. **Exposición Promedio por Alerta Externa en Horizonte $T$ (Decaimiento Temporal):**
   Si existe una alerta activa compatible con el sector del perfil (ver Sección 4.3), con severidad $I_0 \in [0, 1]$, choque esperado $s_{\text{shock}} \ge 0$ y vida media $t_{1/2} > 0$ (tasa de decaimiento $\lambda = \frac{\ln(2)}{t_{1/2}}$):
   $$g(t) = (I_0 + s_{\text{shock}}) \cdot e^{-\lambda t} \cdot \left( 1 + 0.5 \cdot \frac{\max(0, m_{\text{local}}) \cdot 30}{1 + t / 30} \right)$$
   $$u_4(T) = \frac{1}{T} \, I_{\text{Simpson}}(g, 0, T, n) + \max\left(0, \text{CVaR}_{\alpha}^{\text{shock}}(T) - \text{CVaR}_{\alpha}^{\text{base}}(T)\right)$$
   Si la alerta no corresponde al sector del perfil o no hay alertas activas, entonces $\lambda_{\sigma,\text{eff}} = 1.0$ y $u_4(T) = 0.00000$.

### 3.4. Etapa 4: Normalización, Ponderación Contextual y Feature Flags (`attribution.py`)
Para combinar salidas en escala homogénea $[0\%, 100\%]$ sin distorsiones por moneda o magnitud, cada salida bruta $u_i(T)$ se normaliza mediante transformación exponencial acotada:

$$R_i(T) = 100 \cdot \left( 1 - \exp\left( -k_i \cdot \max(0, u_i(T)) \right) \right), \qquad i \in \{1, 2, 3, 4\}$$

Con factores de calibración homogéneos y documentados: $k_1 = 1.80$, $k_2 = 1.60$, $k_3 = 3.20$, $k_4 = 1.50$.

Aplicando los *feature flags* binarios del analista $f_i \in \{0, 1\}$ y los pesos contextuales del perfil $w_i \ge 0$:

$$W_{\text{activo}} = \sum_{i=1}^{4} f_i \cdot w_i$$

$$R_{\text{Total}}(T) = \begin{cases} \dfrac{\sum_{i=1}^{4} f_i \cdot w_i \cdot R_i(T)}{W_{\text{activo}}}, & \text{si } W_{\text{activo}} > 0 \\ 0.00000, & \text{si } W_{\text{activo}} = 0 \text{ (emitir estado } \texttt{NO\_ACTIVE\_SOURCES}\text{)} \end{cases}$$

**Desglose de Atribución Exacta (Aporte en puntos porcentuales y peso relativo):**
* Aporte en puntos porcentuales al índice final: $A_i^{\text{pts}}(T) = \frac{f_i \cdot w_i \cdot R_i(T)}{W_{\text{activo}}}$ (se cumple $\sum_{i=1}^{4} A_i^{\text{pts}}(T) = R_{\text{Total}}(T)$).
* Participación relativa dentro del total: $A_i^{\%}(T) = \begin{cases} \frac{A_i^{\text{pts}}(T)}{R_{\text{Total}}(T)} \times 100, & \text{si } R_{\text{Total}}(T) > 0 \\ 0.00000, & \text{si } R_{\text{Total}}(T) = 0 \end{cases}$.

---

## 4. ARQUITECTURA DE SOFTWARE Y CONTRATOS TÉCNICOS

### 4.1. Stack Tecnológico Aprobado
* **Backend:** Python 3.12+, FastAPI, Uvicorn, Pydantic v2, `openpyxl` (Excel), `pytest` (QA).
* **Frontend:** Next.js (App Router), React, TypeScript (modo estricto), Tailwind CSS, Recharts (o Chart.js).
* **Datasets Base:** Archivos CSV reales/curados en `backend/data/` (mínimo 180 días hábiles cada uno) para garantizar operación **100% offline y determinista** durante la sustentación.

### 4.2. Estructura Obligatoria del Monorepo
```text
finrisk-num/
├── backend/
│   ├── data/
│   │   ├── tech_hardware_usd_pen.csv       # Serie 240 dias: indice costo GPU/RAM * USD/PEN
│   │   └── catering_insumos_pen.csv        # Serie 240 dias: costo unitario por plato en PEN
│   ├── src/
│   │   ├── numerics/                       # ALGORITMOS PUROS DESDE CERO
│   │   │   ├── __init__.py
│   │   │   ├── least_squares.py            # Ecuaciones normales + Eliminacion Gaussiana pivoteo parcial
│   │   │   ├── taylor.py                   # Aproximacion O1/O2 + Error truncamiento
│   │   │   ├── simpson.py                  # Simpson 1/3 compuesto + VaR/CVaR + Convergencia
│   │   │   └── attribution.py              # Normalizacion, ponderacion de ambito y feature flags
│   │   ├── domain/
│   │   │   ├── profiles.py                 # Perfiles TECH_IMPORT y CATERING_LOCAL + reglas de sector
│   │   │   ├── schemas.py                  # Modelos Pydantic v2 (requests, responses, alertas)
│   │   │   └── engine.py                   # Orquestador del pipeline completo multi-horizonte
│   │   ├── exporters/
│   │   │   ├── matlab_exporter.py          # Generador de script .m ejecutable en MATLAB/Octave
│   │   │   └── excel_exporter.py           # Generador de libro .xlsx multi-hoja con formulas vivas
│   │   └── api/
│   │       └── main.py                     # FastAPI app, CORS, endpoints REST y manejo de excepciones
│   ├── tests/
│   │   ├── test_least_squares.py
│   │   ├── test_taylor.py
│   │   ├── test_simpson.py
│   │   ├── test_attribution_and_cases.py
│   │   └── test_exporters_and_api.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx
│   │   │   └── page.tsx                    # Dashboard interactivo principal
│   │   ├── components/
│   │   │   ├── TopBar.tsx                  # Selector de perfil, carga CSV, botones exportar
│   │   │   ├── ControlPanel.tsx            # Feature flags, pesos, sliders n/confianza, inyector alerta
│   │   │   ├── HorizonKPIs.tsx             # Tarjetas 1M / 3M / 1A + barra apilada de atribucion
│   │   │   ├── ChartsTabs.tsx              # Regresion, Taylor O1 vs O2, Simpson VaR y curva R(t)
│   │   │   └── MathValidationTab.tsx       # Tabla convergencia Simpson, R^2 y errores de truncamiento
│   │   └── lib/
│   │       └── api.ts                      # Cliente tipado hacia FastAPI
│   └── package.json
├── docs/
│   ├── FINRISK_NUM_MASTER_DIRECTIVE.md     # Esta directiva
│   ├── ANTIGRAVITY_CONTROL_TRACKER.md      # Archivo de autogobierno del agente
│   ├── DELIVERABLE_1_SRS.html              # Perfil de proyecto listo para PDF
│   ├── DELIVERABLE_2_QA_REPORT.html        # Reporte de QA listo para PDF
│   └── DELIVERABLE_3_IEEE_PAPER.html       # Paper IEEE 2 columnas listo para PDF
└── README.md
```

### 4.3. Contrato de Alertas Externas Desacopladas (`POST /api/alerts/inject` o en payload de simulación)
El sistema **no hace web scraping ni llama a LLMs en tiempo de ejecución numérica**. Recibe alertas ya procesadas bajo el siguiente esquema JSON estricto:

```json
{
  "alert_id": "ALT-2026-001",
  "sector": "TECH",
  "label": "Anuncio de restriccion y nueva generacion de GPUs (CEO NVIDIA)",
  "severity": 0.85,
  "volatility_multiplier": 1.80,
  "expected_shock_pct": 0.085,
  "half_life_days": 18,
  "timestamp": "2026-11-26T16:30:00Z"
}
```

**Regla de Filtrado por Ámbito:**
* Perfil `TECH_IMPORT` acepta alertas con `sector` en `["TECH", "FX", "GLOBAL_MACRO"]`.
* Perfil `CATERING_LOCAL` acepta alertas con `sector` en `["LOCAL_FOOD", "LOCAL_LOGISTICS", "MACRO_LOCAL"]`.
* Si llega una alerta cuyo `sector` no pertenece al perfil activo, el motor registra `"alert_applied": false`, `"alert_filter_reason": "Sector no aplicable al ambito seleccionado"`, mantiene $\lambda_{\sigma,\text{eff}} = 1.0$ y fija $R_4(T) = 0.00000$.

### 4.4. Endpoints REST Mínimos
* `GET /api/health` — Verificación de estado y versión del motor.
* `GET /api/profiles` — Retorna perfiles predeterminados (`TECH_IMPORT`, `CATERING_LOCAL`), pesos y alertas preset.
* `POST /api/simulate` — Recibe perfil, parámetros (`capital`, `confidence`, `simpson_n`, `poly_degree`, `flags`, `weights`, `active_alert`, opcionalmente `custom_csv_rows`) y retorna la evaluación completa a 30, 90 y 365 días, series para gráficas, atribución y tabla de validación matemática.
* `POST /api/upload-csv` — Valida y parsea un CSV cargado por el usuario (columnas `date,value`), rechazando archivos mal formateados, valores nulos o negativos con HTTP `422` descriptivo.
* `POST /api/export/matlab` — Devuelve archivo descargable `.m` (`Content-Type: text/x-matlab`).
* `POST /api/export/excel` — Devuelve archivo descargable `.xlsx` (`Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`).

---

## 5. ESPECIFICACIÓN DE EXPORTADORES AUDITABLES

### 5.1. Exportador MATLAB (`.m`)
El script generado dinámicamente debe cumplir:
1. Ser **100% autocontenido** (ejecutable directamente en MATLAB o GNU Octave sin toolboxes pagados).
2. Incluir encabezado con metadatos (perfil, fecha, capital, flags activos, pesos y estado de alerta).
3. Incluir los vectores de datos exactos de la simulación actual y las funciones locales puras de Mínimos Cuadrados, Taylor O1/O2 y Simpson 1/3.
4. Imprimir en consola con `fprintf('%.5f')` los resultados de $R_{\text{Total}}$ a 1 mes, 3 meses y 1 año, la tabla de atribución y la convergencia de Simpson, coincidiendo exactamente a **5 decimales** con el backend en Python.
5. Renderizar una figura con `subplot(2,2,...)` mostrando: (1) Serie + Regresión Global/Local, (2) Valor Exacto vs. Taylor O1/O2, (3) Campana de distribución con área VaR y (4) Evolución temporal $R(t)$.

### 5.2. Exportador Excel (`.xlsx`)
El libro generado con `openpyxl` debe incluir estilos limpios, formatos numéricos `0.00000` y 4 hojas:
1. `1_Resumen_Ejecutivo`: Perfil, parámetros, tabla de flags/pesos y cálculo del Índice Total para 30, 90 y 365 días usando **fórmulas vivas de Excel** (`=SUMPRODUCT(...)` / `=IF(...)`) para auditabilidad inmediata.
2. `2_Datos_y_Regresion`: Fechas, precios históricos $S_k$, valores ajustados $\hat{S}_k$, residuos $e_k$, $R^2$, $\sigma_d$, pendiente global y pendiente local.
3. `3_Taylor_Sensibilidad`: Barrido de choques $\Delta S$, pérdida exacta, Taylor O1, Taylor O2, $E_{\text{trunc}, 1}$, $E_{\text{trunc}, 2}$ y porcentaje de reducción del error.
4. `4_Simpson_Convergencia`: Tabla de convergencia para $n \in \{10, 50, 100, 500\}$, tamaño de paso $h$, probabilidad de cola $P_{\text{cola}}$, CVaR y error relativo.

---

## 6. REGLAS DE INGENIERÍA, CALIDAD Y PROHIBICIONES (ESTRICTO)

1. **Prohibición Absoluta de Cajas Negra en `backend/src/numerics/`:** Está terminantemente prohibido importar o invocar `scipy`, `statsmodels`, `sklearn`, `numpy.polyfit`, `numpy.linalg.solve` o `numpy.trapz` dentro de los algoritmos numéricos. Usar exclusivamente `math` y estructuras estándar de Python (o arreglos básicos sin rutinas solver).
2. **Documentación Obligatoria en Código (Docstrings):** Toda función en `backend/src/numerics/` debe incluir un *docstring* estructurado indicando: descripción matemática, parámetros de entrada con tipos, valor de retorno y **complejidad computacional temporal y espacial** (ej. $O(d^3 + m d^2)$ en mínimos cuadrados, $O(n)$ en Simpson 1/3).
3. **Validación Defensiva (Zero-Crash Policy):**
   * Rechazar $n$ impar o $n < 2$ en Simpson 1/3.
   * Rechazar capital $C_0 \le 0$ o nivel de confianza fuera de $(0.5, 0.999)$.
   * Manejar de forma segura el caso $f_1 = f_2 = f_3 = f_4 = 0$ sin división por cero.
   * Manejar matrices singulares o series constantes ($\sigma_d = 0$) sin errores no capturados.
4. **Estándar Visual del Frontend (UI Limpia y Académica):**
   * Diseño minimalista, profesional y legible (paleta sobria tipo terminal financiera: fondo claro/neutro, acentos azul marino/esmeralda/rojo de riesgo).
   * **Cero exceso de emojis** ni elementos decorativos innecesarios.
   * Todos los indicadores numéricos clave deben mostrar precisión uniforme y etiquetas claras indicando el método numérico de origen.
5. **Integridad Académica y GAIDeT:**
   * Todo documento entregable en `docs/` deberá cerrar su sección de Referencias Bibliográficas con la **Declaración de Uso de Inteligencia Artificial (Taxonomía GAIDeT)** especificando herramientas, tareas delegadas y validación humana.

---

## 7. PROTOCOLO DE OPERACIÓN AUTÓNOMA PARA ANTIGRAVITY

Antigravity debe operar bajo un flujo de trabajo disciplinado de **Planificar $\rightarrow$ Implementar $\rightarrow$ Verificar $\rightarrow$ Registrar**:

1. **Lectura Inicial Obligatoria:** Antes de escribir código, leer íntegramente `FINRISK_NUM_MASTER_DIRECTIVE.md` y `ANTIGRAVITY_CONTROL_TRACKER.md`.
2. **Ejecución Secuencial por Compuertas (Quality Gates):** No se permite iniciar la Fase $k+1$ mientras existan pruebas fallidas o criterios pendientes en la Fase $k$.
3. **Verificación Empírica Obligatoria:** Un objetivo solo puede marcarse como `[x] COMPLETADO` tras ejecutar el comando real de validación (`pytest`, `npm run build`, verificación de script `.m` / `.xlsx`) y registrar su salida resumida en el tracker.
4. **Prueba de Reproducibilidad Cruzada:** Antes de cerrar `v1.0-release`, Antigravity debe verificar que los resultados a 30, 90 y 365 días producidos por Python (API), el archivo Excel (`.xlsx`) y el script MATLAB (`.m`) coincidan exactamente hasta la **5ta cifra decimal**.
5. **Control de Incidencias:** Cualquier desviación matemática, bug o supuesto técnico debe documentarse inmediatamente en la sección *Registro de Bugs y Decisiones* de `ANTIGRAVITY_CONTROL_TRACKER.md` antes de continuar.
