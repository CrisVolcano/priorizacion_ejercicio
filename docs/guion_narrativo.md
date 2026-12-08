# Guion narrativo y sistema visual de los notebooks

**Aprobado e implementado · 8 de diciembre de 2026** (versiones: 01 V0.12, 02A V0.3, 02B V0.3, 02C V0.2, 02D V0.3, 03A V0.2, 03B V0.4, 03C V0.2)
**Alcance:** reescritura didáctica de los textos (markdown) y preguntas de los ocho notebooks, como un solo recorrido narrativo. **No cambia la metodología ni el código.** Fuente de verdad: [manual metodológico](manual_metodologico.md).

![Recorrido del ejercicio](../assets/recorrido/recorrido_general.png)

---

## 1. La idea en una frase

El ejercicio cuenta cómo un equipo técnico pasa de una pregunta difícil —**«con recursos limitados, ¿dónde conviene empezar a restaurar?»**— a una propuesta que puede explicar, discutir y revisar con otros actores.

- **Protagonista:** el territorio de cada participante (su área de estudio). No hay personajes ni datos inventados: la historia la escriben sus propios mapas.
- **Hilo conductor:** cada notebook es un capítulo que responde **una** pregunta, recibe algo del capítulo anterior y entrega algo al siguiente.
- **Voz:** trato de usted, cercano y preciso (ver la skill `notebooks-didacticos`). Lo técnico se explica primero en palabras, luego con la fórmula y un ejemplo numérico.
- **Cierre:** la bitácora que el equipo completa capítulo a capítulo alimenta la plantilla de la mesa territorial (manual, §11.4).

## 2. Los capítulos

| Cap. | Notebook | Título narrativo | Pregunta del capítulo | Entrega al siguiente |
|---|---|---|---|---|
| Prólogo | 01 (inicio) | La pregunta | ¿Dónde conviene empezar a restaurar, y para qué? | Dos objetivos: A (ríos) y B (conectividad) |
| 1 | 01 | Conocer el territorio | ¿Sobre qué territorio vamos a decidir y con qué datos? | Cuadrícula de 30 m e insumos armonizados |
| 2 | 02A | La historia del bosque | ¿Dónde, cuándo y con qué concentración se ha perdido cobertura arbórea? | DF03 (→ B4) y focos DF06 |
| 3 | 02B | Relieve y vegetación | ¿Cómo es el terreno y cuánto vigor muestra la vegetación en su momento más bajo del año? | Pendiente (→ A3) y NDVI P10 (→ A5, B5) |
| 4 | 02C | El agua y sus orillas | ¿Cómo están los bosques junto a los ríos y cuánto se han transformado sus orillas? | CH02 (→ A1), CH04 (→ A2), CH05 (→ A4) |
| 5 | 02D | Los fragmentos del bosque | ¿Cómo se organiza el bosque en parches y qué espacios quedan entre ellos? | EP04 (→ A6, B2), EP05 (→ B1), EP06 (→ B3) |
| 6 | 03A | Decidir con criterios | ¿Cómo convertimos lo que sabemos en prioridades, de forma transparente? | Índices A y B, máscaras y clases |
| 7 | 03B | Leer y explicar el mapa | ¿Dónde están las prioridades y qué las explica? | Sitios candidatos y fichas |
| 8 (opcional) | 03C | ¿Y si decidimos distinto? | ¿Cuánto cambia el mapa si cambian nuestras preferencias? | Zonas estables y sensibles |
| Epílogo | Mesa territorial (no es notebook) | Del mapa a la decisión | ¿Qué haríamos, dónde, con quién y bajo qué condiciones? | Decisión preliminar y plan de uso; diseño del Modelo C |

La columna «Entrega» hace visible algo que hoy queda implícito: **cada indicador del Nivel 02 tiene un destino** en los modelos del Nivel 03. Esa trazabilidad se repite en el cierre de cada capítulo.

## 3. Estructura común de cada capítulo

1. **Cintillo y encabezado** (como hoy en el 01) + propósito en una frase.
2. **Apertura del capítulo:** imagen del recorrido con «Usted está aquí», caja con la pregunta del capítulo, *Usted trae* / *Usted se llevará*, y dos o tres frases que conectan con el capítulo anterior.
3. **Antes de comenzar:** requisitos, «Al finalizar, usted podrá», tabla de recorrido interno y ruta corta.
4. **Secciones** con el ciclo: qué y por qué → fórmula con ejemplo (si aplica) → **Qué debe hacer** → código (sin cambios) → **Cómo leer el resultado**.
5. **Bitácora del equipo:** tres preguntas por capítulo, en tres niveles —**observar**, **interpretar**, **decidir**—, cada una con su celda de respuesta.
6. **Lo que nos llevamos:** «Para recordar», limitaciones (las advertencias del manual, nunca se eliminan) y la caja **Siguiente capítulo**.

