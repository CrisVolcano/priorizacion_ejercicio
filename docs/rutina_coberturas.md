# Rutina integrada de usos y coberturas

## Secuencia vigente

| Etapa | Notebook | Operación nueva |
|---|---|---|
| Preparación | `01_datos_base.ipynb` | Seleccionar fuente registrada para el ROI o archivo propio; incluye WorldCover 2021 v200 preparado para Costa Rica |
| Caracterización | `02A_dinamica_forestal_y_usos.ipynb` | Sección 12 opcional: composición por usos y contraste descriptivo con bosque 2020 |
| Modelación | `03A_priorizacion_multicriterio.ipynb` | Sin cambios ni nueva dependencia; reutilizar la ejecución existente |
| Interpretación | `03B_interpretacion_territorial.ipynb` | Cruce de B por clases/grupos, mapa, composición de sitios, fichas y capa HTML opcional |

02B, 02C y 02D conservan sus cálculos. 02A y 03B mantienen los cálculos previos
y añaden las secciones opcionales de coberturas. C permanece como discusión de
diseño metodológico.

Los nombres de archivo son canónicos. Las copias anteriores y los generadores
de versiones se retiraron del flujo activo después de guardar un respaldo local.
El cálculo se conserva: ver `reorganizacion_proyecto.md`.

## Si ya tiene el proyecto de Culmí procesado en CDSE

1. Extraiga `coberturas_propias_roi.zip` en la raíz del repositorio manteniendo
   las carpetas `src`, `config`, `data`, `docs` y `notebooks`.
2. En **01, bloque 04.2**, active `INCORPORAR_COBERTURA = True` e indique
   `PROYECTO_COBERTURAS` (la carpeta del `grid_id`). Seleccione la fuente y ejecute
   solo las cuatro celdas de código de ese bloque. Revise cobertura y clases.
   En un recorrido completo de 01 se utiliza el proyecto recién creado. Si hay
   una sola fuente registrada para el ROI, queda preseleccionada, con o sin widgets.
3. En **02A V0.2**, puede ejecutar solo la sección 12, indicando `PROYECTO_USOS`.
   Si ejecuta el notebook completo, esa sección utiliza el proyecto ya seleccionado.
4. Conserve los resultados A/B que ya tiene. Abra **03B V0.3**, indique `PROYECTO`
   y, si hay varias ejecuciones, `RUN_03A`. El cruce recupera automáticamente la
   selección de 01; no necesita volver a elegir archivos.

La caracterización complementaria de 02 es útil para aprender e interpretar,
pero **no es requisito computacional del cruce de 03B**. No se obliga a repetir
02A, 02B, 02C, 02D o 03A para añadir los usos a resultados ya producidos.

## Funcionamiento opcional

- Sin `config/land_cover_selection.json`, las secciones nuevas se omiten y los
  indicadores, mapas y fichas habituales continúan.
- `USAR_COBERTURAS = False` en 02A/03B permite omitir el complemento aun cuando haya
  una selección anterior. En una ejecución solo A, 03B no carga las coberturas.
- `INCORPORAR_COBERTURA = False` en 01 evita preparar otra vez la capa; no elimina
  una selección anterior del proyecto. Las etapas siguientes pueden reutilizarla.
- Si se declara una selección pero sus archivos están incompletos, modificados o
  desalineados, se produce un error localizado con indicación de repetir solamente
  el bloque de coberturas de 01. No se sustituye el problema por ceros ni se
  presenta un cruce con información obsoleta.
- 02/03B no dependen del archivo nacional ni de su ruta original en Downloads:
  consumen los productos guardados dentro del proyecto.
- El catálogo de 01 V0.11 ofrece solo recortes registrados para el ROI exacto.
  No cambia de fuente automáticamente por un fallo. El insumo global de Costa
  Rica se lee desde el paquete; no necesita descarga durante la capacitación.

## Archivos nuevos

### En 02A

`reports/02_usos_coberturas/<firma>/` contiene:

