import json
from pathlib import Path

import pandas as pd

K = 5

ORIGINAL_QUASI_IDENTIFIERS = ["age", "sex", "bmi", "children", "region"]

SCHEMES = {
    "with_children": ["age_group", "sex", "bmi_group", "children_group", "region"],
    "without_children": ["age_group", "sex", "bmi_group", "region"],
}


def _age_group(age):
    if age < 30:
        return "18-29"
    if age < 40:
        return "30-39"
    if age < 50:
        return "40-49"
    return "50-64"


def _bmi_group(bmi):
    if bmi < 18.5:
        return "bajo peso"
    if bmi < 25:
        return "normal"
    if bmi < 30:
        return "sobrepeso"
    return "obesidad"


def _children_group(children):
    if children == 0:
        return "0"
    if children <= 2:
        return "1-2"
    return "3+"


def _evaluar_esquema(df, quasi_identifiers):
    tamanos = df.groupby(quasi_identifiers)["smoker"].transform("size")
    publicados = df[tamanos >= K]

    clases = df.groupby(quasi_identifiers).size()
    diversidad = publicados.groupby(quasi_identifiers)["smoker"].nunique()
    clases_sin_diversidad = diversidad[diversidad == 1]
    tamanos_publicados = publicados.groupby(quasi_identifiers).size()

    resumen = {
        "quasi_identifiers": list(quasi_identifiers),
        "equivalence_classes": int(len(clases)),
        "k_before_suppression": int(clases.min()),
        "suppressed_records": int(len(df) - len(publicados)),
        "published_records": int(len(publicados)),
        "published_classes": int(len(tamanos_publicados)),
        "classes_without_smoker_diversity": int(len(clases_sin_diversidad)),
        "records_without_smoker_diversity": int(
            tamanos_publicados.loc[clases_sin_diversidad.index].sum()
        ),
    }
    return resumen, publicados


def pregunta_01():
    """
    Una aseguradora quiere publicar datos de sus afiliados para que un grupo
    de investigación estudie el costo de los seguros, sin que nadie pueda
    reconocer a una persona. El archivo `data/insurance.csv.gz` tiene una fila
    por afiliado con su edad (`age`), sexo (`sex`), índice de masa corporal
    (`bmi`), número de hijos (`children`), si fuma (`smoker`), región
    (`region`) y el costo de su seguro (`charges`).

    El archivo no tiene nombres ni documentos, pero eso no basta: la edad, el
    sexo, el índice de masa corporal, el número de hijos y la región son
    cuasi-identificadores, porque combinados pueden señalar a una persona.
    `smoker` es el atributo sensible que se quiere proteger.

    En este laboratorio usted va a medir el riesgo de reidentificación y a
    decidir qué publicar. Use estas definiciones:

    - Una clase de equivalencia es un grupo de registros con los mismos
      valores en todos los cuasi-identificadores. Un conjunto de datos cumple
      k-anonimato si toda clase tiene al menos k registros. Use k = 5.
    - `age_group`: `18-29`, `30-39`, `40-49` o `50-64`.
    - `bmi_group`: `bajo peso` (menos de 18.5), `normal` (desde 18.5 y menos
      de 25), `sobrepeso` (desde 25 y menos de 30) u `obesidad` (30 o más).
    - `children_group`: `0`, `1-2` o `3+`.

    Evalúe dos esquemas de generalización:

    - `with_children`: `age_group`, `sex`, `bmi_group`, `children_group` y
      `region`.
    - `without_children`: `age_group`, `sex`, `bmi_group` y `region`; el
      número de hijos no se publica.

    En cada esquema, suprima (no publique) los registros de las clases con
    menos de 5 registros. Luego, entre las clases publicadas, identifique las
    que no tienen diversidad en el atributo sensible, es decir, aquellas en
    las que todos los afiliados fuman o ninguno fuma: en esas clases, saber
    que alguien pertenece a ellas revela si fuma.

    Escriba `submission/privacy_report.json` con estas claves:

    - `original_k`: el menor tamaño de clase usando los cuasi-identificadores
      originales, sin generalizar.
    - `original_unique_records`: cuántos registros son los únicos de su clase
      con los cuasi-identificadores originales.
    - `schemes`: un diccionario con una entrada por esquema (`with_children` y
      `without_children`), cada una con las claves `quasi_identifiers` (la
      lista de columnas del esquema), `equivalence_classes` (clases antes de
      suprimir), `k_before_suppression`, `suppressed_records`,
      `published_records`, `published_classes`,
      `classes_without_smoker_diversity` y
      `records_without_smoker_diversity`.
    - `selected_scheme`: el esquema que suprime menos registros.
    - `mean_charges_original` y `mean_charges_published`: el costo promedio
      de todos los afiliados y el de los registros publicados con el esquema
      seleccionado.
    - `smoker_rate_original` y `smoker_rate_published`: la proporción de
      fumadores en ambos casos.

    Escriba también `submission/insurance_published.csv`, sin el índice de
    Pandas, con los registros publicados del esquema seleccionado, en el
    mismo orden del archivo original, y las columnas del esquema seguidas de
    `smoker` y `charges`.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "original_k": 1,
          "original_unique_records": 1330,
          "schemes": {
            "with_children": {
              "quasi_identifiers": ["age_group", "sex", ...],
              "equivalence_classes": 278,
              ...
            },
            ...
          },
          ...
        }
    """

    df = pd.read_csv("data/insurance.csv.gz")

    clases_originales = df.groupby(ORIGINAL_QUASI_IDENTIFIERS).size()

    df["age_group"] = df["age"].map(_age_group)
    df["bmi_group"] = df["bmi"].map(_bmi_group)
    df["children_group"] = df["children"].map(_children_group)

    esquemas = {}
    publicados_por_esquema = {}
    for nombre, quasi_identifiers in SCHEMES.items():
        resumen, publicados = _evaluar_esquema(df, quasi_identifiers)
        esquemas[nombre] = resumen
        publicados_por_esquema[nombre] = publicados

    seleccionado = min(esquemas, key=lambda n: esquemas[n]["suppressed_records"])
    publicados = publicados_por_esquema[seleccionado]

    report = {
        "original_k": int(clases_originales.min()),
        "original_unique_records": int((clases_originales == 1).sum()),
        "schemes": esquemas,
        "selected_scheme": seleccionado,
        "mean_charges_original": round(float(df["charges"].mean()), 4),
        "mean_charges_published": round(float(publicados["charges"].mean()), 4),
        "smoker_rate_original": round(float((df["smoker"] == "yes").mean()), 4),
        "smoker_rate_published": round(
            float((publicados["smoker"] == "yes").mean()), 4
        ),
    }

    directorio = Path("submission")
    directorio.mkdir(parents=True, exist_ok=True)

    columnas = SCHEMES[seleccionado] + ["smoker", "charges"]
    publicados[columnas].to_csv(
        directorio / "insurance_published.csv", index=False
    )
    (directorio / "privacy_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    return report
