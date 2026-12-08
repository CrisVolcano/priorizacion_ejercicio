# WorldCover 2021 v200 para Costa Rica

## Fuente y alcance

- **Producto:** ESA WorldCover 10 m 2021, algoritmo v200, 11 clases.
- **Fuente:** <https://esa-worldcover.org/en/data-access>.
- **DOI:** <https://doi.org/10.5281/zenodo.7254221>.
- **Licencia:** Creative Commons Attribution 4.0.
- **Tesela utilizada:** `N09W084`, de 3 × 3 grados, en EPSG:4326; NoData 0.
- **Acceso:** HTTPS al bucket público `esa-worldcover`, sin cuenta de Earth Engine.
- **ROI:** Cabécar–Paso Puma, Costa Rica; contexto de 5 km y margen de lectura de 90 m.

Atribución de la fuente:

> © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.

Se descargó una sola tesela, de 16 874 917 bytes, y se guardó en caché con SHA-256,
URL y cabeceras de procedencia. Se validaron CRS, tamaño, tipo, NoData y extensión.
La caché de descarga está en `data/downloads/worldcover/v200/2021/` y no forma
parte del paquete del taller. El recorte, las tablas y metadatos de Costa Rica
ocupan menos de 1 MB; se incluyen en el paquete para CDSE.

2021 es la fecha de esta referencia, no una afirmación sobre cobertura actual.
No sustituye el bosque JRC de referencia de 2020 ni modifica A/B.

## Correspondencia conservadora

La tabla completa está en `config/coberturas/worldcover_2021_v200.csv`.

| Código original | Clase | Grupo operativo |
|---:|---|---|
| 10 | Cobertura arbórea | 18 · Árboles de uso no identificado |
| 20 | Cobertura arbustiva | 7 · Matorral / vegetación secundaria; no asumir su origen |
| 30 | Pastizal / cobertura herbácea | 8 · Vegetación herbácea de uso no confirmado |
| 40 | Cultivos | 19 · Cultivos sin detalle del sistema productivo |
| 50 | Construido | 12 · Asentamiento / infraestructura |
| 60 | Suelo desnudo / vegetación escasa | 13 · Suelo expuesto / arenal / roca |
| 70 | Nieve/hielo | 21 · Nieve / hielo permanente |
| 80 | Agua permanente | 11 · Agua |
| 90 | Humedal herbáceo | 10 · Humedal / vegetación inundable |
| 95 | Manglares | 22 · Manglares según la fuente |
| 100 | Musgos y líquenes | 20 · Musgos y líquenes |

La clase 10 puede incluir árboles en diversos usos y no identifica bosque
natural, plantaciones o agroforestería. La clase 30 no demuestra ganadería.
La clase 40 no permite inferir especies, manejo ni temporalidad del cultivo.
Se conservan los códigos de origen; no se reparten artificialmente esas clases.

En el contexto forestal auxiliar, árboles y manglares reciben estado 3
(condición forestal indeterminada). Esa indeterminación se refiere a la
equivalencia con una definición de **uso forestal**, no a falta de datos ni a
una transición forestal demostrada. La clase 10 permanece claramente identificada
como cobertura arbórea en los mapas y tablas temáticos.

## Resultado del recorte

Se obtuvo 100% de cobertura y correspondencia en ROI/contexto. La superficie
rasterizada del ROI a 30 m es 57 566,88 ha. En el ROI se encontraron siete clases:
10, 30, 40, 50, 60, 80 y 90. Las once clases se conservan en la leyenda, aunque
no todas estén presentes. Son controles de completitud, no de exactitud temática.

## Uso en CDSE

Utilice `01_datos_base.ipynb` y el paquete actualizado. Al seleccionar el ROI
`cabecar_paso_puma`, el bloque 04.2 muestra su fuente WorldCover preparada y la
preselecciona si es la única disponible. Funciona también sin widgets. El participante
no tiene que descargar teselas, homologar códigos o abrir una cuenta adicional.

02A V0.2 y 03B V0.3 consumen los mismos productos de 01. Sus tablas por clase
mantienen la leyenda original; mapas y fichas usan los grupos conservadores.

Para otro ROI, prepare otro recorte o utilice archivo propio; el catálogo no
ofrece un recorte de Costa Rica para Panamá, Honduras o una delimitación distinta.
Si un recorte registrado no está disponible, se informa; no se cambia a otra fuente.

## Preparación técnica, fuera del taller

```bash
python scripts/preparar_coberturas_propias.py --dataset worldcover_2021_v200 --no-zip
python scripts/preparar_coberturas_propias.py --package-only
```

La primera orden recupera solo las teselas necesarias, reutiliza una caché íntegra
y utiliza la misma preparación categórica que los insumos nacionales. Sin
`--dataset`, el script mantiene la preparación local de los tres archivos propios;
no inicia una descarga global inesperada.

La recuperación de varios mosaicos está acotada a la ventana necesaria; nunca se
descarga el producto global completo. El ráster nativo recortado se conserva para
evitar encadenar remuestreos a 30 m.

## Verificación

`docs/verificacion/verificacion_worldcover.json` registra una comprobación con llamadas HTTP
bloqueadas: caché, preselección por ROI, bloque independiente de 01, lectura de
clases originales, caracterización, cruce B, sitios, mapa y capa HTML. El cruce
utiliza prioridad **sintética** sobre la cobertura real para comprobar el software;
no es un resultado de priorización territorial de Costa Rica.

También se comprueba que elegir un ID de otro ROI produce un error antes de
reemplazar la selección válida del proyecto. Las pruebas específicas incluyen las
once clases, NoData, teselas en bordes y hemisferios, y uso de caché sin red.
