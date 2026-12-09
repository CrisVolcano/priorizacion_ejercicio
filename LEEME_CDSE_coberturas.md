# Coberturas listas para CDSE

En cada notebook, ejecute primero la celda 0: seleccione **COLAB** o **CDSE**
y escriba la carpeta del curso en `CARPETA_TRABAJO`. En Colab se conecta Drive;
en CDSE utilice su ruta persistente. Use la misma carpeta en todos los códigos.

Extraiga este paquete en una carpeta de trabajo de su almacenamiento persistente,
conservando juntas las carpetas `notebooks`, `src`, `config`, `data` y `docs`.

1. Abra **`notebooks/01_datos_base.ipynb`**.
2. Seleccione el ROI. En **04.2**, active `INCORPORAR_COBERTURA = True`.
   Aparecerá la fuente preparada para ese territorio; si hay una sola se
   preselecciona, también sin widgets. El recorrido completo utiliza el proyecto
   recién creado; para un proyecto anterior indique `PROYECTO_COBERTURAS`.
3. **02A V0.2** recupera la selección para caracterizarla. **03B V0.3** la utiliza
   para describir en qué usos/coberturas se encuentra la prioridad B ya calculada.

El paquete contiene los ocho notebooks oficiales; sus nombres y orden están en
`README.md`. Para un ejercicio nuevo siga 01 → 02A–02D → 03A → 03B. El 03C es
opcional y no corresponde al modelo agroforestal C.

| ROI | Fuente empaquetada |
|---|---|
| Amortiguamiento de Río Plátano | Honduras 2024 |
| Macizo Trifinio — aparece bajo Guatemala | Trifinio 2024 |
| Subcuencas de Panamá | Panamá 2021 |
| Cabécar–Paso Puma, Costa Rica | ESA WorldCover 2021 v200 |

Para el bloque de coberturas, no necesita conexión ni credenciales. Las demás
descargas de datos base de 01 y los fondos del visor HTML mantienen sus requisitos
de conexión. Las fuentes no cambian los índices A/B ni reemplazan el bosque 2020.

Si ya procesó Culmí, ejecute solo el bloque 04.2 y el nuevo 03B con su ejecución
existente de 03A. La sección 12 de 02A puede ejecutarse por separado; no es una
dependencia obligatoria para el cruce.

Sin selección de cobertura, el flujo anterior continúa. En 02A/03B puede desactivar
el complemento con `USAR_COBERTURAS = False`. Para un área nueva utilice archivo
propio con su leyenda, o prepare otro recorte; los recortes de este paquete cubren
únicamente sus ROI/contextos registrados.

Detalles: `docs/rutina_coberturas.md`, `docs/insumos_coberturas_propias.md` y
`docs/worldcover_coberturas.md`.