- `UC01_clases.csv`, `UC01_grupos.csv`, `UC01_contexto_forestal.csv`.
- `UC01_mapa_grupos.png`.
- `UC02_referencias_forestales.csv`, si existe `processed/forest_2020.tif`.
- `control_calidad.json` con fuente, año, firma y cobertura.

UC02 compara dos referencias: no demuestra cambio real ni permite restar fuentes
para fabricar bosque actual. Los archivos DF01–DF07 y sus parámetros permanecen
iguales y no incorporan usos a su identificador de ejecución.

### En 03B

`priority/03B_visualizacion/<ejecucion>/B/coberturas/` contiene:

- `B_prioridad_por_clase.csv`, `B_prioridad_por_grupo.csv`.
- `B_prioridad_por_uso.tif` y su mapa PNG.
- `B_sitios_clases.csv`, `B_sitios_grupos.csv`.
- `B_sitios_contexto_uso.gpkg`, que añade atributos sin alterar geometrías ni orden.
- `control_calidad.json`, con cierre de área y hashes de entradas 03A.

La ficha B añade el grupo predominante entre sus píxeles prioritarios y, cuando
corresponde, superficie sin información/correspondencia. No describe todo el
hexágono como prioritario. El visor HTML conserva sus capas y añade una capa de
usos en prioridad B, inicialmente desactivada; sus fondos/Leaflet siguen requiriendo
conexión. Los PNG, CSV, GeoTIFF y GeoPackage no requieren red.

## Lectura de porcentajes y datos faltantes

`pct_total_priority = 100 × prioridad de ese uso / toda la prioridad B`.

Incluye prioridad sin cobertura o con clase no homologada. Las filas deben sumar
100% si existe superficie prioritaria. Si no existe, los porcentajes quedan sin
valor; no se informa un reparto ficticio.

`pct_priority_within_use_roi = 100 × prioridad de ese uso / superficie de ese uso en el ROI`.

Es otro denominador, diferente también de la superficie evaluada de ese uso. Las
tablas incluyen hectáreas de ROI, evaluadas, excluidas e indeterminadas para leer
estas diferencias.

En el nuevo mapa de prioridad por uso: 0 es prioridad con clase sin homologar,
254 es prioridad sin dato de cobertura y 255 es exterior a la prioridad. Los
códigos conocidos mantienen sus grupos. Esta convención es propia del cruce y
no cambia la codificación de los productos de 01 o de 03A.

## Verificación y límites

- 16 pruebas específicas: NoData, desconocidos, grilla, porcentajes, áreas,
  polígonos propios, caché, composición de sitios, clases globales y asociación al ROI.
- Ejecución completa local de 02A anterior/nuevo sin cobertura y comparación
  de sus GeoTIFF de indicadores: iguales.
- Ejecución completa local de 03B anterior/nuevo sin cobertura y del nuevo con
  cobertura: se conservan sitios, geometrías, orden, áreas e índices medios.
- Comprobación de que los GeoTIFF de entrada 03A no se modifican; cierre de área
  por usos, composición de fichas y generación de capa HTML.
- Omisión explícita del complemento y ejecución solo A comprobadas.

El control funcional utiliza datos sintéticos pequeños para comprobar el software;
no representa un piloto territorial ni resultados ecológicos. Sus evidencias están
en `docs/verificacion/verificacion_flujo_coberturas.json` y el script reproducible es
`scripts/verificar_flujo_coberturas.py`. La regresión utiliza las pequeñas
referencias en `tests/fixtures/`, sin depender de notebooks antiguos. Los cuatro insumos reales y el bloque 01 ya
se comprobaron en `docs/verificacion/verificacion_coberturas.json`.

WorldCover se comprobó además con todas las llamadas HTTP bloqueadas: selección
automática, lectura de caché válida, caracterización, cruce B, fichas, mapa y capa
HTML. El cruce usa prioridad sintética sobre la cobertura real, no un resultado
ecológico. Véase `docs/verificacion/verificacion_worldcover.json`.

No se dispone aquí del workspace CDSE y resultados reales de Culmí. Su ejecución
final en ese entorno no se presenta como probada. Los controles reducen errores
y hacen los problemas detectables; no garantizan ausencia absoluta de fallos en
cualquier entorno o dato futuro.
