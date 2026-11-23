# Datos del proyecto

Este directorio contiene los datos locales del proyecto. Los ficheros de `raw/`, `interim/` y `silver/` no se versionan en Git (ver `.gitignore`), así que hay que regenerarlos con los pasos de esta página.

## Fuente

- **Conjunto:** licitaciones publicadas en los perfiles del contratante de la Plataforma de Contratación del Sector Público (PLACSP), excluyendo contratos menores.
- **Publicador:** Ministerio de Hacienda, portal de datos abiertos.
- **Fichero usado:** `licitacionesPerfilesContratanteCompleto3_202603.zip`.
- **SHA256:** `82146676D60A58BBD3041883DDCF35BA09EC2361A7E3085A7AF49C959A32E77D`.
- **Tamaño:** 194.593.012 bytes.
- **Periodo de actualizaciones:** 27/02/2026 a 31/03/2026.
- **Condiciones de reutilización:** modalidad básica. Citar PLACSP y la fecha de última actualización. Más detalle en `docs/entregas/01_python.md`.

## Cómo obtener los datos

1. Descargar el ZIP desde la página de datos abiertos de Hacienda (https://www.hacienda.gob.es/es-ES/GobiernoAbierto/Datos%20Abiertos/Paginas/Datosabiertos.aspx) y guardarlo en `data/raw/`.
2. Comprobar el SHA256 con `Get-FileHash`. Debe coincidir con el valor de arriba.
3. Extraer el ZIP en `data/raw/202603/`. Quedan 122 ficheros `.atom`.

## Pasos de procesamiento

Ejecutar desde la raíz del repositorio, con el entorno virtual activo y las dependencias de `requirements.txt` instaladas:

```powershell
# 1. Parsear los .atom a data\interim\202603_lotes
python src\parse_placsp.py data\interim\202603_lotes $(Get-ChildItem data\raw\202603\*.atom | ForEach-Object FullName)

# 2. Generar la capa silver
python src\build_silver.py
```

El paso 1 escribe `entradas.csv`, `resultados.csv`, `lotes.csv` y `resumen_ficheros.csv`. El paso 2 lee esos ficheros y escribe `silver/202603/unidades_silver.csv`. Ambos pasos sobrescriben sus salidas.

Las cifras de control que deben aparecer al final del paso 2 son:

| Control | Valor esperado |
|---|---|
| Filas en `entradas.csv` (todas las versiones) | 60.717 |
| Licitaciones vigentes | 37.519 |
| Lotes vigentes | 27.766 |
| Resultados vigentes | 33.409 |
| Incoherencias `n_lotes` | 0 |
| Resultados sin unidad | 0 |
| Unidades | 58.460 |
| Unidades con adjudicación ambigua | 323 |
| Descuento mediano (válidas) | 5,49 % |

## Estructura

- `raw/`: ZIP original y los `.atom` extraídos. Sin modificar.
- `interim/202603_lotes/`: CSV intermedios generados por el parser.
- `silver/202603/unidades_silver.csv`: salida limpia, una fila por unidad (lote o licitación sin lotes). Es la entrada de la Actividad 2.

## Variables principales de `unidades_silver.csv`

- `entry_id`, `lote_id`: identificadores de la licitación y del lote (vacío si no hay lotes).
- `updated`: fecha de la versión vigente de la licitación.
- `tipo_contrato`, `tipo_fuera_alcance`: tipo de contrato y si queda fuera del alcance (tipos 1, 2 y 3).
- `ambito_territorial`, `nuts1`, `nuts2`: territorio de ejecución.
- `estado`: estado de la licitación en la versión vigente.
- `presupuesto_unidad`: presupuesto sin IVA del lote o de la licitación.
- `adjudicado_sin_iva`, `ratio_adjudicado_presupuesto`, `descuento`: importe adjudicado y descuento.
- `adjudicacion_ambigua`, `sin_precio`, `sin_adjudicacion`, `sin_resultado_registrado`: indicadores de exclusión.
- `motivo_exclusion`: motivo principal de exclusión; `valida` si la unidad entra en el cálculo.

Sin datos del adjudicatario: no se guarda NIF, nombre ni identificador alguno.