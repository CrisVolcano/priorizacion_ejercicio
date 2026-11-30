# Priorización de oportunidades de restauración del paisaje

## Propósito

Este proyecto busca desarrollar una metodología abierta, reproducible y adaptable
para identificar y priorizar oportunidades de restauración del paisaje en
Centroamérica. El territorio piloto previsto es la zona de amortiguamiento de
Río Plátano, Honduras.

## Alcance de esta etapa

Esta primera etapa establece la infraestructura del repositorio: documentación
inicial, configuración general, catálogo de áreas de estudio y notebooks
preliminares. La resolución espacial de análisis prevista es de 30 metros.

Todavía no se implementan algoritmos geoespaciales, recuperación de datos,
indicadores, modelos multicriterio ni autenticación. Los ROI de referencia
podrán complementarse con áreas de estudio personalizadas. No se incluyen
geometrías generadas artificialmente.

## Arquitectura inicial

- `notebooks/`: flujo de trabajo exploratorio organizado en datos base,
  indicadores y priorización.
- `data/roi/`: áreas de estudio de referencia organizadas por país.
- `data/reference/`: espacio para datos de referencia que se incorporen al
  proyecto.
- `config/`: parámetros generales y catálogo de ROI.
- `src/`: espacio reservado para código reutilizable en Python.
- `docs/`: espacio reservado para documentación metodológica.

Los notebooks están preparados para desarrollarse en CDSE JupyterLab y Google
Colab. QGIS se contempla como herramienta complementaria de visualización y
análisis; GitHub será el repositorio central para distribución y colaboración.
Las rutas de los archivos del catálogo son relativas a la raíz del proyecto.

## Estructura

```text
priorizacion_ejercicio/
├── README.md
├── requirements.txt
├── .gitignore
├── notebooks/
│   ├── 01_datos_base.ipynb
│   ├── 02_indicadores.ipynb
│   └── 03_priorizacion.ipynb
├── data/
│   ├── roi/
│   │   ├── BLZ/
│   │   ├── GTM/
│   │   ├── HND/
│   │   ├── SLV/
│   │   ├── NIC/
│   │   ├── CRI/
│   │   └── PAN/
│   └── reference/
├── config/
│   ├── roi_catalog.csv
│   └── config.yaml
├── src/
└── docs/
```

Los archivos `.gitkeep` permiten registrar en Git los directorios que aún no
tienen contenido. Los datos descargados, temporales e intermedios se excluyen
mediante `.gitignore`; los ROI de referencia no se excluyen.

## Inicio

Instale las dependencias de `requirements.txt` en el entorno Python que vaya a
utilizar. Consulte `config/config.yaml` para los parámetros generales y
`config/roi_catalog.csv` para los ROI registrados. Antes de registrar un ROI en
el catálogo, incorpore el archivo y complete únicamente los metadatos que hayan
sido verificados.

