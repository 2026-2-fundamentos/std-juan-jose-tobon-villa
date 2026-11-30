import re

import pandas as pd


def pregunta_01():
    """
    El archivo `data/clusters_report.txt` es un reporte de clústeres de
    palabras clave pensado para ser leído por una persona, no por un programa:
    los encabezados ocupan varias líneas, las columnas están alineadas con
    espacios y la lista de palabras clave de un clúster continúa en las líneas
    siguientes.

    Su tarea es convertir ese reporte en un DataFrame de Pandas con una fila
    por clúster y las columnas:

    - `cluster`: número del clúster, como entero.
    - `cantidad_de_palabras_clave`: como entero.
    - `porcentaje_de_palabras_clave`: como número decimal; por ejemplo, el
      texto `15,9 %` debe quedar como `15.9`.
    - `principales_palabras_clave`: todas las palabras clave del clúster en un
      solo texto, separadas por una coma y un único espacio.

    Retorne el DataFrame.

    Ejemplo del formato de la respuesta (se omite la última columna):

           cluster  cantidad_de_palabras_clave  porcentaje_de_palabras_clave
        0        1                         105                          15.9
        1        2                         102                          15.4
        ...
    """

    with open("data/clusters_report.txt", "r", encoding="utf-8") as archivo:
        lineas = archivo.read().splitlines()

    # Se omiten las líneas del encabezado (hasta la línea de guiones).
    inicio = next(i for i, linea in enumerate(lineas) if linea.startswith("---"))
    lineas = lineas[inicio + 1 :]

    patron = re.compile(r"^\s*(\d+)\s+(\d+)\s+([\d,]+)\s*%\s*(.*)$")
    registros = []

    for linea in lineas:
        if not linea.strip():
            continue
        coincidencia = patron.match(linea)
        if coincidencia:
            registros.append(
                {
                    "cluster": int(coincidencia.group(1)),
                    "cantidad_de_palabras_clave": int(coincidencia.group(2)),
                    "porcentaje_de_palabras_clave": float(
                        coincidencia.group(3).replace(",", ".")
                    ),
                    "principales_palabras_clave": coincidencia.group(4),
                }
            )
        elif registros:
            registros[-1]["principales_palabras_clave"] += " " + linea.strip()

    for registro in registros:
        texto = registro["principales_palabras_clave"]
        texto = re.sub(r"\s+", " ", texto).strip()
        texto = re.sub(r"\s*,\s*", ", ", texto)
        texto = texto.rstrip(".").strip()
        registro["principales_palabras_clave"] = texto

    return pd.DataFrame(
        registros,
        columns=[
            "cluster",
            "cantidad_de_palabras_clave",
            "porcentaje_de_palabras_clave",
            "principales_palabras_clave",
        ],
    )
