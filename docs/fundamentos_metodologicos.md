# Fundamentos metodológicos y bibliográficos

**Ejercicio de priorización espacial para la restauración del paisaje en Centroamérica**  
**Versión del documento:** 0.2 · 8 de diciembre de 2026  
**Estado:** fundamentos del ejercicio implementado, para capacitación, discusión y mejora continua.

La especificación operativa vigente se desarrolla en el [manual metodológico](manual_metodologico.md); las decisiones sobre usos/coberturas y C se registran en los [acuerdos del 8 de diciembre](acuerdos_metodologicos_2026-12-08.md). Este documento conserva el respaldo conceptual y bibliográfico.

## 1. Propósito y alcance

El ejercicio desarrolla una metodología modular y reproducible de caracterización biofísica y priorización biofísica espacial para restauración mediante datos de observación de la Tierra, análisis geoespacial y análisis multicriterio mediante los modelos independientes A/B ya implementados. Está orientado al fortalecimiento de capacidades y al apoyo a la elaboración de planes de uso de información geoespacial.

Se inspira en la guía del Fondo de Desarrollo Verde (FDV) para la región SICA (Flores y Jiménez, 2021) y en ROAM (UICN y WRI, 2014). La primera proporciona antecedentes regionales para preparar información biofísica y construir índices de aptitud; la segunda aporta un marco flexible para evaluar oportunidades de restauración e incorporar la participación de actores. No se pretende reproducir integralmente ninguna de las dos metodologías, estimar todos los servicios ecosistémicos ni sustituir la planificación participativa.

La separación entre caracterización y decisión es central: las variables describen condiciones territoriales, mientras que la selección de criterios, restricciones, ponderaciones y objetivos pertenece a la etapa de decisión.

```mermaid
flowchart TD
    A[01 · Datos base armonizados] --> B[02A · Dinámica forestal]
    A -. opcional .-> L[Usos y coberturas]
    L --> UC[02A · Caracterización de coberturas]
    A --> C[02B · Condición topo-vegetal]
    A --> D[02C · Condición hidrográfica]
    A --> E[02D · Estructura forestal]
    B --> F[Banco de productos descriptivos]
    C --> F
    D --> F
    E --> F
    F --> G[03A · Modelos A y B independientes]
    G --> I[03B · Interpretación territorial]
    L --> I
    G -.-> S[03C · Sensibilidad opcional de A/B]
    I --> H[Discusión territorial, diseño conceptual de C y planes de uso]
```

### 1.1. Niveles de respaldo

- **Estándar:** operación geoespacial o métrica ampliamente establecida; no implica que el resultado local esté validado.
- **Adaptado:** procedimiento conocido aplicado con una escala, dominio o combinación específica del ejercicio.
- **Exploratorio:** regla diagnóstica propia inspirada en literatura, sin equivalencia directa con un indicador publicado o validado.

Los parámetros numéricos son configuraciones iniciales de trabajo, no umbrales ecológicos universales. La bibliografía sustenta el concepto o la operación, pero no necesariamente los valores escogidos.

### 1.2. Versiones documentadas

| Nivel | Notebook | Estado |
|---|---|---|
| 01 | `01_datos_base.ipynb` | Infraestructura y datos armonizados |
| 02A | `02A_dinamica_forestal_y_usos.ipynb` | Pérdidas y caracterización opcional de usos/coberturas |
| 02B | `02B_relieve_y_vegetacion.ipynb` | Relieve y NDVI P10 trimestral |
| 02C | `02C_caracterizacion_hidrografica.ipynb` | Caracterización ribereña |
| 02D | `02D_estructura_y_conectividad_forestal.ipynb` | Estructura de referencia y EP06 para B3 |
| 03A | `03A_priorizacion_multicriterio.ipynb` | Modelos independientes A/B implementados |
| 03B | `03B_interpretacion_territorial.ipynb` | Mapas, sitios y cruce descriptivo de B con usos/coberturas |
| 03C | `03C_sensibilidad_opcional.ipynb` | Sensibilidad optativa de A/B; distinto del modelo C conceptual |

## 2. Nivel 01 — Infraestructura y datos base

Se define una cuadrícula métrica común de 30 m por defecto, con un contexto de 5 km alrededor del área de interés (ROI). Las operaciones espaciales utilizan el contexto cuando corresponde y los productos se reportan dentro del ROI. Esto reduce, pero no elimina, efectos de borde. A 30 m, cada celda cuadrada representa 900 m² (0,09 ha) en la proyección de trabajo.

