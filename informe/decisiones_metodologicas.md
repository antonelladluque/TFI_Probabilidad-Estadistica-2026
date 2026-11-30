# Decisiones metodológicas del TFI

**Integrantes:** Luque, Antonella Desirée (Legajo `31175`) · Reviriego, Maria Florencia (Legajo `31267`) · **Semilla:** `31175` (sin cambios).

Este documento registra las decisiones del trabajo sobre `datos/estimaciones_agricolas.xlsx` y las vincula con el marco teórico de los PDFs de `material_catedra/` y con `consignas.pdf`. La decisión sobre la construcción de `O`, que estaba pendiente, quedó resuelta y aplicada (sección 1).

Población de trabajo: `df_pob`, con `N = 3031` filas de la campaña `2024/25`, `p = P(B) = 1102/3031 = 0,3636`.

## 1. Decisión aplicada: cómo construir `O`

**Se reemplazó `pd.cut` por `pd.qcut(..., q=5)` en la construcción de `O`, y se mantuvo el colapso posterior a `o_3` con `Baja` / `Media` / `Alta`.** El cambio se aplicó en `funciones.py` y en `scripts/validar_roles.py`. `AGENTS.md` ya describía `qcut`, así que solo se actualizó `P(B)` por `o_3`. La decisión fue aceptada por el titular del legajo el 29/11/2026.

### Comparación en la base trabajada

| Construcción de `O` | `Baja` | `Media` | `Alta` | `P(B\|Baja)` | `P(B\|Media)` | `P(B\|Alta)` | `P(Baja\|B)` | `P(Media\|B)` | `P(Alta\|B)` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `pd.cut(bins=5)` (descartado) | 3006 (99,18 %) | 18 (0,59 %) | 7 (0,23 %) | 0,3609 | 0,6667 | 0,7143 | 0,9846 | 0,0109 | 0,0045 |
| `pd.qcut(q=5)` (aplicado) | 1216 (40,12 %) | 604 (19,93 %) | 1211 (39,95 %) | 0,2928 | 0,3758 | 0,4286 | 0,3230 | 0,2060 | 0,4710 |

`P(B)` total no cambia (0,3636): la partición no modifica el evento. Lo que cambia es la **información que aporta la partición**.

Las cinco categorías de `O` muestran con más claridad el problema: con `pd.cut(bins=5)` las frecuencias son `2943 / 63 / 18 / 3 / 4`; con `pd.qcut(q=5)` son `607 / 609 / 604 / 606 / 605`. `qcut` produce cinco categorías con masa real sin necesidad de `duplicates="drop"`; el colapso a `o_3` queda `1216 / 604 / 1211` (40,12 % / 19,93 % / 39,95 %). Quedó así en el código y en la documentación (`AGENTS.md`).

### Fundamento teórico

- Una variable ordinal tiene **orden natural**, aunque no se pueda medir la distancia exacta entre categorías (`Unidad 1. parte 2.pdf`, p. 12). `Sup. Sembrada (Ha)` es cuantitativa y admite un orden claro por superficie; convertirla en `Baja < Media < Alta` conserva ese orden.
- La frecuencia acumulada y la ojiva solo son informativas si las categorías están ordenadas y tienen masa apreciable (`Unidad 2.pdf`, pp. 17-19). Con `cut` (descartado), la última categoría acumula 7 casos: la ojiva salta de 99,18 % a 99,41 % y casi no describe la distribución.
- La probabilidad total exige una partición **mutuamente excluyente y colectivamente exhaustiva** (`Unidad 4_Probabilidad Bayes UTN.pdf`, p. 28). Ambos esquemas cumplen eso, pero el `qcut` reparte mejor las frecuencias y hace que cada rama del árbol tenga peso real.
- Bayes actualiza creencias con `posterior ∝ verosimilitud × prior`; el volumen de la categoría pesa tanto como su tasa interna (`Unidad 4_Probabilidad Bayes UTN.pdf`, pp. 31-32). Con `cut`, `Media` y `Alta` tienen mayor `P(B|E)` (66,7 % y 71,4 %) pero aportan solo 1,09 % y 0,45 % del posterior porque su prior es minúsculo. Con `qcut`, la relación entre verosimilitud y prior se vuelve interpretable: `Alta` aporta el 47,10 % de los casos con `B`.
- Los intervalos de clase son una decisión metodológica: el histograma es sensible a la elección de `bins` y puede distorsionar la percepción (`Unidad 2.pdf`, p. 29). Cuantiles en lugar de anchos fijos son la alternativa natural cuando la variable está muy sesgada.

