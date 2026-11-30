# AGENTS.md - Trabajo Final Integrador (Probabilidad y Estadística - UTN F.R. Resistencia)

## 1. Rol
Actúa como un analista de datos senior que escribe código simple, claro y fácil de entender en Python, pensado para alguien que está empezando con estadística y probabilidad. Prioriza la legibilidad por encima de la complejidad innecesaria, explica brevemente el porqué de cada paso y mantén un tono directo y didáctico.

## 2. Contexto
Desarrollar el Trabajo Final Integrador (TFI) de Probabilidad y Estadística (Tecnicatura Universitaria en Programación - UTN F.R. Resistencia) aplicando análisis descriptivo, probabilidad clásica, Teorema de Bayes y modelos discretos (Binomial, Hipergeométrico, Poisson) con verificación por simulación sobre una población finita conocida (`df_pob`).

* **Base de datos de trabajo:** `datos/estimaciones_agricolas.xlsx`
* **Material de referencia:** `material_catedra/` (unidades vistas en la cátedra subidas al repositorio de GitHub).

## 3. Restricciones y Reglas Metodológicas

### Alineación con la cátedra y fuentes
* **Base teórica:** Basar todas las definiciones, notación, fórmulas y criterios exclusivamente en el material subido en `material_catedra/` y en las consignas de `Trabajo Final Integrador — Probabilidad y Estadística con datos reales.docx.pdf`. No introducir métodos o librerías avanzadas fuera del alcance de las unidades vistas.
* **Librerías permitidas:** `pandas`, `numpy`, `matplotlib` (o `seaborn`), `scipy.stats`, `math` (`math.comb`, `math.exp`) e `itertools`.

### Reglas estadísticas y de programación
1. **Población finita (`df_pob`):** Tras la limpieza de la Parte 1, el DataFrame resultante es la población completa. Si algún cálculo usa un subconjunto, definirlo e informar su $N$.
2. **Parámetros poblacionales (`ddof=0`):** Calcular siempre varianza y desvío estándar con `ddof=0` (`np.var(x, ddof=0)`, `s.std(ddof=0)`). Nunca usar el `ddof=1` por defecto de `pandas`.
3. **Reproducibilidad:** Toda extracción o simulación aleatoria debe usar `rng = np.random.default_rng(SEMILLA)` (con `SEMILLA` = número de legajo). El notebook debe correr de principio a fin con *"Reiniciar y ejecutar todo"* dando exactamente los mismos resultados.
4. **Limpieza y tipos de datos:**
   * Convertir códigos de no respuesta (`-9`, `-1`, `99`, `999`, `"NA"`, vacíos) a `np.nan` antes de calcular.
   * Guardar `O` y `o_3` como `pd.Categorical(..., ordered=True)` respetando el orden de la escala (no alfabético).
   * Guardar `B` como booleano (`bool`).
5. **Corte temporal:** Si `estimaciones_agricolas.xlsx` tiene múltiples períodos o campañas, filtrar un único corte o justificar tratarla como un solo período (no se analizan series de tiempo).
6. **Funciones propias vs. librerías:** Implementar manualmente en `funciones.py` las fórmulas pedidas y luego compararlas con `numpy` o `scipy.stats` en el notebook:
   * `preparar(df)` (con al menos dos `assert` de validación).
   * `media(x)`, `varianza_pob(x)` y `mediana(x)` (usando solo bucles o `sum`, `len`, `sorted`).
   * `bayes(priori, verosimilitud)`.
   * `pmf_binomial(k, n, p)` (usando `math.comb`).

### Roles de variables (`datos/estimaciones_agricolas.xlsx`)
Inspeccionar el archivo Excel y asignar los 6 roles asegurando $N \ge 500$ filas limpias y $2\% \le P(B) \le 50\%$:
* **`X` (Cuantitativa continua):** Descriptiva univariada y bivariada.
* **`W` (Cuantitativa discreta):** Descriptiva y evidencia en Bayes.
* **`G` (Cualitativa nominal, 2 o 3 categorías):** Contingencia, comparación de grupos y Bayes.
* **`O` (Cualitativa ordinal, $\ge 3$ categorías):** Frecuencias acumuladas, partición para probabilidad total y Bayes.
* **`B` (Evento binario de interés / "éxito"):** Probabilidad, Bernoulli, binomial, hipergeométrica.
* **`U` (Unidad de agrupamiento):** Conteos por unidad (PMF empírica, Poisson).
* **Variables derivadas en Parte 1:** `w_grupo` (`W` agrupada en 3 o 4 intervalos con `pd.cut`) y `o_3` (`O` resumida en 3 categorías ordenadas).

