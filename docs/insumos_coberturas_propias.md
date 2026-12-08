# Usos, coberturas y contexto forestal propios

## Propósito

Preparar las fuentes entregadas por el usuario para caracterizar resultados de A/B,
en especial localizar prioridad B en pastos y cultivos. Las capas no alteran el
modelo ni sustituyen su bosque de referencia de 2020. Los acuerdos vigentes están
en [acuerdos_metodologicos_2026-12-08.md](acuerdos_metodologicos_2026-12-08.md).

## Análisis por fuente

| Fuente | Datos comprobados en archivos | Uso pertinente | Precauciones |
|---|---|---|---|
| Honduras, Mapa Forestal 2024 | Una banda Byte, EPSG:4326, paso angular ~0,0000898315°, NoData 0; 23 categorías en QML/RAT | Diferenciar cultivos específicos, pastizales, matorral, tipos de bosque, sabana y humedales | No describir el paso angular como 10 m exactos en todo el país; hay huecos en los códigos; pastizal no prueba ganadería; sabana de pino no equivale a bosque cerrado |
| Panamá, cobertura boscosa y uso 2021 | Una banda Byte a 10 m, EPSG:32617, NoData 255; 33 categorías en VAT DBF | Diferenciar bosques naturales y plantados, café, otros cultivos, pasto y mosaico agropecuario | Código 0 sin definición en VAT; vegetación herbácea no equivale a pasto; rastrojo no es bosque confirmado; no repartir mosaicos |
| Trifinio, uso/cobertura 2024 | Ráster Float32 con valores categóricos 1–9, EPSG:32616, resolución casi 10 m, NoData 1 000 000 000; vector de 423 659 polígonos con los mismos nueve grupos finales | Preferir ráster para el taller; vector para consultas locales y trazabilidad | `id` vectorial corresponde a códigos 1–9 del ráster; `cod_2` usa 1100–5100 y necesita otra correspondencia; cultivos permanentes/café y suelo desnudo/impermeable son clases mixtas |
| Costa Rica, WorldCover 2021 v200 | Fuente global de 11 clases; tesela N09W084 en EPSG:4326, paso angular 1/12000°, NoData 0 | Coberturas generales para Cabécar–Paso Puma; se conserva el detalle posible y se preparan grupos específicos | Árboles no identifica uso forestal; herbácea no confirma ganadería; cultivos no distingue sistema productivo. Véase `worldcover_coberturas.md` |

Honduras se atribuye a ICF/SIGMOF por el contexto aportado, no por un campo de
autoría del TIFF. En Panamá se confirma país/CRS/estructura en XML, pero proveedor,
licencia y protocolo deben completarse. Los metadatos Trifinio indican CATIE,
Comisión Trinacional del Plan Trifinio, proyecto BLF y licencia CC BY 4.0.
Las extensiones espaciales de sus QMD incluyen valores centinela inválidos:
se usan las extensiones del TIFF/SHP real, no esos valores.

El ROI `trifinio_macizo.gpkg` contiene cuatro registros, tres con geometría vacía.
Se conserva ese archivo y se registra en el catálogo una copia
`trifinio_macizo_validado.gpkg`, con la única geometría útil y sin cambio de área.
El detalle está en `docs/verificacion/roi_trifinio_validacion.json`. La selección territorial de
01 V0.11 prefiere catálogo/archivos locales y usa GitHub solo si faltan.

### Leyendas de trabajo

Las correspondencias completas están en `config/coberturas/*.csv`. Son editables y
explícitas: `code`, `label`, `group`, `forest_status`, `color`, `note`.

- La clase original se conserva aunque varias clases compartan grupo operativo.
- Café, frutales y palma son usos que pueden contener árboles. No se deriva su
  porcentaje de copa ni sombra a partir del nombre de clase.
- Caña y piña conservan un grupo de cultivo específico sin forzar equivalencia
  anual/permanente entre leyendas.
- En Trifinio, matorral se mantiene separado de pasturas aunque el nivel superior
  vectorial lo agrupe en «ganadería y pastos».
- Suelo desnudo/impermeable de Trifinio no se reparte en suelo y asentamiento.
- Albinas de Panamá conserva su nombre y se agrupa provisionalmente con humedales;
  revisar su definición en el protocolo nacional. No tiene efecto sobre A/B.

## Productos y codificación

Por fuente/ROI se guarda `data/processed/coberturas/<dataset_id>/<roi_id>/`:

Esa carpeta es una caché de preparación local. El catálogo que consume 01 apunta
a los recortes nativos de `data/reference/coberturas/`, con hashes y recuentos
de referencia en `preparacion.json`. No depende de conservar los productos
a 30 m o grillas auxiliares de esa caché.

| Archivo | Significado |
|---|---|
| `land_cover_native.tif` | Recorte categórico nativo, con contexto de 5 km y margen de lectura de 90 m; códigos originales, NoData normalizado a 65535 |
| `grid/` | ROI disuelto, contexto y máscaras a 30 m para preparar/verificar los recortes; no representa una corrida histórica CDSE |
| `aligned/land_cover_source.tif` | Códigos de fuente armonizados a esa grilla; NoData 65535 |
| `aligned/land_use_groups.tif` | Grupos comunes, 0 clase sin correspondencia, 255 sin información de fuente |
| `aligned/forest_context_<año>.tif` | Estado forestal según leyenda, no fracción de copa |
| `aligned/areas_*.csv` | Hectáreas cartográficas y porcentaje del ROI, incluyendo desconocidos |
| `aligned/legend.csv`, `manifest.json` | Correspondencias usadas, parámetros, hashes, cobertura y advertencias |
| `source_inventory.json`, `source_metadata/` | Características originales y copias de metadatos/leyendas pequeños |

