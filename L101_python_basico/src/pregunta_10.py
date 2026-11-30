import gzip


def _leer_registros():
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        return [linea.rstrip("\n").split("\t") for linea in archivo if linea.strip()]


def pregunta_10():
    """
    Para cada registro del archivo, en el mismo orden en que aparecen,
    retorne una tupla con la letra de la primera columna (`letter`), la
    cantidad de elementos de la cuarta columna (`codes`) y la cantidad de
    pares de la quinta columna (`metrics`). El resultado es una lista con una
    tupla por registro.

    Ejemplo del formato de la respuesta:

        [("E", 3, 5), ("A", 3, 4), ("B", 4, 4), ...]
    """

    return [
        (fila[0], len(fila[3].split(",")), len(fila[4].split(",")))
        for fila in _leer_registros()
    ]
