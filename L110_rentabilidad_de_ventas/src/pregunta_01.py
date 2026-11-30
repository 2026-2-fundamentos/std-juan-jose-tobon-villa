from pathlib import Path

import pandas as pd

DISCOUNT_BANDS = ["0%", "1%-5%", "6%-10%", "más de 10%"]


def _banda_descuento(descuento):
    if descuento == 0:
        return "0%"
    if descuento <= 0.05:
        return "1%-5%"
    if descuento <= 0.10:
        return "6%-10%"
    return "más de 10%"


def _resumir(grupo):
    ventas = grupo["Sales"].sum()
    utilidad = grupo["Profit"].sum()
    perdidas = grupo["Profit"] < 0
    return pd.Series(
        {
            "lines": int(len(grupo)),
            "sales": round(float(ventas), 4),
            "profit": round(float(utilidad), 4),
            "profit_margin": round(float(utilidad / ventas), 4),
            "loss_lines": int(perdidas.sum()),
            "loss_line_rate": round(float(perdidas.mean()), 4),
            "lost_profit": round(float(-grupo.loc[perdidas, "Profit"].sum()), 4),
        }
    )


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una cadena de suministros de oficina vende mucho, pero la gerencia
    sospecha que parte de esas ventas no deja utilidad. El archivo
    `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
    el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
    (`Profit`), el descuento aplicado (`Discount`, como proporción), el
    segmento del cliente (`Customer Segment`) y la categoría del producto
    (`Product Category`). Una utilidad negativa significa que la línea se
    vendió con pérdida.

    Use estas definiciones:

    - Margen (`profit_margin`): utilidad sobre ventas.
    - Línea con pérdida: una línea cuya utilidad es negativa.
    - `loss_line_rate`: la proporción de líneas con pérdida.
    - `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
      escrita como número positivo.
    - Rango de descuento (`discount_band`): `0%` si no hubo descuento,
      `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
      hasta 10 %, y `más de 10%` en otro caso.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
       líneas), `orders` (pedidos distintos), `sales`, `profit`,
       `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
       `loss_line_rate` y `lost_profit`.

    2. `discount_summary.csv`, con una fila por rango de descuento, en el
       orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
       `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.

    3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
       que más utilidad pierden: `Customer Segment`, `Product Category`,
       `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
       solamente segmentos con al menos 100 líneas y ordénelos por
       `lost_profit` de mayor a menor.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `discount_summary.csv`:

        discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
        0%,166,170539.05,29472.3789,0.1728,0.488,...
        ...
    """

    df = pd.read_csv(
        "data/superstore_orders.csv.gz",
        sep=";",
        decimal=",",
        encoding="utf-8-sig",
    )

    # 1. Resumen general
    general = _resumir(df)
    summary = pd.DataFrame(
        [
            {
                "lines": int(general["lines"]),
                "orders": int(df["Order ID"].nunique()),
                "sales": general["sales"],
                "profit": general["profit"],
                "profit_margin": general["profit_margin"],
                "loss_lines": int(general["loss_lines"]),
                "loss_line_rate": general["loss_line_rate"],
                "lost_profit": general["lost_profit"],
            }
        ]
    )

    # 2. Resumen por rango de descuento
    df["discount_band"] = df["Discount"].map(_banda_descuento)
    filas = []
    for banda in DISCOUNT_BANDS:
        grupo = df[df["discount_band"] == banda]
        if grupo.empty:
            continue
        resumen = _resumir(grupo)
        filas.append(
            {
                "discount_band": banda,
                "lines": int(resumen["lines"]),
                "sales": resumen["sales"],
                "profit": resumen["profit"],
                "profit_margin": resumen["profit_margin"],
                "loss_line_rate": resumen["loss_line_rate"],
                "lost_profit": resumen["lost_profit"],
            }
        )
    discounts = pd.DataFrame(filas)

    # 3. Segmentos prioritarios
    filas = []
    for (segmento, categoria), grupo in df.groupby(
        ["Customer Segment", "Product Category"]
    ):
        resumen = _resumir(grupo)
        filas.append(
            {
                "Customer Segment": segmento,
                "Product Category": categoria,
                "lines": int(resumen["lines"]),
                "sales": resumen["sales"],
                "profit": resumen["profit"],
                "profit_margin": resumen["profit_margin"],
                "lost_profit": resumen["lost_profit"],
            }
        )
    segments = pd.DataFrame(filas)
    segments = (
        segments[segments["lines"] >= 100]
        .sort_values("lost_profit", ascending=False)
        .head(5)
        .reset_index(drop=True)
    )

    directorio = Path("submission")
    directorio.mkdir(parents=True, exist_ok=True)
    summary.to_csv(directorio / "profitability_summary.csv", index=False)
    discounts.to_csv(directorio / "discount_summary.csv", index=False)
    segments.to_csv(directorio / "priority_segments.csv", index=False)

    return summary, discounts, segments
