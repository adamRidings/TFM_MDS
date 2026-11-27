# Registro de decisiones

Actividad 1 · Fuente PLACSP, fichero de marzo de 2026.
Las decisiones marcadas como **provisional** se revisarán con el equipo y con Julio Valero antes de darlas por cerradas.

## D1. Fuente
PLACSP (Ministerio de Hacienda), licitaciones de perfiles del contratante sin contratos menores. Fichero `licitacionesPerfilesContratanteCompleto3_202603.zip`, accedido el 09/11/2026. SHA256 y condiciones de reutilización en la ficha de fuente.

## D2. Clave de expediente
La clave expediente + órgano de contratación, extraída del `<summary>`, es un atributo informativo. El UUID (`schemeName="TED"`) solo aparece en 66 de 416 entradas de la cabecera, así que no sirve como clave. Se han observado 8 `entry_id` con dos claves y ninguna clave con dos `entry_id`.

## D3. Presupuesto de la licitación
Presupuesto de la licitación sin IVA = `ProcurementProject/BudgetAmount/TaxExclusiveAmount`. `TotalAmount` incluye IVA. `EstimatedOverallContractAmount` no es el presupuesto base: en 2025-0099 y 6104/2025 es exactamente el doble del presupuesto sin IVA.

## D4. Descuento y validez
Descuento = 1 − adjudicado / presupuesto, ambos sin IVA. El cociente adjudicado / presupuesto es válido si está entre 0,05 y 1, ambos incluidos. Un cociente de exactamente 1 (descuento 0) es válido.

Se contrastó con la celda `descuento_valido` del notebook sobre 120 licitaciones de la cabecera: 114 válidas, 4 excluidas como `adjudicado_implausiblemente_bajo` y 2 como `adjudicado_supera_presupuesto`. El límite inferior es inclusivo: `build_silver.py` excluye solo los ratios menores que 0,05 (`ratio < 0.05`). En la versión de marzo de 2026 ninguna unidad tiene ratio exactamente 0,05, así que la decisión no cambia ninguna cifra (comprobado el 12/11/2026).

## D5. Datos del adjudicatario
Los datos identificativos del adjudicatario no pasan a silver ni al repositorio. Ver D15.

## D6. Unidad de análisis
La licitación se identifica por `entry_id`. La unidad de cálculo es el lote si la licitación tiene lotes, y la licitación completa si no los tiene.

## D7. Versión vigente
Para cada `entry_id` se toma la entrada de mayor `updated`, incluida la cabecera del fichero `licitacionesPerfilesContratanteCompleto3.atom`. Los resultados se unen a su versión por `fichero` + `entry_id` + `updated`. De las 37.519 licitaciones, 14.773 tienen dos o más versiones.

## D8. Duplicados idénticos
Dentro de cada `entry_id` + `lote_id`, los importes positivos idénticos cuentan una sola vez. Caso de referencia: 13327986, lote 2, importe 924.018,30 €, aparece en dos bloques idénticos del XML y cuenta una vez. Si hay importes positivos distintos, aplica D14.

## D9. Importe adjudicado y ceros
El importe adjudicado es el `TaxExclusiveAmount` del bloque de resultado con adjudicatario.
- Si un lote tiene un importe positivo, los ceros del mismo lote son redundantes y no cuentan. Caso 6092002: dos bloques, con 0 € y con 15.920 €; se queda 15.920 €.
- Si un lote solo tiene ceros, la unidad se marca `sin_precio` y queda fuera del descuento. Caso 18964577: lotes adjudicados con importe 0 en el registro original de PLACSP.

`LowerTenderAmount` (oferta mínima) se guarda como variable informativa y no sustituye al importe adjudicado.

## D10. Alcance y ámbito territorial
**Alcance:** tipos de contrato 1 (suministros), 2 (servicios) y 3 (obras), según la lista oficial ContractCode-2.08. En la versión vigente son 35.331 de 37.519 licitaciones (94 %). El resto se conserva con `tipo_fuera_alcance = true`.

**NUTS:** en silver se conserva el código original. Para el análisis se derivan `nuts1 = nuts[:3]` y `nuts2 = nuts[:4]`.

**Ámbito (`ambito_territorial`)**, en este orden:
- `extra_regio`: código NUTS que empieza por `ESZ` (Extra-Regio NUTS 1, 2 y 3 según la lista TED: `ESZ`, `ESZZ`, `ESZZZ`). Confirmado el 12/11/2026 con la lista de códigos NUTS de TED para España.
- `espana_nuts`: código NUTS español con región.
- `nacional_espana`: código `ES` sin región, o sin NUTS con país de ejecución `ES`.
- `extranjero_ejecucion`: NUTS o país de ejecución distinto de `ES`.
- `territorio_desconocido`: sin NUTS ni país de ejecución.

