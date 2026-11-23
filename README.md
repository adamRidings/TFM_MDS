# Licitómetro · TFM_MDS

Proyecto transversal del Máster de Data Science e IA (Evolve, 2026-2027).

## Equipo

- Antonio Jesús Blondelle Pareja ([Antonioeb03](https://github.com/Antonioeb03))
- Andrea Domínguez Badillo ([andreadmngz3012](https://github.com/andreadmngz3012))
- Joseba Andoni Narvaiza Brau ([andoninarvaiza](https://github.com/andoninarvaiza))
- Adam Christopher Ridings ([adamRidings](https://github.com/adamRidings))

Tutor: Julio Valero.

## Producto

Licitómetro estima, para cada licitación pública, la competencia esperada y el descuento habitual de adjudicación, a partir de la Plataforma de Contratación del Sector Público (PLACSP). Va dirigido a pymes que preparan ofertas. Es descriptivo: no predice si una oferta concreta gana. Plan B: RadarBOE.

## Estado

Actividad 1 (Python: fuentes, EDA y limpieza) en curso. Muestra de marzo de 2026 procesada hasta la capa silver.

## Índice

- [00 · Ideas de producto](docs/entregas/00_ideas.md)
- [01 · Python: fuentes, EDA y limpieza](docs/entregas/01_python.md)
- [Registro de decisiones](docs/decisiones.md)

## Estructura

- `src/`: parser de PLACSP (`parse_placsp.py`) y generación de silver (`build_silver.py`).
- `data/`: datos locales (`raw`, `interim`, `silver`). No se versionan.
- `docs/`: decisiones y entregas por actividad.
- `notebooks/`: exploración.

## Ejecución

Requisitos en `requirements.txt` (pandas 3.1.1). Los pasos completos y el orden de ejecución se documentarán en `data/README.md` y en la entrega de la Actividad 1.
