# Priorización espacial para la restauración del paisaje

Ejercicio pedagógico en notebooks para comprender cómo se construye, interpreta y
discute una priorización biofísica relativa. El usuario realizó la versión sin
usos de la tierra en Culmí, CDSE. La geometría hondureña disponible conserva su
nombre de archivo de zona de amortiguamiento de Río Plátano; no se presume que
ambas delimitaciones sean idénticas.

## Orden de los códigos

![Recorrido del ejercicio](assets/recorrido/recorrido_general.png)

| Notebook | Capítulo del recorrido | Propósito |
|---|---|---|
| [01 · Datos base](notebooks/01_datos_base.ipynb) | Prólogo y 1 · Conocer el territorio | ROI, grilla de 30 m, fuentes y controles; coberturas opcionales |
| [02A · Dinámica forestal y usos](notebooks/02A_dinamica_forestal_y_usos.ipynb) | 2 · La historia del bosque | Pérdidas forestales y composición de usos/coberturas |
| [02B · Relieve y vegetación](notebooks/02B_relieve_y_vegetacion.ipynb) | 3 · Relieve y vegetación | Pendiente, posición topográfica y condición vegetal |
| [02C · Caracterización hidrográfica](notebooks/02C_caracterizacion_hidrografica.ipynb) | 4 · El agua y sus orillas | Cauces y condición ribereña |
| [02D · Estructura y conectividad forestal](notebooks/02D_estructura_y_conectividad_forestal.ipynb) | 5 · Los fragmentos del bosque | Parches y relaciones geométricas |
| [03A · Priorización multicriterio](notebooks/03A_priorizacion_multicriterio.ipynb) | 6 · Decidir con criterios | Modelos A, ribereño, y B, conectividad estructural |
| [03B · Interpretación territorial](notebooks/03B_interpretacion_territorial.ipynb) | 7 · Leer y explicar el mapa | Prioridades, cruce B por usos, sitios, fichas y visor opcional |
| [03C · Sensibilidad opcional](notebooks/03C_sensibilidad_opcional.ipynb) | 8 · ¿Y si decidimos distinto? | Escenarios a partir de 03A; no depende de 03B |

Los notebooks se leen como una sola historia, desde la pregunta «¿dónde conviene
empezar a restaurar?» hasta la mesa territorial. Cada capítulo cierra con tres
preguntas para el equipo; su versión imprimible es la
[bitácora del equipo](docs/bitacora_del_equipo.md). La estructura narrativa y el
sistema visual se describen en el [guion narrativo](docs/guion_narrativo.md); las
imágenes del recorrido se regeneran con `python scripts/generar_recorrido.py`.

Recorrido principal: **01 → 02A → 02B → 02C → 02D → 03A → 03B**.
Los cuatro códigos 02 pueden ejecutarse independientemente después de 01.
Los nombres de los ocho archivos son estables; las versiones se registran en
metadatos, historial y etiquetas de Git, sin copias paralelas en `notebooks/`.

El modelo agroforestal **C se aborda como actividad de diseño metodológico** a
partir del aprendizaje de A/B, sin tercer índice calculado en esta etapa.

La pregunta ampliada de B es: **¿dónde se localizan las áreas prioritarias para
recuperar la conectividad estructural forestal y a qué usos y coberturas
corresponden, particularmente pastos y cultivos?** Usos no cambia criterios,
pesos ni máscaras. El cruce posterior describe el resultado existente.

## Coberturas: Honduras, Panamá, Trifinio y Costa Rica

Se han preparado recortes de contexto y correspondencias de Honduras 2024,
Panamá 2021, Trifinio 2024 y WorldCover 2021 v200 para Cabécar–Paso Puma, manteniendo las clases originales y distinguiendo
grupos de interpretación y contexto forestal. Los recortes se ajustan de nuevo a
la grilla real de cada proyecto. No reemplazan `forest_2020.tif`.

- [Acuerdos metodológicos vigentes](docs/acuerdos_metodologicos_2026-12-08.md).
- [Análisis de fuentes, productos y uso en CDSE](docs/insumos_coberturas_propias.md).
- [Rutina integrada 01 → 02A → 03B, con y sin cobertura](docs/rutina_coberturas.md).
- [Inicio rápido en CDSE](LEEME_CDSE_coberturas.md) y [fuente global y correspondencias](docs/worldcover_coberturas.md).
- [Catálogo de fuentes](config/coberturas_fuentes.json) y [recortes preparados](config/coberturas_catalogo_preparado.csv).
- Leyendas editables: `config/coberturas/*.csv`.

Los recortes nativos pequeños y su procedencia están en `data/reference/coberturas/`.
Las fuentes completas, cachés, `workspace_restauracion/` y resultados se excluyen
de Git. Las condiciones de las fuentes están en
[el registro de referencias](data/reference/coberturas/README.md).
El paquete local completo
`outputs/paquetes_coberturas/coberturas_propias_roi.zip` permite trasladar los
ocho notebooks, módulos, catálogos, ROI, recortes y recursos visuales a CDSE.

## Inicio y reproducción

Cada notebook comienza con una celda para elegir **COLAB** o **CDSE** y la
`CARPETA_TRABAJO`. Use la misma carpeta del curso en todos los códigos. En Colab,
la celda conecta Drive antes de escribir resultados; en CDSE, indique la ruta
de su almacenamiento persistente.

Instale `requirements.txt` en CDSE JupyterLab, Google Colab o un entorno local
compatible. QGIS sirve como apoyo de inspección. `config/roi_catalog.csv` registra
las geometrías disponibles; selección de archivo propio y dibujo se mantienen
en 01. Las rutas de catálogo son relativas a la raíz del repositorio.

Para preparar nuevamente los archivos locales entregados:

```bash
python scripts/preparar_coberturas_propias.py --input-root /ruta/a/Downloads
```

Para comprobar estructura y operaciones críticas:

```bash
python -m unittest discover -s tests -v
python scripts/verificar_estructura.py
```

La preparación no ejecuta A/B. `scripts/verificar_flujo_coberturas.py` compara los
notebooks oficiales con una referencia numérica sintética capturada antes de la
reorganización, sin descargar fuentes ni ejecutar 03A. Las comprobaciones de
estructura y unitarias también quedan configuradas en GitHub Actions.

Documentación: [manual metodológico](docs/manual_metodologico.md),
[fundamentos](docs/fundamentos_metodologicos.md) y
[registro de reorganización](docs/reorganizacion_proyecto.md).

