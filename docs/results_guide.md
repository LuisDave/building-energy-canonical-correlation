# Dónde encontrar cada resultado

Todos los CSV se regeneran con `python run_analysis.py`. Los archivos conservan precisión completa.

| Archivo en outputs/tables | Contenido |
|---|---|
| data_audit.csv | Dimensiones, calidad, error de identidad geométrica y SHA-256 |
| descriptive_statistics.csv / correlations.csv | Resúmenes originales (los códigos categóricos no se interpretan como correlaciones métricas) |
| geometry_counts.csv / geometry_manifest.csv / geometry_means.csv | Diseño de grupos y medias |
| canonical_roots.csv | Correlaciones, lambda, varianza extraída y redundancia |
| weights_X.csv / weights_Y.csv | Coeficientes de las combinaciones estandarizadas |
| loadings_X.csv / loadings_Y.csv | Cargas dentro del bloque |
| cross_loadings_X.csv / cross_loadings_Y.csv | Cargas entre bloques |
| scaler_parameters.csv / canonical_scores.csv | Parámetros y proyecciones descriptivas |
| example_row0.csv | Valores y productos para reconstruir U1, U2, V1 y V2 de la primera fila |
| score_cross_correlations.csv | Correlaciones entre U y V (diagonal canónica) |
| sensitivity.csv | Alternativas de entradas |
| geometry_bootstrap.csv / bootstrap_quantiles.csv | Remuestreo por geometrías |
| geometry_permutation_summary.csv / geometry_permutation_null.csv | Contraste exploratorio de medias |
| geometry_folds.csv / geometry_predictions.csv / validation_metrics.csv | Evaluación fuera de pliegue |

`outputs/summary.json` reúne los indicadores principales. Los archivos por fila se conservan localmente y no se incluyen automáticamente en Git. Los 12 PNG numerados corresponden a exploración, correlaciones, cargas, puntuaciones, redundancia, validación y sensibilidad. No se necesita editar manualmente las salidas.
