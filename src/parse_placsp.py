"""Parseo en streaming de ficheros .atom de PLACSP a tablas planas.

Entrada : uno o varios .atom (data/raw/...).
Salida  : CSV con una fila por <entry> (versión de una licitación) y otro
          con una fila por TenderResult (resultado, por lote si lo hay).
Se usan nombres locales de etiqueta para no depender de los prefijos de
namespace. No se interpreta ningún código: se guardan tal cual.
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd


def ln(tag):
    """Nombre local de una etiqueta (sin namespace)."""
    return tag.rsplit("}", 1)[-1]


def child(el, name):
    """Primer hijo directo con ese nombre local, o None."""
    if el is None:
        return None
    for c in el:
        if ln(c.tag) == name:
            return c
    return None


def path_text(el, *names):
    """Texto del elemento al final de una ruta de hijos directos, o None."""
    for n in names:
        el = child(el, n)
        if el is None:
            return None
    return (el.text or "").strip() or None

RE_SUMMARY = re.compile(
    r"Id licitaci[oó]n:\s*(?P<exp>.*?);\s*"
    r"[ÓO]rgano de Contrataci[oó]n:\s*(?P<org>.*?)(?:;|$)",
    re.IGNORECASE | re.DOTALL,
)


def parse_entry(entry, fichero):
    """Devuelve (fila_entrada, [filas_resultado]) para un <entry>."""
    cfs = child(entry, "ContractFolderStatus")
    summary = (child(entry, "summary").text or "") if child(entry, "summary") is not None else ""
    m = RE_SUMMARY.search(summary)
    exp_sum = m.group("exp").strip() if m else None
    org_sum = m.group("org").strip() if m else None

    proj = child(cfs, "ProcurementProject")
    entry_id = path_text(entry, "id")
    fila = {
        "fichero": fichero,
        "entry_id": entry_id,
        "updated": path_text(entry, "updated"),
        "expediente_summary": exp_sum,
        "organo_summary": org_sum,
        "expediente_cfs": path_text(cfs, "ContractFolderID"),
        "organo_cfs": path_text(cfs, "LocatedContractingParty", "Party", "PartyName", "Name"),
        "estado": path_text(cfs, "ContractFolderStatusCode"),
        "tipo_contrato": path_text(proj, "TypeCode"),
        "procedimiento": path_text(cfs, "TenderingProcess", "ProcedureCode"),
        "nuts": path_text(proj, "RealizedLocation", "CountrySubentityCode"),
        "pais_ejecucion": path_text(proj, "RealizedLocation", "Address", "Country", "IdentificationCode"),
        "cpv": path_text(proj, "RequiredCommodityClassification", "ItemClassificationCode"),
        "presupuesto_sin_iva": path_text(proj, "BudgetAmount", "TaxExclusiveAmount"),
        "n_lotes": sum(1 for c in (cfs if cfs is not None else []) if ln(c.tag) == "ProcurementProjectLot"),
    }

    resultados = []
    for tr in (cfs if cfs is not None else []):
        if ln(tr.tag) != "TenderResult":
            continue
        resultados.append({
            "fichero": fichero,
            "entry_id": entry_id,
            "updated": fila["updated"],
            "lote_id": path_text(tr, "AwardedTenderedProject", "ProcurementProjectLotID"),
            "adjudicado_sin_iva": path_text(
                tr, "AwardedTenderedProject", "LegalMonetaryTotal", "TaxExclusiveAmount"),
            "oferta_minima_sin_iva": path_text(tr, "LowerTenderAmount"),    
            "num_ofertas": path_text(tr, "ReceivedTenderQuantity"),
        })

          
    fila["n_resultados"] = len(resultados)
    lotes = extraer_lotes(cfs, fichero, entry_id, fila["updated"])
    return fila, resultados, lotes

def extraer_lotes(cfs, fichero, entry_id, updated):
    """Un registro por bloque ProcurementProjectLot: id del lote y presupuesto sin IVA."""
    lotes = []
    for c in (cfs if cfs is not None else []):
        if ln(c.tag) != "ProcurementProjectLot":
            continue
        lotes.append({
            "fichero": fichero,
            "entry_id": entry_id,
            "updated": updated,
            "lote_id": path_text(c, "ID"),
            "presupuesto_lote_sin_iva": path_text(
                c, "ProcurementProject", "BudgetAmount", "TaxExclusiveAmount"),
        })
    return lotes

def parse_atom(ruta):
    """Recorre un .atom en streaming. Devuelve (entradas, resultados, borradas, lotes)."""
    entradas, resultados, lotes, borradas = [], [], [], 0
    for _, el in ET.iterparse(ruta, events=("end",)):
        nombre = ln(el.tag)
        if nombre == "entry":
            f, r, l = parse_entry(el, Path(ruta).name)
            entradas.append(f)
            resultados.extend(r)
            lotes.extend(l)
            el.clear()
        elif nombre == "deleted-entry":
            borradas += 1
    return entradas, resultados, borradas, lotes


def main(rutas, salida):
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    todas_e, todos_r, todos_l, resumen = [], [], [], []
    for ruta in rutas:
        e, r, b, l = parse_atom(ruta)
        todas_e += e
        todos_r += r
        todos_l += l
        resumen.append({"fichero": Path(ruta).name, "entradas": len(e),
                        "resultados": len(r), "lotes": len(l), "borradas": b})
        print(f"{Path(ruta).name}: {len(e)} entradas, {len(r)} resultados, {len(l)} lotes, {b} borradas")
    pd.DataFrame(todas_e).to_csv(salida / "entradas.csv", index=False)
    pd.DataFrame(todos_r).to_csv(salida / "resultados.csv", index=False)
    pd.DataFrame(todos_l).to_csv(salida / "lotes.csv", index=False)
    pd.DataFrame(resumen).to_csv(salida / "resumen_ficheros.csv", index=False)

if __name__ == "__main__":
    # uso: python src/parse_placsp.py <carpeta_salida> <fichero.atom> [<fichero.atom> ...]
    main(sys.argv[2:], sys.argv[1])
