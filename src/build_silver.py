"""Construye la capa silver a nivel de unidad de análisis.

Unidad: un lote si la licitación tiene lotes; la licitación completa si no.
Entrada:  data/interim/202603_lotes/  (entradas.csv, resultados.csv, lotes.csv)
Salida:   data/silver/202603/unidades_silver.csv

Reglas (ver docs/decisiones.md):
  D6  unidad de análisis = entry_id
  D7  versión vigente = mayor updated por entry_id
  D8  un resultado por entry_id + lote_id; importes positivos distintos = ambigüedad
  D9  importe adjudicado = TaxExclusiveAmount; los importes 0 no cuentan
  D10 alcance tipos 1-3; ámbito según NUTS y país de ejecución
  D11 unidades sin resultado en estado EV, PUB, PRE o ANUL = sin_adjudicacion
  Descuento = 1 - adjudicado / presupuesto; válido si adjudicado / presupuesto está entre 0,05 y 1
"""
from pathlib import Path

import pandas as pd

ENTRADA = Path('data/interim/202603_lotes')
SALIDA = Path('data/silver/202603')
CLAVES = ['fichero', 'entry_id', 'updated']
CLAVE_UNIDAD = CLAVES + ['lote_id']
ESTADOS_SIN_ADJUDICAR = {'EV', 'PUB', 'PRE', 'ANUL'}
TIPOS_EN_ALCANCE = {'1', '2', '3'}
COLUMNAS = CLAVES + [
    'lote_id', 'tipo_contrato', 'tipo_fuera_alcance', 'ambito_territorial',
    'nuts1', 'nuts2', 'estado', 'presupuesto_unidad', 'adjudicado_sin_iva',
    'ratio_adjudicado_presupuesto', 'descuento', 'n_importes',
    'adjudicacion_ambigua', 'sin_precio', 'sin_adjudicacion',
    'sin_resultado_registrado', 'motivo_exclusion',
]


def leer(nombre):
    """Lee un CSV del parser como texto, sin convertir vacíos en NaN."""
    return pd.read_csv(ENTRADA / nombre, dtype=str, keep_default_na=False)


def numero(serie):
    """Convierte texto a número; vacío o no numérico pasa a NaN."""
    return pd.to_numeric(serie.where(serie != ''), errors='coerce')


def version_vigente(entradas):
    """Conserva una fila por entry_id: la de mayor updated (D7)."""
    e = entradas.assign(updated_dt=pd.to_datetime(entradas['updated'], utc=True, errors='coerce'))
    e = e.sort_values('updated_dt').drop_duplicates('entry_id', keep='last')
    return e.drop(columns='updated_dt')


def ambito(nuts, pais):
    """Ámbito territorial según NUTS y país de ejecución (D10)."""
    if nuts.startswith('ESZ'):
        return 'extra_regio'
    if nuts.startswith('ES'):
        return 'espana_nuts' if len(nuts) >= 3 else 'nacional_espana'
    if nuts:
        return 'extranjero_ejecucion'
    if pais == 'ES':
        return 'nacional_espana'
    if pais:
        return 'extranjero_ejecucion'
    return 'territorio_desconocido'