| Insumo | Versión o periodo | Función | Referencia |
|---|---|---|---|
| Copernicus DEM GLO-30 | DSM, ~30 m | Pendiente y posición topográfica | [D1] |
| JRC Global Forest Cover | 2020, V4 | Bosque de referencia, no bosque actual | [D2] |
| Hansen Global Forest Change | v1.13, 2001–2025 | Año de pérdida arbórea y máscara de datos | [R3], [D3] |
| JRC Tropical Moist Forest | Transiciones hasta 2025 | Contexto complementario de cambios en bosque húmedo tropical | [R4], [D4] |
| Sentinel-2 mosaicos trimestrales | 2025, Q1–Q4 | NDVI trimestral y P10 | [R5], [D5] |
| HydroRIVERS | v1.0 | Red hidrográfica y orden | [R8], [D6] |
| HydroBASINS | Nivel 8 | Contexto hidrográfico; no impone agregación por subcuenca | [R8], [D6] |

### 2.1. Armonización y precauciones

La armonización incluye reproyección, alineación, máscaras y controles de cobertura. El DEM global se remuestrea mediante interpolación bilineal y el bosque global JRC mediante moda; las bandas espectrales se agregan por promedio antes de calcular NDVI. La resolución de salida no equivale a exactitud posicional ni implica que todas las fuentes tengan el mismo detalle efectivo. NoData debe mantenerse separado de ausencia de bosque o pérdida.

La máscara Hansen distingue tierra válida, agua conocida y datos ausentes; no constituye un mapa actualizado de cuerpos de agua. El bosque 2020 permanece independiente de las pérdidas posteriores: no se genera un supuesto bosque remanente por simple sustracción, dado que no se consideran adecuadamente ganancias, regeneración ni discrepancias entre fuentes.

### 2.2. Usos y coberturas como complemento interpretativo

Se incorporan fuentes preparadas de Honduras 2024, Panamá 2021, Trifinio 2024 y WorldCover 2021 v200 para el ROI de Costa Rica, además de archivo propio opcional. Se mantienen clase original, grupo común, contexto forestal, fecha y procedencia. Sus definiciones no son intercambiables: cobertura arbórea global no demuestra uso forestal, herbáceas no confirman pastoreo y cultivos no identifican una práctica agroforestal. No se reemplaza el bosque 2020 ni se interpreta el contexto forestal como porcentaje de copa.

La caracterización UC01 y el contraste de referencias UC02 se añaden a 02A; las diferencias con bosque 2020 no constituyen cambio forestal validado. En 03B las coberturas describen la prioridad B sin modificar cálculos ni exclusiones. Véanse las secciones 2.2, 3.3 y 8.4 del [manual](manual_metodologico.md), las [fuentes propias](insumos_coberturas_propias.md) y [WorldCover](worldcover_coberturas.md).

## 3. Nivel 02A — Dinámica forestal y usos/coberturas

**Pregunta:** ¿dónde, cuándo y con qué concentración se han detectado pérdidas de cobertura arbórea?

Hansen et al. (2013) sustentan la fuente de pérdida arbórea; Vancutsem et al. (2021) aportan una perspectiva complementaria sobre trayectorias de cambio en bosque húmedo tropical. El análisis de densidad y recurrencia es una adaptación espacial y temporal, no una identificación de causas ni una prueba estadística de agrupamiento.

### 3.1. Fichas de productos

| ID | Operación y unidad | Respaldo | Interpretación y limitación |
|---|---|---|---|
| DF01 | Año de pérdida detectada, 2001–2025; 0 sin pérdida registrada | Estándar [R3] | No equivale a deforestación confirmada ni a pérdida de bosque actual. |
| DF02 | Superficie cartográfica anual (ha), por conteo de píxeles | Estándar [R3], [R16] | No es una estimación de superficie corregida por exactitud. |
| DF03 | Porcentaje acumulado de tierra válida con pérdida, ventana circular de 500 m | Adaptado [R3], [R10] | Concentración histórica, no tasa respecto al bosque inicial. |
| DF04 | Densidad acumulada 2021–2025 y comparación de intensidades medias anuales de periodos disjuntos | Adaptado [R3] | La densidad reciente está incluida en la histórica; no son variables independientes. |
| DF05 | Porcentaje de años recientes con al menos 0,5 ha de pérdida dentro de la ventana | Exploratorio [R3], [R4] | Recurrencia de actividad en la vecindad, no pérdida repetida del mismo píxel. |
| DF06 | Tipología de focos potenciales mediante intensidad y persistencia | Exploratorio | Identifica zonas de concentración descriptiva, no hotspots estadísticamente significativos. |
| DF07 | Distribución de clases originales TMF dentro de los focos (opcional) | Adaptado [R4] | Contextualización; no es validación independiente. |