Vista previa de cómo se ve (fragmento del 02A, con textos de ejemplo):

![Vista previa del capítulo 02A](guion_narrativo/vista_previa_02A.png)

## 4. Sistema visual

| Elemento | Forma | Uso |
|---|---|---|
| Cintillo + encabezado | Imagen institucional + bloque verde oscuro `#294C3B` | Celda 1 de todos los notebooks (`nb_didactico.py cintillo`) |
| Recorrido | `assets/recorrido/recorrido_<capítulo>.png` | Apertura de cada capítulo; versión general en el 01 y en este guion |
| Pregunta del capítulo | Caja con borde izquierdo del color del nivel | Una por notebook, en la apertura |
| Bitácora del equipo | Caja con borde punteado + celda «Respuesta del equipo» | Tres por notebook |
| Para recordar / Importante | Cita markdown (`>`) | Síntesis y advertencias metodológicas |
| Siguiente capítulo | Caja con el color del nivel del capítulo siguiente | Cierre de cada notebook |

**Colores por nivel** (tomados de `Priorizacion_espacial_flujograma_unico.drawio`): Nivel 01 azul `#365d76` / `#edf3f7`; Nivel 02 verde `#436747` / `#edf3e9`; Nivel 03 ocre `#795a2e` / `#f7f1e5`; mesa territorial `#e0ebe3`.

Las imágenes del recorrido se regeneran con `python scripts/generar_recorrido.py` (SVG editable + PNG). Si cambia un título de capítulo, se cambia allí y se vuelven a generar todas.

## 5. Contenido por capítulo

Para cada capítulo: ideas clave que el texto debe transmitir, fórmulas que se explican con ejemplo, preguntas de la bitácora y advertencias que deben conservarse. Las cifras provienen del manual.

### Prólogo — La pregunta (inicio del 01)
- **Ideas clave:** los recursos son limitados y el territorio es diverso; no basta con encontrar superficies sin bosque: hay que decidir dónde una acción contribuiría a un objetivo explícito. El ejercicio responde dos preguntas **independientes**: A, recuperar cobertura forestal asociada a cauces; B, recuperar conectividad estructural forestal. Un 0,8 en A y un 0,8 en B no son equivalentes.
- **Recurso:** versión breve de la tabla de conceptos (§1.2): indicador, criterio, restricción, prioridad, viabilidad, *y lo que cada uno no significa*.
- **Bitácora 0:** ¿Qué decisión de restauración enfrenta hoy su institución en este territorio? ¿Quién la toma?

### Capítulo 1 — Conocer el territorio (01)
- **Ideas clave:** área de estudio vs. contexto de 5 km (reduce efectos de borde); cuadrícula común de 30 m (una celda = 900 m² = 0,09 ha); armonización (proyección, alineación, máscaras); la resolución de salida no equivale a exactitud.
- **Fórmulas:** NDVI $= (B08 - B04)/(B08 + B04)$; P10 de cuatro trimestres $= 0{,}7\,x_1 + 0{,}3\,x_2$ (ejemplo con cuatro valores).
- **Bitácora:** *Observar:* ¿el área de estudio coincide con el territorio que su institución gestiona? · *Interpretar:* ¿por qué se calcula en un contexto de 5 km si los resultados se reportan dentro del área? · *Decidir:* si dispone de un mapa nacional de coberturas, ¿lo usaría? ¿qué limitaciones tiene su fecha y su leyenda?
- **Conservar:** bosque 2020 ≠ bosque actual; NoData ≠ ausencia de bosque; un área dibujada es solo exploratoria.

### Capítulo 2 — La historia del bosque (02A)
- **Ideas clave:** Hansen detecta pérdida de cobertura arbórea, no deforestación confirmada; concentración (DF03), comparación entre periodos (DF04), persistencia (DF05) y focos (DF06: histórico, emergente, persistente, activo).
- **Fórmulas:** $D_T = 100 \times N(\text{pérdida en } T)/N(\text{tierra válida en } W)$, con ejemplo de un círculo de 500 m (≈ 873 píxeles); intensidad anual = densidad / años; persistencia; umbral de focos = máximo entre el P90 y 0,1 puntos porcentuales por año.
- **Bitácora:** *Observar:* ¿dónde se concentran las pérdidas? ¿coinciden con algo que usted conoce del lugar? · *Interpretar:* ¿qué diferencia hay entre un foco histórico y uno emergente? ¿qué hipótesis tendría que verificar en campo? · *Decidir:* ¿la historia de pérdida debería aumentar la prioridad de un lugar? ¿siempre?
- **Conservar:** DF05 no es pérdida repetida del mismo píxel; los códigos DF06 son nominales; TMF es complementario, no validación; coberturas opcionales: las discrepancias no son un mapa de cambio.

