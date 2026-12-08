# Priorización espacial para la restauración del paisaje

**Manual metodológico y guía de estudio para el facilitador**  
**Versión 1.1 — 8 de diciembre de 2026**  
**Ámbito:** ejercicio de fortalecimiento de capacidades en observación de la Tierra y análisis geoespacial en Centroamérica, con ROI de Honduras, Panamá, Trifinio y Costa Rica.  
**Estado:** metodología operativa de capacitación; resultados biofísicos exploratorios, no plan de restauración aprobado.

## Cómo utilizar este documento

Este manual reúne la lógica conceptual, los insumos, las fórmulas y las decisiones del ejercicio. Puede leerse como documento de estudio antes del taller y servir de base para un documento metodológico formal. Las secciones de cálculo están dirigidas principalmente al facilitador; la actividad participativa final es para todo el grupo. Las referencias [R] y [D] remiten al repertorio bibliográfico al final. Las referencias clásicas proceden de la documentación técnica previa; se contrastaron directamente las guías FDV y ROAM y el artículo de Rappaport disponibles en el proyecto, no todos los artículos citados.

Esta revisión integra los [acuerdos del 8 de diciembre](acuerdos_metodologicos_2026-12-08.md). El antecedente comunicado por el usuario es la ejecución sin usos de la tierra en **Culmí, en CDSE**. El ROI de Honduras disponible está rotulado `rio_platano_amortiguamiento`; no se presume que ambas delimitaciones sean idénticas. La incorporación de coberturas amplía la interpretación sin modificar los índices A/B.

## 1. Marco conceptual y razón de ser

### 1.1. Problema de decisión

Los recursos para restaurar paisajes son limitados, el territorio es heterogéneo y las intervenciones tienen efectos que trascienden una parcela. No basta con identificar superficies sin bosque: hay que decidir dónde una acción contribuiría a un objetivo territorial específico, con qué evidencias y bajo qué supuestos. El ejercicio transforma datos de observación de la Tierra en información descriptiva y después en una valoración explícita, reproducible y discutible. Su objetivo docente no es dominar toda la estadística, sino aprender a construir y argumentar decisiones espaciales.

### 1.2. Conceptos clave

| Concepto | Definición operacional | Lo que no significa |
|---|---|---|
| Restauración del paisaje forestal (RPF) | Proceso de recuperar funcionalidad ecológica y mejorar bienestar humano en paisajes deforestados o degradados; admite un mosaico de intervenciones y usos. | Plantar árboles indiscriminadamente o restaurar toda superficie sin bosque. |
| Priorización espacial | Proceso de ordenar o diferenciar lugares según su contribución relativa esperada a un objetivo explícito, mediante criterios, restricciones y preferencias. | Una decisión universal o un diagnóstico causal. |
| Prioridad biofísica para restauración | Valoración relativa de cada píxel elegible según la formulación del modelo. | Probabilidad de éxito, rentabilidad, obligación legal o autorización de intervención. |
| Indicador | Variable descriptiva obtenida de datos o análisis; por ejemplo, distancia a bosque. | Un criterio favorable por definición. |
| Criterio | Indicador transformado mediante una función que expresa preferencia para un objetivo. | Una medida de verdad ecológica. |
| Restricción | Condición no compensable que define elegibilidad. | Un criterio de peso alto. |
| Aptitud | Idoneidad para una práctica bajo condiciones definidas. | Prioridad relativa o viabilidad integral necesariamente. |
| Oportunidad de restauración (ROAM) | Posibilidad contextual de una intervención, evaluada en dimensiones biofísicas, sociales, institucionales y económicas. | Sinónimo exacto del índice biofísico del ejercicio. |
| Conectividad estructural | Disposición geométrica de los fragmentos y distancias entre ellos. | Conectividad funcional, que depende de organismos, matriz y procesos. |
| Sitio candidato | Sector sugerido por el modelo para exploración y revisión. | Polígono definitivo para ejecutar obras o plantar. |
| Viabilidad | Condiciones ecológicas, técnicas, sociales, jurídicas, económicas y de gobernanza que permiten actuar. | Algo inferible exclusivamente del índice. |

La restauración requiere un ecosistema de referencia apropiado: humedales, sabanas y otros ecosistemas naturalmente abiertos no deben convertirse a bosque solo por presentar un índice elevado. La recuperación de paisajes ribereños y de conectividad forestal son **objetivos**; regeneración asistida, enriquecimiento, exclusión de ganado o sistemas agroforestales son posibles **intervenciones**, cuya pertinencia se discute después del cálculo.

### 1.3. Dos preguntas independientes

- **Modelo A:** ¿dónde conviene concentrar inicialmente la atención para recuperar cobertura forestal asociada a cauces?
- **Modelo B:** ¿dónde se localizan las áreas prioritarias para recuperar la conectividad estructural forestal y a qué usos y coberturas corresponden, particularmente pastos y cultivos?

B responde en dos pasos: primero calcula la prioridad existente; después caracteriza esas áreas mediante un cruce con usos y coberturas. Este cruce no añade pesos, criterios ni exclusiones. La vista de áreas agrícolas describe un subconjunto de B; no identifica todas las áreas agrícolas que podrían requerir restauración ni evalúa aptitud agroforestal.

No se suman ni se cruzan los dos modelos. Un valor de 0,8 en A y otro de 0,8 en B no son equivalentes ecológicamente.

### 1.4. Arquitectura vigente

| Nivel | Notebook | Rol |
|---|---|---|
| 01 | `01_datos_base.ipynb` | Datos, contexto, cuadrícula, trazabilidad y selección opcional de coberturas |
| 02A | `02A_dinamica_forestal_y_usos.ipynb` | Trayectorias de pérdida y caracterización opcional de usos/coberturas |
| 02B | `02B_relieve_y_vegetacion.ipynb` | Relieve y vegetación |
| 02C | `02C_caracterizacion_hidrografica.ipynb` | Cauces y entorno ribereño |
| 02D | `02D_estructura_y_conectividad_forestal.ipynb` | Configuración de fragmentos |
| 03A | `03A_priorizacion_multicriterio.ipynb` | Prioridad biofísica y diagnóstico |
| 03B | `03B_interpretacion_territorial.ipynb` | Comunicación, sitios candidatos y cruce descriptivo de B con usos/coberturas |
| 03C | `03C_sensibilidad_opcional.ipynb` | Profundización optativa; depende de 03A, no de 03B |

```mermaid
flowchart TD
  D[01 Datos armonizados] --> F[02A Dinámica forestal]
  D -. selección opcional .-> L[Usos y coberturas]
  L --> UC[02A Caracterización de coberturas]
  D --> T[02B Relieve y vegetación]
  D --> H[02C Hidrografía]
  D --> E[02D Estructura forestal]
  F --> M[03A Modelación multicriterio]
  T --> M
  H --> M
  E --> M
  M --> A[Modelo A: ribereño]
  M --> B[Modelo B: conectividad]
  A --> VA[03B Mapas y sitios A]
  B --> VB[03B Mapas a 30 m, síntesis hexagonal y sitios B]
  L --> VB
  M -.-> S[03C Sensibilidad optativa]
  VA --> P[Discusión participativa por objetivo]
  VB --> P
  P --> U[Propuesta de plan de uso y verificación]
  P --> C[Diseño conceptual de C agroforestal, sin índice calculado]
```