### 3.2. Operaciones

Para una vecindad circular W y un periodo T:

`D_T = 100 × N(píxeles terrestres válidos con pérdida en T) / N(píxeles terrestres válidos en W)`.

La intensidad media anual se obtiene dividiendo la densidad acumulada por el número de años del periodo. No representa la probabilidad anual de pérdida del bosque existente.

`Persistencia = 100 × N(años recientes con pérdida local ≥ 0,5 ha) / N(años recientes)`.

DF06 compara 2001–2020 y 2021–2025. Para cada periodo se aplica el máximo entre el percentil 90 de intensidades positivas dentro del ROI y 0,1 puntos porcentuales de tierra válida por año. Se clasifican:

| Código | Condición |
|---|---|
| 0 | Otras superficies |
| 1 | Histórico: previo alto y reciente no alto |
| 2 | Emergente: reciente alto y previo no alto |
| 3 | Persistente: ambos altos y persistencia reciente ≥ 60 % |
| 4 | Activo en ambos periodos sin persistencia suficiente |

Los componentes por clase se agrupan con cuatro vecinos y se excluyen aquellos menores de 1 ha. La cobertura mínima de información de la ventana es 80 %; el denominador de densidad excluye agua. Los polígonos DF06 delimitan concentraciones, no superficies efectivamente deforestadas.

**Uso posterior:** DF03 y DF06 son insumos diagnósticos destacados; DF04 y DF05 pueden apoyar escenarios específicos. No combinar automáticamente variables derivadas de la misma pérdida. Los códigos DF06 son nominales.

## 4. Nivel 02B — Condición topo-vegetal

**Pregunta:** ¿cómo se combinan las condiciones de relieve y la respuesta espectral inferior de la vegetación durante el año de análisis?

El análisis se fundamenta en geomorfometría, posición topográfica relativa y teledetección de vegetación (Horn, 1981; Weiss, 2001; Tucker, 1979). La tipología integrada es una construcción exploratoria propia.

| ID | Operación y unidad | Respaldo | Interpretación y limitación |
|---|---|---|---|
| TV01 | Gradiente de elevación por diferencias centrales, pendiente en % | Estándar [R6] | No estima erosión; el DSM puede estar influido por dosel. No se implementa específicamente el algoritmo Horn. |
| TV02 | Elevación central menos media de vecinos de 500 m, excluyendo el centro; m | Adaptado [R7] | Posición elevada o deprimida relativa; depende de escala y no clasifica geoformas por sí sola. |
| TV03 | P10 de cuatro NDVI trimestrales de 2025, adimensional | Adaptado [R5], [D5] | Condición espectral inferior; no equivale a degradación, biomasa ni estrés confirmado. |
| TV04 | Cruce de tres clases de pendiente y tres de NDVI P10 | Exploratorio | Nueve condiciones descriptivas; códigos nominales, no niveles de prioridad. |

### 4.1. Operaciones y parámetros

`Pendiente (%) = 100 × sqrt((dz/dx)^2 + (dz/dy)^2)`.

`TPI = z_centro − media(z_vecinos válidos)`; cobertura mínima de vecindad: 80 %.

`NDVI = (B08 − B04) / (B08 + B04)`.

Se utilizan los mosaicos trimestrales publicados de Sentinel-2. En el Nivel 01 se calcula NDVI sobre las bandas agregadas a 30 m y posteriormente el P10 por píxel. Con cuatro valores ordenados x1 ≤ x2 ≤ x3 ≤ x4 y la interpolación lineal utilizada, `P10 = 0,7 × x1 + 0,3 × x2`. Por tanto, se trata de una aproximación al extremo inferior de cuatro compuestos trimestrales, no del percentil anual de todas las observaciones originales. Se exigen cuatro trimestres válidos y 95 % de cobertura mínima del ROI terrestre en el módulo 02B.

