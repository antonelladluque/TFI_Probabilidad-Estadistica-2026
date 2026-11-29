"""Funciones propias del TFI de Probabilidad y Estadistica.

Las formulas se escriben a mano (como pide la consigna) y despues se comparan
con numpy o scipy.stats en el notebook. Solo se usan pandas, numpy, math e
itertools, ademas de la biblioteca estandar.
"""

import math
from datetime import datetime

import numpy as np
import pandas as pd

# TODO: reemplazar por el numero de legajo real antes de ejecutar simulaciones.
TU_LEGAJO = 0
SEMILLA = TU_LEGAJO

# Codigos de "sin dato" en las columnas numericas de la base.
CODIGOS_SIN_DATO = [-9, -1, 99, 999, 0]

COLUMNAS_NUMERICAS = [
    "Sup. Sembrada (Ha)",
    "Sup. Cosechada (Ha)",
    "Producción (Tn)",
    "Rendimiento (Kg/Ha)",
]

CAMPANA = "2024/25"

# Los 41 cultivos se agrupan en 3 categorias nominales para el rol G.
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


def _normalizar_campana(valor):
    """Excel convirtio 12 campanas en fechas; las devuelve a 'AAAA/AA'."""
    if isinstance(valor, (datetime, pd.Timestamp)):
        return f"{valor.year:04d}/{str(valor.year + 1)[-2:]}"
    return valor


def _normalizar_departamento(valor):
    """Excel convirtió 5 nombres de departamento en fechas (ej. 25 DE MAYO)."""
    if isinstance(valor, (datetime, pd.Timestamp)):
        return f"{valor.day} DE {MESES[valor.month]}"
    return valor


def _categoria_cultivo(cultivo):
    """Construye G a partir de los 41 valores de Cultivo."""
    if cultivo in CEREALES:
        return "Cereales"
    if cultivo in OLEAGINOSAS:
        return "Oleaginosas"
    return "Otros cultivos"


def preparar(df):
    """Aplica el corte temporal, la limpieza y las variables derivadas.

    Devuelve df_pob, que se trata como poblacion finita conocida en el TFI.
    """
    df = df.copy()

    # 1. Normalizar lo que Excel leyó como fechas.
    df["Campana"] = df["Campana"].map(_normalizar_campana)
    df["Departamento"] = df["Departamento"].map(_normalizar_departamento)

    # 2. Un solo corte: la ultima campaña completa.
    df = df[df["Campana"] == CAMPANA].copy()

    # 3. Convertir los codigos de no respuesta en NaN antes de calcular.
    df[COLUMNAS_NUMERICAS] = df[COLUMNAS_NUMERICAS].replace(CODIGOS_SIN_DATO, np.nan)
    df = df.dropna(subset=COLUMNAS_NUMERICAS).copy()

    # 4. Variables derivadas de la Parte 1.
    df["G"] = df["Cultivo"].map(_categoria_cultivo)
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
    df["U"] = df["Provincia"] + " / " + df["Departamento"]

    # Dos assert de validacion sobre la poblacion resultante.
    assert (df["Rendimiento (Kg/Ha)"] > 0).all(), "X tiene valores imposibles"
    assert df[["G", "O", "o_3", "B", "U"]].notna().all().all(), "hay roles vacíos"

    return df


def media(x):
    """Media aritmetica calculada a mano, sin pandas ni numpy."""
    return sum(x) / len(x)


def varianza_pob(x):
    """Varianza poblacional: divide por N, equivalente a np.var(x, ddof=0)."""
    m = media(x)
    return sum((valor - m) ** 2 for valor in x) / len(x)


def mediana(x):
    """Mediana calculada a mano con sorted: promedio de los dos centrales si N es par."""
    ordenados = sorted(x)
    n = len(ordenados)
    mitad = n // 2
    if n % 2 == 1:
        return ordenados[mitad]
    return (ordenados[mitad - 1] + ordenados[mitad]) / 2


def bayes(priori, verosimilitud):
    """P(E_i | B) = P(B | E_i) * P(E_i) / suma de todos esos productos."""
    priori = list(priori)
    verosimilitud = list(verosimilitud)
    assert len(priori) == len(verosimilitud), "las listas deben tener el mismo largo"

    productos = [p * v for p, v in zip(priori, verosimilitud)]
    total = sum(productos)
    assert total > 0, "la probabilidad total de B debe ser mayor que cero"

    return [producto / total for producto in productos]


def pmf_binomial(k, n, p):
    """P(X = k) para X ~ Binomial(n, p), usando math.comb para el conteo."""
    return math.comb(n, k) * p ** k * (1 - p) ** (n - k)