Los parámetros se distinguen como **estándar** (operación establecida), **adaptado** (aplicación a este contexto) y **exploratorio** (regla propia). Los números iniciales de ponderación, franjas, vecindades y cortes son decisiones operativas, no parámetros universalmente validados.

El **modelo C** es una actividad de diseño metodológico posterior a A/B (sección 11.8). El notebook **03C** es sensibilidad optativa de A/B; la letra no indica un tercer modelo calculado.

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
| HydroBASINS | Nivel 8 | Contexto hidrográfico disponible; no se agrega por subcuenca en 03B | [R8], [D6] |

### 2.1. Armonización y precauciones

La armonización incluye reproyección, alineación, máscaras y controles de cobertura. El DEM global se remuestrea mediante interpolación bilineal y el bosque global JRC mediante moda; las bandas espectrales se agregan por promedio antes de calcular NDVI. La resolución de salida no equivale a exactitud posicional ni implica que todas las fuentes tengan el mismo detalle efectivo. NoData debe mantenerse separado de ausencia de bosque o pérdida.

La máscara Hansen distingue tierra válida, agua conocida y datos ausentes; no constituye un mapa actualizado de cuerpos de agua. El bosque 2020 permanece independiente de las pérdidas posteriores: no se genera un supuesto bosque remanente por simple sustracción, dado que no se consideran adecuadamente ganancias, regeneración ni discrepancias entre fuentes.

### 2.2. Fuentes opcionales de usos y coberturas

| Fuente preparada | Año / versión | ROI asociado | Alcance de la leyenda |
|---|---|---|---|
| Honduras, Mapa Forestal | 2024 | Río Plátano, amortiguamiento | 23 clases originales |
| Panamá, cobertura boscosa y uso del suelo 1:25 000 | 2021 | Panamá, subcuencas | 33 clases definidas en VAT; código 0 sin definición conservado aparte |
| Trifinio, uso y cobertura de la tierra | 2024 | Trifinio, macizo | 9 clases originales |
| ESA WorldCover | 2021 v200 | Cabécar–Paso Puma | 11 clases de cobertura global |

Las fuentes se entregan recortadas sobre ROI y contexto, con sus leyendas y procedencia. La selección depende del ROI registrado y de archivos disponibles; no se sustituye silenciosamente una fuente por otra. También se permite un archivo propio con leyenda explícita o continuar sin este complemento. El recorte nativo conserva la fuente; la capa alineada con la cuadrícula permite los conteos comunes. Las superficies reportadas corresponden al ROI, no a todo el contexto.

Se conservan **clases originales**, **grupos comunes** y **contexto forestal derivado de la leyenda**. Los grupos facilitan la lectura, pero no homogeneizan las definiciones ni la exactitud de los mapas. No se dividen artificialmente categorías mixtas. En WorldCover, cobertura arbórea no demuestra uso forestal, herbáceas no confirman pastoreo y cultivos no identifican un sistema productivo concreto. El contexto forestal no estima porcentaje de copa, árboles dispersos ni sombra de cultivos, y no reemplaza la referencia 2020 utilizada por A/B.

Una selección sin datos válidos o sin clases interpretables en el ROI se rechaza; los vacíos parciales y clases sin correspondencia se conservan explícitos. La completitud de datos no demuestra exactitud temática. Los años 2021/2024 tampoco representan necesariamente el uso actual. Catálogo, correspondencias y limitaciones por fuente: [insumos propios](insumos_coberturas_propias.md), [WorldCover](worldcover_coberturas.md) y [rutina de integración](rutina_coberturas.md).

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

### 3.3. Caracterización opcional de usos y coberturas

**UC01** presenta mapas y superficies por clase original, grupo común y contexto forestal. **UC02**, si existe bosque 2020, cruza esa referencia con el contexto forestal de la fuente seleccionada. Las discrepancias pueden deberse a fecha, definiciones, resolución y métodos; no constituyen un mapa validado de cambio forestal. Este bloque recupera la selección de 01 y puede omitirse sin alterar DF01–DF07 ni el cálculo de A/B.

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
| EP06 | Tamaño del menor de los dos parches distintos ≥1 ha más próximos dentro de 500 m, ha | Exploratorio | Área observada en el contexto; no prueba conectividad funcional. |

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

**Uso posterior:** EP04 y EP05 son criterios candidatos para regeneración y reconexión; EP02 y EP03 complementan su interpretación. EP06, incorporado en V0.2, se utiliza directamente en B3. Todo el módulo describe la estructura de referencia 2020, no necesariamente la configuración actual.


### 6.3. EP06: tamaño del menor de los dos parches más próximos (V0.2)

Sea $\mathcal P(x)=\{p:A_p\ge1\,ha,\ d(x,p)\le500\,m\}$, con $d(x,p)=\min_{y\in p}\|x-y\|_2$. Ordenamos los parches distintos por distancia, desempate por ID, y seleccionamos $p_1,p_2$. Entonces:

$$EP06(x)=\min(A_{p_1},A_{p_2}),\qquad |\mathcal P(x)|\ge2.$$

EP06 se expresa en ha, no en escala 0–1. El menor evita que un fragmento inmenso oculte el tamaño reducido de su contraparte. No se seleccionan necesariamente los dos mayores parches ni los situados a lados opuestos del píxel. Se exportan IDs, distancias y bandera de posible truncamiento. El área observada dentro del contexto es una cota inferior para parches truncados. La transformación logarítmica pertenece exclusivamente al 03A.

## 7. Nivel 03A — Fundamento y formulación matemática

La notación $I$ sustituye a $O$ de los documentos iniciales; los archivos y código heredados pueden conservar nombres de «oportunidad». No se modifican los cálculos por este cambio terminológico.
### 7.1. Fundamento algebraico

Se adopta la combinación lineal ponderada (WLC), descrita en la literatura de evaluación multicriterio SIG (Malczewski, 2000, 2006):

$$I_k(x)=\sum_{i=1}^{n_k}w_{ki}f_{ki}(x),\quad w_{ki}\geq0,\quad \sum_iw_{ki}=1,\quad 0\leq f_{ki}(x)\leq1.$$

- $x$: píxel; $k$: objetivo A o B; $f_{ki}$: función de valoración del criterio; $w_{ki}$: peso; $I_k$: índice adimensional entre 0 y 1.
- Los pesos representan la contribución máxima de un criterio al índice, condicionada a su función de valoración. Un aumento de 0,1 en un criterio con peso 0,30 incrementa el índice en 0,03, manteniendo lo demás constante.
- La relación 0,30/0,20 = 1,5 expresa una preferencia relativa en escalas normalizadas, no una relación causal ecológica. Para variables categóricas se interpretan diferencias discretas, no derivadas continuas.
- La WLC es compensatoria: un criterio favorable puede compensar otro desfavorable. Es apropiada para explorar preferencias transparentes y escenarios en el taller. No modela interacciones ecológicas ni optimiza automáticamente un presupuesto. La independencia preferencial y la ausencia de doble contabilización deben discutirse; una correlación baja no las garantiza.
- Una media geométrica ponderada, $\prod_i f_i^{w_i}$, penalizaría más los valores bajos y sería cero si cualquier criterio de peso positivo fuera cero. No se adopta inicialmente: las condiciones indispensables se manejan como restricciones, no como penalizaciones implícitas.