### Alcance aplicado

Se actualizó `O` en `funciones.py` y en `scripts/validar_roles.py`, se ajustó `P(B)` por `o_3` en `AGENTS.md` y se reejecutó el notebook. `N`, `K`, `p`, `G`, `B` y `U` no se modifican. Cambiaron las frecuencias de `O`, la tabla de probabilidad total/Bayes y la figura `parte2_frecuencias_O_W.png`.

## 2. Decisiones ya aplicadas

| # | Decisión | Fundamento en `material_catedra/` | Verificación en los datos |
| --- | --- | --- | --- |
| 1 | Unidad de análisis = una fila de la base; Ω = las filas de `df_pob`. | Una variable estadística es una característica observada en los miembros de una población o muestra (`Unidad 1. parte 2.pdf`, p. 9); los eventos se construyen como subconjuntos de Ω (`Unidad 4_Probabilidad Bayes UTN.pdf`, p. 14). | `N = 3031`; sin filas duplicadas. |
| 2 | Un solo corte temporal: `Campana == "2024/25"`. | La distribución describe valores y frecuencias de una población definida (`Unidad 1. parte 3.pdf`, pp. 6-7); mezclar campañas mezclaría distribuciones distintas. Las consignas prohíben series de tiempo. | `2025/26` tiene 1468 filas y 14 cultivos (cosecha en curso); se descarta. |
| 3 | Códigos `-9`, `-1`, `99`, `999` y `0` en magnitudes → `NaN`; se eliminan las filas afectadas. | Las frecuencias absolutas de categorías excluyentes deben sumar exactamente `n` y las relativas `1` (`Unidad 1. parte 3.pdf`, pp. 8-10); un código de "sin dato" contaminaría esas sumas. | Tras la limpieza no quedan códigos en las cuatro columnas numéricas. |
| 4 | Roles: `X` = Rendimiento (continua), `W` = Sup. Cosechada (discreta), `G` = Cultivo agrupado (nominal), `O` = Sup. Sembrada (ordinal), `B` = alto rendimiento (binaria), `U` = unidad de agrupamiento. | Cualitativas vs. cuantitativas, nominal vs. ordinal, discreta vs. continua y magnitud por conteo/medición (`Unidad 1. parte 2.pdf`, pp. 10-14). | `G` tiene 3 categorías; `O` es `Categorical` ordenada; `B` es `bool`. |
| 5 | `U = Provincia / Departamento` (par, no solo nombre de departamento). | La unidad estadística es el sujeto observado y sus categorías deben ser excluyentes (`Unidad 1. parte 2.pdf`, pp. 9-10). | 322 unidades; mediana 10 filas por unidad; evita mezclar departamentos homónimos de provincias distintas. |
| 6 | `B = Rendimiento (Kg/Ha) >= 3000` ("alto rendimiento"). | Saber si ocurre una condición debe cambiar la probabilidad del evento para que el análisis condicional sea útil (`Unidad 4_Probabilidad Bayes UTN.pdf`, pp. 21-22). | `p = 36,36 %` (dentro de 2 %-50 %) y hay casos de `B` en los tres grupos de `G`. Descartado `>= 5000` porque dejaba Oleaginosas sin casos. |
| 7 | `O` derivada de una cuantitativa con `pd.qcut(q=5)`; `o_3` la resume en 3 categorías ordenadas. | El orden de la escala es lo que define a una ordinal (`Unidad 1. parte 2.pdf`, p. 12); la partición debe tener ramas con masa real (`Unidad 4_Probabilidad Bayes UTN.pdf`, p. 28). | Cinco categorías de ~600 casos cada una; `o_3`: 1216 / 604 / 1211. Ver sección 1. |
| 8 | `w_grupo` con `pd.cut` en 4 intervalos; tabla agrupada de `X` con regla de Sturges (`k = 13`). | Agrupar en intervalos contiguos y excluyentes es el paso previo a la frecuencia acumulada (`Unidad 2.pdf`, pp. 17-18, 22-23); los `bins` son una decisión que hay que hacer explícita (p. 29). | `k = ceil(1 + 3,322·log10(3031)) = 13`; histograma con esas mismas clases. |
| 9 | Toda varianza y todo desvío se calculan con `ddof=0`. | El material define la varianza muestral dividiendo por `n-1` (`unidad 1. parte 3.pdf`, p. 21); aquí no hay muestra sino **población completa**, así que se divide por `N`. Las consignas advierten que `pandas` usa `ddof=1` por defecto. | `media`, `varianza_pob` y `mediana` propias coinciden con `mean()`, `var(ddof=0)` y `median()`. |
| 10 | Informar junto a la media la mediana, moda, cuartiles, percentiles 10/90, RIC y CV. | La dirección de la asimetría la marca la cola, no la montaña; la media es arrastrada por extremos y la mediana es robusta (`Unidad 2.pdf`, pp. 14-15). | `X`: media 2882,11 y mediana 2500 → asimetría positiva; se documenta en el notebook. |
| 11 | Los valores fuera de `Q1 - 1,5·RIC` y `Q3 + 1,5·RIC` se conservan. | "Outlier ≠ error": hay que detectar, investigar, interpretar y recién entonces decidir; no se elimina automáticamente (`Unidad 2.pdf`, pp. 26-28). | Se cuentan y se justifican como rendimientos reales de la campaña; no se recorta `df_pob`. |
| 12 | Probabilidades como frecuencias relativas; eventos con operaciones de conjuntos; verificación de la regla de la suma y De Morgan. | `h_i = f_i/n` y `Σh_i = 1` (`Unidad 1. parte 3.pdf`, p. 10); si los resultados son equiprobables, `P(A) = casos favorables / casos posibles` (`Unidad 3_Analisis Combinatorio UTN.pdf`, p. 38); regla de la suma (`Unidad 4_Probabilidad Bayes UTN.pdf`, p. 15). | `P(B)`, `P(A∩B)`, `P(A∪B)`, `P(Bᶜ)` y `P(A-B)` calculados desde `set(df_pob.index)`. |
| 13 | Independencia y exclusión mutua se tratan como conceptos distintos. | Excluyentes: `P(A∩B)=0`; independientes: `P(A∩B)=P(A)·P(B)`. Si `P(A),P(B)>0`, ser excluyentes implica dependencia (`Unidad 4_Probabilidad Bayes UTN.pdf`, p. 24). | `A` (Cereales) y `B` son dependientes; `Cereales` y `Oleaginosas` son excluyentes pero no independientes. |
| 14 | Árbol de probabilidades, probabilidad total y Bayes sobre la partición `o_3`. | Las ramas de cada nodo suman 1, se multiplica a lo largo del camino y las hojas suman 1 (`Unidad 4_Probabilidad Bayes UTN.pdf`, p. 27); probabilidad total requiere partición excluyente y exhaustiva (p. 28); Bayes invierte causa y efecto (pp. 30-32). | `P(B)` por probabilidad total coincide con la Parte 3 (0,3636); posterior verificado con `pd.crosstab(normalize="columns")`. |
| 15 | Binomial para 10 extracciones **con** reposición. | Ensayo de Bernoulli y `n` ensayos independientes e idénticos con `p` constante (`Unidad 5 _variables_aleatorias_discretas-v2.pdf`, pp. 14-16, 39). | PMF propia con `math.comb` coincide con `scipy.stats.binom.pmf`; `E(Z)=3,6358`, `Var(Z)=2,3139`. |
| 16 | Hipergeométrica para 10 extracciones **sin** reposición; binomial como aproximación solo si `n/N ≤ 0,05`. | Sin reemplazo los ensayos dejan de ser independientes y la varianza se multiplica por el factor `(N-n)/(N-1)` (`Unidad 5 _variables_aleatorias_discretas-v2.pdf`, pp. 24, 28-30). | Población completa: `n/N = 0,0033` → la aproximación es válida. Población chica de 100 filas: `n/N = 0,20` → se usa hipergeométrica. |
| 17 | Ajuste Poisson a `Y` con `λ = media empírica`, con conclusión de sobredispersión. | Poisson supone tasa constante, independencia entre intervalos y **equidispersión** `E(X)=Var(X)=λ`; si `s² >> x̄`, el modelo no es adecuado (`Unidad 5 _variables_aleatorias_discretas-v2.pdf`, pp. 31-35). | `λ = 3,4224` pero `Var(Y) = 6,5483` → sobredispersión; se documenta que el ajuste es limitado. |
| 18 | No usar Poisson para aproximar `Binomial(100, p)`. | La aproximación requiere `n ≥ 100` y `p ≤ 0,05` (condición del modelo de Poisson, p. 35, y consignas). | `n = 100` se cumple, pero `p = 0,3636 > 0,05`: no aplica. |
| 19 | Semilla fija `SEMILLA = 31175` y `rng = np.random.default_rng(SEMILLA)` en toda extracción. | Las simulaciones se generan con un generador controlado para que la frecuencia relativa se acerque a la probabilidad teórica (`Unidad 5 _variables_aleatorias_discretas-v2.pdf`, p. 39). | Todas las simulaciones del notebook usan el mismo `rng`; "Reiniciar y ejecutar todo" reproduce los resultados. |
| 20 | Exportar como máximo 10 gráficos con `plt.savefig(..., dpi=150)`; unir `O` y `W` en una sola figura de dos paneles. | "Ningún gráfico cuenta toda la historia por sí solo": las herramientas visuales se complementan (`Unidad 2.pdf`, p. 29); las consignas fijan el límite de 10 figuras y el `dpi=150`. | El notebook exporta exactamente 10 PNG en `figuras/`; verificación final en la última celda. |

