import gzip


def _leer_registros():
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        return [linea.rstrip("\n").split("\t") for linea in archivo if linea.strip()]


def pregunta_08():
    """
    Repita la pregunta 7, pero ahora cada lista de letras debe contener cada
    letra una sola vez y estar ordenada alfabéticamente. Retorne una lista de
    tuplas `(valor, letras)` ordenada por el valor.

    Ejemplo del formato de la respuesta:

        [(0, ["C"]), (1, ["B", "E"]), (2, ["A", "E"]), ...]
    """

    letras = {}
    for fila in _leer_registros():
        letras.setdefault(int(fila[1]), set()).add(fila[0])
    return [(valor, sorted(conjunto)) for valor, conjunto in sorted(letras.items())]
