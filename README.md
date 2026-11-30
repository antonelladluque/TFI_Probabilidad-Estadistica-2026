# TFI — Probabilidad y Estadística con datos agrícolas reales

**Integrantes**
- Luque, Antonella Desirée — Legajo `31175`
- Reviriego, Maria Florencia — Legajo `31267`

**Semilla:** `31175` (se mantiene sin cambios) · **Campaña analizada:** `2024/25` · **Carrera:** Tecnicatura Universitaria en Programación, UTN F.R. Resistencia.

Trabajo Final Integrador de Probabilidad y Estadística. La base limpia `datos/df_pob.csv` se trata como una **población finita conocida** (`N = 3031`): las probabilidades son frecuencias relativas y toda varianza o desvío se calcula con `ddof=0`. Cada extracción o simulación usa `rng = np.random.default_rng(31175)`.

## 1. Ficha técnica de la base

| Campo | Valor |
| --- | --- |
| Nombre del dataset | *Agricultura — Estimaciones agrícolas* (serie completa de cultivos por campaña, provincia y departamento de Argentina). |
| Archivo local | `datos/estimaciones_agricolas.xlsx`, hoja `Estimaciones`. |
| Fuente | Dirección de Estimaciones Agrícolas, Ministerio de Economía / MAGyP. [Dataset en datos.magyp.gob.ar](https://datos.magyp.gob.ar/dataset/estimaciones-agricolas) · [Portal de origen](http://datosestimaciones.magyp.gob.ar/reportes.php?reporte=Estimaciones). |
| Licencia | [Creative Commons Attribution 4.0 (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/), declarada en el dataset. Uso académico con atribución a la fuente. |
| Fecha de descarga | 29/11/2026 (fecha de incorporación del archivo a este repositorio; el recurso informa su último cambio el 05/03/2026). |
| Dimensiones de la base cruda | 162.041 filas × 12 columnas. |
| Cobertura temporal | Campañas `1969/70` a `2025/26`. Se analiza solo `2024/25` (3.161 filas), la última completa; `2025/26` se descarta por ser una cosecha en curso. |
| Unidad de análisis | Una fila: combinación de provincia / departamento / cultivo / campaña. Tras la limpieza, una fila de `df_pob`. |
| Variables de la base | `ID Provincia`, `Provincia`, `ID Departamento`, `Departamento`, `Id Cultivo`, `Cultivo`, `ID Campaña`, `Campana`, `Sup. Sembrada (Ha)`, `Sup. Cosechada (Ha)`, `Producción (Tn)`, `Rendimiento (Kg/Ha)`. |
| Limpieza aplicada | Códigos `-9`, `-1`, `99`, `999` y `0` en magnitudes → `NaN`; se eliminan las filas afectadas. Excel había convertido 12 campañas y 5 nombres de departamento en fechas: se normalizan antes de filtrar. No hay filas duplicadas completas. |
| Pregunta de interés sobre `B` | ¿Cambia la probabilidad de alto rendimiento (`Rendimiento >= 3000 kg/ha`) según el grupo de cultivo (`G`) y la superficie sembrada (`O`)? |

## 2. Parámetros reales generados

Valores exactos leídos de `datos/parametros.json`, producido por el notebook con la semilla `31175` y `ddof=0`:

| Parámetro | Valor exacto |
| --- | --- |
| `semilla` | `31175` |
| `campana` | `2024/25` |
| `N` | `3031` |
| `K` (casos con `B`) | `1102` |
| `p = P(B)` | `0.3635763774331904` (36,36 %) |
| `X.media` | `2882.110524579347` kg/ha |
| `X.mediana` | `2500.0` kg/ha |
| `X.varianza_pob` | `3134941.7235150994` |
| `X.desvio_pob` | `1770.576664116835` kg/ha |
| `W.media` | `18774.46354338502` ha |
| `W.mediana` | `2450.0` ha |
| `W.varianza_pob` | `2165142736.987041` |
| `W.desvio_pob` | `46531.094302488105` ha |

## 3. Tabla de roles

| Rol | Variable en la base / derivación | Tipo estadístico | Uso en el TFI |
| --- | --- | --- | --- |
| `X` | `Rendimiento (Kg/Ha)` | Cuantitativa continua | Descriptiva univariada, histograma (Sturges, `k = 13`), box plot, asimetría, atípicos y comparación por `G`. |
| `W` | `Sup. Cosechada (Ha)`; derivada `w_grupo` con `pd.cut` en 4 intervalos (`W1`–`W4`) | Cuantitativa discreta | Tabla de frecuencias y comparación de dispersiones. |
| `G` | `Cultivo` agrupado en `Cereales`, `Oleaginosas`, `Otros cultivos` | Cualitativa nominal (3 categorías) | Tabla de contingencia, comparación de grupos y Bayes. |
| `O` | `Sup. Sembrada (Ha)` discretizada con `pd.qcut(q=5)`: `Muy baja`, `Baja`, `Media`, `Alta`, `Muy alta` | Cualitativa ordinal (5 categorías, ordenada) | Frecuencias acumuladas y partición ordenada para probabilidad total y Bayes. |
| `B` | `Rendimiento (Kg/Ha) >= 3000` | Binaria (evento de interés) | Probabilidad, Bernoulli, binomial e hipergeométrica. `P(B) = 1102/3031`. |
| `U` | `Provincia / Departamento` (par provincia-departamento) | Unidad de agrupamiento | PMF empírica de `Y` (casos con `B` por unidad) y ajuste Poisson. |

Variables derivadas en la Parte 1: `w_grupo` (`pd.cut`, 4 intervalos) y `o_3` (`O` colapsada en `Baja`, `Media`, `Alta` como `pd.Categorical(..., ordered=True)`). `P(B)` por `o_3`: `0,2928` / `0,3758` / `0,4286`. La elección de `pd.qcut` para `O` y el resto de decisiones están fundamentadas en `informe/decisiones_metodologicas.md`.

## 4. Figuras generadas

Las 10 imágenes están en `figuras/` y se exportaron con `plt.savefig(..., dpi=150)`:

| Archivo | Contenido |
| --- | --- |
| `parte2_frecuencias_O_W.png` | Frecuencias absolutas de `O` (5 categorías) y de `W` agrupada en `w_grupo`. |
| `parte2_histograma_X.png` | Histograma de `X` con las 13 clases de Sturges. |
| `parte2_boxplot_X.png` | Diagrama de caja de `X`; límites `[-1250, 6350]` y 202 casos fuera de ellos (6,66 %). |
| `parte2_boxplot_X_por_G.png` | Distribución de `X` según el grupo de cultivo `G`. |
| `parte3_convergencia.png` | Convergencia de la frecuencia relativa de `B` en 10.000 extracciones con reposición, con `p = 0,3636` como referencia. |
| `parte4_arbol.png` | Árbol de probabilidades sobre la partición `o_3`: priori, verosimilitud y probabilidad de cada camino. |
| `parte5_pmf_cdf_Y.png` | PMF y CDF empíricas de `Y` = cantidad de casos con `B` por unidad `U`. |
| `parte5_pmf_binomial.png` | PMF de `Binomial(n=10, p=0,3636)` calculada con `math.comb` y comparada con `scipy`. |
| `parte5_poisson_vs_empirica.png` | PMF empírica de `Y` frente a `Poisson(lambda=3,42236)`; la varianza `6,54832` supera a la media, por lo que el ajuste es limitado. |
| `parte5_simulacion_modelos.png` | PMF teóricas binomial/hipergeométrica frente a las simulaciones con y sin reposición. |

## 5. Estructura y ejecución

```text
TFI_Probabilidad-Estadistica-2026/
├── AGENTS.md
├── README.md
├── requirements.txt
├── funciones.py
├── consignas.pdf
├── material_catedra/
├── datos/
│   ├── estimaciones_agricolas.xlsx   # base original
│   ├── df_pob.csv                    # población limpia (3031 filas)
│   └── parametros.json               # parámetros poblacionales
├── notebooks/
│   └── tfi_legajo_31175_legajo_ 31267.ipynb   # notebook principal (Partes 1 a 5)
├── scripts/
│   └── validar_roles.py
├── figuras/                          # 10 PNG a 150 dpi
└── informe/
    └── decisiones_metodologicas.md
```

### Local

```bash
python -m pip install -r requirements.txt
python scripts/validar_roles.py
# Abrir notebooks/tfi_legajo_31175_legajo_ 31267.ipynb y ejecutar "Reiniciar y ejecutar todo".
```

`scripts/validar_roles.py` verifica los seis roles, `N >= 500`, `2 % <= P(B) <= 50 %`, la ausencia de códigos de no respuesta y el orden de las categorías. La última celda del notebook comprueba los entregables: `OK: df_pob.csv`, `OK: parametros.json`, 10 figuras y `Todos los entregables estan en datos/ y figuras/.`

### Google Colab

1. Abrir el notebook desde GitHub: <https://colab.research.google.com/github/antonelladluque/TFI_Probabilidad-Estadistica-2026/blob/main/notebooks/tfi_legajo_31175_legajo_%2031267.ipynb>.
2. Como el cuaderno se abre desde GitHub, la primera celda debe montar Drive, clonar el repo si aún no existe y entrar en él para que `datos/`, `figuras/` y `funciones.py` funcionen:

```python
from google.colab import drive
drive.mount('/content/drive')

import os
PROYECTO = '/content/drive/MyDrive/TFI_Probabilidad-Estadistica-2026'
if not os.path.isdir(PROYECTO):
    os.system('git clone -q https://github.com/antonelladluque/TFI_Probabilidad-Estadistica-2026.git ' + PROYECTO)
%cd /content/drive/MyDrive/TFI_Probabilidad-Estadistica-2026
```

3. Ejecutar **Entorno de ejecución > Reiniciar sesión y ejecutar todo**. La salida esperada es `Semilla: 31175`, `Ruta de datos: .../datos`, `N = 3031`, `p = P(B) = 0.3636` y los 10 PNG exportados.

Los resultados quedan en `/content/drive/MyDrive/TFI_Probabilidad-Estadistica-2026/`. Si no hay Drive sincronizado en la máquina local, los archivos se pueden bajar desde Colab (`files.download`) y copiar a las carpetas `datos/` y `figuras/` de este repositorio.