| Pendiente | NDVI alto ≥ 0,75 | NDVI medio 0,60–<0,75 | NDVI bajo < 0,60 |
|---|---:|---:|---:|
| Baja < 15 % | 1 | 2 | 3 |
| Media 15–<30 % | 4 | 5 | 6 |
| Alta ≥ 30 % | 7 | 8 | 9 |

Los cortes son experimentales, definidos para una primera aproximación. Deben contrastarse con histogramas, coberturas y condiciones fenológicas locales. Un NDVI bajo puede corresponder a cultivos, ecosistemas abiertos naturales, estacionalidad o artefactos; no implica necesidad de restauración.

**Uso posterior:** TV01 y TV03 como criterios candidatos; TV02 como caracterización complementaria y TV04 como herramienta de interpretación. No sumar TV04 junto a sus componentes sin una justificación explícita.

## 5. Nivel 02C — Condición hidrográfica y ribereña

**Pregunta:** ¿cómo se relacionan la red de drenaje, el bosque de referencia y las pérdidas detectadas en su entorno inmediato?

La organización hidrográfica se fundamenta en Strahler (1957) y la infraestructura HydroSHEDS (Lehner y Grill, 2013). La relevancia ecológica de la vegetación ribereña y la dependencia del ancho de franja respecto a sus funciones se respaldan en Sweeney y Newbold (2014). Las distancias del ejercicio no reproducen prescripciones de dicho estudio.

| ID | Operación y unidad | Respaldo | Interpretación y limitación |
|---|---|---|---|
| CH01 | Conservación del orden Strahler original de HydroRIVERS (`ORD_STRA`) | Estándar [R8], [R9] | No recalcular jerarquía sobre la red recortada; pueden faltar cauces pequeños. |
| CH02 | Distancia euclidiana a píxeles intersectados por cauces, m | Estándar [R8] | No representa distancia a la margen, recorrido del agua ni conexión hidrológica. |
| CH03 | Franjas excluyentes 0–30, >30–90 y >90–150 m | Adaptado [R11] | Delimitación analítica, no zona legal de protección. |
| CH04 | Proporción local de bosque 2020 dentro de franja ribereña, % | Adaptado [R11], [D2] | Condición forestal de referencia, no integridad ecológica actual. |
| CH05A/B | Proporción local de tierra ribereña con pérdida en 2001–2025 y 2021–2025, % | Adaptado [R3], [R11] | Concentración de pérdidas, no deforestación confirmada ni tasa sobre bosque inicial. |

### 5.1. Vecindades restringidas

Sea R la franja de hasta 150 m desde los cauces rasterizados y W una ventana circular de radio 500 m alrededor de cada píxel terrestre situado en R:

`CH04 = 100 × N(bosque 2020 válido en W ∩ R) / N(tierra válida para bosque en W ∩ R)`.

`CH05_T = 100 × N(pérdida Hansen en T dentro de W ∩ R) / N(tierra válida para Hansen en W ∩ R)`.

Se exige al menos 10 píxeles válidos en la franja local, cobertura mínima de datos de 80 % y cobertura mínima de contexto de 80 %. El agua conocida se excluye de los denominadores. CH05 recalcula las pérdidas restringidas a la franja: no utiliza directamente las superficies DF03/DF04 recortadas, pues estas incluyen el paisaje no ribereño. Los periodos se solapan y tienen duraciones distintas; anualizar o comparar periodos disjuntos si se pretende contrastar intensidades.

CH02 se enmascara para distancias mayores que el buffer de contexto, donde no se garantiza encontrar el cauce más cercano. Una red hidrográfica nacional de mejor detalle puede modificar sustancialmente el resultado.

**Uso posterior:** CH02 y CH04 como criterios candidatos; CH03 como delimitación analítica de elegibilidad; CH05 como contexto de transformación. La aplicación real requiere verificar la red, las coberturas actuales, la normativa y las condiciones de campo.

## 6. Nivel 02D — Estructura y conectividad forestal

**Pregunta:** ¿cómo se organiza espacialmente el bosque de referencia 2020 y qué relaciones geométricas existen entre fragmentos?