#### 7.1.1. Normalización como función de preferencia

Para límites fijos $a<b$:

$$g(z;a,b)=\max(0,\min(1,(z-a)/(b-a))),\qquad h(z;a,b)=1-g(z;a,b).$$

$g$ es creciente y saturada, $h$ decreciente. Se utilizan también reglas categóricas explícitas y una función logarítmica para el área de parches. Los límites fijos facilitan comparar escenarios sin alterar la escala al cambiar pesos. No se aplica min–max local automáticamente; no se recortarán datos físicamente inválidos para ocultar errores. Un cambio de función o umbral es un cambio de hipótesis, no solo de unidades.

### 7.2. Modelo A — Recuperación de paisajes ribereños

$$I_A=0.20A_1+0.25A_2+0.15A_3+0.15A_4+0.10A_5+0.15A_6.$$

| ID | Variable fuente | Unidad | Función de valoración | Peso | Interpretación y razón |
|---|---|---|---|---:|---|
| A1 | CH02: distancia a cauce $d_r$ | m | $h(d_r;0,150)$ | 20% | Favorecer proximidad al cauce; mayor relevancia espacial ribereña. |
| A2 | CH04: bosque ribereño 2020 $CF_r$ | % | $1-CF_r/100$ | 25% | Mayor necesidad relativa donde había menor cobertura de referencia. |
| A3 | TV01: pendiente $P$ | % | $g(P;0,30)$ | 15% | Preferencia por protección de suelos inclinados, saturada a 30%. |
| A4 | CH05 histórica: pérdida ribereña $PF_r$ | % | $PF_r/100$ | 15% | Antecedentes acumulados de transformación 2001–2025. |
| A5 | TV03: NDVI P10 $V$ | adimensional | $h(V;0.60,0.75)$ | 10% | Preferencia exploratoria por menor condición espectral vegetal. |
| A6 | EP04: distancia al bosque $d_f$ | m | $h(d_f;0,500)$ | 15% | Contexto espacial potencialmente favorable para recuperación. |
| | **Total** | | | **100%** | |

#### 7.2.1. Justificación de la estructura y parámetros

- A1 y A2 (45%) representan el núcleo hidrográfico: proximidad y cobertura forestal de referencia. La revisión de Sweeney y Newbold (2014) sustenta la importancia ecológica de las franjas forestales, no la distancia de 150 m adoptada aquí. Esta franja no equivale a una delimitación legal.
- A3 (15%) introduce una preferencia topográfica por protección del suelo. No representa riesgo de erosión; no se modelan lluvia, suelo, longitud de pendiente ni prácticas de manejo. La saturación a 30% evita recompensar indefinidamente pendientes extremas.
- A4 (15%) añade perspectiva histórica, inspirada en Rappaport et al. (2015). CH05 calcula la pérdida dentro de la franja de 150 m, en vecindades de 500 m; no es una simple máscara de DF03. No representa pérdida neta de bosque ni urgencia biológica; trata de igual manera pérdidas antiguas y recientes.
- A5 (10%) usa el P10 calculado a partir de cuatro NDVI trimestrales de 2025, no el percentil de todas las escenas del año. NDVI bajo no demuestra degradación; puede identificar cultivos, fenología o ecosistemas abiertos. Criterio experimental y desactivable.
- A6 (15%) favorece proximidad a bosque 2020 como aproximación espacial, no como estimación de disponibilidad de semillas o éxito. Puede entrar en tensión con A2: déficit alto y proximidad al bosque no siempre coinciden. Esa tensión es explícita y debe examinarse.

En términos de dimensiones: necesidad de recuperación (A2+A4+A5 = 50%), relevancia hidrográfica/topográfica (A1+A3 = 35%), contexto forestal favorable (A6 = 15%). Los pesos son preferencias iniciales de diseño, no coeficientes estimados ni valores publicados.

#### 7.2.2. Ejemplo hipotético reproducible

| Criterio | Valor original | Normalizado | Peso | Aporte |
|---|---:|---:|---:|---:|
| A1 | 30 m | 0,80 | 0,20 | 0,160 |
| A2 | 20% | 0,80 | 0,25 | 0,200 |
| A3 | 24% | 0,80 | 0,15 | 0,120 |
| A4 | 40% | 0,40 | 0,15 | 0,060 |
| A5 | 0,63 | 0,80 | 0,10 | 0,080 |
| A6 | 100 m | 0,80 | 0,15 | 0,120 |
| Total | | | 1,00 | **0,740** |

0,740 no significa 74% de probabilidad de éxito ni 74% de superficie restaurable.

### 7.3. Modelo B — Recuperación de la conectividad forestal

$$I_B=0.30B_1+0.20B_2+0.20B_3+0.20B_4+0.10B_5.$$

| ID | Variable fuente | Unidad | Función | Peso | Interpretación |
|---|---|---|---|---:|---|
| B1 | EP05: número de fragmentos próximos $N$ | clase | $v(N)$ | 30% | Favorece proximidad simultánea a varios parches. |
| B2 | EP04: distancia al bosque $d_f$ | m | $h(d_f;0,500)$ | 20% | Favorece proximidad a cobertura existente. |
| B3 | EP06: tamaño del menor de los dos parches elegibles más próximos $A_e$ | ha | $\min(1,\ln(1+A_e/1\text{ ha})/\ln(1001))$ | 20% | Favorece relaciones entre parches de mayor tamaño. EP06 lo calcula en 02D V0.2. |
| B4 | DF03: concentración histórica de pérdida $PF_h$ | % | $PF_h/100$ | 20% | Prioriza antecedentes de transformación del entorno. |
| B5 | TV03: NDVI P10 $V$ | adimensional | $g(V;0.60,0.75)$ | 10% | Favorece mayor condición espectral vegetal como hipótesis exploratoria. |
| | **Total** | | | **100%** | |

Estructura forestal = 70%; trayectoria histórica = 20%; condición vegetal = 10%. Esta distribución es intencional por el objetivo de reconexión, no evidencia de independencia entre los tres factores estructurales.

#### 7.3.1. B1: función categórica y restricción

| Clase EP05 | Valor | Estado con máscara base |
|---|---:|---|
| 0 | 0 | Excluido |
| 1 | 0,25 | Excluido (ampliación, no reconexión potencial) |
| 2 | 0,75 | Elegible |
| 3 (tres o más) | 1 | Elegible |

EP05 usa parches de al menos 1 ha y radio de 500 m, con conectividad de 8 vecinos en la configuración base. La valoración no lineal expresa mayor importancia del salto entre uno y dos parches. Sin embargo, al excluir 0 y 1, la variación efectiva de B1 entre candidatos es solo 0,25, por lo que su contribución diferenciadora máxima es 0,30 × 0,25 = 0,075. Se conserva la regla acordada para la V0.1 y se propone contrastar una recodificación 2 → 0, 3 → 1 como sensibilidad (cambia la escala y la compensación, no solo la estética). No se interpreta el conteo como conectividad funcional.

