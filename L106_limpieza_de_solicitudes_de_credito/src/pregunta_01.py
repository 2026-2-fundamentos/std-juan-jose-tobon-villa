from pathlib import Path

import pandas as pd

TEXT_COLUMNS = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "línea_credito",
]

FINAL_COLUMNS = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "estrato",
    "comuna_ciudadano",
    "fecha_de_beneficio",
    "monto_del_credito",
    "línea_credito",
]


def _limpiar_texto(serie):
    return (
        serie.str.lower()
        .str.replace(r"[-_]", " ", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
        .replace("", pd.NA)
    )


def _limpiar_fecha(valor):
    partes = str(valor).strip().split("/")
    if len(partes[0]) == 4:
        anio, mes, dia = partes
    else:
        dia, mes, anio = partes
    return f"{int(anio):04d}-{int(mes):02d}-{int(dia):02d}"


def _limpiar_monto(serie):
    monto = (
        serie.astype(str)
        .str.strip()
        .str.replace(r"[$,\s]", "", regex=True)
    )
    return pd.to_numeric(monto).astype("int64")


def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden.
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles.
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`.
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse.
    - No hay registros duplicados.

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """

    df = pd.read_csv(
        "data/solicitudes_de_credito.csv.gz",
        sep=";",
        index_col=0,
        encoding="utf-8",
    )

    for columna in TEXT_COLUMNS:
        df[columna] = _limpiar_texto(df[columna])

    # Registros incompletos (comuna_ciudadano puede tener faltantes válidos).
    columnas_obligatorias = [c for c in FINAL_COLUMNS if c != "comuna_ciudadano"]
    df = df.dropna(subset=columnas_obligatorias)

    df["estrato"] = pd.to_numeric(df["estrato"]).astype("int64")
    df["comuna_ciudadano"] = pd.to_numeric(df["comuna_ciudadano"]).astype("Int64")
    df["fecha_de_beneficio"] = df["fecha_de_beneficio"].map(_limpiar_fecha)
    df["monto_del_credito"] = _limpiar_monto(df["monto_del_credito"])

    df = df[FINAL_COLUMNS].drop_duplicates().reset_index(drop=True)

    salida = Path("submission/solicitudes_de_credito.csv")
    salida.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(salida, sep=";", index=False, encoding="utf-8")
