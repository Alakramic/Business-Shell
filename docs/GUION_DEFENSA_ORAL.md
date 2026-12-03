# Guion de Estudio y Defensa Oral — Business Shell

**Estudiante:** Emil Keyser Vizcarra Arana  
**Curso:** Métodos Numéricos (VI Semestre — UNSA) · Práctica N° 11 (**Versión D: Análisis de Riesgo Financiero**)  
**Métodos de mi caso:** Regresión por Mínimos Cuadrados + Series de Taylor (O1/O2) + Integración por Simpson 1/3  
**Duración sugerida:** 10 a 12 minutos (presentación + demo en vivo)

---

## 0. Antes de empezar (Preparación en 30 segundos)

1. Abrir la terminal en la carpeta del proyecto y encender todo en modo producción con el simulador de alertas:
   ```bash
   ./finrisk.sh start --prod --mock
   ```
2. Dejar abiertas **2 pestañas** en el navegador:
   - Pestaña 1: `http://127.0.0.1:3000` (**Business Shell** en el perfil *Importador Hardware* con valores por defecto).
   - Pestaña 2: `http://127.0.0.1:8001` (**Simulador de Alertas Externas**).
3. Tener abierta tu presentación [Business_Shell_Presentacion.pptx](file:///home/alakramic/metodosNum/docs/Business_Shell_Presentacion.pptx).

---

## 1. Guion Diapositiva por Diapositiva

### Diapositiva 1 — Portada
> *"Buenos días/tardes. Soy Emil Vizcarra y presento **Business Shell**, mi trabajo final de la Versión D: Análisis de Riesgo Financiero. Es un simulador web que aplica los tres métodos numéricos asignados a mi caso —**Regresión por Mínimos Cuadrados, Series de Taylor e Integración por Simpson 1/3**— programados desde cero en Python puro para ayudar a un negocio a medir qué tan expuesto está su capital."*

### Diapositiva 2 — El Problema
> *"Cuando una empresa intenta saber si puede bajar la guardia —por ejemplo, dar vacaciones, repartir utilidades o mantener al mismo proveedor— los cálculos básicos fallan por tres motivos:*
> 1. *Un promedio simple no separa la tendencia del año de una subida brusca reciente; para eso la máquina aplica **Regresión por Mínimos Cuadrados** sobre 240 días y sobre los últimos 21 días.*
> 2. *Cuando un costo sube fuerte, la pérdida no crece en línea recta, sino como bola de nieve; por eso usamos **Series de Taylor de 2do Orden** para corregir lo que una regla lineal oculta.*
> 3. *Y calcular el área del 5% de peores escenarios o cuánto dura el impacto de una noticia externa no tiene fórmula directa simple; ahí entra **Simpson 1/3 Compuesto**.*
> *Todo está programado desde cero, solo con `math`, sin `scipy` ni `numpy`, y reportado a 5 decimales."*

### Diapositiva 3 — Dos Rubros, Un Solo Motor
> *"Para demostrar que el motor es general y no sirve para un solo caso, lo configuré con dos negocios opuestos usando exactamente el mismo código:*
> - ***Hardware (`TECH_IMPORT`):** importa GPUs/RAM en dólares y vende en soles. Su costo actual es S/ 5,316.59, viene subiendo todo el año ($R^2 = 0.85613$) y se aceleró casi 5 veces en las últimas 3 semanas.*
> - ***Catering (`CATERING_LOCAL`):** opera en soles con insumos locales (~S/ 47.92 por plato), con variaciones de temporada pero sin disparada estructural.*
> *Lo clave es el filtro por sector: si entra una noticia tecnológica de NVIDIA, a Hardware le salta el riesgo mensual de **12.34% a 27.84%**, pero a Catering lo deja exactamente igual en **7.30%** (0.00000% de impacto)."*

### Diapositiva 4 — Cómo usa la máquina los métodos (4 pasos)
> *"Aquí se ve el flujo completo de los datos:*
> 1. ***Mínimos Cuadrados** lee los 240 días y detecta la tendencia global y la aceleración reciente.*
> 2. ***Taylor O1 y O2** calcula cuánto dinero del capital se pierde en el peor 5% de casos si el negocio no ajusta precios ni cambia proveedor.*
> 3. ***Simpson 1/3** integra la cola del 5% de peores escenarios (CVaR) y promedia cuánto dura una alerta externa.*
> 4. *Finalmente todo se traduce a un **semáforo de 0% a 100%** a 1 mes, 3 meses y 1 año. Ese porcentaje no significa que vas a quebrar sí o sí: significa qué tanto riesgo asumes si dejas tu negocio en piloto automático sin reaccionar al mercado."*

### Diapositiva 5 — Arquitectura de Software
> *"A nivel de sistemas, separé todo en tres piezas claras: el backend en **FastAPI** con el núcleo numérico aislado en `src/numerics/`, el dashboard web en **Next.js** organizado en 4 vistas para que sea fácil de leer, y un **Simulador de Alertas Externas** en el puerto 8001, además de exportadores directos a **Excel con fórmulas vivas** y **MATLAB**."*

### Diapositiva 6 — Demostración en Vivo (Pasar al navegador)
Sigue estos **5 pasos exactos** (sin apurarte):

1. **Resumen Ejecutivo (Hardware):**
   - Señala el semáforo, el valor actual (`5316.59263 PEN`, 240 días) y los 3 plazos (`12.34%` a 1 mes, `24.31%` a 3 meses, `54.82%` a 1 año).
   - Di: *"A 1 mes el riesgo es bajo, pero si dejo mis precios congelados un año completo con el costo subiendo así, el riesgo sube a 54.8% — señal clara de revisar precios o buscar otro proveedor."*
2. **Alerta en vivo (ir a `:8001` y volver a `:3000`):**
   - Dispara la alerta de **NVIDIA (`TECH`)** en `:8001` y vuelve a `:3000`.
   - Muestra cómo el riesgo a 1 mes sube solo hasta **`27.84442%`** y la barra de composición se pinta de rojo.
3. **Filtro por sector (cambiar a Catering arriba):**
   - Cambia a **Catering Local** manteniendo la misma alerta de NVIDIA.
   - Muestra el aviso verde: **FILTRADA (0.00000% impacto)** y el riesgo en **`7.30018%`**.
   - *(Opcional)* Selecciona la alerta de **Paro de transportistas (`LOCAL_FOOD`)** para ver que esa sí afecta a Catering (`9.92853%`).
4. **Gráficas, Configuración y Auditoría Matemática:**
   - Entra a **Gráficas y Tendencias** y muestra brevemente las pestañas: Mínimos Cuadrados, Taylor O1 vs O2, Simpson VaR/CVaR y **5. Auditoría Matemática** (tabla de errores de Taylor y convergencia de Simpson).
   - Entra a **Configuración y Fuentes** y muestra que puedes prender/apagar fuentes (si apagas todas sale `NO_ACTIVE_SOURCES` en `0.00000%` sin caerse) o cargar tu propio CSV de otro proveedor.
5. **Exportadores verificables:**
   - Haz clic en **Exportar Excel (`.xlsx`)** y **Exportar MATLAB (`.m`)** para mostrar que salen listos con fórmulas vivas y 4 gráficas reproducibles a 5 decimales.

*(Volver a las diapositivas para cerrar)*

### Diapositiva 7 — Resultados Reales · Series de Taylor
> *"Aquí comprobamos para qué sirve realmente **Taylor de Orden 2**. En la gráfica, la línea roja (modelo lineal) se queda muy por debajo de la curva negra (pérdida real) cuando los costos suben fuerte. En Hardware a 90 días, usar una regla lineal te esconde **7,909.92 soles** de pérdida; al sumar el término de Orden 2, el error cae a **952.24 soles** — una reducción del **87.96%** (y en Catering llega al **97.27%**)."*

### Diapositiva 8 — Resultados Reales · Simpson 1/3
> *"Aquí vemos **Simpson 1/3** calculando el área roja del 5% de peores escenarios. La tabla demuestra que el método converge como manda la teoría ($O(h^4)$): al duplicar los subintervalos de `n=50` a `n=100`, el error relativo cae **15.82 veces** (el valor teórico es 16 veces), y con `n=100` ya tenemos precisión de sobra para 5 decimales exactos."*

### Diapositiva 9 — Control de Calidad y Paridad a 5 Decimales
> *"Para asegurar calidad de software, corrí **31 pruebas automatizadas** en `pytest` (todas en verde), una auditoría AST que garantiza **cero librerías matemáticas de caja negra** en `numerics/`, y verifiqué que en los 7 escenarios clave los resultados coinciden exactamente a **5 decimales** entre la web, Excel y MATLAB."*

### Diapositiva 10 — Conclusiones y Declaración GAIDeT
> *"En conclusión, **Business Shell** demuestra en la práctica cómo Mínimos Cuadrados, Taylor de 2do orden y Simpson 1/3 convierten un historial de precios en decisiones concretas de negocio, usando un solo motor auditable para rubros distintos.*
> *Por transparencia académica bajo la taxonomía **GAIDeT**, utilicé el asistente Antigravity como apoyo en la programación modular, pruebas y maquetación, mientras yo definí los casos de estudio, validé los métodos sin cajas negra, comprobé la precisión a 5 decimales y asumo por completo la defensa del proyecto. Muchas gracias."*

---

## 2. Chuleta Rápida: Preguntas Típicas del Jurado (solo para estudiar)

1. **¿Por qué en Hardware sale más de 50% a 1 año? ¿Significa que va a quebrar?**
   > *No. Es un índice de riesgo de estrés (escenario adverso al 95% de confianza) asumiendo que dejo la empresa sin gestionar ni actualizar precios durante un año entero. Sirve justamente para avisar con tiempo que debo ajustar márgenes, cubrir el dólar o evaluar otro proveedor.*

2. **¿Por qué el porcentaje grande (`8.23%` o `27.55%`) no coincide exactamente con `Pérdida estimada / 100,000`?**
   > *Porque el número grande es el **Índice de Riesgo (0%–100%)**, que promedia las 4 fuentes según los pesos `w1..w4` que elija el usuario. En cambio, la **Pérdida estimada en soles** sale directo de la fórmula de Taylor sobre el capital base (`100,000 PEN`) y la sensibilidad $\eta$, sin depender de los pesos.*

3. **¿Qué hace exactamente cada uno de los 4 pesos (`w1`, `w2`, `w3`, `w4`)?**
   > - `w1` (Azul marino): cómo viene subiendo/variando el precio del insumo (Mínimos Cuadrados).
   > - `w2` (Azul): pérdida directa proporcional sobre el margen (Taylor O1).
   > - `w3` (Morado): efecto "bola de nieve" cuando la subida ya es fuerte (Taylor O2).
   > - `w4` (Rojo): impacto de noticias o crisis externas del sector (Simpson 1/3). Si no hay alerta activa, vale 0%.

4. **¿Qué es `Valor actual: 47.91562 PEN` (o `5316.59263 PEN`)?**
   > *Es el último precio unitario registrado hoy ($S_0$, día 240) del archivo CSV cargado: costo por plato en Catering o costo unitario de importación en Hardware.*

5. **¿Qué pasa si subo `n` de Simpson de 100 a 500 o cambio la confianza de 95% a 99%?**
   > - *Subir `n` de 100 a 500 casi no cambia el número porque Simpson 1/3 ya convergió más allá de 5 decimales.*
   > - *Cambiar de 95% a 99% sí sube el riesgo y la pérdida, porque pasamos de evaluar el peor 5% de casos al peor 1% (escenario extremo).*

6. **¿Qué pasa si subo un CSV con datos malos o apago todas las fuentes?**
   > *Si el CSV tiene columnas incorrectas, vacíos o precios negativos, el backend lo rechaza limpiamente con HTTP 422 indicando el error. Si apago las 4 fuentes, el motor evita dividir por cero y responde `0.00000%` con estado `NO_ACTIVE_SOURCES`.*