#### 7.3.2. B2: distancia

EP04 mide distancia al bosque de referencia, incluso a parches menores de 1 ha. B1 y B3 solo consideran parches elegibles de al menos 1 ha. Mantener EP04 conserva la propuesta acordada, pero debe documentarse esta diferencia de dominio; una variante de sensibilidad puede medir distancia solo a parches elegibles. Cercanía a un parche no prueba reconexión.

#### 7.3.3. B3: tamaño de los dos parches más próximos

Para cada píxel no forestal elegible, seleccionar dos IDs distintos según distancia euclidiana mínima a sus píxeles forestales dentro de 500 m; desempatar por ID ascendente. Sean sus áreas $A_1,A_2$ en hectáreas:

$$A_e=\min(A_1,A_2).$$

| Área menor | Valor aproximado |
|---:|---:|
| 1 ha | 0,100 |
| 10 ha | 0,347 |
| 100 ha | 0,668 |
| 500 ha | 0,900 |
| 1000 ha o más | 1,000 |

El logaritmo reduce la dominancia de áreas extremas; el mínimo favorece pares en los que ambos parches son grandes. No equivale a importancia ecológica ni demuestra que conectar parches pequeños sea menos valioso. Saturación de 1000 ha y elección del mínimo son hipótesis propias. Tambosi et al. (2014) y Rappaport et al. (2015) respaldan considerar cantidad de hábitat y configuración, no esta función particular.

**Implementación vigente:** 02D calcula EP06 y sus auxiliares sobre el contexto, con parches distintos de al menos 1 ha, radio de 500 m y desempate por ID. Exporta IDs, distancias y bandera de posible truncamiento. 03A lee EP06 en hectáreas y aplica únicamente la normalización logarítmica; no reconstruye los parches ni deriva B3 desde EP01/EP02 recortados al ROI. Sin dos vecinos válidos, EP06 es NoData, no cero. Los parches que tocan límites del contexto tienen áreas observadas potencialmente inferiores a sus áreas reales; se conserva esa advertencia y 03C permite explorar una variante sin B3.

#### 7.3.4. B4 y B5

DF03 es concentración de pérdida acumulada dentro de 500 m sobre tierra válida; representa antecedentes, no variación neta de área ni de conectividad. B5 favorece valores altos de NDVI P10, en contraste con A5. Esta es una hipótesis de contexto vegetal, no un indicador de permeabilidad, semillas ni factibilidad ecológica. Evaluar escenarios sin NDVI y con sentido alternativo. No justificar su dirección como una conclusión de la bibliografía.

#### 7.3.5. Ejemplo hipotético

| Criterio | Original | Normalizado | Peso | Aporte |
|---|---:|---:|---:|---:|
| B1 | ≥3 parches | 1 | 0,30 | 0,300 |
| B2 | 100 m | 0,80 | 0,20 | 0,160 |
| B3 | 100 ha | 0,668 | 0,20 | 0,134 |
| B4 | 40% | 0,40 | 0,20 | 0,080 |
| B5 | 0,72 | 0,80 | 0,10 | 0,080 |
| Total | | | 1 | **0,754** |

El resultado no garantiza que restaurar un píxel conecte fragmentos. Se requieren intervenciones espacialmente coherentes, verificación territorial y, para conectividad funcional, información de especies y resistencia de la matriz.

### 7.4. Máscaras de elegibilidad

$$M_k(x)=\prod_j r_{kj}(x),\qquad r_{kj}\in\{0,1\}.$$

Solo calcular $I_k$ en píxeles elegibles con datos válidos para todos los criterios activos. La máscara uint8 distingue cuatro códigos: **0 excluido, 1 elegible, 2 indeterminado dentro del ROI y 255 exterior/NoData**. La máscara física representa elegibilidad; la máscara efectiva pasa de 1 a 2 cuando falta un criterio de peso positivo. El índice float32 exporta NoData = −9999 tanto para excluidos como indeterminados y exterior, diferenciados mediante las máscaras. El valor cero del índice es válido y no equivale a exclusión.

| Condición | A | B | Razón / estado |
|---|---|---|---|
| Dentro ROI y tierra válida (`hansen_datamask == 1`) | Sí | Sí | Limitar dominio; agua excluida; máscara inválida o desconocida = indeterminado. |
| Bosque 2020 = 0, clase válida | Sí | Sí | Recuperación de cobertura respecto de línea base; no evaluar bosque de referencia. |
| Distancia cauce ≤150 m | Sí | No | Delimitar ámbito ribereño. |
| EP05 ≥2 | No | Sí | Reconexión potencial entre parches diferenciados. |
| Datos válidos de factores de peso positivo | Sí | Sí | Sin imputaciones ni renormalización espacial automática. |
| Infraestructura, áreas urbanas | Sin restricción específica | Sin restricción específica | Las coberturas seleccionadas describen estas clases después del cálculo; no añaden exclusiones. |
| Humedales y ecosistemas naturalmente abiertos | Sin restricción específica | Sin restricción específica | Revisar pertinencia de la intervención; una prioridad alta no recomienda convertirlos a bosque. |
| Tenencia, costos y aceptación | No evaluados | No evaluados | La viabilidad social, jurídica y económica requiere información adicional. |

Si existe una exclusión conocida, prevalece sobre ausencia de un criterio innecesario; si ninguna exclusión es conocida pero falta una restricción, registrar indeterminado. Mantener máscara de elegibilidad física separada de cobertura efectiva de evaluación. Reportar exclusiones por razón y combinaciones (las áreas por motivo pueden solaparse).

Algunos avisos heredados del reporte señalan la ausencia de restricciones por usos incompatibles. Describen el alcance de la máscara original, incluso cuando se ha seleccionado una capa temática para interpretación. Esa capa no modifica la elegibilidad.

**Advertencia temporal:** bosque 2020 no equivale a cobertura actual. Se pueden excluir áreas deforestadas después de 2020 e incluir áreas regeneradas. No actualizar automáticamente restando Hansen. Esta es una evaluación preliminar de prioridades sobre la línea base 2020 con información contextual 2001–2025 y NDVI 2025.

### 7.5. Variables no ponderadas directamente

| Producto | Rol | Razón |
|---|---|---|
| DF01, DF02 | Contexto histórico | Año de pérdida y serie territorial no son factores independientes. |
| DF03 en A / CH05 histórica en B | Alternativa / contexto | Evitar doble contabilización; A usa pérdida restringida a franja. |
| DF04, DF05, DF06, DF07 si disponible | Contexto y escenarios opcionales | Actividad reciente, persistencia, hotspots y transiciones aportan diagnóstico; comparten información con pérdidas acumuladas. Hotspots son nominales, no ordinales. |
| TV01 en B | Contexto | Sin relación de valoración universal con reconexión. |
| TV02 TPI | Contexto | Falta una hipótesis de preferencia clara. |
| TV04 | Contexto | Cruza pendiente y NDVI, duplicaría factores. |
| CH01 | Contexto | No hay justificación universal para favorecer cauces de mayor orden. |
| CH02/CH03 en B | Contexto | No imponer el objetivo ribereño al modelo de conectividad. |
| CH03 en A | Restricción | Derivado de CH02, no otro factor ponderado. |
| CH04 en B, CH05 reciente | Contexto | Condición ribereña y presiones recientes. |
| EP01, EP02 | Derivación B3 / contexto | Identificadores no ordinales; tamaño original solo definido para bosque. |
| EP03 | Contexto | Morfología forestal de referencia, no valoración directa de píxeles no forestales. |
| EP05 en A | Contexto | No introducir redundancia adicional con proximidad forestal sin una hipótesis específica. |