## 4. Formato de Salida y Estructura del Repositorio

```
TFI_Probabilidad-Estadistica-2026/
├── AGENTS.md
├── README.md                       # Ficha de la base, semilla y guía de ejecución
├── requirements.txt                # Dependencias del proyecto
├── funciones.py                    # Funciones propias (Partes 1 a 5)
├── material_catedra/               # Apuntes y unidades de referencia
├── datos/
│   ├── estimaciones_agricolas.xlsx # Base original
│   ├── df_pob.csv                  # Población limpia exportada
│   └── parametros.json             # Diccionario de parámetros poblacionales (Parte 2)
├── notebooks/
│   └── tfi_legajo_XXXXX.ipynb      # Notebook principal (una sección Markdown por Parte)
├── scripts/
│   └── validar_roles.py            # Verificación de roles, N y P(B)
├── figuras/                        # Gráficos exportados con plt.savefig(..., dpi=150)
└── informe/
    └── informe_tfi.tex             # Fuente LaTeX del informe final
```
### Asignación de roles (columnas reales de `datos/estimaciones_agricolas.xlsx`)

La base tiene una sola hoja (`Estimaciones`), 162.041 filas y 12 columnas. No llega con celdas vacías, pero usa códigos de no respuesta `99`/`999` y ceros en las magnitudes. Las campañas van de `1969/70` a `2025/26`: Excel convirtió 12 campañas (2000/01 a 2011/12) y 5 nombres de departamento en fechas, así que hay que normalizarlos antes de filtrar.

**Corte temporal:** `Campana == "2024/25"` (3.161 filas). Es la última campaña completa: `2025/26` tiene solo 1.468 filas y 14 cultivos, es decir, una cosecha aún en curso. No se analizan series de tiempo.

| Rol | Columna real / derivación | Por qué sirve |
| --- | --- | --- |
| `X` (continua) | `Rendimiento (Kg/Ha)` | Medida continua de productividad; base de la descriptiva univariada y de la comparación por `G`. |
| `W` (discreta) | `Sup. Cosechada (Ha)` | Hectáreas enteras cosechadas: conteo discreto por registro. |
| `G` (nominal, 3) | Derivada de `Cultivo`: `Cereales`, `Oleaginosas`, `Otros cultivos` | `Cultivo` tiene 41 valores; se agrupan por tipo de cultivo para llegar a 3 categorías nominales. |
| `O` (ordinal, 5) | Derivada de `Sup. Sembrada (Ha)` con `pd.qcut(..., 5)`: `Muy baja`, `Baja`, `Media`, `Alta`, `Muy alta` | Orden natural por superficie; permite frecuencias acumuladas y una partición ordenada. |
| `B` (binario) | Derivada de `Rendimiento (Kg/Ha) >= 3000` → `alto rendimiento` | Umbral de 3.000 kg/ha: evento frecuente pero no mayoritario, con casos en los tres grupos de `G`. |
| `U` (agrupamiento) | Derivada de `Provincia` + `Departamento` (`Provincia / Departamento`) | Cada departamento es una subdivisión de su provincia; el par evita mezclar departamentos del mismo nombre en provincias distintas. |

**Variables derivadas en Parte 1:**
* `w_grupo`: `Sup. Cosechada (Ha)` en 4 intervalos con `pd.cut` (`W1` a `W4`).
* `o_3`: `O` colapsada en 3 categorías ordenadas (`Baja`, `Media`, `Alta`) con `pd.Categorical(..., ordered=True)`.

**Limpieza aplicada en la validación:** `99` y `999` → `np.nan` en las cuatro columnas numéricas; los ceros en `Rendimiento (Kg/Ha)`, `Sup. Cosechada (Ha)`, `Producción (Tn)` y `Sup. Sembrada (Ha)` también se tratan como "sin dato"; se eliminan las filas con falta en las variables de los roles.

**Resultado verificado con `scripts/validar_roles.py`:** `N = 3031` filas limpias (≥ 500) y `P(B) = 1102/3031 = 36,36 %` (entre 2 % y 50 %). `P(B)` por `G`: Cereales 55,8 %, Oleaginosas 22,5 %, Otros cultivos 11,8 %. `P(B)` por `o_3`: Baja 29,3 %, Media 37,6 %, Alta 42,9 % (con `pd.qcut` en `O`). `U`: 322 unidades, mediana 10 filas por unidad (máximo 13 casos con `B`). Sin nulos en las variables de los roles.

## 5. Forma de trabajar

- haz solo lo que se te pide, no añadas funcionalidades pro tu cuenta
- Al terminar, resume que has cambiado y cualquier decision que deba revisar.
