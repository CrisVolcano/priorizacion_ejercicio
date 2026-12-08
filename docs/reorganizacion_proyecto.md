# Reorganización para distribución · 8 de diciembre de 2026

## Ocho notebooks oficiales

| Versión de partida | Nombre estable |
|---|---|
| 01 V0.11 | `01_datos_base.ipynb` |
| 02A V0.2 | `02A_dinamica_forestal_y_usos.ipynb` |
| 02B V0.2 | `02B_relieve_y_vegetacion.ipynb` |
| 02C V0.1 | `02C_caracterizacion_hidrografica.ipynb` |
| 02D V0.2 | `02D_estructura_y_conectividad_forestal.ipynb` |
| 03A V0.1 | `03A_priorizacion_multicriterio.ipynb` |
| 03B V0.3 | `03B_interpretacion_territorial.ipynb` |
| 03C V0.1 | `03C_sensibilidad_opcional.ipynb` |

Se preservaron exactamente las celdas de código de estas ocho versiones. Las
huellas anteriores y el mapeo están en `verificacion/reorganizacion_codigo.json`.
No se cambiaron parámetros, nombres de productos, contratos de carpetas,
identificadores de ejecución ni cálculos de A/B. Se limpiaron salidas y contadores
de ejecución. Las versiones de algoritmo internas se mantienen por compatibilidad.

Se retiraron las copias anteriores de 01, 02A y 03B, la plantilla 02 sin código
y los cuatro scripts que generaban nuevas versiones a partir de copias anteriores.
El script 03 preliminar ya figuraba eliminado antes de esta reorganización.

## Respaldo

Antes de retirar archivos se creó el respaldo local
`outputs/backups/proyecto_antes_reorganizacion_2026-12-08.zip`, con inventario SHA-256.
Incluye archivos que todavía no estaban registrados en Git. El respaldo queda
fuera del paquete, de Git y de la carpeta de notebooks utilizada por participantes.

## Organización

- `notebooks/`: los ocho códigos oficiales, sin sufijos de versión.
- `src/`: funciones compartidas de preparación, adquisición global e interpretación.
- `config/`: parámetros, catálogos, leyendas y orden/dependencias de notebooks.
- `data/roi/`: geometrías; se conserva el original Trifinio para trazabilidad y el
  catálogo selecciona su copia validada.
- `data/reference/coberturas/`: cuatro recortes nativos y procedencia. Son los
  archivos que el catálogo necesita para un checkout independiente de cachés.
- `assets/`: identidad visual, incluida en el paquete.
- `docs/`: manual, fundamentos, guía técnica, acuerdos y fuentes.
- `docs/historial/`: documentación de ejecuciones anteriores.
- `docs/verificacion/`: inventarios y evidencias de comprobación.
- `scripts/`: preparación, empaquetado y verificaciones mantenidas.
- `tests/`: pruebas unitarias y referencias sintéticas pequeñas.

`workspace_restauracion/`, descargas, productos procesados, resultados, respaldos
y cachés se excluyen de Git. El paquete CDSE se genera desde la misma estructura,
incluye los ocho notebooks y no incorpora estos directorios de ejecución.

## Comprobaciones

`python scripts/verificar_estructura.py --verify-migration` comprueba los nombres,
referencias, hashes, salidas limpias y huellas de código de la migración. Sin la
opción adicional, sirve como control habitual sin fijar para siempre el código a
esta fecha. GitHub Actions ejecuta el control estructural y las pruebas unitarias.

La regresión numérica de 02A y los sitios de 03B ya no necesitan notebooks
antiguos: `tests/fixtures/02A_control_sintetico.npz` y `control_sintetico.json`
conservan la referencia generada antes de retirar las versiones anteriores.
Son datos sintéticos de 96 × 96 celdas, no resultados territoriales.

La reorganización se verifica también desde una carpeta limpia del paquete, sin
`.git`, `data/processed/`, descargas ni rutas al workspace de desarrollo.
No se ha hecho commit, creado una etiqueta ni realizado push a GitHub.

Resultado local: estructura y huellas de los ocho códigos correctas, 16 pruebas
unitarias superadas, cuatro fuentes reales consumidas desde referencias y control
WorldCover sin caché de adquisición ni llamadas HTTP. La evidencia está en
`verificacion/distribucion.json`; puede reproducirse con
`python scripts/verificar_distribucion.py` después de generar el paquete.

Las condiciones de redistribución pública de Honduras/Panamá siguen documentadas
como pendientes en `data/reference/coberturas/README.md`; no se presume que mover
los archivos a otra carpeta cambie sus condiciones.
