# Código 01 — Configuración territorial y datos base (V0.8)

**Ejercicio de priorización espacial para la restauración del paisaje forestal en Centroamérica**

## 1. Lugar dentro del flujo general

El Código 01 establece la infraestructura geoespacial del ejercicio. Su propósito es definir el territorio, recuperar y armonizar los datos base, verificar su calidad y dejarlos disponibles para construir indicadores. Todavía no identifica áreas prioritarias ni prescribe intervenciones.

```mermaid
flowchart LR
    A["01 · Territorio y datos base"] --> B["02 · Indicadores espaciales"]
    B --> C["03 · Priorización multicriterio"]
    C --> D["Interpretación y planes de uso"]
```

## 2. ¿Qué logramos?

- Selección dinámica del país y área de interés (ROI) desde un catálogo regional, con opción de incorporar geometrías propias.
- Validación de geometrías y CRS; definición de una cuadrícula maestra métrica, de 30 m por defecto, y un contexto territorial de 5 km alrededor del ROI.
- Generación de máscaras independientes para el ROI y el contexto. El contexto permite incorporar procesos que trascienden los límites del territorio; los resultados finales se reportarán dentro del ROI.
- Selección y recuperación de fuentes globales, nacionales, regionales o propias, según disponibilidad y compatibilidad.
- Armonización de los rásteres a una misma proyección, extensión, resolución y alineamiento; recorte y reproyección de los vectores.
- Visualizaciones individuales e integrales, controles de calidad y registro de fuentes, configuración y resultados.
- Sustitución del procesamiento multitemporal de escenas Sentinel-2 mediante openEO por mosaicos trimestrales previamente elaborados, con lectura COG por ventanas, paralelismo y caché.

## 3. Insumos y aporte a la siguiente etapa

| Insumo / fuente predeterminada | Producto preparado | Aporte previsto al Código 02 |
|---|---|---|
| Copernicus DEM GLO-30 (DSM) | `dem.tif` | Derivar pendiente y caracterizar la susceptibilidad topográfica. |
| JRC Global Forest Cover 2020 V4 | `forest_2020.tif` | Establecer el bosque de referencia; delimitar áreas forestales iniciales y analizar fragmentación y déficit de bosque. |
| Hansen Global Forest Change v1.13 (2001–2025) | `forest_loss_year.tif`, `hansen_datamask.tif` | Identificar pérdida de cobertura arbórea posterior a 2020 y distinguir zonas sin información. |
| JRC Tropical Moist Forest (TMF), transición 2025 | `tmf_transition.tif` | Complementar la interpretación de la dinámica del bosque húmedo tropical mediante sus clases originales de transición. |
| Sentinel-2 L3 Quarterly Cloudless Mosaics, 2025 | Cuatro mosaicos B04/B08, cuatro NDVI trimestrales, `ndvi_p10.tif`, `ndvi_valid_quarters.tif` | Aproximar condiciones de bajo vigor vegetal y verificar la disponibilidad temporal del insumo; combinar con pendiente. |
| HydroRIVERS v1.0 | `rivers.gpkg` | Derivar proximidad a cauces y franjas ribereñas para evaluar oportunidades de restauración. |
| HydroBASINS, nivel 8 | `basins.gpkg` | Organizar análisis y estadísticas zonales por unidades hidrográficas. |
| Geometrías y máscaras del territorio | `roi_validado.gpkg`, `roi_contexto.gpkg`, `roi_mask.tif`, `context_mask.tif` | Delimitar el procesamiento, controlar efectos de borde y restringir el reporte final al ROI. |

### Componente espectral

Se recuperan las bandas roja (B04) e infrarroja cercana (B08) de cuatro mosaicos trimestrales de Copernicus, mediante la copia pública de Taylor Geospatial en Source Cooperative. Se armonizan a la cuadrícula y se calcula por separado el NDVI de cada trimestre y el P10 por píxel.

Con cuatro valores válidos ordenados, el P10 lineal equivale a `0.7 × mínimo + 0.3 × segundo menor`. Por defecto se requieren cuatro trimestres válidos y una cobertura mínima del 95 % del ROI para superar el control obligatorio. Este P10 es de **NDVI trimestral**, no de todas las observaciones individuales del año.

## 4. Resultados de la prueba piloto: Río Plátano, Honduras

Resultados registrados en las salidas del notebook V0.8 adjunto:

| Control | Resultado |
|---|---:|
| Superficie vectorial del ROI | 197 421,45 ha |
| Superficie del contexto | 370 884,76 ha |
| Resolución de trabajo | 30 m |
| Celdas dentro del ROI | 2 193 573 |
| Celdas dentro del contexto | 4 120 909 |
| Diferencia de área vector–ráster | 0,000061 % |
| Cobertura del ROI con suficientes trimestres válidos | 99,67 % |
| Control obligatorio del NDVI | Superado |