No se elimina ningún registro. Cada filtro se aplica en el análisis.

## D11. Sin adjudicación (propuesta, pendiente de aprobación del equipo).
Las unidades sin resultado en estado EV, PUB, PRE o ANUL se marcan `sin_adjudicacion = true` y quedan fuera del descuento. No se borran. En total son 24.846 unidades, e incluyen licitaciones sin lotes y lotes.

Dentro de las 6.825 licitaciones con lotes, 2.954 no tienen ningún resultado por lote (EV 1.558, PUB 1.362, PRE 23, ANUL 11) y 3.871 sí lo tienen.

## D12. Presupuesto de referencia en licitaciones con lotes (provisional)
En licitaciones con lotes, el descuento se calcula con `presupuesto_lote_sin_iva` y no con el presupuesto total.

Motivo: en la versión vigente, de las 6.825 licitaciones con lotes, 6.469 cuadran (la suma de lotes coincide con el total con una diferencia de 1 € o menos) y 356 no. Las 356 tienen cocientes exactos (2, 3, 4, 5, 10, 13 o 0,5), lo que apunta a una inconsistencia de la fuente y no a un error de lectura. Caso de referencia: 19153029, con 13 lotes que suman 9.822,52 € frente a un total de 39.290,08 €. Se documenta como limitación de la fuente y no se corrige.

## D13. Presupuestos a cero (provisional)
Hay 185 licitaciones con presupuesto total 0 y 1.298 lotes con presupuesto 0 en 184 licitaciones. Las unidades con presupuesto 0 quedan fuera del descuento con el motivo `presupuesto_cero`. No hay lotes con presupuesto negativo ni nulo.

## D14. Adjudicación ambigua (aprobada)
Si un mismo `entry_id` + `lote_id` tiene varios importes adjudicados positivos distintos, la unidad se marca `adjudicacion_ambigua` y queda fuera del descuento. Sobre todas las versiones son 442 grupos; en la versión vigente son 323 unidades. De los 442, 59 difieren 1 € o menos y 383 más de 1 €. No se intentan unificar los redondeos.

## D15. Privacidad y adjudicatarios (aprobada)
No se guardan identificadores del adjudicatario: ni NIF, ni nombre, ni huella. En los ficheros de marzo aparecen 2.150 líneas con NIF de persona física dentro de `WinningParty`. La huella SHA-256 sin clave se descartó: en autónomos el nombre es dato personal, y una huella así es comprobable con una lista de nombres. Se eliminó `adjudicatario_huella` del parser y de `resultados.csv` el 12/11/2026.

## D16. Revisión de ficha de fuente, privacidad y granularidad (aprobada)
Tras revisar la sección 2 de `docs/entregas/01_python.md` frente a la lista de verificación de la Actividad 1, se confirma que la documentación de la fuente cumple con los criterios exigidos y se deja constancia de los siguientes puntos para trazabilidad:

- **Frecuencia:** se confirma que PLACSP actualiza sus ficheros diariamente con las modificaciones del día anterior y que el paquete mensual recoge las actualizaciones hasta el día previo a su generación.
- **Condiciones de uso:** se verifican y citan explícitamente los artículos 7 y 8 del Real Decreto 1495/2011 junto con la página de datos abiertos del Ministerio de Hacienda, eliminando cualquier referencia no contrastada al apartado 8.1.
- **Privacidad:** se ratifica lo establecido en D15. Los ATOM originales contienen NIF de personas físicas adjudicatarias (`WinningParty`), pero ningún identificador ni huella pasa a la capa *silver* ni al repositorio (que solo aloja código, documentación y, en su caso, salidas agregadas).
- **Granularidad y cobertura:** en la Actividad 1 la tabla intermedia mantiene una fila por versión de licitación (D6, D7) sobre la muestra de marzo de 2026, excluyendo contratos menores y reflejando la incorporación progresiva de entidades desde 2012. Se deja nota de que, aunque este esquema es válido para el análisis exploratorio actual, de cara al Producto Mínimo Viable (PMV) se ampliará la cobertura temporal para trabajar con el ejercicio completo de 2025.

## Pendientes

Para confirmar con Julio Valero y el equipo:
- Para "conocido antes de ofertar", ¿se usa el primer presupuesto publicado o el último antes del plazo?
- Con varios lotes, ¿el descuento se calcula por lote o por licitación? (ver D12)
- ¿Un mes de datos basta para el MVP o se espera repetibilidad en varios meses?
- ¿Territorio toda España o una comunidad como caso de estudio?
- ¿Hace falta entrevistar a alguien o basta el backtest con ejemplo?

Técnicos:
- Opcional: contrastar también en la tabla de Eurostat que `ESZZZ` es extra-regio.
