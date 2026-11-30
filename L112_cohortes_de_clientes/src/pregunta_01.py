from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import PercentFormatter  # noqa: E402


def _guardar_mapa_de_calor(retention, ruta):
    matriz = retention.pivot(
        index="cohort_month", columns="period_index", values="retention_rate"
    ).sort_index()
    valores = matriz.to_numpy(dtype=float)

    fig, ax = plt.subplots(figsize=(10, 6))
    imagen = ax.imshow(
        np.ma.masked_invalid(valores), cmap="Blues", vmin=0, vmax=1, aspect="auto"
    )

    for i in range(valores.shape[0]):
        for j in range(valores.shape[1]):
            valor = valores[i, j]
            if np.isnan(valor):
                continue
            ax.text(
                j,
                i,
                f"{valor:.0%}",
                ha="center",
                va="center",
                color="white" if valor > 0.6 else "black",
                fontsize=9,
            )

    ax.set_xticks(range(len(matriz.columns)))
    ax.set_xticklabels(matriz.columns)
    ax.set_yticks(range(len(matriz.index)))
    ax.set_yticklabels(matriz.index)
    ax.set_xlabel("Meses desde la primera compra (period_index)")
    ax.set_ylabel("Cohorte (mes de la primera compra)")
    ax.set_title("Retención de clientes por cohorte")
    barra = fig.colorbar(imagen, ax=ax)
    barra.ax.yaxis.set_major_formatter(PercentFormatter(xmax=1.0, decimals=0))

    fig.tight_layout()
    fig.savefig(ruta, format="png", dpi=100)
    plt.close(fig)


def build_cohort_analysis() -> pd.DataFrame:
    """
    Una tienda quiere saber si sus clientes vuelven a comprar después de su
    primera compra. Para responder, agrupe a los clientes en cohortes según
    el mes de su primera compra y mida, mes a mes, qué proporción de cada
    cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
    orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

    Use estas definiciones:

    - `cohort_month`: el mes de la primera compra del cliente, escrito como
      `AAAA-MM`.
    - `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
      mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
    - `active_customers`: la cantidad de clientes distintos de la cohorte que
      compraron en ese período.
    - `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
      clientes activos en el período 0.
    - `retention_rate`: `active_customers` sobre `cohort_size`.

    Genere dos archivos en `submission/`:

    1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
       `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
       `retention_rate`, y una fila por cada combinación cohorte–período
       observada, ordenadas por cohorte y período.

    2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
       con una fila por cohorte (eje vertical) y una columna por período
       (eje horizontal). Muestre los valores como porcentajes. Los períodos
       que todavía no se pueden observar para una cohorte no significan
       retención cero: déjelos vacíos en el mapa.

    La función también debe retornar la tabla de retención.

    Ejemplo del formato de `cohort_retention.csv`:

        cohort_month,period_index,active_customers,cohort_size,retention_rate
        2022-01,0,100,100,1.0
        2022-01,1,26,100,0.26
        ...
    """

    sales = pd.read_csv("data/sales.csv.gz", parse_dates=["OrderDate"])

    # Primer día del mes de cada orden y de la primera compra de cada cliente.
    sales["order_month"] = sales["OrderDate"].dt.to_period("M").dt.to_timestamp()
    sales["cohort"] = sales.groupby("CustomerID")["order_month"].transform("min")
    sales["period_index"] = (
        (sales["order_month"].dt.year - sales["cohort"].dt.year) * 12
        + (sales["order_month"].dt.month - sales["cohort"].dt.month)
    ).astype(int)

    retention = (
        sales.groupby(["cohort", "period_index"])["CustomerID"]
        .nunique()
        .reset_index(name="active_customers")
        .sort_values(["cohort", "period_index"])
    )
    tamanos = retention[retention["period_index"] == 0].set_index("cohort")[
        "active_customers"
    ]
    retention["cohort_size"] = retention["cohort"].map(tamanos).astype(int)
    retention["retention_rate"] = (
        retention["active_customers"] / retention["cohort_size"]
    )
    retention["cohort_month"] = retention["cohort"].dt.strftime("%Y-%m")

    retention = retention[
        [
            "cohort_month",
            "period_index",
            "active_customers",
            "cohort_size",
            "retention_rate",
        ]
    ].reset_index(drop=True)

    directorio = Path("submission")
    directorio.mkdir(parents=True, exist_ok=True)
    retention.to_csv(directorio / "cohort_retention.csv", index=False)
    _guardar_mapa_de_calor(retention, directorio / "cohort_retention_heatmap.png")

    return retention
