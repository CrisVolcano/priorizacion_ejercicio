# Recortes de referencia del taller

Cada carpeta `<dataset_id>/<roi_id>/` contiene el recorte nativo, su inventario y
procedencia. `preparacion.json` guarda SHA-256, grilla de preparación, cobertura,
área y recuentos de clases usados como control. Las leyendas están en
`config/coberturas/` y las rutas del catálogo son relativas a la raíz del proyecto.

Son insumos pequeños, preparados con contexto de 5 km y margen de lectura de 90 m.
01 los ajusta a la grilla real del proyecto; los rásteres derivados se guardan
en su workspace, no en esta carpeta. Las fuentes completas y cachés no se incluyen.

| Fuente | Procedencia / condiciones documentadas |
|---|---|
| Honduras 2024 | Archivo aportado por el usuario; atribución ICF/SIGMOF indicada en contexto. Completar condiciones de redistribución pública |
| Panamá 2021 | Archivo aportado por el usuario; proveedor y condiciones de redistribución pública pendientes de completar |
| Trifinio 2024 | CATIE / Comisión Trinacional del Plan Trifinio / BLF; CC BY 4.0 según los metadatos entregados |
| WorldCover 2021 v200 | ESA WorldCover consortium; CC BY 4.0; DOI 10.5281/zenodo.7254221 |

La organización local no cambia las licencias. No se ha realizado publicación ni
push de estos archivos. Conservar las condiciones de Honduras/Panamá como punto
de revisión antes de publicar el conjunto.

Atribución WorldCover: © ESA WorldCover project 2021 / Contains modified Copernicus
Sentinel data (2021) processed by ESA WorldCover consortium.