Las clases originales, grupos de usos/coberturas y contexto forestal complementario tampoco se ponderan: caracterizan el ROI en 02A y las prioridades B en 03B. No sustituyen EP01–EP06 ni actualizan el bosque 2020.

No ponderar todo el banco no significa descartarlo; conservar productos como capas de diagnóstico e interpretación.


### 7.6. Diagnóstico, clasificación y ejemplo territorial

El 03A guarda máscaras físicas y finales, criterios normalizados, contribuciones $w_i f_i$, índices continuos, clases, matrices de Spearman y reportes. Un peso cero elimina el requisito de dato de ese criterio. Las superficies de los estados se contabilizan separadamente; los motivos de exclusión por bits pueden solaparse y no se suman como si fueran mutuamente excluyentes. La ausencia de EP05 sobre bosque o agua puede aparecer como restricción sin dato en el reporte de motivos sin significar una falta de información en candidatos.

| Clase | Intervalo de prioridad |
|---|---|
| Muy baja | [0, 0.2) |
| Baja | [0.2, 0.4) |
| Media | [0.4, 0.6) |
| Alta | [0.6, 0.8) |
| Muy alta | [0.8, 1] |

Los intervalos fijos permiten comparar escenarios del mismo objetivo. La clase alta no representa un umbral de éxito ecológico. La superficie cartográfica de una clase es $0.09\sum_x\mathbf 1[I(x)\in clase]$ ha. Los diagnósticos se calculan sobre píxeles evaluados; Spearman es la correlación de Pearson de los rangos (con rangos medios para empates). Se usa una muestra de hasta 30.000 píxeles con semilla 2026. No se interpreta como prueba de independencia, ni como inferencia con observaciones independientes debido a autocorrelación espacial.

Ejemplo territorial conservado de la documentación anterior (capturas de resultados 03A, rotuladas Río Plátano; no recalculado en este manual). No se utiliza para demostrar identidad con la delimitación de Culmí ni como verificación de los otros ROI:

| Magnitud | A | B |
|---|---:|---:|
| ROI (ha) | 197.421,57 | 197.421,57 |
| Superficie efectivamente evaluada (ha) | 15.592,23 | 46.685,34 |
| Prioridad alta y muy alta (ha) | 6.740,01 | 26.491,41 |
| Prioridad muy alta (ha) | 454,77 | 386,73 |

A2 y A6 muestran $\rho\approx-0.845$: tensión entre necesidad y contexto forestal. En B, las correlaciones reportadas entre criterios fueron menores a 0,15 en valor absoluto. No son evidencia de independencia ni validación de los pesos. El criterio B1 aporta entre 0,225 y 0,30 dentro de la máscara base, por lo que su rango ponderado es 0,075 aunque su peso nominal sea 30%. Los histogramas muestran saturaciones del NDVI y de la pendiente: motivan experimentos, no correcciones automáticas. No se deben comparar directamente las hectáreas A y B como si midieran el mismo fenómeno.

## 8. Nivel 03B — Visualización e interpretación de áreas prioritarias

La finalidad es pasar del resultado ráster a una lectura territorial comprensible; no construir otro modelo. Se recupera la ejecución del 03A, se comprueba la cuadrícula y se mantiene la simbología de prioridad con tonos cálidos, bosque verde, cauces azules y estados excluido e indeterminado diferenciados. Se generan mapas generales y focalizados, localización de candidatos, fichas PNG, GeoPackage y visores HTML independientes. La vista regional puede reducir resolución de pantalla; la cuantificación y los datos fuente conservan 30 m.

### 8.1. Modelo A: sectores ribereños sin hexágonos

Se etiquetan componentes de ocho vecinos de los píxeles de clases 4 y 5. Para cada componente $G_j$, $S_j=0.09|G_j|$ ha y $\bar I_j=\sum_{x\in G_j}I_A(x)/|G_j|$. Se ordenan por superficie descendente, índice medio descendente e ID ascendente. Se muestran hasta cinco candidatos. La contigüidad diagonal puede generar agrupaciones que no corresponden a un tramo hidrológico funcional; no se impone separación entre candidatos ni mínimo de superficie. Las franjas lineales se interpretan en su escala original.

### 8.2. Modelo B: dos escalas complementarias

El mapa original de prioridad a 30 m es el producto principal. La malla hexagonal solo orienta la búsqueda de sectores; no crea un índice de restauración adicional. Para un hexágono regular de área nominal $H$ ha y lado $a$ m:

$$a=\sqrt{\frac{10000H}{3\sqrt3/2}},\qquad d_{caras}=\sqrt3a.$$

Para $H=100$ ha, el lado es aproximadamente 620 m. Se asigna cada píxel por su centro y se calcula:

$$C_h=100\frac{N_h(I_B\ge0.60,\ evaluado)}{N_h(ROI)}.$$

El numerador representa área de prioridad alta y muy alta y el denominador toda el área del ROI dentro de la unidad, incluida la superficie excluida e indeterminada. No equivale al porcentaje respecto a píxeles evaluados. Un hexágono sin evaluación se distingue gráficamente. Se marcan como parciales los de cobertura ROI inferior al 95% nominal; para fichas se excluyen aquellos con menos del 50% nominal y aquellos sin superficie prioritaria. Se ordenan por concentración descendente, hectáreas prioritarias descendentes e ID ascendente. Se seleccionan hasta cinco. No se recomienda restaurar el hexágono completo.

La elección de 100 ha es exploratoria; tamaño y origen de la cuadrícula pueden cambiar patrones (problema de unidad espacial modificable, MAUP). Comparar 500 ha si interesa un nivel de síntesis mayor. Los hexágonos de Rappaport tenían otro propósito (unidad de análisis ecológico); no se traslada su escala de 5.000 ha.

### 8.3. Fichas: explicar un sitio

Para cada criterio se muestra el aporte medio sobre píxeles prioritarios del sitio $G$:

$$\bar c_i=\frac{1}{|G|}\sum_{x\in G}w_i f_i(x),\qquad \sum_i\bar c_i=\bar I_G.$$

La ficha debe interpretarse como explicación aritmética de la valoración, no causalidad ecológica. Para B el promedio de la ficha corresponde a los píxeles prioritarios internos, no al hexágono completo. Los sitios seleccionados no son un ranking de viabilidad. Los visores ligeros permiten explorar el entorno sin recalcular; las capas de fondo no sustituyen comprobación de uso actual.