El contexto forestal usa: 0 otra clase (puede tener árboles), 1 clase de bosque
sin plantación explícita, 2 plantación forestal explícita, 3 condición forestal indeterminada o
transicional, 255 sin información/correspondencia. No es una máscara binaria de
bosque lista para sustituir la de 2020. El grupo de bosque no demuestra origen
natural, integridad ni ausencia de manejo cuando la leyenda no lo distingue.

El remuestreo por defecto es **moda**, adecuado para agregar códigos categóricos.
Vecino más cercano está disponible de forma explícita. Ninguno preserva todas las
clases estrechas ni las áreas nativas exactas: las tablas se refieren a la grilla
final. Se conserva el recorte nativo para evitar encadenar remuestreos a 30 m.
Los códigos originales se agregan antes de homologar grupos: esto conserva la
clase modal, no necesariamente el grupo de mayor fracción. No se calculan fracciones
de cobertura ni estadísticas de área desde imágenes reducidas de pantalla.

## Uso en CDSE o con un proyecto ya procesado

1. Extraer `outputs/paquetes_coberturas/coberturas_propias_roi.zip` en la raíz del
   repositorio/espacio de trabajo manteniendo las rutas relativas.
2. Abrir `notebooks/01_datos_base.ipynb`. En el bloque **04.2 · Usos y coberturas
   propios**, indicar la raíz del repositorio y el proyecto existente que contiene
   `config/project_config.yaml`, `grid/roi_mask.tif` y `grid/context_mask.tif`.
3. Seleccionar fuente preparada o archivo propio; confirmar año y leyenda. Si se
   usa vector, indicar campo de código y capa cuando corresponda.
4. Ejecutar solamente ese bloque para añadir las capas. No necesita DEM, NDVI,
   credenciales ni nueva descarga de las fuentes anteriores.
5. Revisar mapa, clases, cobertura y áreas antes del cruce con B. El nombre del
   ROI del catálogo orienta, pero los controles espaciales deciden cobertura.

La selección queda disponible para 02A V0.2 y 03B V0.3. La secuencia integrada,
los productos, la omisión opcional y la forma de reutilizar A/B ya calculados se
detallan en [rutina_coberturas.md](rutina_coberturas.md).

El recorte preparado solo cubre su ROI más contexto. Para otro ROI utilizar la
fuente original o preparar otro recorte. Cambiar país no garantiza cobertura.
El producto se vuelve a armonizar a la **grilla real del proyecto**, evitando
suponer que la grilla de preparación coincide con la corrida previa.

## Reproducir la preparación local

Con las dependencias del proyecto instaladas:

```bash
python scripts/preparar_coberturas_propias.py --input-root /ruta/a/Downloads
```

`--dataset <dataset_id>` permite preparar una sola fuente. La operación utiliza
solo los archivos entregados y las geometrías locales. No ejecuta A/B ni descarga
datos. Las rutas de entrada esperadas se detallan en `config/coberturas_fuentes.json`.

El módulo `src/coberturas.py` admite ráster categórico o vector poligonal propio con
campo numérico y CSV de correspondencias. Rechaza datos continuos, máscaras
desalineadas, unidades no métricas y polígonos solapados a escala de grilla.
En vector se utiliza el centro de píxel; en ráster, moda o vecino según selección.
Un código válido no documentado se conserva en la clase original y se identifica
como grupo 0. NoData de fuente, exterior y clase desconocida no se convierten en
ausencia de bosque ni en prioridad baja.

## Alcance de la verificación

### Resultado local del 8 de diciembre de 2026

| Fuente | ROI utilizado | Área rasterizada a 30 m (ha) | Cobertura de fuente / correspondencia en ROI |
|---|---|---:|---:|
| Honduras 2024 | Archivo de amortiguamiento de Río Plátano | 197 421,57 | 100% / 100% |
| Panamá 2021 | Subcuencas de Panamá | 42 333,03 | 100% / 100% |
| Trifinio 2024 | Macizo, copia validada | 28 723,95 | 100% / 100% |
| WorldCover 2021 v200 | Cabécar–Paso Puma | 57 566,88 | 100% / 100% |

También se obtiene 100% de cobertura y correspondencia en los contextos de 5 km.
Son controles de completitud de los archivos entregados, no exactitud temática,
validación de campo ni resultados de prioridad. Los valores son áreas de grilla,
por lo que difieren ligeramente de las áreas vectoriales.

El informe reproducible está en `docs/verificacion/verificacion_coberturas.json`. Se ejecuta
con `python scripts/verificar_coberturas_preparadas.py`; utiliza workspaces
temporales para comprobar el bloque nuevo y la selección local de ROI sin red.

Se verifican casos sintéticos de NoData/código 0, agregación modal, datos continuos,
alineación, vector/solapamientos y caché modificada; también los cuatro recortes reales.
No se dispone de resultados A/B o del workspace CDSE de Culmí en este repositorio.
El cruce y las fichas sí se ejecutaron como control funcional con prioridades
sintéticas; véase `docs/verificacion/verificacion_flujo_coberturas.json`. No se presentan como
resultados territoriales de Culmí. El cálculo original de 03A permanece intacto.

Los recortes pequeños se organizan como referencias del proyecto. Las fuentes
nacionales completas, las cachés y los resultados quedan fuera de Git. Esta
reorganización no ha publicado datos ni hecho push: antes de redistribuir
públicamente, completar atribución y licencia de Honduras y Panamá.
