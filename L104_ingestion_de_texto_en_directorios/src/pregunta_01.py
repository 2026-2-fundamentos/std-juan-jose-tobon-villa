from pathlib import Path

import pandas as pd


def pregunta_01():
    """
    Las frases de este laboratorio no están en una tabla, sino en miles de
    archivos de texto organizados en carpetas. Dentro de `data/` hay dos
    carpetas, `train/` y `test/`, y cada una contiene las carpetas
    `negative/`, `neutral/` y `positive/`. Cada archivo `.txt` contiene una
    frase, y la carpeta donde se encuentra indica su sentimiento.

    Su tarea es construir un dataset para cada división y guardarlo en:

    - `submission/train_dataset.csv`
    - `submission/test_dataset.csv`

    Cada archivo debe tener dos columnas: `phrase`, con el texto de la frase,
    y `target`, con el nombre de la carpeta de sentimiento (`negative`,
    `neutral` o `positive`). Recorra las carpetas y los archivos en orden
    alfabético, de modo que el resultado sea siempre el mismo. No guarde el
    índice de Pandas en el CSV.

    Ejemplo del formato de cada archivo:

        phrase,target
        "The real estate company posted a net loss ...",negative
        ...
        "Cardona slowed her vehicle , turned around ...",neutral
        ...
    """

    directorio_datos = Path("data")
    directorio_salida = Path("submission")
    directorio_salida.mkdir(parents=True, exist_ok=True)

    for division in ["train", "test"]:
        registros = []
        directorio_division = directorio_datos / division
        carpetas = sorted(p for p in directorio_division.iterdir() if p.is_dir())
        for carpeta in carpetas:
            for archivo in sorted(carpeta.glob("*.txt")):
                frase = archivo.read_text(encoding="utf-8").strip()
                registros.append({"phrase": frase, "target": carpeta.name})

        dataset = pd.DataFrame(registros, columns=["phrase", "target"])
        dataset.to_csv(directorio_salida / f"{division}_dataset.csv", index=False)
