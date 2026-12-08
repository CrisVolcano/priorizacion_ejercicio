# Acuerdos metodológicos y didácticos · 8 de diciembre de 2026

Este registro conserva decisiones de la conversación con el usuario. Las propuestas
anteriores de un modelo agroforestal calculado no constituyen decisiones vigentes.

## Base del ejercicio

- El usuario ejecutó el ejercicio sin usos de la tierra en **Culmí, en CDSE**.
- Esa ejecución es el antecedente de trabajo. No se exige repetir pilotos completos
  para avanzar con documentación e insumos complementarios.
- El archivo de ROI disponible en el repositorio para Honduras está rotulado
  `rio_platano_amortiguamiento.gpkg`. No se ha identificado aquí una geometría
  independiente llamada Culmí ni el workspace de aquella ejecución. Se respeta
  el nombre real del archivo; no se asume identidad entre delimitaciones.
- La verificación acompaña cambios concretos: grilla, clases, NoData, cierre de áreas,
  trazabilidad y conservación de resultados. No se promete ausencia absoluta de errores.

## Pregunta ampliada de B

**¿Dónde se localizan las áreas prioritarias para recuperar la conectividad
estructural forestal y a qué usos y coberturas corresponden, particularmente
pastos y cultivos?**

Se distinguen dos operaciones:

1. **Priorizar:** utilizar B con sus criterios, pesos, máscaras y cálculo existentes.
2. **Caracterizar:** cruzar sus resultados con cartografía de usos y coberturas.

En esta ampliación, usos/coberturas **no** entra en la suma ponderada ni añade
exclusiones a A/B. La vista agrícola es un subconjunto descriptivo de la prioridad
existente, no un índice general de restauración agrícola ni una evaluación de
aptitud agroforestal. Las áreas productivas sin relación geométrica con los parches
de B pueden requerir restauración por otros objetivos que B no representa.

### Resultados previstos para 03B

- Mapa de prioridad B contextualizado con usos/coberturas.
- Hectáreas de prioridad alta/muy alta por clase original y por grupo operativo.
- Porcentaje de cada uso sobre el **total de área prioritaria B**. Incluir
  explícitamente áreas prioritarias sin información o sin correspondencia.
- El porcentaje de un uso que es prioritario utiliza como denominador la superficie
  completa de ese uso dentro del ROI (`pct_priority_within_use_roi`), no solamente
  su superficie evaluada. Las tablas reportan ambas superficies por separado.
- Composición de usos de cada sitio candidato; no repartir clases mixtas.
- Preguntas sobre intervenciones compatibles y verificaciones locales necesarias.

El cruce debe conservar la superficie prioritaria B: la suma por usos, incluyendo
desconocidos, debe cerrar. No se recalcula el índice para hacer este cruce.

## Modelo C: actividad de diseño metodológico

C no se implementa como tercer índice en esta etapa. El aprendizaje con A/B
orienta una discusión sobre cómo diseñar una priorización agroforestal:

1. Precisar objetivo, beneficios esperados y sistemas productivos.
2. Diferenciar indicadores, criterios, restricciones y contexto.
3. Proponer variables y justificar dirección de preferencia y escala.
4. Identificar fuentes, vacíos, incertidumbres y supuestos.
5. Contrastar propuestas con sitios y contraejemplos; revisar reglas.

Producto del grupo: matriz de especificación preliminar de C, no mapa calculado.
El código 03A y el análisis opcional 03C conservan sus funciones actuales. La letra
del modelo C no debe confundirse con la numeración del notebook de sensibilidad.
No se agregan SoilGrids, dosel, copa ni hidrografía adicional para construir C.

## Incorporación de datos propios

- Admitir fuente preparada de catálogo o archivo propio, como en la selección de ROI.
- Admitir ráster categórico y vector poligonal con campo numérico y leyenda explícita.
- Conservar clase original, grupo común, fecha, procedencia y tratamiento de NoData.
- Preparar sobre el contexto y reportar superficies dentro del ROI, sin confundirlos.
- Integrar también contexto forestal derivado de clases; distinguirlo de fracción de
  copa, árboles dispersos, sombra o inventario arbóreo.
- No reemplazar `forest_2020.tif` con mapas de 2021/2024. Reemplazar la referencia
  implicaría otro escenario y recalcular las dependencias de estructura e hidrografía.
- Para Culmí ya procesado, cargar el workspace y ejecutar solamente el bloque nuevo.

## Alcance de la entrega de datos propios

Se prepararon recortes y correspondencias de Honduras 2024, Panamá 2021 y Trifinio
2024; 01 V0.10 añade el bloque opcional. La integración posterior incorpora la
sección 12 de 02A V0.2 y el cruce con prioridades/sitios en 03B V0.3. Las etapas
recuperan automáticamente la selección de 01 y omiten el complemento si no existe.
03A, sus criterios, pesos, máscaras e índices permanecen intactos.

La integración se verificó localmente con pruebas específicas y ejecución
comparativa sobre un caso sintético pequeño, no con una repetición del piloto de
Culmí en CDSE. Véase [rutina_coberturas.md](rutina_coberturas.md).

### Ampliación acordada: fuente global preparada

Se incorpora WorldCover 2021 v200 para Cabécar–Paso Puma, con versión, leyenda y
procedencia fijadas. 01 V0.11 ofrece recortes asociados al ROI, con preselección
si hay uno solo; conserva archivo propio y omisión opcional. El insumo global se
entrega ya recortado, sin requerir descarga ni cuenta adicional en el taller.
No hay sustitución silenciosa de una fuente nacional por la global.

Se mantienen grupos propios para árboles de uso no identificado, herbáceas de
uso no confirmado y cultivos sin detalle. No se fuerza su equivalencia con
bosque natural, pastos ganaderos o cultivos anuales/permanentes. Una capa sin
información válida o sin clases interpretables en el ROI se rechaza antes de
guardar la selección; los vacíos parciales permanecen visibles.