Los cuatro mosaicos se recuperaron en 520,5 s (8 min 40,5 s), sumando los tiempos registrados por trimestre. Frente a los 1 060,6 s reportados durante la prueba V0.7, representa una reducción aproximada del 51 %. Es una comparación de ejecuciones observadas, no un ensayo controlado de rendimiento.

El control integral registra seis insumos aprobados (DEM, bosque, Hansen, TMF, ríos y cuencas) y el NDVI en estado `revisar`, pese a superar su control obligatorio específico. Esto es compatible con criterios diferentes: el control general ráster exige cobertura completa del contexto para aprobar, mientras el control espectral específico exige al menos 95 % del ROI con suficientes trimestres. Conviene consultar `ndvi.json` para confirmar el detalle antes de utilizarlo.

## 5. Transición al Código 02: construcción de indicadores

La siguiente etapa utilizará los productos armonizados, sin necesidad de recuperar nuevamente los datos. La propuesta metodológica de indicadores es:

| Indicador propuesto | Insumos principales | Operación prevista / sentido |
|---|---|---|
| I01. Dinámica forestal | Bosque 2020, Hansen, TMF | Identificar pérdida posterior a 2020 y aproximar el bosque remanente; caracterizar áreas de transformación. |
| I02. Susceptibilidad topo-vegetal | DEM, NDVI P10 | Derivar pendiente y combinarla con una medida normalizada de bajo vigor vegetal. |
| I03. Oportunidad de restauración ribereña | Ríos, bosque 2020, pérdida arbórea | Delimitar franjas de influencia y evaluar déficit forestal asociado a cauces. |
| I04. Conectividad estructural | Bosque de referencia, pérdida arbórea, contexto | Analizar parches, separación y oportunidades de conexión del bosque remanente estimado. |

HydroBASINS facilitará la agregación territorial de los indicadores y, posteriormente, de las superficies priorizadas.

El Código 02 deberá definir reglas, escalas, normalización, dirección de cada indicador, tratamiento de NoData y exclusiones. El Código 03 combinará los indicadores mediante criterios y ponderaciones explícitos para explorar escenarios de agua, conectividad e integrado y discutir alternativas de intervención (restauración ribereña, regeneración natural asistida y mosaicos productivos). Estas son etapas propuestas del flujo general, no resultados ya generados por el Código 01.

## 6. Productos de enlace y trazabilidad

El espacio de trabajo se organiza por país, ROI e identificador de cuadrícula:

```text
workspace_restauracion/<país>/<roi>/<grid_id>/
├── roi/          # Geometrías originales y validadas
├── grid/         # Máscaras de ROI y contexto
├── config/       # project_config.yaml y datasets_selection.json
├── raw/          # Fuentes, mosaicos y caché
├── processed/    # Insumos armonizados para el Código 02
├── reports/      # Mapas, controles y tiempos
├── indicators/   # Destino previsto del Código 02
└── priority/     # Destino previsto del Código 03
```

Para iniciar el Código 02 se debe recuperar `config/project_config.yaml`, las máscaras y los productos de `processed/`, y revisar `reports/control_integral.json` y los reportes individuales. La existencia de un archivo no garantiza que corresponda a una ejecución válida.

## 7. Alcances y precauciones

- La pérdida de cobertura arbórea de Hansen no equivale automáticamente a deforestación. Restarla del bosque de referencia permite aproximar remanentes, pero no representa ganancias, regeneración ni un mapa actualizado validado.
- TMF es específico del bosque húmedo tropical. El NDVI bajo no prueba degradación ni susceptibilidad a erosión por sí solo; puede reflejar estacionalidad, agua o ecosistemas naturalmente abiertos.
- HydroRIVERS puede omitir cauces menores; HydroBASINS nivel 8 es una escala inicial de reporte. El DEM es un modelo de superficie.
- Antes de priorizar se deben definir exclusiones ecológicas y de infraestructura, revisar fuentes nacionales cuando existan y acordar criterios con los actores territoriales. No se incorporó una cartografía general de usos del suelo como insumo obligatorio.
- El resultado de esta etapa es una base geoespacial trazable y operativamente funcional para el piloto, no una validación temática independiente de todos los productos ni una prescripción de restauración.

---

**Base documental:** `01_datos_base_v08 (1).ipynb` (código y salidas guardadas). La comparación V0.7–V0.8 utiliza los tiempos reportados durante las pruebas; los indicadores y escenarios corresponden a la propuesta metodológica del flujo general.
