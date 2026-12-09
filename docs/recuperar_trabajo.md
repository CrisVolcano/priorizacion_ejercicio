# Recuperar mi trabajo desde un ZIP

Utilidad de apoyo para participantes que ejecutaron 01 y descargaron el proyecto.
Se utiliza una vez para recuperar el trabajo; no es un noveno capítulo del curso.

## Antes de subir: preparar el ZIP ligero en la computadora

Conserve el ZIP original. El ZIP de continuidad debe contener estas carpetas
completas, con todas sus subcarpetas:

```text
config/
grid/
processed/
reports/
roi/
```

Si ya avanzó con otros capítulos, incluya también `indicators/` y `priority/`.
Las coberturas se conservan en `processed/coberturas/`, junto a su selección en
`config/land_cover_selection.json`. Deje fuera `raw/`: contiene descargas y cachés
que los capítulos posteriores no requieren para leer los productos preparados.

Puede abrir el ZIP original, extraer esas carpetas y comprimirlas juntas. No hace
falta crear país, territorio ni cuadrícula. La utilidad acepta un ZIP plano o con
las carpetas originales superiores; exige que contenga un único proyecto.

Si dispone de Python 3 en su computadora, descargue
[recuperacion.py](../src/recuperacion.py) y ejecútelo:

```bash
python recuperacion.py
```

Se abre un selector del ZIP original y se crea, al lado, un nuevo archivo terminado
en `_continuidad.zip`. No necesita instalar paquetes para reducirlo. También puede
indicar la ruta directamente:

```bash
python recuperacion.py "/ruta/al/proyecto_original.zip"
```

El original permanece intacto. Si ya existe el destino, no lo sobrescribe.
Prepararlo en Colab después de subir el ZIP completo no reduce la transferencia;
esta preparación debe hacerse localmente.

## Recuperar en Colab o CDSE

Abra [recuperar_mi_trabajo.ipynb](../utilidades/recuperar_mi_trabajo.ipynb).
Es independiente del repositorio para esta recuperación: contiene sus funciones
y comprueba las dos dependencias de validación.

1. Ejecute **Conectar el almacenamiento**. En Colab autorice Drive. Si la carpeta
   del curso ya está en otra ubicación, indique esa carpeta en `CARPETA_PROYECTO`.
   La predeterminada es `/content/drive/MyDrive/priorizacion_ejercicio`.
   En CDSE/Jupyter indique la carpeta persistente del curso.
2. Ejecute **Preparar la recuperación**, sin modificar las funciones.
3. Ejecute **Seleccionar el ZIP** y elija el reducido desde su computadora. Si ya
   está en Drive, indique `RUTA_ZIP` para no subirlo de nuevo.
4. Ejecute **Recuperar y comprobar**.

La rutina lee `country_code`, `roi_id` y `grid_id` desde
`config/project_config.yaml` y crea automáticamente:

```text
<carpeta del curso>/workspace_restauracion/<país>/<roi>/<cuadrícula>/
```

El nombre externo del ZIP o de sus carpetas no determina el país. Se verifican
los insumos base requeridos, la cuadrícula de los rásteres de `grid/` y `processed/`
y, si hay una selección de coberturas, su manifiesto, archivos y firmas. TMF,
subcuencas y NDVI trimestrales se conservan cuando están presentes. La validación
no ejecuta los modelos ni comprueba la exactitud temática de los mapas.

La extracción se prepara y valida antes de publicar el proyecto. Una copia
idéntica se puede recuperar otra vez. Si el destino tiene archivos distintos o
está incompleto, se detiene sin sobrescribirlo. Los resultados adicionales ya
presentes en ese destino se conservan. No se fusionan automáticamente dos
versiones diferentes de un trabajo.

## Continuar con los códigos 02 y 03

La última celda muestra la línea `PROYECTO = '...'` que debe copiarse en el campo
`PROYECTO` de cada notebook posterior. Esa selección hace que se lean los datos y
se guarden los nuevos productos dentro del proyecto recuperado.

En una sesión nueva de Colab vuelva a montar Drive antes de usar esa ruta. No
necesita recuperar el ZIP otra vez ni volver a ejecutar 01. Los notebooks y los
módulos `src/` del curso deben estar disponibles en la carpeta del curso; el ZIP
de resultados de 01 no contiene por sí solo todo el código. Si el bloque de usos
solicita `RAIZ_MODULOS_USOS`, indique la carpeta del curso que contiene `src/`.

Algunos reportes originales conservan rutas de `/content/` como procedencia de
la primera ejecución. No se reescriben ni se usan para decidir el nuevo destino.
La recuperación deja un recibo en `reports/recuperacion.json` y registra la ruta
relativa recuperada en `config/proyecto_recuperado.json` de la carpeta del curso.
Este registro no cambia por sí solo los selectores de los notebooks existentes:
utilice el campo `PROYECTO` que se muestra al terminar.
