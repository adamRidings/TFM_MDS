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
| Unidad de cada fila | Entrada de una versión | Unidad de análisis: lote o licitación sin lotes |
| Licitaciones distintas | 37.519 | 37.519 (solo versión vigente) |

Distribución de motivos de exclusión en silver. Cada unidad tiene un único motivo, por orden de prioridad:

| Motivo | Unidades |
|---|---|
| valida | 23.947 |
| sin_adjudicacion | 24.846 |
| tipo_fuera_alcance | 3.928 |
| sin_precio | 2.974 |
| sin_resultado_registrado | 1.435 |
| adjudicado_implausiblemente_bajo | 579 |
| adjudicacion_ambigua | 313 |
| presupuesto_cero | 273 |
| adjudicado_supera_presupuesto | 165 |
| **Total** | **58.460** |

El descuento mediano en las unidades válidas es del 5,49 %.

Nota sobre la adjudicación ambigua: en la versión vigente hay 323 unidades con `adjudicacion_ambigua = true`. La tabla anterior cuenta 313 porque, según el orden de prioridad, las otras 10 tienen como motivo principal `tipo_fuera_alcance` (tipos de contrato fuera de 1, 2 y 3). Ambas marcas se conservan en `unidades_silver.csv`; la tabla solo muestra un motivo por unidad.

## 4. Calidad de datos y EDA

### 4.1 Valores ausentes

Cifras sobre la muestra completa (60.717 filas, todas las versiones) y sobre la versión vigente (37.519 licitaciones).

| Campo | Muestra completa | Versión vigente | Tratamiento |
|---|---|---|---|
| `nuts` | 81 | 53 | No se rellena. Todas las licitaciones vigentes sin NUTS tienen país de ejecución informado |
| `pais_ejecucion` | 7 | 0 | No se rellena. En la vigente, ninguna licitación queda sin NUTS y sin país |
| `cpv` | 439 | 300 | No se rellena. Las 300 vigentes son de tipo 50, fuera de alcance (D10) |

Solo `nuts` y `pais_ejecucion` tienen efecto en el análisis, y ese efecto está resuelto por la regla de `ambito_territorial` (D10). Los nulos de `cpv` no afectan a ninguna unidad analizada. Además, 5 licitaciones de la versión vigente tienen NUTS y no tienen país de ejecución. Su ámbito se asigna por el NUTS, así que no requieren tratamiento.

### 4.2 Duplicados, valores fuera de rango y controles de coherencia

| Control | Resultado | Acción |
|---|---|---|
| Duplicados por `fichero` + `entry_id` + `updated` en `entradas.csv` | 0 | Ninguna |
| Duplicados por `entry_id` + `lote_id` en `unidades_silver.csv` | 0 | Ninguna. La deduplicación de importes idénticos (D8) se aplica antes |
| Importes adjudicados negativos | 0 | Ninguna |
| Presupuesto de unidad menor o igual que 0 | 2.000 unidades | Todas quedan excluidas: 273 con motivo `presupuesto_cero` y 1.727 con otro motivo previo. Ninguna es válida |
| Ratio adjudicado / presupuesto fuera de 0,05–1 en unidades válidas | 0 | Ninguna. Las 23.947 válidas cumplen la regla de D4 |
| Descuento mediano en unidades válidas | 5,49 % | Cifra de referencia, calculada sobre las 23.947 válidas |

Los controles se han ejecutado sobre `unidades_silver.csv` tras corregir el guardado del motivo de exclusión. Las unidades válidas tienen ahora `motivo_exclusion = valida`, de modo que cada unidad tiene un único valor en esa columna.

## 5. Conclusiones y limitaciones

### 5.1 Qué muestran los datos

De las 58.460 unidades de análisis de marzo de 2026, 23.947 son válidas para calcular el descuento. Las 34.513 restantes quedan excluidas por un motivo registrado en `unidades_silver.csv`. La mayoría son unidades sin adjudicar (24.846), lo que confirma que el producto no puede describir la adjudicación de las licitaciones que siguen abiertas.

Sobre las unidades válidas, el descuento mediano es del 5,49 %. Esta cifra es **provisional**: depende de D12 (cálculo por lote o por licitación en licitaciones con lotes). Si el equipo y Julio Valero eligen el cálculo por licitación, habrá que recalcularla.

### 5.2 Si los datos sirven para la idea

Sí para la versión descriptiva del producto: hay suficientes unidades válidas para mostrar una distribución del descuento por tipo de contrato y por ámbito territorial, con la limitación de que la muestra cubre un mes.

No sirven para estimar el descuento que obtendría una pyme concreta. Tampoco describen las licitaciones menores, porque PLACSP excluye los contratos menores según la fuente, y las pymes compiten mucho en ese segmento.

### 5.3 Limitaciones

- **Un solo mes.** El fichero de marzo de 2026 cubre las fechas de actualización del 27/02 al 31/03/2026. No permite estudiar estacionalidad ni repetibilidad (pregunta abierta a Julio Valero).
- **Contratos menores excluidos.** La fuente no los incluye, lo que limita la representatividad para pymes (D1).
- **Presupuesto por lote inconsistente en la fuente.** En 356 de 6.825 licitaciones con lotes, la suma de los lotes no coincide con el presupuesto total. Se documenta como limitación de PLACSP y no se corrige (D12).
- **Presupuestos a cero.** Hay 185 licitaciones con presupuesto total 0 y 1.298 lotes a 0. Quedan fuera del descuento (D13).
- **Adjudicaciones ambiguas.** Los lotes con varios importes adjudicados distintos quedan excluidos (323 unidades en la versión vigente, D14). Sin identificadores de adjudicatario no podemos distinguir si son duplicados o adjudicatarios reales.
- **Muestra de descuentos.** El descuento se calcula sobre adjudicaciones ya cerradas. No recoge las ofertas presentadas ni el número de licitadores, que no están en el fichero como variables utilizables.

### 5.4 Siguientes pasos

1. Confirmar con Julio Valero el cálculo por lote o por licitación (D12) y, si cambia, volver a ejecutar `build_silver.py`.
2. Decidir si el producto necesita más de un mes de datos para el MVP.