### Capítulo 3 — Relieve y vegetación (02B)
- **Ideas clave:** pendiente y posición topográfica describen el terreno; el NDVI P10 resume el momento de menor vigor de la vegetación en 2025; la tipología cruza ambos en nueve condiciones descriptivas.
- **Fórmulas:** pendiente $= 100\sqrt{(dz/dx)^2+(dz/dy)^2}$; TPI $= z_{centro} - \overline{z}_{vecinos}$ en 500 m; tabla 3 × 3 de la tipología (cortes 15/30 % y 0,60/0,75).
- **Bitácora:** *Observar:* ¿dónde coinciden pendientes fuertes y NDVI bajo? · *Interpretar:* además de degradación, ¿qué podría explicar un NDVI bajo? (cultivos, ecosistemas abiertos, estacionalidad, nubes) · *Decidir:* ¿hasta qué pendiente tendría sentido aumentar la prioridad? (el Modelo A deja de sumar a partir del 30 %).
- **Conservar:** no estima erosión; el DSM puede incluir el dosel; los cortes son experimentales; los códigos de la tipología no son niveles de prioridad.

### Capítulo 4 — El agua y sus orillas (02C)
- **Ideas clave:** la red HydroRIVERS y su orden de Strahler; distancia al cauce; franjas analíticas de 0–30, 30–90 y 90–150 m; bosque ribereño 2020 y pérdida en las orillas.
- **Fórmulas:** $CH04 = 100 \times N(\text{bosque 2020 en } W \cap R)/N(\text{tierra válida en } W \cap R)$ y su equivalente para pérdidas (CH05), con un ejemplo dibujado de ventana ∩ franja.
- **Bitácora:** *Observar:* ¿qué tramos tienen menos bosque ribereño? · *Interpretar:* ¿faltan ríos o quebradas que usted conoce? ¿qué cambiaría si estuvieran? · *Decidir:* ¿150 m es una distancia razonable para su objetivo ribereño?
- **Conservar:** franjas analíticas, no zonas legales; la distancia es al píxel de cauce, no a la margen; la red global omite cauces pequeños.

### Capítulo 5 — Los fragmentos del bosque (02D)
- **Ideas clave:** composición (cuánto bosque) vs. configuración (cómo se distribuye); parches, núcleos (> 90 m del borde), bordes y posibles conexiones; espacios no forestales cercanos a varios parches.
- **Fórmulas:** EP05 = número de parches ≥ 1 ha a ≤ 500 m (máximo 3); EP06 $= \min(A_{p_1}, A_{p_2})$, con ejemplo de dos parches de 12 y 300 ha.
- **Bitácora:** *Observar:* ¿dónde hay espacios sin bosque cercanos a dos o más parches? · *Interpretar:* ¿por qué un espacio entre dos parches podría no funcionar como conexión para la fauna? · *Decidir:* ¿preferiría conectar parches grandes o pequeños? ¿por qué?
- **Conservar:** conectividad estructural, no funcional; los parches truncados por el contexto pueden ser mayores; la categoría 3 es solo una candidata geométrica.

### Capítulo 6 — Decidir con criterios (03A)
- **Ideas clave:** un indicador se vuelve criterio cuando se le da una dirección de preferencia; las restricciones no se compensan; la combinación lineal ponderada es transparente y compensatoria; A y B se calculan por separado y nunca se suman.
- **Fórmulas:** $I_k = \sum_i w_{ki} f_{ki}$; funciones $g$ y $h$; ejemplos reproducibles del manual ($I_A = 0{,}740$; $I_B = 0{,}754$); B3 logarítmico (1 ha → 0,10; 100 ha → 0,67); máscara $M_k = \prod_j r_{kj}$; clases de 0,2 en 0,2.
- **Bitácora:** *Observar:* ¿qué superficie quedó evaluada y cuánta quedó excluida o indeterminada? · *Interpretar:* déficit ribereño (A2) y cercanía al bosque (A6) tiran en sentidos opuestos: ¿qué significa esa tensión? · *Decidir:* si usted integrara el comité técnico, ¿qué peso cambiaría y por qué? (esta respuesta abre el capítulo 8).
- **Conservar:** 0,74 no es 74 % de probabilidad de éxito; los pesos son preferencias iniciales, no coeficientes calibrados; la línea base es el bosque 2020.