def construir(entradas, lotes, resultados):
    """Devuelve una fila por unidad de análisis."""
    # Unidades: lotes de las licitaciones con lotes, y la licitación completa si no tiene
    n_lotes = numero(entradas['n_lotes']).fillna(0)
    sin_lotes = entradas.loc[n_lotes == 0, CLAVES + ['presupuesto_sin_iva']]
    sin_lotes = sin_lotes.assign(lote_id='').rename(columns={'presupuesto_sin_iva': 'presupuesto_unidad'})
    con_lotes = lotes.rename(columns={'presupuesto_lote_sin_iva': 'presupuesto_unidad'})
    con_lotes = con_lotes[CLAVE_UNIDAD + ['presupuesto_unidad']]
    unidades = pd.concat([con_lotes, sin_lotes], ignore_index=True)
    unidades['presupuesto_unidad'] = numero(unidades['presupuesto_unidad'])

    # Resultados por unidad (D8, D9)
    res = resultados.assign(adj=numero(resultados['adjudicado_sin_iva']))
    con_res = res[CLAVE_UNIDAD].drop_duplicates().assign(tiene_resultado=True)
    pos = res.loc[res['adj'] > 0, CLAVE_UNIDAD + ['adj']].drop_duplicates()
    pos_u = pos.groupby(CLAVE_UNIDAD)['adj'].agg(n_importes='count', adj_min='min').reset_index()

    atributos = entradas[CLAVES + ['estado', 'tipo_contrato', 'tipo_fuera_alcance',
                                   'ambito_territorial', 'nuts1', 'nuts2']]
    unidades = (unidades
                .merge(con_res, on=CLAVE_UNIDAD, how='left')
                .merge(pos_u, on=CLAVE_UNIDAD, how='left')
                .merge(atributos, on=CLAVES, how='left'))
    unidades['tiene_resultado'] = unidades['tiene_resultado'].fillna(False).astype(bool)
    unidades['n_importes'] = unidades['n_importes'].fillna(0).astype(int)

    # Banderas de calidad
    adj = unidades['adj_min'].where(unidades['n_importes'] == 1)
    en_sin_adj = unidades['estado'].isin(ESTADOS_SIN_ADJUDICAR)
    unidades['adjudicado_sin_iva'] = adj
    unidades['adjudicacion_ambigua'] = unidades['n_importes'] > 1
    unidades['sin_precio'] = unidades['tiene_resultado'] & (unidades['n_importes'] == 0)
    unidades['sin_adjudicacion'] = ~unidades['tiene_resultado'] & en_sin_adj
    unidades['sin_resultado_registrado'] = ~unidades['tiene_resultado'] & ~en_sin_adj

    # Descuento y motivo de exclusión (el último de la lista tiene prioridad)
    pres = unidades['presupuesto_unidad']
    ratio = (adj / pres).where((pres > 0) & adj.notna())
    unidades['ratio_adjudicado_presupuesto'] = ratio
    reglas = [
        (ratio.notna() & (ratio < 0.05), 'adjudicado_implausiblemente_bajo'),
        (ratio.notna() & (ratio > 1.0), 'adjudicado_supera_presupuesto'),
        (pres == 0, 'presupuesto_cero'),
        (pres.isna(), 'presupuesto_nulo'),
        (unidades['sin_precio'], 'sin_precio'),
        (unidades['adjudicacion_ambigua'], 'adjudicacion_ambigua'),
        (unidades['sin_resultado_registrado'], 'sin_resultado_registrado'),
        (unidades['sin_adjudicacion'], 'sin_adjudicacion'),
        (unidades['tipo_fuera_alcance'], 'tipo_fuera_alcance'),
    ]
    motivo = pd.Series('', index=unidades.index)
    for cond, nombre in reglas:
        motivo[cond.fillna(False).astype(bool)] = nombre
    unidades['motivo_exclusion'] = motivo
    unidades['descuento'] = (1 - ratio).where(motivo == '')
    unidades['motivo_exclusion'] = motivo.replace('', 'valida')
    return unidades


def main():
    todas = leer('entradas.csv')
    entradas = version_vigente(todas)
    print('filas en entradas.csv (todas las versiones):', len(todas))
    print('licitaciones en version vigente:', len(entradas))
    entradas = entradas.assign(
        tipo_fuera_alcance=~entradas['tipo_contrato'].isin(TIPOS_EN_ALCANCE),
        ambito_territorial=[ambito(n, p) for n, p in zip(entradas['nuts'], entradas['pais_ejecucion'])],
        nuts1=entradas['nuts'].str[:3],
        nuts2=entradas['nuts'].str[:4],
    )

    vigente = entradas[CLAVES]
    lotes = leer('lotes.csv').merge(vigente, on=CLAVES)
    resultados = leer('resultados.csv').merge(vigente, on=CLAVES)
    print('lotes en version vigente:', len(lotes))
    print('resultados en version vigente:', len(resultados))

    # Coherencia: n_lotes > 0 debe coincidir con tener filas en lotes.csv
    con_filas = set(map(tuple, lotes[CLAVES].drop_duplicates().values))
    n = numero(entradas['n_lotes']).fillna(0)
    incoh = sum((tuple(k) in con_filas) != (x > 0)
                for k, x in zip(entradas[CLAVES].values, n))
    print('incoherencias n_lotes frente a lotes.csv (debe ser 0):', incoh)

    unidades = construir(entradas, lotes, resultados)

    huerfanos = (resultados[CLAVE_UNIDAD].drop_duplicates()
                 .merge(unidades[CLAVE_UNIDAD].drop_duplicates(), on=CLAVE_UNIDAD, how='left', indicator=True))
    print('resultados sin unidad (debe ser 0):', (huerfanos['_merge'] == 'left_only').sum())

    print('unidades:', len(unidades))
    print('unidades con adjudicacion ambigua:', unidades['adjudicacion_ambigua'].sum())
    print(unidades['motivo_exclusion'].replace('', 'valida').value_counts().to_string())
    ok = unidades['motivo_exclusion'] == 'valida'
    print('descuento mediano (validas):', round(unidades.loc[ok, 'descuento'].median(), 4))

    SALIDA.mkdir(parents=True, exist_ok=True)
    unidades[COLUMNAS].to_csv(SALIDA / 'unidades_silver.csv', index=False)
    print('guardado:', SALIDA / 'unidades_silver.csv')


if __name__ == '__main__':
    main()