La composición (cantidad de bosque) y la configuración (disposición de sus elementos) son dimensiones distintas. Se utilizan conceptos de FRAGSTATS (McGarigal y Marks, 1995) y análisis morfológico de patrones espaciales (Vogt et al., 2007; Soille y Vogt, 2009). La implementación no ejecuta FRAGSTATS ni MSPA completos. Tampoco modela movimientos de especies, resistencia del paisaje ni conectividad funcional (Taylor et al., 1993).

| ID | Operación y unidad | Respaldo | Interpretación y limitación |
|---|---|---|---|
| EP01 | Etiquetado de componentes forestales conectados por 8 vecinos | Estándar [R10], [R12] | Identificadores arbitrarios; sensibles a resolución y conectividad elegida. |
| EP02 | Superficie del parche observado dentro del contexto (ha) | Estándar [R10] | Parches truncados pueden tener una superficie real mayor. |
| EP03 | Núcleos, bordes, conexiones candidatas y fragmentos sin núcleo | Adaptado [R12], [R13] | Clasificación geométrica propia; no MSPA completo ni demostración de puentes indispensables. |
| EP04 | Distancia euclidiana al píxel forestal más próximo, m | Estándar [R10] | No representa distancia efectiva de dispersión. |
| EP05 | Número de parches diferentes ≥ 1 ha próximos a un píxel no forestal, saturado en 3 | Exploratorio [R10], [R14] | Proximidad múltiple, no una métrica FRAGSTATS publicada ni garantía de reconexión. |
| EP06 | Tamaño del menor de los dos parches distintos ≥1 ha más próximos dentro de 500 m, ha | Exploratorio | Área observada en el contexto; auxiliares con IDs, distancias y truncamiento. |

### 6.1. EP03: reglas morfológicas

Profundidad de borde inicial: 90 m, medida entre centros de píxeles. Los núcleos son píxeles forestales a distancia superior a 90 m del fondo conocido y de información desconocida. Se trabaja con vecindad de 8 píxeles por defecto.

| Código | Regla |
|---|---|
| 0 | Tierra no forestal conocida |
| 1 | Núcleo forestal |
| 2 | Borde u otro píxel forestal no núcleo sin condición especial |
| 3 | Candidato a conexión estrecha: píxel no núcleo próximo a dos núcleos distintos del mismo parche, radio de 180 m (dos veces el borde) |
| 4 | Islote: parche sin núcleo observado, no truncado, menor de 1 ha |
| 5 | Fragmento sin núcleo observado, no truncado, de al menos 1 ha |

Se excluyen píxeles forestales demasiado próximos a información desconocida (≤ 180 m) y parches truncados sin núcleo observado cuando su clasificación sería incierta. La categoría 3 no comprueba que retirar ese píxel desconecte los núcleos; debe entenderse exclusivamente como candidata geométrica.

### 6.2. EP05: proximidad simultánea a fragmentos

Para un píxel terrestre no forestal x, se define el conjunto de identificadores distintos de parches observados con superficie ≥ 1 ha y distancia euclidiana mínima a x ≤ 500 m. El resultado es el tamaño de ese conjunto, limitado a 3.

| Código | Interpretación |
|---|---|
| 0 | Ningún parche elegible próximo |
| 1 | Un parche próximo |
| 2 | Dos parches distintos próximos |
| 3 | Tres o más parches distintos próximos |

El bosque existente queda fuera del dominio de EP05, no se codifica como cero. Se excluyen vecindades que alcanzan información desconocida y se consideran casos inciertos de parches truncados por debajo de la superficie mínima. Para evitar recorrer cada píxel individualmente, se calcula una transformada de distancia local por objeto dentro de su caja envolvente ampliada por el radio; cada objeto aporta una sola unidad al contador.

Esta métrica no considera si los fragmentos están en lados opuestos, si existe una trayectoria viable entre ellos ni si pertenecen a hábitats compatibles. La superficie mínima de 1 ha reduce la influencia de fragmentos muy pequeños pero no implica que carezcan de importancia ecológica.

La proporción local de bosque fue descartada como producto obligatorio para priorizar información de configuración espacial. Puede recuperarse como variable complementaria si el objetivo futuro la requiere, por ejemplo, para estudiar contexto de regeneración natural.

