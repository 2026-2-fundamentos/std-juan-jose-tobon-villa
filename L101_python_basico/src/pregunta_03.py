import gzip


def _leer_registros():
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        return [linea.rstrip("\n").split("\t") for linea in archivo if linea.strip()]


def pregunta_03():
    """
    Sume los valores de la segunda columna (`value`) para cada letra de la
    primera columna (`letter`). Retorne una lista de tuplas `(letra, suma)`
    ordenada alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 53), ("B", 36), ("C", 27), ...]
    """

    sumas = {}
    for fila in _leer_registros():
        sumas[fila[0]] = sumas.get(fila[0], 0) + int(fila[1])
    return sorted(sumas.items())