### 8.4. Cruce descriptivo de B con usos y coberturas

Se superponen los píxeles B de clases **4 y 5** con la capa seleccionada en 01. Se generan tablas por clase original y por grupo común, mapa de prioridad por grupo y composición de los sitios ya seleccionados. El cruce conserva índices, máscaras, clases, geometrías y orden de candidatos.

Para cada uso u:

- `pct_total_priority = 100 × área prioritaria B del uso u / área prioritaria B total`.
- `pct_priority_within_use_roi = 100 × área prioritaria B del uso u / área total del uso u dentro del ROI`.

El segundo denominador incluye todo ese uso en el ROI, no solamente su superficie evaluada. Las tablas también reportan superficies evaluadas, excluidas e indeterminadas por uso. Un denominador nulo no produce un porcentaje interpretable. Los porcentajes de un sitio se calculan sobre **sus píxeles prioritarios**, no sobre el hexágono completo; la composición no reordena los candidatos.

La suma de hectáreas por clase y por grupo debe coincidir con toda la prioridad B, incluyendo **sin información de cobertura** y **clases sin correspondencia**. Los códigos del mapa por grupo son 0 para clase sin correspondencia, 254 para prioridad sin dato temático y 255 fuera de prioridad; no deben confundirse con los estados de elegibilidad de 03A. Una zona sin datos temáticos conserva su prioridad y queda señalada como desconocida.

La pregunta es «¿cuánta prioridad se localiza en estos usos?». La respuesta no demuestra que un cultivo sea degradado, que todo pasto deba convertirse en bosque ni qué práctica conviene implementar. Las etiquetas conservan el detalle y las limitaciones de la fuente elegida.

## 9. Nivel 03C — Sensibilidad optativa

El 03C se ejecuta desde 03A, no desde 03B. Por defecto selecciona A y dos alternativas de pesos; puede seleccionarse B o ambos, siempre por separado. Comprueba reproducción del índice base con tolerancia $10^{-6}$. La modalidad avanzada cambia una función o excluye un criterio por vez. No se varían restricciones físicas ni radios. El procesamiento por bloques 512 × 512 reduce memoria.

| Modelo | Base | Alternativa 1 | Alternativa 2 |
|---|---|---|---|
| A (A1–A6, %) | 20,25,15,15,10,15 | 20,35,15,15,10,5 | 20,15,15,15,10,25 |
| B (B1–B5, %) | 30,20,20,20,10 | 30,25,30,10,5 | 20,15,15,40,10 |

Pruebas avanzadas: A y B sin NDVI; límites NDVI 0.45–0.85; A pendiente saturada en 45% y 60%; B sin tamaño del parche, saturación del tamaño a 100 y 500 ha, recodificación B1 (2→0, 3→1). Al excluir criterio $j$, $w'_i=w_i/(1-w_j)$ para $i\ne j$. Se reportan cambios de dominio por criterios faltantes.

Sobre píxeles evaluados comunes $V$, diferencia $\Delta_s(x)=I_s(x)-I_0(x)$ y diferencia absoluta media $D_s=|V|^{-1}\sum_{x\in V}|\Delta_s(x)|$. No es error de predicción. Para conjuntos altos $H_0,H_s$ restringidos a $V$, $J=|H_0\cap H_s|/|H_0\cup H_s|$ (indefinido si la unión está vacía). Superficies ganadas y perdidas se reportan por separado; no confundir con entradas y salidas del dominio evaluable.

Estabilidad de pesos: $F(x)=\sum_{s=0}^2\mathbf1[I_s(x)\ge0.60]$ en píxeles evaluados en los tres escenarios. Valores 0,1,2,3 indican frecuencia de prioridad alta, no probabilidad. Rango $R(x)=\max_s I_s(x)-\min_s I_s(x)$. La estabilidad principal no mezcla los experimentos de normalización. No seleccionar automáticamente el escenario con más hectáreas altas.

## 10. Influencia bibliográfica: qué adoptamos y qué no

| Referencia | Aporte al diseño | Límite de la transferencia |
|---|---|---|
| Flores y Jiménez / GIZ-FDV (2021), pp. 257–273, especialmente 272–273 | Antecedente regional de índices por práctica y álgebra de mapas. En bosque de galería combina cuatro subíndices: vegetación y distancia a ríos con coeficiente 2, pendiente y bosque con 1; después normaliza. | Nuestro A incluye historia de pérdida y otras reglas de vecindad; normaliza antes de integrar con pesos que suman uno. No reproduce IRBG ni calcula los servicios ecosistémicos de la guía. |
| UICN y WRI (2014), ROAM, pp. 42, 74, 106–108 | Definición contextual de criterios, opciones de restauración y discusión de resultados con actores. | El ejercicio geoespacial es un insumo parcial; no realiza evaluación económica, carbono, financiamiento ni preparación institucional integral. |
| Rappaport et al. (2015), pp. 590–601 | Considerar estructura del paisaje, historia de transformación, urgencia, factibilidad e importancia regional. Hexágonos de 5.000 ha definidos en función del contexto y especies. | No calculamos sus métricas de conectividad funcional, resiliencia o deuda de extinción. Los hexágonos B agregan un índice ya calculado, no son paisajes focales ecológicos. |
| Tambosi et al. (2014) | Cantidad de hábitat y conectividad como condicionantes de restauración a escala de paisaje. | No implementamos sus categorías de resiliencia ni umbrales ecológicos. |
| Malczewski (2000, 2006) | WLC, funciones de valor, pesos, restricciones y decisiones compensatorias. | No fundamenta los pesos particulares ni las preferencias elegidas. |
| Sweeney y Newbold (2014) | Relevancia ecológica de franjas forestales ribereñas; ancho depende de funciones. | No sustenta automáticamente 150 m ni define la legislación de Honduras. |
| Hansen et al. (2013), Vancutsem et al. (2021), Tucker (1979) | Bases de observación de pérdidas, trayectorias y respuesta espectral vegetal. | No identifican por sí solos degradación, causas o viabilidad. |
| McGarigal y Marks (1995), Vogt et al. (2007), Taylor et al. (1993) | Composición/configuración, patrones morfológicos y distinción estructural/funcional. | EP05 y EP06 son reglas propias; no son indicadores publicados con esos parámetros. |

En Rappaport et al., el indicador de urgencia combina cambios estandarizados en cantidad de hábitat y probabilidad de conectividad (PC): $UI=-Z(\Delta HA)-Z(\Delta PC)$. La factibilidad utiliza categorías de resiliencia, y la importancia regional utiliza componentes de flujo y conexión del IIC. No se trasladan estos indicadores a nuestra WLC: DF03/CH05 representan historia de pérdida, EP04–06 representan geometría, y el NDVI es una preferencia exploratoria. La tensión A2–A6 permite discutir necesidad y condiciones facilitadoras, sin identificar la factibilidad de Rappaport con la nuestra.

## 11. Actividad posterior inspirada en ROAM: del mapa a una intervención discutible

