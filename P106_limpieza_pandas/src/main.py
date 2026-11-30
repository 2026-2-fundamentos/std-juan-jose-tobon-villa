"""Limpieza del archivo data/ventas.csv con Pandas.

Ejecute desde cualquier carpeta:

    python P106_limpieza_pandas/src/main.py

El resultado se guarda en submission/ventas.csv.
"""

import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "ventas.csv"
OUTPUT_FILE = ACTIVITY_DIR / "submission" / "ventas.csv"

COLUMNS = [
    "supplier_id",
    "supplier",
    "country",
    "city",
    "purchase_date",
    "amount",
    "discount",
    "weight",
    "units",
    "unit_price",
    "contact_email",
]

CITIES = {
    "bogota": "Bogotá",
    "medellin": "Medellín",
    "sopo": "Sopó",
    "tenjo": "Tenjo",
}

MISSING_VALUES = {"", "N/A", "NA", "NAN", "NULL", "NONE"}


# -----------------------------------------------------------------------------
# Utilidades
# -----------------------------------------------------------------------------


def normalize_header(name):
    name = str(name).replace("﻿", "").strip().lower()
    return re.sub(r"\s+", "_", name)


def is_missing(value):
    return pd.isna(value) or str(value).strip().upper() in MISSING_VALUES


def remove_accents(text):
    text = unicodedata.normalize("NFKD", text)
    return "".join(char for char in text if not unicodedata.combining(char))


def collapse_spaces(text):
    return re.sub(r"\s+", " ", str(text)).strip()


# -----------------------------------------------------------------------------
# Limpieza por columna
# -----------------------------------------------------------------------------


def clean_supplier_id(value):
    if is_missing(value):
        return np.nan
    return str(value).strip().zfill(4)


def clean_supplier(value):
    if is_missing(value):
        return np.nan
    return collapse_spaces(value).upper()


def clean_city(value):
    if is_missing(value):
        return np.nan
    key = remove_accents(collapse_spaces(value)).lower()
    return CITIES.get(key, np.nan)


def clean_date(value):
    """Convierte las distintas representaciones de fecha a AAAA-MM-DD."""
    if is_missing(value):
        return np.nan
    parts = re.split(r"[/.\-]", str(value).strip())
    if len(parts) != 3:
        return np.nan
    if len(parts[0]) == 4:
        year, month, day = (int(part) for part in parts)
    else:
        first, second, year = (int(part) for part in parts)
        if year < 100:
            year += 2000
        # Por defecto el formato es día/mes; si el segundo valor no puede ser
        # un mes, el formato es mes/día.
        if second > 12:
            month, day = first, second
        else:
            day, month = first, second
    try:
        return pd.Timestamp(year=year, month=month, day=day).strftime("%Y-%m-%d")
    except ValueError:
        return np.nan


def parse_number(text):
    """Convierte un texto numérico con separadores de miles a float."""
    text = str(text).strip().replace(" ", "")
    if not text:
        return np.nan
    if "," in text and "." in text:
        # Formato 1,234,567.89
        text = text.replace(",", "")
    elif "," in text:
        # Comas como separador de miles (1,250,000) o decimal (2,5)
        if re.fullmatch(r"-?\d{1,3}(,\d{3})+", text):
            text = text.replace(",", "")
        else:
            text = text.replace(",", ".")
    if text.count(".") > 1:
        # Puntos como separador de miles; el último puede ser decimal (.00)
        head, _, tail = text.rpartition(".")
        if len(tail) == 3:
            text = text.replace(".", "")
        else:
            text = head.replace(".", "") + "." + tail
    elif re.fullmatch(r"-?\d{1,3}\.\d{3}", text):
        # 480.000 -> 480000
        text = text.replace(".", "")
    try:
        return float(text)
    except ValueError:
        return np.nan


def clean_amount(value):
    if is_missing(value):
        return np.nan
    text = str(value).upper().replace("COP", "").replace("$", "").strip()
    multiplier = 1
    if text.endswith("K"):
        multiplier = 1000
        text = text[:-1]
    number = parse_number(text)
    if pd.isna(number):
        return np.nan
    return abs(number) * multiplier


def clean_discount(value):
    if is_missing(value):
        return np.nan
    text = str(value).strip()
    is_percent = text.endswith("%")
    number = parse_number(text.rstrip("%"))
    if pd.isna(number):
        return np.nan
    if is_percent or number > 1:
        number = number / 100
    return number if 0 <= number <= 1 else np.nan


def clean_weight(value):
    """Convierte el peso a kilogramos."""
    if is_missing(value):
        return np.nan
    text = str(value).strip().lower()
    match = re.fullmatch(r"([\d.,]+)\s*(kg|g|ton)?", text)
    if not match:
        return np.nan
    number = parse_number(match.group(1))
    unit = match.group(2) or "kg"
    factor = {"g": 0.001, "kg": 1, "ton": 1000}[unit]
    number = number * factor
    return round(number, 4) if number >= 0 else np.nan


def clean_units(value):
    if is_missing(value):
        return np.nan
    number = parse_number(value)
    if pd.isna(number) or number <= 0 or number != int(number):
        return np.nan
    return int(number)


def clean_unit_price(value):
    if is_missing(value):
        return np.nan
    text = str(value).replace("$", "").strip()
    number = parse_number(text)
    # Un precio unitario negativo no es válido.
    if pd.isna(number) or number < 0:
        return np.nan
    return number


def clean_email(value):
    if is_missing(value):
        return np.nan
    email = str(value).strip().lower()
    if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s.]+", email):
        return email
    return np.nan


# -----------------------------------------------------------------------------
# Programa principal
# -----------------------------------------------------------------------------


def main():

    sales = pd.read_csv(
        INPUT_FILE,
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
    )
    sales.columns = [normalize_header(column) for column in sales.columns]
    sales = sales[COLUMNS].copy()

    sales["supplier_id"] = sales["supplier_id"].map(clean_supplier_id)
    sales["supplier"] = sales["supplier"].map(clean_supplier)
    sales["country"] = "COL"
    sales["city"] = sales["city"].map(clean_city)
    sales["purchase_date"] = sales["purchase_date"].map(clean_date)
    sales["amount"] = sales["amount"].map(clean_amount)
    sales["discount"] = sales["discount"].map(clean_discount)
    sales["weight"] = sales["weight"].map(clean_weight)
    sales["units"] = sales["units"].map(clean_units).astype("Int64")
    sales["unit_price"] = sales["unit_price"].map(clean_unit_price)
    sales["contact_email"] = sales["contact_email"].map(clean_email)

    # Registros duplicados (idénticos tras la limpieza o con el mismo
    # identificador de proveedor).
    sales = sales.drop_duplicates()
    sales = sales.drop_duplicates(subset="supplier_id", keep="first")

    # Registros sin los campos mínimos para el análisis.
    sales = sales.dropna(subset=["supplier_id", "supplier", "city", "purchase_date"])
    sales = sales.reset_index(drop=True)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    sales.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")


if __name__ == "__main__":
    main()
