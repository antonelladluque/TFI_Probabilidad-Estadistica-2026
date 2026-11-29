"""Verificación rápida de los roles, el corte temporal y las restricciones de la base.

Se ejecuta desde cualquier directorio:

    python scripts/validar_roles.py

Solo usa pandas y numpy. No modifica la base original: todo lo que muestra
es el resultado de aplicar la limpieza propuesta en AGENTS.md (sección 4).
"""

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

# RUTAS: relativas al repositorio, para que el script corra igual en Colab,
# en la máquina local o en cualquier carpeta de trabajo.
RAIZ = Path(__file__).resolve().parents[1]
RUTA_EXCEL = RAIZ / "datos" / "estimaciones_agricolas.xlsx"
CAMPANA = "2024/25"

# En esta base, -9, -1, 99, 999 y 0 son códigos de "sin dato" en las magnitudes.
CODIGOS_SIN_DATO = [-9, -1, 99, 999, 0]

COLUMNAS_NUMERICAS = [
    "Sup. Sembrada (Ha)",
    "Sup. Cosechada (Ha)",
    "Producción (Tn)",
    "Rendimiento (Kg/Ha)",
]

# Los 41 cultivos se agrupan en 3 categorías nominales (rol G).
CEREALES = {
    "Maíz", "Trigo total", "Sorgo", "Avena", "Cebada forrajera",
    "Cebada cervecera", "Cebada total", "Centeno", "Mijo", "Arroz",
    "Alpiste", "Trigo candeal",
}
OLEAGINOSAS = {
    "Soja total", "Soja 1ra", "Soja 2da", "Girasol", "Lino",
    "Colza", "Cártamo", "Maní", "Tung", "Jojoba",
}

MESES = {
    1: "ENERO", 2: "FEBRERO", 3: "MARZO", 4: "ABRIL", 5: "MAYO", 6: "JUNIO",
    7: "JULIO", 8: "AGOSTO", 9: "SEPTIEMBRE", 10: "OCTUBRE",
    11: "NOVIEMBRE", 12: "DICIEMBRE",
}


def normalizar_campana(valor):
    """Excel convirtió 12 campañas en fechas; las devuelve a 'AAAA/AA'."""
    if isinstance(valor, (datetime, pd.Timestamp)):
        return f"{valor.year:04d}/{str(valor.year + 1)[-2:]}"
    return valor


def normalizar_departamento(valor):
    """Excel convirtió 5 nombres de departamento en fechas (ej. 25 DE MAYO)."""
    if isinstance(valor, (datetime, pd.Timestamp)):
        return f"{valor.day} DE {MESES[valor.month]}"
    return valor


def categoria_cultivo(cultivo):
    """Función simple para construir G a partir de Cultivo."""
    if cultivo in CEREALES:
        return "Cereales"
    if cultivo in OLEAGINOSAS:
        return "Oleaginosas"
    return "Otros cultivos"


def preparar(df):
    """Aplica el corte temporal, la limpieza y las variables derivadas."""
    # Paso 1: normalizar los valores que Excel leyó como fechas.
    df = df.copy()
    df["Campana"] = df["Campana"].map(normalizar_campana)
    df["Departamento"] = df["Departamento"].map(normalizar_departamento)

    # Paso 2: quedarse con una sola campaña (no se analizan series de tiempo).
    df = df[df["Campana"] == CAMPANA].copy()

    # Paso 3: convertir los códigos de no respuesta en NaN antes de calcular.
    # Como la población es conocida, después descartamos esas filas.
    df[COLUMNAS_NUMERICAS] = df[COLUMNAS_NUMERICAS].replace(CODIGOS_SIN_DATO, np.nan)
    df = df.dropna(subset=COLUMNAS_NUMERICAS).copy()

    # Paso 4: variables derivadas de la Parte 1.
    df["G"] = df["Cultivo"].map(categoria_cultivo)
    df["w_grupo"] = pd.cut(df["Sup. Cosechada (Ha)"], bins=4,
                           labels=["W1", "W2", "W3", "W4"])
    df["O"] = pd.cut(df["Sup. Sembrada (Ha)"], bins=5,
                     labels=["Muy baja", "Baja", "Media", "Alta", "Muy alta"])
    colapso = {
        "Muy baja": "Baja", "Baja": "Baja", "Media": "Media",
        "Alta": "Alta", "Muy alta": "Alta",
    }
    df["o_3"] = pd.Categorical(
        df["O"].astype(str).map(colapso),
        categories=["Baja", "Media", "Alta"],
        ordered=True,
    )
    df["B"] = (df["Rendimiento (Kg/Ha)"] >= 3000).astype(bool)

    # Paso 5: U es el par provincia-departamento para no mezclar nombres repetidos.
    df["U"] = df["Provincia"] + " / " + df["Departamento"]

    # Dos asserts de validación, como pide la consigna de preparar(df).
    assert (df["Rendimiento (Kg/Ha)"] > 0).all(), "X tiene valores imposibles"
    assert df[["G", "O", "o_3", "B", "U"]].notna().all().all(), "hay roles vacíos"

    return df


def main():
    print(f"Leyendo {RUTA_EXCEL}")
    crudo = pd.read_excel(RUTA_EXCEL, sheet_name="Estimaciones", engine="openpyxl")
    print(f"Base original: {len(crudo)} filas, {len(crudo.columns)} columnas")

    df = preparar(crudo)
    n = len(df)
    k = int(df["B"].sum())
    p_b = k / n

    print(f"\nCorte temporal: Campana == {CAMPANA!r}")
    print(f"N después de limpiar: {n}")
    print(f"Casos con B: {k};  P(B): {p_b * 100:.2f} %")
    print("P(B) por G:", df.groupby("G")["B"].mean().round(4).to_dict())
    print("P(B) por o_3:", df.groupby("o_3", observed=True)["B"].mean().round(4).to_dict())

    tamanos = df.groupby("U").size()
    print(f"U: {df['U'].nunique()} unidades; filas por unidad -> "
          f"min {tamanos.min()}, mediana {tamanos.median()}, max {tamanos.max()}")

    # Verificaciones exigidas por las consignas.
    assert n >= 500, "la base limpia tiene menos de 500 filas"
    assert 0.02 <= p_b <= 0.50, "P(B) está fuera del rango 2 % - 50 %"
    assert df["G"].nunique() == 3, "G debe tener 3 categorías"
    assert list(df["o_3"].cat.categories) == ["Baja", "Media", "Alta"]
    assert df["U"].nunique() > 50, "U no agrupa suficientes unidades"
    print("\nTodas las verificaciones pasaron.")


if __name__ == "__main__":
    main()