**Nombre:** Mesa territorial de interpretación y revisión de prioridades.  
**Duración sugerida:** 70–80 minutos, al cierre presencial.  
**Propósito:** convertir la lectura de mapas en hipótesis de intervención, identificar condiciones habilitantes, obstáculos e información pendiente. No requiere programar, sumar nuevos índices ni ejecutar 03C.

### 11.1. Fundamentación

ROAM, edición española, pp. 106–108, propone que la discusión de validación se centre menos en la técnica y más en la pertinencia y factibilidad de los resultados, sus implicaciones normativas e institucionales, brechas y pasos siguientes. La tabla 24 pide examinar si las intervenciones son prioridades reales, si su distribución espacial tiene sentido, cómo se alinean con programas existentes y quién asume costos y beneficios. La actividad siguiente adapta esos principios a una sesión corta de formación. No es una validación ROAM formal: los participantes pueden no representar a todos los actores ni disponer de datos de costos y tenencia.

### 11.2. Preparación del facilitador

Preparar mapas 03B por objetivo, fichas de candidatos, mapa base actual si disponible, una plantilla por grupo y papel/rotuladores o QGIS. Si no se cuenta con información sobre uso del suelo, tenencia, territorios comunitarios o normas, identificar explícitamente esa ausencia. Evitar que los grupos inventen datos de campo. Trabajar en equipos de 3–5; cada grupo selecciona A o B, sin combinar sus índices. Elegir dos sitios candidatos, preferentemente uno que parezca claro y otro que genere dudas; opcionalmente un sitio de menor prioridad para discutir omisiones.

### 11.3. Secuencia de trabajo

| Tiempo | Dinámica | Producto |
|---:|---|---|
| 10 min | Lectura del mapa: localizar sitios, explicar criterio y límites; identificar qué muestra y qué no muestra. | Dos sitios marcados. |
| 15 min | Contraste territorial: revisar cobertura, cauces, parches, evidencia visual y conocimiento local. ¿El resultado parece razonable? ¿Qué podría contradecirlo? | Anotaciones de evidencia, dudas y posibles omisiones. |
| 15 min | Proponer intervenciones según el objetivo, sin asumir que plantar es la única opción. | Una alternativa principal y otra posible por sitio. |
| 15 min | Simular una mesa de actores: quién decide, quién asume costos, quién recibe beneficios, qué derechos y permisos deben respetarse, qué barreras existen. | Matriz cualitativa de condiciones y actores faltantes. |
| 15 min | Presentar un sitio por grupo en 3 minutos y discutir discrepancias entre prioridad biofísica y posibilidad de acción. | Decisión preliminar argumentada y siguiente paso. |
| 5 min | Cierre: registrar mejoras al mapa y plan de uso. | Lista de verificaciones y responsables por confirmar. |

### 11.4. Plantilla para completar (una por sitio)

| Campo | Respuesta del grupo |
|---|---|
| Objetivo y código de sitio | |
| Prioridad e indicadores que la explican | |
| Evidencia observable y fuente/fecha | |
| ¿Qué condición territorial falta verificar? | |
| Intervención sugerida y justificación | |
| Alternativa si la primera no es pertinente | |
| Actores titulares de derechos / personas afectadas | |
| Beneficios previstos y para quién | |
| Costos, barreras y riesgos posibles | |
| Condiciones habilitantes y datos faltantes | |
| Decisión preliminar y razón | |
| Próxima acción, responsable por confirmar y evidencia requerida | |

Usar estados cualitativos **confirmado / plausible / desconocido / contradictorio** para la evidencia. No sumar estados ni convertirlos en un nuevo índice. Para decisiones: **explorar acción temprana** (solo si existe evidencia preliminar favorable), **verificar antes de decidir**, **resolver barreras o concertar**, **reconsiderar intervención** (p. ej., ecosistema naturalmente abierto). Ningún estado autoriza automáticamente actuar.

### 11.5. Ejemplo hipotético de discusión

A-01 presenta prioridad alta por déficit ribereño y pérdida histórica. La imagen actual sugiere pastura, pero no se dispone de tenencia, acuerdos ni verificación de campo. El grupo propone evaluar regeneración natural asistida y exclusión de ganado con propietarios, no establecer plantación inmediatamente. Si se descubre que es humedal natural, se reevalúa la acción. Resultado: **verificar antes de decidir**; solicitar visita conjunta, cartografía de uso y consulta de derechos. El índice no cambia por esta discusión; cambia la recomendación preliminar.

B-01 presenta alta concentración de prioridad en un hexágono, pero los parches pueden estar en el mismo lado de una barrera. El grupo consulta la resolución original, identifica posibles trayectorias y propone estudiar una franja de regeneración o sistemas agroforestales compatibles. Resultado: **explorar conectividad y barreras**, sin afirmar que existe un corredor funcional. Se necesitan cobertura reciente, usos, actores, derechos y objetivos de conectividad.

### 11.6. Preguntas de cierre

- ¿Qué lugar recomendarían estudiar primero y por qué? ¿Cambiaría la recomendación si hubiese restricciones sociales o jurídicas?
- ¿Qué evidencia haría reconsiderar una prioridad alta? ¿Qué lugares de menor prioridad pudieron quedar omitidos?
- ¿Qué diferencia existe entre recuperar cobertura, restaurar funcionalidad y mejorar condiciones de vida?
- ¿Quién debería participar en una validación real? ¿A quién no estamos escuchando?
- ¿Qué capas, criterios o supuestos mejorarían el próximo ciclo? ¿Qué información no puede proporcionar un satélite?
- ¿Qué decisión concreta puede apoyar el producto en su institución y qué decisión no puede apoyar todavía?

### 11.7. Producto final: ficha de plan de uso

| Elemento | Pregunta |
|---|---|
| Usuario institucional | ¿Quién usaría el producto y con qué mandato? |
| Decisión | ¿Qué proceso o decisión concreta apoyará? |
| Producto | ¿Mapa, ficha, visor, capa o informe? |
| Verificación | ¿Qué fuentes locales o visitas son indispensables? |
| Participación | ¿Quiénes deben participar y cómo se respetan derechos y acuerdos? |
| Mantenimiento | ¿Quién actualiza los insumos, cada cuánto y cómo registra cambios? |
| Indicador de uso | ¿Cómo sabremos si se utilizó para una decisión? |

Ejemplo de indicador de uso: número de sitios revisados con actores locales y evidencia documentada, no número de hectáreas supuestamente restauradas a partir del mapa.

### 11.8. Diseñar el modelo C a partir del aprendizaje de A/B

C queda como actividad de diseño de una priorización agroforestal, sin tercer índice calculado. Puede desarrollarse en una sesión adicional o integrarse en la mesa territorial ajustando su tiempo. A/B permiten discutir cómo cambian los resultados al formular otro objetivo, qué áreas agrícolas quedan fuera de B y qué información haría falta para evaluarlas.

Cada grupo elabora una matriz preliminar con estas columnas:

| Elemento | Especificación a discutir |
|---|---|
| Objetivo y población territorial | ¿Qué beneficio se busca, en cuáles sistemas productivos y para quién? |
| Elegibilidad | ¿Qué áreas podrían evaluarse y qué restricciones requieren evidencia? |
| Variable propuesta | ¿Qué mide, en qué unidad y a qué escala espacial y temporal? |
| Rol y preferencia | ¿Es criterio, restricción o contexto? ¿Por qué favorecer valores altos, bajos o intermedios? |
| Redundancia | ¿Duplica información ya representada por otra variable? |
| Fuente y vacíos | ¿Existe un insumo accesible? ¿Qué significan su leyenda y sus datos faltantes? |
| Contraejemplo y verificación | ¿Dónde podría fallar la regla y qué evidencia la haría reconsiderar? |

Pueden discutirse sistemas productivos, prácticas existentes, erosión observada, biodiversidad, barreras, tenencia, costos y aceptación como hipótesis por precisar. Proponer una variable no obliga a incorporarla al código. No se añaden SoilGrids, copas ni hidrografía adicional en esta etapa, ni se fijan pesos finales sin una formulación defendible. El producto es una especificación argumentada y una lista de brechas, no una recomendación agroforestal automática. **03C sigue siendo exclusivamente sensibilidad de A/B.**

## 12. Plan docente, control de calidad y límites

### 12.1. Organización del taller

Sesión virtual (2–3 horas): objetivos, diferencia entre datos e indicadores, lectura de mapas, fundamentos de priorización y comprobación del entorno. Jornada presencial: usar datos preparados como respaldo; dedicar más tiempo a interpretar que a descargar. Distribución orientativa de 390 minutos efectivos: 40 repaso y datos, 90 caracterización, 90 multicriterio, 65 visualización, 75 mesa ROAM, 30 cierre y planes de uso. Descansos aparte. 03C se entrega como profundización optativa, sin exigir métricas de sensibilidad a todos.

### 12.2. Puntos críticos de control

| Etapa | Control |
|---|---|
| 01 | CRS métrico, geometría válida, extensión y contexto, cobertura, fechas, NoData, resolución común y persistencia del almacenamiento. |
| 02 | Denominadores válidos, dominios de indicadores, radios compatibles, efectos de borde, parches truncados y consistencia temporal. |
| 03A | Identificar ejecución de origen, pesos no negativos que suman uno, máscaras, rango 0–1, aportes y suma, cortes fijos y cierre de áreas. |
| 03B | Conservar índice y candidatos originales; verificar suma de áreas hexagonales y cierre del cruce por usos, incluyendo vacíos y clases sin correspondencia; indicar denominadores y fuente/fecha. |
| 03C | Reproducción de base, dominio común, cambios de elegibilidad por dato faltante y escenarios independientes. |
| Discusión | Distinguir observación, inferencia y supuesto; registrar incertidumbres y actores faltantes. |

### 12.3. Reproducibilidad y almacenamiento

Estructura `workspace_restauracion/<país>/<roi>/<grid_id>/` con `roi`, `grid`, `config`, `raw`, `processed`, `indicators`, `priority`, `reports`. Guardar configuraciones, `run_id`, catálogos, control de calidad, manifest de archivos y versiones del código. En CDSE, utilizar almacenamiento persistente (`mystorage`) o una copia externa verificada; el 01 crea el workspace bajo la raíz de ejecución, por lo que se debe comprobar la ubicación antes de descargar. Si el proyecto se mueve a `mystorage`, fijar la ruta `PROYECTO` explícitamente cuando el descubrimiento automático no lo encuentre. Evitar reiniciar kernel antes de guardar y verificar resultados. No se presupone que una ejecución previa esté disponible.

### 12.4. Limitaciones transversales y mejoras futuras

El bosque corresponde a 2020; las pérdidas llegan a 2025 y el NDVI a 2025. Esta combinación no es un mapa sincronizado de condición actual. No se validó de forma independiente la exactitud de cada capa ni se calculó área corregida por error. Las cartografías de usos/coberturas incorporadas tienen fechas, leyendas y detalle diferentes; no permiten confirmar por sí solas la condición actual ni la aptitud de una práctica. Persisten vacíos sobre ecosistemas abiertos, tenencia, costos, prácticas y normativa que impiden declarar viabilidad. La red global puede omitir cauces pequeños. El relieve y el NDVI son proxies, no medidas directas de erosión o degradación. No se modela conectividad funcional, ni se optimiza un presupuesto. La elección de ventanas, franjas y pesos condiciona los patrones; 03C cubre solo parte de esa incertidumbre. La discusión participativa no equivale a consentimiento ni consulta formal. La integración se verificó localmente con 16 pruebas unitarias, comparación numérica sintética, controles sobre cuatro fuentes reales y ejecución de verificadores desde un paquete extraído limpio, incluido WorldCover sin caché de descarga. Estas verificaciones computacionales no son validación ecológica ni una nueva ejecución integral con datos reales en CDSE; esa comprobación del flujo actualizado sigue pendiente. El antecedente de Culmí comunicado por el usuario se mantiene sin exigir repetir pilotos para documentar estos cambios.

**Mensaje de cierre para la clase:** la priorización espacial no decide por los actores; estructura evidencia para que una decisión territorial pueda ser explicada, contrastada, revisada y mejorada.

## 13. Referencias bibliográficas y fuentes

Las referencias bibliográficas se conservan como repertorio de estudio; comprobar metadatos editoriales y listas completas de autores antes de una publicación formal.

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

### 13.1. Documentación de fuentes de datos

- **[D1]** Copernicus DEM. https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM
- **[D2]** European Commission, Joint Research Centre. (2026). *Global map of forest cover 2020 — version 4* [Dataset]. https://doi.org/10.2905/JRC.3KATEH8 ; https://forobs.jrc.ec.europa.eu/GFC
- **[D3]** University of Maryland, Global Forest Change. https://glad.earthengine.app/view/global-forest-change ; catálogo v1.13: https://developers.google.com/earth-engine/datasets/catalog/UMD_hansen_global_forest_change_2025_v1_13
- **[D4]** JRC Tropical Moist Forest. https://forobs.jrc.ec.europa.eu/TMF
- **[D5]** Copernicus Sentinel-2 Quarterly Mosaics: https://documentation.dataspace.copernicus.eu/Data/SentinelMissions/Sentinel2.html ; copia utilizada: https://source.coop/tge-labs/sentinel-2-quarterly-cloudless-mosaics
- **[D6]** HydroSHEDS, HydroRIVERS y HydroBASINS. https://www.hydrosheds.org/products/hydrorivers ; https://www.hydrosheds.org/products/hydrobasins


- Malczewski, J. (2000). On the use of weighted linear combination method in GIS: Common and best practice approaches. *Transactions in GIS, 4*(1), 5–22. https://doi.org/10.1111/1467-9671.00035
- Rappaport, D. I., Tambosi, L. R., & Metzger, J. P. (2015). A landscape triage approach: Combining spatial and temporal dynamics to prioritize restoration and conservation. *Journal of Applied Ecology, 52*(3), 590–601. https://doi.org/10.1111/1365-2664.12405
- Tambosi, L. R., Martensen, A. C., Ribeiro, M. C., & Metzger, J. P. (2014). A framework to optimize biodiversity restoration efforts based on habitat amount and landscape connectivity. *Restoration Ecology, 22*(2), 169–177. https://doi.org/10.1111/rec.12049