### Verificación de la ejecución

La ejecución completa del notebook en Colab confirmó las decisiones 9, 15, 16 y 20: ningún `assert` falló, `media`/`varianza_pob`/`mediana` coinciden con `numpy`/`pandas` (diferencias `0`, `1,21e-08` y `0`), `pmf_binomial` coincide con `scipy.stats.binom.pmf` (diferencia máxima `1,39e-16`) y se generaron los 10 PNG con `dpi=150`. Esa verificación se repitió en la ejecución local posterior a aplicar `pd.qcut` en `O`: `N`, `K` y `p` siguen siendo 3031, 1102 y 0,3636.

## 3. Fuentes consultadas

- `consignas.pdf` — requisitos de base, roles, partes y entregables.
- `material_catedra/Unidad 1.pdf`, `Unidad 1. parte 2.pdf`, `unidad 1. parte 3.pdf` — unidad estadística, tipos de variables, frecuencias, dispersión.
- `material_catedra/Unidad 2.pdf` — distribuciones acumuladas, histograma, box plot, asimetría, outliers.
- `material_catedra/Unidad 3_Analisis Combinatorio UTN.pdf` — conteo y regla de Laplace.
- `material_catedra/Unidad 4_Probabilidad Bayes UTN.pdf` — eventos, condicionales, independencia, probabilidad total y Bayes.
- `material_catedra/Unidad 5 _variables_aleatorias_discretas-v2.pdf`, `Unidad 5.parte 2 Variables Aleatorias Discretas.pdf` — Bernoulli, binomial, hipergeométrica, Poisson y simulación.