**Uso posterior:** EP04 y EP05 son criterios candidatos para regeneración y reconexión; EP02 y EP03 complementan su interpretación. EP06 se calcula en 02D y se normaliza para B3 en 03A; sin dos vecinos válidos es NoData, no cero. Todo el módulo describe la estructura de referencia 2020, no necesariamente la configuración actual.

## 7. Nivel 03 — Priorización e interpretación implementadas

El análisis multicriterio geoespacial permite estructurar objetivos, restricciones, funciones de valor y ponderaciones (Malczewski, 2006). La priorización puede involucrar compromisos entre objetivos ecológicos, sociales y económicos (Strassburg et al., 2020). Nuestro ejercicio utiliza combinación lineal ponderada con preferencias exploratorias, sin reproducir esos modelos de optimización.

- **A:** recuperación de paisajes ribereños, con seis criterios.
- **B:** «¿Dónde se localizan las áreas prioritarias para recuperar la conectividad estructural forestal y a qué usos y coberturas corresponden, particularmente pastos y cultivos?». Cinco criterios calculan la prioridad; el cruce posterior describe sus usos.

Los índices A/B se mantienen separados: no se suman ni se construye un producto de coincidencia entre objetivos. Las fórmulas, pesos, máscaras y ejemplos vigentes están en la sección 7 del [manual](manual_metodologico.md). El índice no representa probabilidad calibrada de éxito ni viabilidad integral. Crouzeilles et al. (2017) aportan evidencia sobre regeneración natural, pero no validan nuestras reglas espaciales.

03B interpreta cada resultado y selecciona sitios sin recalcular los indicadores. En B, el mapa a 30 m es principal y los hexágonos son síntesis descriptiva. Las tablas por usos incluyen áreas sin dato o sin correspondencia para conservar toda la superficie prioritaria; explicitan el denominador de cada porcentaje. No se exige agregar por HydroBASINS. Una capa de uso no determina automáticamente qué intervención ejecutar.

03C explora sensibilidad dentro de cada modelo mediante cambios de pesos y algunas funciones; no construye C. El **modelo C agroforestal** se aborda como actividad de diseño a partir de A/B: precisar objetivo y elegibilidad, proponer variables y preferencias, evaluar redundancia, fuentes, vacíos y contraejemplos. Su producto es una matriz metodológica preliminar, sin tercer índice calculado ni nuevos insumos obligatorios de suelo, copas o hidrografía.

## 8. Control de calidad, incertidumbre y sensibilidad

### 8.1. Controles mínimos

- **Geometría:** CRS métrico, alineación exacta, extensión, resolución, área del ROI y contexto.
- **Semántica:** versiones, años, unidades, leyendas y distinción entre cero y NoData.
- **Cobertura:** comprobar denominadores, máscaras, datos desconocidos y vecindades truncadas.
- **Coherencia:** revisar rangos físicos, distribución de clases, superficies y patrones visuales; comparar con imágenes de referencia.
- **Trazabilidad:** preservar configuración, catálogo de insumos, parámetros, reportes, código y versión de ejecución.
- **Validación:** diferenciar pruebas de código, controles de calidad, exactitud de mapas y validación ecológica de interpretaciones. Para estimaciones de superficie ajustadas por error, considerar un diseño de muestreo probabilístico e interpretación independiente (Olofsson et al., 2014).

### 8.2. Posibles ampliaciones futuras de sensibilidad

La tabla siguiente recoge propuestas fuera del alcance implementado de 03C. No son requisitos del taller ni cambios aprobados del modelo base. 03C ya permite variar pesos y algunas funciones de valoración, sin alterar radios ni restricciones físicas (manual, sección 9).

| Parámetro | Base | Alternativas exploratorias |
|---|---|---|
| DF03–DF06: radio | 500 m | 250, 1000 m |
| DF06: percentil | 90 | 85, 95 |
| DF06: persistencia | 60 % | 40, 80 % |
| TV02: radio TPI | 500 m | 250, 1000 m |
| TV04: cortes NDVI | 0,60 / 0,75 | Variaciones de ±0,05 y contraste por cobertura |
| CH04–CH05: franja | 150 m | 90, 300 m |
| CH04–CH05: radio | 500 m | 250, 1000 m |
| EP01: conectividad | 8 | 4 vecinos |
| EP03: borde | 90 m | 60, 150 m |
| EP05: radio | 500 m | 250, 1000 m |
| EP05: parche mínimo | 1 ha | 0,5, 2 ha |

