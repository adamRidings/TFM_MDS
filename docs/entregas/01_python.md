# Actividad 1 · Python: fuentes de datos, EDA y limpieza

## 1. Idea candidata y datos necesarios

Licitómetro es un panel para pymes que preparan licitaciones públicas. Muestra el descuento típico que obtienen los adjudicatarios respecto al presupuesto base sin IVA de licitaciones similares. Es un producto descriptivo: no predice si una oferta concreta gana.

Los datos necesarios son los presupuestos y los importes adjudicados de las licitaciones publicadas en la Plataforma de Contratación del Sector Público (PLACSP), con su tipo de contrato, su ámbito territorial y la indicación de si tienen lotes.

## 2. Fuente

| Campo | Descripción |
|---|---|
| Origen | PLACSP, Ministerio de Hacienda. Licitaciones de perfiles del contratante, sin contratos menores |
| Fichero | `licitacionesPerfilesContratanteCompleto3_202603.zip` (194.593.012 bytes) |
| SHA256 | 82146676D60A58BBD3041883DDCF35BA09EC2361A7E3085A7AF49C959A32E77D |
| Acceso | 09/11/2026, descarga manual documentada |
| Formato | ATOM dentro de ZIP, 122 ficheros, máximo 500 entradas por fichero |
| Granularidad | Una fila por versión de una entrada. Una licitación aparece tantas veces como modificaciones tenga (D6, D7) |
| Frecuencia | PLACSP se actualiza a diario y el paquete mensual llega hasta el día anterior (cada día se publican las modificaciones del día previo, y los paquetes mensuales del año en curso recogen las actualizaciones hasta el día anterior a su generación). En esta muestra de marzo de 2026, las fechas de actualización abarcan del 27/02/2026 al 31/03/2026. Fuente: [página de sindicación de PLACSP](https://contrataciondelsectorpublico.gob.es/sindicacion/sindicacion_643/licitacionesPerfilesContratanteCompleto3.atom). Para el MVP (por ejemplo, si se amplía a todo 2025) aplica la misma lógica de actualización, ya que el análisis descriptivo no requiere datos en tiempo real. |
| Cobertura | Archivos disponibles desde 2012, con periodo no homogéneo por incorporación progresiva de entidades. Fechas de actualización de las versiones de este fichero: del 27/02/2026 al 31/03/2026. Excluye contratos menores, lo que limita el análisis para pymes. |
| Condiciones de uso | Reutilización en modalidad básica según la página de datos abiertos de Hacienda (verificada el 11/11/2026). Obligaciones que aplican según el Real Decreto 1495/2011 (artículos 7 y 8): no alterar el contenido ni desnaturalizar su sentido; citar la fuente; mencionar la fecha de última actualización; no sugerir que el Ministerio participa o respalda la reutilización; conservar los metadatos de fecha y condiciones de reutilización |
| Privacidad | Los ficheros ATOM originales contienen NIF de personas físicas adjudicatarias dentro del bloque `WinningParty` (2.150 líneas con NIF de persona física en los ficheros de marzo). Esos datos no se guardan en `silver` ni pasan al repositorio: ni NIF, ni nombre, ni ninguna huella del adjudicatario. La huella SHA-256 sin clave se descartó porque, en el caso de autónomos, un hash así puede comprobarse con una lista de nombres (se eliminó del parser y de `resultados.csv` el 12/11/2026, según D15). El repositorio contiene únicamente código, documentación y, si se decide incluirla, la salida agregada. |

## 3. Comparación antes y después

| Concepto | Antes: `entradas.csv` | Después: `unidades_silver.csv` |
|---|---|---|
| Filas | 60.717 | 58.460 |
| Columnas | 16 | 20 |
| Tipos | 16 columnas de texto (el parser no convierte tipos) | Texto, enteros, importes decimales y banderas booleanas |
| Unidad de cada fila | Entrada de una versión | Unidad de análisis: lote o licitación sin lotes |
| Licitaciones distintas | 37.519 | 37.519 (solo versión vigente) |

### 3.1 Columnas

| Cambio | Columnas |
|---|---|
| Se conservan | `fichero`, `entry_id`, `updated`, `estado`, `tipo_contrato` |
| Se transforman | `presupuesto_sin_iva` → `presupuesto_unidad` (presupuesto del lote si hay lotes, D6 y D12); `nuts` y `pais_ejecucion` → `ambito_territorial`, `nuts1`, `nuts2` (D10) |
| Se añaden | `lote_id`, `tipo_fuera_alcance`, `adjudicado_sin_iva`, `ratio_adjudicado_presupuesto`, `descuento`, `n_importes`, `adjudicacion_ambigua`, `sin_precio`, `sin_adjudicacion`, `sin_resultado_registrado`, `motivo_exclusion` |
| No pasan a silver | `expediente_summary`, `organo_summary`, `expediente_cfs`, `organo_cfs`, `procedimiento`, `cpv`, `n_lotes`, `n_resultados` |

Las columnas que no pasan a silver siguen disponibles en `entradas.csv`. `cpv` y `organo_summary` serán necesarias si el producto agrupa por sector o por órgano (ver 6.4).

### 3.2 Motivos de exclusión

Cada unidad tiene un único motivo, por orden de prioridad:

| Motivo | Unidades | % |
|---|---|---|
| valida | 23.947 | 41,0 |
| sin_adjudicacion | 24.846 | 42,5 |
| tipo_fuera_alcance | 3.928 | 6,7 |
| sin_precio | 2.974 | 5,1 |
| sin_resultado_registrado | 1.435 | 2,5 |
| adjudicado_implausiblemente_bajo | 579 | 1,0 |
| adjudicacion_ambigua | 313 | 0,5 |
| presupuesto_cero | 273 | 0,5 |
| adjudicado_supera_presupuesto | 165 | 0,3 |
| **Total** | **58.460** | **100** |

![Unidades por motivo de exclusión](../figuras/03_motivos_exclusion.png)

Nota sobre la adjudicación ambigua: en la versión vigente hay 323 unidades con `adjudicacion_ambigua = true`. La tabla anterior cuenta 313 porque, según el orden de prioridad, las otras 10 tienen como motivo principal `tipo_fuera_alcance` (tipos de contrato fuera de 1, 2 y 3). Ambas marcas se conservan en `unidades_silver.csv`; la tabla solo muestra un motivo por unidad.

### 3.3 Descuento

El descuento mediano en las unidades válidas es del **5,49 %**. Los cuartiles son 0 % y 19,87 %.

### 3.4 Problemas encontrados y acciones

| Problema | Acción |
|---|---|
| Una licitación aparece una vez por versión: 14.773 de 37.519 tienen 2 o más (hasta 17) | Se toma la versión de mayor `updated` (D7) |
| Importes positivos idénticos repetidos en un mismo lote | Cuentan una sola vez (D8) |
| Importes adjudicados a 0 (1.538 resultados vigentes) | Se ignoran si el lote tiene otro importe positivo; si solo hay ceros, la unidad queda como `sin_precio` (D9) |
| Unidades que no sirven para calcular el descuento: sin adjudicación, tipo de contrato fuera de alcance, presupuesto cero, ratio fuera de 0,05–1 o adjudicación ambigua | No se borran: se conservan con su motivo de exclusión (D4, D10, D11, D13, D14). Recuento en 3.2 |
| NIF de personas físicas en el bloque del adjudicatario | No se extraen (D15) |
| 356 licitaciones con lotes cuya suma no cuadra con el total | Se documenta y no se corrige; el descuento usa el presupuesto del lote (D12) |
| 18 unidades con 50 o más ofertas | Se conservan y se señalan en el EDA (4.5) |

## 4. Calidad de datos y EDA

El código y los gráficos de esta sección están en las celdas finales de [`notebooks/01_python_exploracion.ipynb`](../../notebooks/01_python_exploracion.ipynb) (apartado "EDA de la capa silver"). Los gráficos se generan en el notebook y se guardan en `docs/figuras/`. El notebook lee las salidas del pipeline y no recalcula el descuento: lo toma de `unidades_silver.csv`.

### 4.1 Estructura y tipos

- `entradas.csv`: 60.717 filas y 16 columnas, todas de texto. El parser guarda los valores tal como aparecen en el XML y la conversión de tipos se hace en `build_silver.py`.
- `unidades_silver.csv`: 58.460 filas y 20 columnas. Tipos: identificadores, fechas y categorías como texto; `tipo_contrato` y `n_importes` como enteros; presupuesto, adjudicado, ratio y descuento como decimales; cinco banderas booleanas.

### 4.2 Valores ausentes

Cifras sobre la muestra completa (60.717 filas, todas las versiones) y sobre la versión vigente (37.519 licitaciones).

| Campo | Muestra completa | Versión vigente | Tratamiento |
|---|---|---|---|
| `nuts` | 81 | 53 | No se rellena. Todas las licitaciones vigentes sin NUTS tienen país de ejecución informado |
| `pais_ejecucion` | 7 | 0 | No se rellena. En la vigente, ninguna licitación queda sin NUTS y sin país |
| `cpv` | 439 | 300 | No se rellena. Las 300 vigentes son de tipo 50, fuera de alcance (D10) |

Solo `nuts` y `pais_ejecucion` tienen efecto en el análisis, y ese efecto está resuelto por la regla de `ambito_territorial` (D10). Los nulos de `cpv` no afectan a ninguna unidad analizada. Además, 5 licitaciones de la versión vigente tienen NUTS y no tienen país de ejecución. Su ámbito se asigna por el NUTS, así que no requieren tratamiento.

En `unidades_silver.csv`, los nulos están donde se esperan:

| Columna | Nulos | % | Motivo |
|---|---|---|---|
| `nuts1`, `nuts2` | 72 | 0,1 | Unidades sin NUTS (ámbito asignado por país de ejecución) |
| `adjudicado_sin_iva` | 32.490 | 55,6 | Unidades sin adjudicación, sin precio o con adjudicación ambigua |
| `ratio_adjudicado_presupuesto` | 32.805 | 56,1 | Lo anterior más las unidades con presupuesto 0 |
| `descuento` | 34.513 | 59,0 | Solo existe en las unidades válidas |

Ninguna de las 23.947 unidades válidas tiene nulos en presupuesto, adjudicado, ratio o descuento.

### 4.3 Duplicados, valores fuera de rango y controles de coherencia

| Control | Resultado | Acción |
|---|---|---|
| Duplicados por `fichero` + `entry_id` + `updated` en `entradas.csv` | 0 | Ninguna |
| Licitaciones con 2 o más versiones | 14.773 de 37.519 (máximo 17 versiones) | Se usa la versión vigente (D7) |
| Duplicados por `entry_id` + `lote_id` en `unidades_silver.csv` | 0 | Ninguna. La deduplicación de importes idénticos (D8) se aplica antes |
| Importes adjudicados negativos | 0 | Ninguna |
| Importes adjudicados a 0 (resultados vigentes) | 1.538 de 33.409 | Tratamiento según D9 |
| Importes adjudicados vacíos (resultados vigentes) | 2.790 de 33.409 | Si la unidad no tiene ningún importe positivo, queda como `sin_precio` (D9) |
| Presupuesto de unidad menor o igual que 0 | 2.000 unidades | Todas quedan excluidas: 273 con motivo `presupuesto_cero` y 1.727 con otro motivo previo. Ninguna es válida |
| Licitaciones con lotes cuya suma no cuadra con el total (diferencia > 1 €) | 356 de 6.825 | Se documenta como limitación de la fuente (D12) |
| Ratio adjudicado / presupuesto fuera de 0,05–1 en unidades válidas | 0 (mínimo 0,0513; máximo 1) | Ninguna. Las 23.947 válidas cumplen la regla de D4 |

Los controles se han ejecutado sobre `unidades_silver.csv` tras corregir el guardado del motivo de exclusión. Las unidades válidas tienen ahora `motivo_exclusion = valida`, de modo que cada unidad tiene un único valor en esa columna.

### 4.4 Descuento

![Descuento sobre el presupuesto sin IVA](../figuras/01_descuento.png)

| Estadístico | Valor |
|---|---|
| Unidades válidas | 23.947 |
| Mediana | 5,49 % |
| Media | 12,58 % |
| Percentiles 10 / 25 / 75 / 90 | 0 % / 0 % / 19,87 % / 35,88 % |
| Unidades con descuento 0 | 6.977 (29,1 %) |

| Tipo de contrato | Unidades válidas | Descuento mediano |
|---|---|---|
| 1 Suministros | 9.606 | 2,82 % |
| 2 Servicios | 10.735 | 7,46 % |
| 3 Obras | 3.606 | 6,42 % |

Qué revela:

- La distribución es muy asimétrica. La media (12,58 %) duplica la mediana, así que el producto debe mostrar la mediana y los percentiles, no la media.
- Casi tres de cada diez unidades válidas se adjudican exactamente por el presupuesto. Es un valor poco habitual en otros mercados, pero válido aquí: D4 lo acepta. Puede corresponder a contratos con precio fijado de antemano. No se elimina.
- El descuento cambia con el tipo de contrato: la mediana en servicios casi triplica la de suministros. Conviene que el producto compare licitaciones del mismo tipo.

### 4.5 Número de ofertas

El número de ofertas (`num_ofertas`, campo `ReceivedTenderQuantity` de PLACSP) está en `resultados.csv`. No pasa a `unidades_silver.csv`, pero se puede unir a cada unidad por `fichero` + `entry_id` + `updated` + `lote_id`. Todas las unidades válidas tienen el dato. En 3 unidades hay valores distintos entre resultados y se toma el mayor.

**Uso limitado:** el número de ofertas es información posterior a la oferta. No se conoce en una licitación abierta y no se usará para estimar el descuento, como pidió Julio Valero en su feedback. Se analiza aquí por dos motivos: en `00_ideas.md` nos comprometimos a medir en la Actividad 1 si la fuente tiene este campo, y como contexto histórico permite entender la muestra (por ejemplo, para detectar casos atípicos).

![Número de ofertas recibidas](../figuras/02_ofertas.png)

| Ofertas | Unidades válidas | % |
|---|---|---|
| 1 | 9.952 | 41,6 |
| 2 | 4.603 | 19,2 |
| 3 | 3.198 | 13,4 |
| 4 | 1.951 | 8,1 |
| 5 | 1.224 | 5,1 |
| 6–10 | 2.249 | 9,4 |
| 11–20 | 629 | 2,6 |
| 21–49 | 123 | 0,5 |
| 50 o más | 18 | 0,1 |

La mediana es de 2 ofertas (cuartiles 1 y 4).

Qué revela:

- La fuente tiene el campo en todas las unidades válidas, así que la pregunta de `00_ideas.md` queda respondida.
- En el 41,6 % de las unidades válidas solo se presentó una oferta. Es un dato histórico de contexto, no una estimación para licitaciones abiertas.
- Hay 18 unidades con 50 o más ofertas (hasta 265), de 8 licitaciones. 8 de ellas tienen un presupuesto de unidad de más de 1 millón de euros. En las dos licitaciones con más ofertas (258 y 265), todos los lotes tienen descuento 0, lo que encaja con un acuerdo marco y no con un error de registro. Son valores poco habituales que pueden ser válidos: se conservan y quedan pendientes de revisión.

### 4.6 Cobertura territorial

De las 23.947 unidades válidas, 22.090 tienen un NUTS español con región, 1.628 son de ámbito nacional sin región, 184 son extra-regio y 45 se ejecutan en el extranjero. Otras 106 tienen un NUTS de gran región sin detalle de comunidad.

![Unidades válidas por comunidad autónoma](../figuras/04_territorios.png)

| Comunidad | Unidades válidas | Unidades totales | % válidas | Descuento mediano |
|---|---|---|---|---|
| Navarra | 35 | 91 | 38,5 | 6,23 % |
| Melilla | 111 | 247 | 44,9 | 9,36 % |
| La Rioja | 134 | 350 | 38,3 | 7,60 % |
| Ceuta | 148 | 287 | 51,6 | 12,76 % |
| País Vasco | 159 | 286 | 55,6 | 5,20 % |
| Cataluña | 405 | 852 | 47,5 | 4,20 % |
| Asturias | 725 | 1.795 | 40,4 | 11,00 % |
| Murcia | 732 | 1.995 | 36,7 | 8,58 % |
| Cantabria | 735 | 1.453 | 50,6 | 1,01 % |
| Galicia | 790 | 2.052 | 38,5 | 5,66 % |
| Illes Balears | 950 | 2.190 | 43,4 | 4,92 % |
| Castilla-La Mancha | 974 | 3.214 | 30,3 | 3,97 % |
| Extremadura | 1.077 | 2.491 | 43,2 | 6,41 % |
| Aragón | 1.108 | 2.479 | 44,7 | 4,97 % |
| Castilla y León | 1.326 | 3.434 | 38,6 | 5,00 % |
| Canarias | 1.874 | 4.487 | 41,8 | 2,80 % |
| C. Valenciana | 2.443 | 6.247 | 39,1 | 8,28 % |
| Madrid | 4.053 | 9.614 | 42,2 | 3,30 % |
| Andalucía | 4.205 | 11.100 | 37,9 | 7,78 % |

Qué revela:

- Navarra, La Rioja, País Vasco, Ceuta, Melilla y Cataluña tienen menos de 500 unidades válidas en el mes. En un segmento concreto (por ejemplo, servicios TIC en Navarra) quedarían muy pocos casos.
- En Navarra, País Vasco y Cataluña el problema no es la proporción de válidas, que es similar al resto, sino que la fuente tiene pocas unidades en total para el tamaño de esas comunidades. Una posible explicación, que no hemos comprobado, es que publican buena parte de sus licitaciones en plataformas autonómicas propias que no están en este fichero.

### 4.7 Historial por órgano de contratación

En la versión vigente hay 5.397 órganos de contratación. 3.155 tienen al menos una unidad válida. De ellos, 1.105 (35 %) tienen una sola, y solo 551 tienen 10 o más. Con un mes de datos, una referencia de descuento por órgano sería poco fiable para la mayoría.

## 5. Pipeline de limpieza

El pipeline tiene dos scripts que se ejecutan en orden. Los pasos exactos para reproducirlo están en [`data/README.md`](../../data/README.md).

```
ZIP de PLACSP (122 ficheros .atom)
  → src/parse_placsp.py → data/interim/202603_lotes/ (entradas, resultados, lotes, resumen_ficheros)
  → src/build_silver.py → data/silver/202603/unidades_silver.csv
```

### 5.1 Carga

- **Entrada:** `licitacionesPerfilesContratanteCompleto3_202603.zip`, descargado de la web de PLACSP y verificado con su SHA256 (sección 2). El original se guarda sin modificar en `data/raw/`.
- **[`src/parse_placsp.py`](../../src/parse_placsp.py)** lee cada fichero ATOM entrada a entrada y escribe cuatro CSV:
  - `entradas.csv`: una fila por versión de licitación (60.717), con estado, tipo de contrato, procedimiento, NUTS, país, CPV, presupuesto sin IVA y número de lotes.
  - `lotes.csv`: una fila por lote y versión, con su presupuesto sin IVA.
  - `resultados.csv`: una fila por resultado de adjudicación, con importe adjudicado sin IVA, oferta mínima y número de ofertas.
  - `resumen_ficheros.csv`: recuento de entradas, resultados, lotes y entradas borradas por fichero.
- Los datos del adjudicatario no se extraen (D15).

### 5.2 Transformaciones

[`src/build_silver.py`](../../src/build_silver.py) aplica, en este orden:

1. **Versión vigente (D7):** una fila por `entry_id`, la de mayor `updated`. Quedan 37.519 licitaciones, 27.766 lotes y 33.409 resultados.
2. **Alcance y territorio (D10):** marca `tipo_fuera_alcance` y calcula `ambito_territorial`, `nuts1` y `nuts2`.
3. **Unidades de análisis (D6):** un lote si la licitación tiene lotes y la licitación completa si no. El presupuesto de la unidad es el del lote o el de la licitación (D12).
4. **Importes (D8, D9):** cuenta una sola vez los importes positivos idénticos e ignora los ceros cuando hay un importe positivo.
5. **Banderas de calidad:** `adjudicacion_ambigua` (D14), `sin_precio` (D9), `sin_adjudicacion` (D11) y `sin_resultado_registrado`.
6. **Descuento y motivo (D4, D13):** calcula el ratio adjudicado / presupuesto y asigna un único `motivo_exclusion` por orden de prioridad. El descuento solo se guarda en las unidades válidas.

No se borra ninguna unidad: las excluidas se conservan con su motivo.

### 5.3 Validación

Al terminar, `build_silver.py` imprime estos controles. Los valores son los obtenidos al ejecutar el pipeline sobre el fichero de marzo de 2026 y coinciden con los de `data/README.md`:

| Control | Resultado |
|---|---|
| Filas en `entradas.csv` | 60.717 |
| Licitaciones vigentes | 37.519 |
| Lotes vigentes | 27.766 |
| Resultados vigentes | 33.409 |
| Incoherencias entre `n_lotes` y `lotes.csv` | 0 |
| Resultados sin unidad | 0 |
| Unidades | 58.460 |
| Unidades con adjudicación ambigua | 323 |
| Descuento mediano (válidas) | 5,49 % |

Los controles adicionales sobre la silver (duplicados, nulos y rangos) están en la sección 4.

### 5.4 Salida

`data/silver/202603/unidades_silver.csv`: una fila por unidad de análisis, 58.460 filas y 20 columnas, sin datos del adjudicatario. Es la entrada de la Actividad 2. No se versiona en Git y se regenera con los pasos de `data/README.md`.

## 6. Conclusiones y limitaciones

### 6.1 Qué muestran los datos

De las 58.460 unidades de análisis de marzo de 2026, 23.947 son válidas para calcular el descuento. Las 34.513 restantes quedan excluidas por un motivo registrado en `unidades_silver.csv`. La mayoría son unidades sin adjudicar (24.846), lo que confirma que el producto no puede describir la adjudicación de las licitaciones que siguen abiertas.

Sobre las unidades válidas, el descuento mediano es del 5,49 %, con mucha dispersión: el 29,1 % se adjudica sin descuento y el 10 % con más del 35,88 %. La mediana varía por tipo de contrato (2,82 % en suministros, 7,46 % en servicios y 6,42 % en obras). Estas cifras son **provisionales**: dependen de D12 (cálculo por lote o por licitación en licitaciones con lotes). Si el equipo y Julio Valero eligen el cálculo por licitación, habrá que recalcularlas.

El número de ofertas está disponible en todas las unidades válidas (mediana de 2; el 41,6 % recibió una sola), lo que responde a la duda planteada en `00_ideas.md`. Pero es información posterior a la oferta: no se conoce en una licitación abierta, así que no sirve para estimar el descuento y solo se usa como contexto histórico.

### 6.2 Si los datos sirven para la idea

Sí para la versión descriptiva del producto: hay suficientes unidades válidas para mostrar una distribución del descuento por tipo de contrato y por ámbito territorial, con la limitación de que la muestra cubre un mes.

No sirven para estimar el descuento que obtendría una pyme concreta. Tampoco describen las licitaciones menores, porque PLACSP excluye los contratos menores según la fuente, y las pymes compiten mucho en ese segmento. Y para segmentos pequeños (una comunidad con pocas unidades, o un órgano concreto) un mes no da casos suficientes.

### 6.3 Limitaciones

- **Un solo mes.** El fichero de marzo de 2026 cubre las fechas de actualización del 27/02 al 31/03/2026. No permite estudiar estacionalidad ni repetibilidad (pregunta abierta a Julio Valero).
- **Contratos menores excluidos.** La fuente no los incluye, lo que limita la representatividad para pymes (D1).
- **Territorios con pocas unidades válidas.** Navarra (35), Melilla (111), La Rioja (134), Ceuta (148), País Vasco (159) y Cataluña (405) tienen pocas unidades en el mes. En Navarra, País Vasco y Cataluña la fuente tiene pocas unidades en total, posiblemente porque publican en plataformas propias (sin comprobar). Un análisis por comunidad sería poco fiable en ellas.
- **Poco historial por órgano.** El 35 % de los órganos con unidades válidas tiene una sola, y solo 551 tienen 10 o más.
- **Presupuesto por lote inconsistente en la fuente.** En 356 de 6.825 licitaciones con lotes, la suma de los lotes no coincide con el presupuesto total. Se documenta como limitación de PLACSP y no se corrige (D12).
- **Presupuestos a cero.** Hay 185 licitaciones con presupuesto total 0 y 1.298 lotes a 0. Quedan fuera del descuento (D13).
- **Adjudicaciones ambiguas.** Los lotes con varios importes adjudicados distintos quedan excluidos (323 unidades en la versión vigente, D14). Sin identificadores de adjudicatario no podemos distinguir si son duplicados o adjudicatarios reales.
- **Licitaciones con muchas ofertas.** 18 unidades de 8 licitaciones tienen 50 o más ofertas. Pueden ser acuerdos marco, que tienen una lógica de precios distinta. Se conservan y quedan pendientes de revisión.
- **Muestra de descuentos.** El descuento se calcula sobre adjudicaciones ya cerradas. No recoge el importe de cada oferta presentada, solo el adjudicado, la oferta mínima y el número de ofertas.

### 6.4 Qué falta y hacia dónde se amplía

- **Más meses.** Ampliar a todo 2025, como propone D16, aumentaría los casos por comunidad y por órgano y permitiría comprobar si el descuento es estable entre meses. El pipeline funciona por fichero mensual, así que la ampliación consiste en repetirlo por mes.
- **Sector (CPV).** `entradas.csv` incluye el código CPV, pero no pasa a `unidades_silver.csv`. Si el producto agrupa por sector (por ejemplo, TIC), habrá que incorporarlo.
- **Número de ofertas.** Está en `resultados.csv` y no en la silver. Al ser información posterior a la oferta, no sirve para estimar el descuento. Solo habría que incorporarlo si el equipo decide mostrarlo como contexto histórico.
- **Órgano de contratación.** Está en `entradas.csv` (`organo_summary`) y no en la silver. Hace falta si se ofrece una referencia por órgano.
- **Licitaciones de plataformas autonómicas.** Comprobar si las comunidades con poca cobertura publican en otra fuente y si se puede incorporar.

### 6.5 Siguientes pasos

1. Confirmar con Julio Valero el cálculo por lote o por licitación (D12) y, si cambia, volver a ejecutar `build_silver.py`.
2. Decidir si el producto necesita más de un mes de datos para el MVP.
3. Revisar las 8 licitaciones con 50 o más ofertas y decidir si se excluyen o se marcan.
4. Decidir qué columnas de 6.4 (CPV, número de ofertas, órgano) se incorporan a la silver para la Actividad 2.