### Capítulo 7 — Leer y explicar el mapa (03B)
- **Ideas clave:** pasar del ráster a una lectura territorial; A se lee por sectores ribereños; B a 30 m y con hexágonos de 100 ha solo como guía; las fichas explican la aritmética de un sitio; el cruce con usos describe, no decide.
- **Fórmulas:** aporte medio de cada criterio $\bar c_i$ (suman el índice medio); concentración hexagonal $C_h$ (denominador: todo el ROI del hexágono); lado del hexágono ≈ 620 m.
- **Bitácora:** *Observar:* ¿dónde aparecen los sitios candidatos? · *Interpretar:* en la ficha, ¿qué criterio aporta más? ¿le parece razonable para ese lugar? · *Decidir:* elija dos sitios para la mesa: uno que parezca claro y otro que genere dudas.
- **Conservar:** la ficha no es causalidad ecológica; no se recomienda restaurar el hexágono completo; un uso agrícola no demuestra degradación; los sitios no son un ranking de viabilidad.

### Capítulo 8 (opcional) — ¿Y si decidimos distinto? (03C)
- **Ideas clave:** el mapa depende de decisiones; cambiar pesos o funciones es cambiar hipótesis; se comparan escenarios contra la base.
- **Fórmulas:** diferencia $\Delta_s$; diferencia absoluta media $D_s$; índice de Jaccard; frecuencia de prioridad alta $F(x)$; renormalización $w'_i = w_i/(1 - w_j)$.
- **Bitácora:** *Observar:* ¿qué zonas siguen siendo altas en los tres escenarios? · *Interpretar:* ¿qué preferencia explica los cambios más grandes? · *Decidir:* ¿qué escenario defendería ante su institución? (nunca el de más hectáreas por defecto).
- **Conservar:** la estabilidad no es probabilidad ni robustez ante todos los supuestos; no se varían restricciones ni radios.

### Epílogo — Del mapa a la decisión (mesa territorial)
- No es un notebook: es la actividad del manual (§11). El cierre del 03B y del 03C la anuncia.
- La bitácora del equipo se traslada a la plantilla por sitio (§11.4) y a la ficha de plan de uso (§11.7). El diseño del **Modelo C** agroforestal (§11.8) ocurre aquí, sin índice calculado.
- **Mensaje de cierre:** «la priorización espacial no decide por los actores; estructura evidencia para que una decisión territorial pueda ser explicada, contrastada, revisada y mejorada».

## 6. Garantías de que no cambia la metodología

1. **Solo markdown.** No se modifica, divide, agrega ni elimina ninguna celda de código.
2. **Huella del código.** Antes de empezar se guarda la huella (SHA-256) del código de cada notebook; al terminar, `scripts/verificar_estructura.py` debe confirmar que es idéntica.
3. **Contraste con el manual.** Cada cifra, umbral, nombre de producto y advertencia de los textos se verifica contra este manual.
4. **Controles habituales:** `nb_didactico.py revisar`, notebooks sin salidas, ids únicos, validación nbformat y las pruebas del repositorio.
5. **Extensión controlada:** detalle técnico y notas para el facilitador en bloques desplegables, para respetar los 390 minutos del taller.

## 7. Decisiones tomadas en esta propuesta (para confirmar)

- **03C sigue siendo la sensibilidad optativa** y el Modelo C es actividad de la mesa, como establece el manual (§1.4 y §11.8). El diagrama drawio muestra «03C · Interpretación C»; convendría actualizarlo para que coincida.
- **Historia genérica** para cualquier área de estudio; Culmí/CDSE quedan como referencia técnica, no como parte del relato.
- **Versión:** cada notebook sube una décima (por ejemplo, 01 a 0.12 y 02A a 0.3) y se actualiza la fecha.
- **Bitácora:** las respuestas se escriben en celdas markdown dentro de cada notebook. Se propone además una versión imprimible (`docs/bitacora_del_equipo.md`) para quien trabaje en papel.

## 8. Plan de implementación

1. Aprobación de este guion (o ajustes).
2. Piloto con el **02A** completo; revisión de tono, extensión y visual.
3. Resto de notebooks, en orden de capítulos; verificación de huella y controles después de cada uno.
4. Bitácora imprimible, actualización del README y, si usted lo desea, del diagrama drawio.