Estas alternativas son propuestas de diagnóstico, no recomendaciones ecológicas. Cambiar un parámetro a la vez inicialmente; comparar superficies, mapas de transición de clases, correlaciones entre variables y estabilidad espacial. Los parámetros definitivos deben discutirse según escala, territorio y práctica. Asegurar que el contexto siga siendo suficiente.

### 8.3. Limitaciones transversales

- Desfase entre bosque de referencia 2020, pérdida acumulada hasta 2025 y NDVI 2025.
- Dependencia de definiciones, fechas y exactitud de fuentes globales, nacionales y regionales, y del remuestreo a 30 m.
- Sensibilidad a escalas de vecindad y efectos de borde; la delimitación territorial puede truncar parches o redes.
- Ausencia de información directa sobre tenencia, costos, degradación del suelo, biodiversidad, causas de pérdida, disponibilidad de propágulos y viabilidad social.
- Posible redundancia entre métricas derivadas de las mismas capas.
- La metodología no ha sido validada integralmente como predictor de éxito de restauración; los controles computacionales no reemplazan esa validación.

## 9. Referencias bibliográficas

Las referencias R identifican fundamentos conceptuales y metodológicos; las D remiten a documentación de datos. Una referencia asociada a un producto exploratorio no significa que el artículo haya publicado o validado nuestra regla exacta.

- **[R1]** Flores, E., & Jiménez, A. (2021). *Guía metodológica para la implementación de línea base de servicios ecosistémicos y la generación de índices de aptitud para prácticas de restauración de paisajes del Fondo de Desarrollo Verde para la región SICA*. GIZ. Documento aportado al proyecto. Se utiliza el año de portada (noviembre de 2021); los créditos internos indican versión enero de 2020 y revisión por Efraín Alberto Duarte.
- **[R2]** IUCN & WRI. (2014). *A guide to the Restoration Opportunities Assessment Methodology (ROAM): Assessing forest landscape restoration opportunities at the national or sub-national level*. Working paper (road-test edition). https://iucn.org/resources/grey-literature/guide-restoration-opportunities-assessment-methodology-roam
- **[R3]** Hansen, M. C., Potapov, P. V., Moore, R., Hancher, M., Turubanova, S. A., Tyukavina, A., et al. (2013). High-resolution global maps of 21st-century forest cover change. *Science, 342*, 850–853. https://doi.org/10.1126/science.1244693
- **[R4]** Vancutsem, C., Achard, F., Pekel, J.-F., Vieilledent, G., Carboni, S., Simonetti, D., et al. (2021). Long-term (1990–2019) monitoring of forest cover changes in the humid tropics. *Science Advances, 7*, eabe1603. https://doi.org/10.1126/sciadv.abe1603
- **[R5]** Tucker, C. J. (1979). Red and photographic infrared linear combinations for monitoring vegetation. *Remote Sensing of Environment, 8*(2), 127–150. https://doi.org/10.1016/0034-4257(79)90013-0
- **[R6]** Horn, B. K. P. (1981). Hill shading and the reflectance map. *Proceedings of the IEEE, 69*(1), 14–47. https://doi.org/10.1109/PROC.1981.11918
- **[R7]** Weiss, A. D. (2001). *Topographic position and landforms analysis*. ESRI International User Conference, San Diego. Referencia de conferencia.
- **[R8]** Lehner, B., & Grill, G. (2013). Global river hydrography and network routing: Baseline data and new approaches to study the world's large river systems. *Hydrological Processes, 27*, 2171–2186. https://doi.org/10.1002/hyp.9740
- **[R9]** Strahler, A. N. (1957). Quantitative analysis of watershed geomorphology. *Transactions, American Geophysical Union, 38*(6), 913–920. https://doi.org/10.1029/TR038i006p00913
- **[R10]** McGarigal, K., & Marks, B. J. (1995). *FRAGSTATS: Spatial pattern analysis program for quantifying landscape structure*. USDA Forest Service, General Technical Report PNW-GTR-351. https://doi.org/10.2737/PNW-GTR-351
- **[R11]** Sweeney, B. W., & Newbold, J. D. (2014). Streamside forest buffer width needed to protect stream water quality, habitat, and organisms: A literature review. *Journal of the American Water Resources Association, 50*(3), 560–584. https://doi.org/10.1111/jawr.12203
- **[R12]** Vogt, P., Riitters, K. H., Estreguil, C., Kozak, J., Wade, T. G., & Wickham, J. D. (2007). Mapping spatial patterns with morphological image processing. *Landscape Ecology, 22*, 171–177. https://doi.org/10.1007/s10980-006-9013-2
- **[R13]** Soille, P., & Vogt, P. (2009). Morphological segmentation of binary patterns. *Pattern Recognition Letters, 30*, 456–459. https://doi.org/10.1016/j.patrec.2008.10.015
- **[R14]** Taylor, P. D., Fahrig, L., Henein, K., & Merriam, G. (1993). Connectivity is a vital element of landscape structure. *Oikos, 68*, 571–573. https://doi.org/10.2307/3544927
- **[R15]** Malczewski, J. (2006). GIS-based multicriteria decision analysis: A survey of the literature. *International Journal of Geographical Information Science, 20*(7), 703–726. https://doi.org/10.1080/13658810600661508
- **[R16]** Olofsson, P., Foody, G. M., Herold, M., Stehman, S. V., Woodcock, C. E., & Wulder, M. A. (2014). Good practices for estimating area and assessing accuracy of land change. *Remote Sensing of Environment, 148*, 42–57. https://doi.org/10.1016/j.rse.2014.02.015
- **[R17]** Crouzeilles, R., Ferreira, M. S., Chazdon, R. L., Lindenmayer, D. B., Sansevero, J. B. B., Monteiro, L., et al. (2017). Ecological restoration success is higher for natural regeneration than for active restoration in tropical forests. *Science Advances, 3*, e1701345. https://doi.org/10.1126/sciadv.1701345
- **[R18]** Strassburg, B. B. N., Iribarrem, A., Beyer, H. L., Cordeiro, C. L., Crouzeilles, R., Jakovac, C. C., et al. (2020). Global priority areas for ecosystem restoration. *Nature, 586*, 724–729. https://doi.org/10.1038/s41586-020-2784-9

