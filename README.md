# Building Energy · Canonical Correlation

¿Qué tienen en común las características de un edificio y sus necesidades de calefacción y refrigeración? Este proyecto explora las relaciones entre ambos bloques de datos con análisis de correlación canónica (CCA). En vez de estudiar cada carga por separado, busca patrones compartidos entre el diseño y las dos respuestas energéticas.

![Puntuaciones canónicas](outputs/figures/05_canonical_scores.png)

## Los datos

Se utiliza el archivo `ENB2012_data.csv` descargado de [Kaggle](https://www.kaggle.com/datasets/elikplim/eergy-efficiency-dataset), correspondiente a [Energy Efficiency de UCI](https://archive.ics.uci.edu/dataset/242/energy+efficiency), de Tsanas y Xifara. Son 768 configuraciones simuladas con Ecotect, no 768 edificios reales independientes. Hay 12 geometrías y 64 variantes por geometría; el CSV no contiene faltantes ni duplicados exactos.

El bloque de diseño principal incluye compacidad relativa (X1), área de paredes (X3), área de techo (X4), altura (X5) y fracción acristalada (X7). Se excluye X2 porque X2 = X3 + 2·X4 en todas las filas. Orientación (X6) y distribución del acristalamiento (X8) son categorías: se exploran mediante indicadores binarios en una variante, no como magnitudes continuas. El bloque de demanda contiene Y1 (calefacción) y Y2 (refrigeración). El [diccionario de datos](docs/variable_dictionary.md) explica las diez columnas.

## Qué aparece en los datos

| Par | Correlación | Correlación al cuadrado | Redundancia de Y desde X |
|---|---:|---:|---:|
| 1 | 0.9571 | 0.9160 | 0.8994 |
| 2 | 0.3291 | 0.1083 | 0.0020 |

El primer par concentra casi toda la asociación lineal entre los bloques. En el lado del diseño destacan la altura (+0.9330) y el área del techo (−0.9032); ambas cargas energéticas tienen asociaciones positivas con la primera puntuación de demanda. En el segundo par destaca la fracción acristalada (+0.8020) y aparece un contraste entre las cargas, aunque su capacidad de representar la variación energética es pequeña. Los signos pueden invertirse simultáneamente sin cambiar el resultado.

![Cargas canónicas](outputs/figures/06_loadings.png)

La redundancia acumulada de Y desde X es 90.14 % dentro de la muestra (promedio de varianza de las variables originales de Y representada por las puntuaciones X). No equivale a un R² fuera de muestra ni implica causalidad. La redundancia en sentido inverso es 46.29 %.

## ¿Qué pasa al cambiar el diseño del análisis?

- Sustituir el área de paredes por el área total, o usar las seis variables continuas con SVD de rango reducido, conserva las dos correlaciones a precisión numérica. No son seis dimensiones independientes.
- Agregar indicadores de orientación y distribución eleva las correlaciones descriptivas a 0.9613 y 0.4171. Esta variante no se valida como modelo predictivo ni demuestra una mejora de generalización.
- En 200 remuestreos de geometrías completas, los percentiles 2.5 y 97.5 de la primera correlación son 0.9283 y 0.9927; para la segunda, 0.2542 y 0.5667. Son bandas descriptivas de sensibilidad a las formas disponibles, no intervalos inferenciales garantizados.
- Como comprobación exploratoria adicional, se permutan las cargas medias entre las 12 geometrías (1,999 permutaciones). El contraste global basado en lambda de Wilks obtiene p=0.0055 bajo una hipótesis de intercambio de las medias; no es una prueba de significancia para las 768 filas ni para el segundo par por separado. Las geometrías son configuraciones de simulación fijas, por lo que la interpretación poblacional es limitada.

## Validación por geometría

Se reserva cada una de las 12 formas completas y se vuelve a ajustar el escalado, CCA y regresión con las otras 11. Esto permite revisar si la representación sirve para estimar cargas de una geometría que no participó en el ajuste.

| Modelo | RMSE calefacción | RMSE refrigeración | R² calefacción | R² refrigeración |
|---|---:|---:|---:|---:|
| CCA + regresión, 2 pares | 4.8150 | 5.3257 | 0.7720 | 0.6862 |
| CCA + regresión, 1 par | 4.8730 | 5.0950 | 0.7665 | 0.7128 |
| Regresión con 5 variables | 4.8150 | 5.3257 | 0.7720 | 0.6862 |
| Media de entrenamiento | 10.9195 | 10.3063 | −0.1727 | −0.1752 |

![Comparación de error](outputs/figures/08_validation.png)

Los dos pares reproducen la regresión lineal completa en este caso: no aportan por sí mismos una mejora de predicción. Un solo par sacrifica un poco de precisión en calefacción, pero mejora refrigeración en estas particiones. Las geometrías 7, 8 y 9 son más difíciles para el modelo de dos pares (ver `geometry_folds.csv`). La comparación se refiere a estas formas simuladas; no se ha validado con consumos reales ni con otros climas.

## Ejecutar en VS Code

Probado con Python 3.13.5. Desde la raíz del proyecto, en PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_analysis.py
.\.venv\Scripts\python.exe -m pytest -q
```

En Linux/macOS utiliza `.venv/bin/python`. El CSV se incluye en el ZIP local; si clonas el repositorio sin los datos, descárgalo y colócalo en `data/raw/ENB2012_data.csv`. También puedes pasar `--data ruta.csv --out outputs`. El notebook `notebooks/01_energy_cca.ipynb` se puede abrir con la extensión Jupyter de VS Code y el kernel `.venv`.

## Organización

```text
├── data/raw/          CSV original (ZIP local)
├── docs/              Diccionario, procedimiento y guía de resultados
├── notebooks/         Exploración y análisis ejecutado
├── outputs/           Gráficas, tablas y resumen JSON
├── src/               Ingesta, CCA y visualización
├── tests/             Pruebas de consistencia
├── run_analysis.py    Pipeline reproducible
└── requirements.txt   Dependencias probadas
```

El método utiliza SVD y estandarización muestral. Los coeficientes, cargas, puntuaciones y parámetros de escala se exportan por separado; se incluye un ejemplo real de proyección de la primera fila. Consulta [cómo funciona](docs/methodology.md) y la [guía de resultados](docs/results_guide.md).

La fuente original tiene su propia licencia; el CSV de Kaggle y las exportaciones por fila se excluyen de Git por precaución. Ver [data/README.md](data/README.md). El análisis sirve para explorar alternativas de diseño, no para dimensionar sistemas HVAC ni sustituir simulaciones físicas o mediciones reales.