### 9.1. Documentación de fuentes de datos

- **[D1]** Copernicus DEM. https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM
- **[D2]** European Commission, Joint Research Centre. (2026). *Global map of forest cover 2020 — version 4* [Dataset]. https://doi.org/10.2905/JRC.3KATEH8 ; https://forobs.jrc.ec.europa.eu/GFC
- **[D3]** University of Maryland, Global Forest Change. https://glad.earthengine.app/view/global-forest-change ; catálogo v1.13: https://developers.google.com/earth-engine/datasets/catalog/UMD_hansen_global_forest_change_2025_v1_13
- **[D4]** JRC Tropical Moist Forest. https://forobs.jrc.ec.europa.eu/TMF
- **[D5]** Copernicus Sentinel-2 Quarterly Mosaics: https://documentation.dataspace.copernicus.eu/Data/SentinelMissions/Sentinel2.html ; copia utilizada: https://source.coop/tge-labs/sentinel-2-quarterly-cloudless-mosaics
- **[D6]** HydroSHEDS, HydroRIVERS y HydroBASINS. https://www.hydrosheds.org/products/hydrorivers ; https://www.hydrosheds.org/products/hydrobasins

## 10. Estado de la documentación y siguientes pasos

La versión inicial de este documento contrastó las reglas de los notebooks 01 V0.8 y 02A–02D con el marco discutido y una selección de referencias fundamentales. Se consultaron los metadatos de la guía FDV aportada y documentación pública de ROAM, JRC, Sentinel-2 y análisis morfológico. No constituye una revisión sistemática; algunas referencias clásicas se incluyen como bibliografía de base y requieren comprobación editorial individual antes de una publicación formal. Las listas extensas de autores se abrevian para facilitar el mantenimiento del repositorio.

La revisión del 8 de diciembre alinea este documento con los ocho notebooks activos, EP06 implementado, A/B independientes, usos/coberturas como interpretación y C como diseño conceptual. Se preservan los cálculos y parámetros. Las verificaciones locales incluyen 16 pruebas unitarias, comparación numérica sintética y controles de cuatro fuentes reales y distribución limpia; no sustituyen una ejecución integral del flujo actualizado en CDSE ni una validación ecológica. El usuario ya ejecutó en Culmí la versión sin usos. Mantener sincronizados manual, acuerdos y notebooks al introducir cambios posteriores.
