# Cómo funciona el análisis

## 1. Auditar antes de ajustar

Se verifica el esquema, valores finitos, duplicados y combinaciones de diseño. La igualdad X2 = X3 + 2 X4 se comprueba fila a fila. El modelo base conserva cinco variables continuas y elimina X2; se documentan también alternativas de representación. Los códigos X6 y X8 se convierten a indicadores en la variante ampliada con referencias 2 y 0. Como X8=0 coincide con X7=0, se interpreta la variante con cautela.

## 2. Encontrar las relaciones entre bloques

Se centran y escalan X e Y con media y desviación estándar muestral (ddof=1). Con matrices estandarizadas Zx, Zy se busca maximizar corr(Zx a, Zy b), sujeto a varianza muestral unitaria en ambas puntuaciones; los pares sucesivos son ortogonales dentro de cada bloque.

Sean Zx = Qx Dx Pxᵀ y Zy = Qy Dy Pyᵀ las SVD truncadas al rango numérico. La SVD de Qxᵀ Qy = L diag(rho) Rᵀ proporciona las correlaciones canónicas. Los pesos son A = sqrt(n−1) Px Dx⁻¹ L y B = sqrt(n−1) Py Dy⁻¹ R. Se evita invertir covarianzas de rango deficiente. El signo de cada par se orienta para que la carga de Y1 en V sea no negativa; puede cambiar si esa asociación está cerca de cero.

U = Zx A y V = Zy B. Los pesos son coeficientes de las combinaciones estandarizadas; las cargas son corr(Xj, Uk) y corr(Yj, Vk). Las cargas cruzadas son corr(Xj, Vk) y corr(Yj, Uk). No se confunden pesos grandes con importancia causal, especialmente con colinealidad.

Para el par k, la varianza extraída de X es el promedio de sus cargas al cuadrado, y su redundancia desde Y es ese promedio multiplicado por rho_k². Se calcula análogamente Y desde X. La lambda de Wilks descriptiva para los pares k en adelante es el producto de (1−rho²). No se usa una aproximación chi-cuadrada por fila.

## 3. Comprobar sensibilidad

Se repiten los ajustes al sustituir X3 por X2, incluir las seis variables continuas (rango reducido) y añadir categorías. Se remuestrean 12 bloques completos con reemplazo en 200 réplicas (semilla 42), reajustando escala y CCA. Las bandas de percentiles son descriptivas; las formas no constituyen una muestra aleatoria de edificios.

El contraste exploratorio se hace sobre las 12 medias de geometría: se relacionan X1, X3, X4, X5 con las medias de Y1, Y2. X7 no se incluye porque su media es constante. Se permutan conjuntamente las dos columnas Y entre formas (1,999 permutaciones, semilla 42), y se calcula p=(1+extremos)/(1+B) para lambda global y raíz máxima. Esto presupone intercambiabilidad de las medias bajo la hipótesis nula. No constituye una prueba para el segundo par condicionado al primero, ni para todas las filas. El diseño fijo limita la inferencia.

## 4. Evaluar transferencia a otras formas del dataset

LeaveOneGroupOut reserva una forma por vez (64 filas). Los parámetros de escala, CCA y regresión se ajustan con las otras 704 filas. La regresión usa U de entrenamiento para estimar las dos respuestas en su escala original. En prueba utiliza exclusivamente X, no los scores V observados. Se comparan uno y dos pares, regresión lineal original y media de entrenamiento, con RMSE, MAE y R² agregados sobre las 768 predicciones fuera de pliegue. Las puntuaciones de cada pliegue tienen parámetros propios, por lo que no se reporta una correlación canónica pooled como si fueran un solo sistema de ejes. No hay una muestra externa independiente ni una selección de modelo anidada; la comparación de uno y dos pares es exploratoria.

## Referencias

- Hotelling, H. (1936). Relations between two sets of variates. Biometrika, 28(3/4), 321–377. https://doi.org/10.1093/biomet/28.3-4.321
- Tsanas, A. y Xifara, A. (2012). Accurate quantitative estimation of energy performance of residential buildings using statistical machine learning tools. Energy and Buildings, 49, 560–567. https://doi.org/10.1016/j.enbuild.2012.03.003
- UCI Energy Efficiency: https://doi.org/10.24432/C51307
- SciPy SVD: https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.svd.html
- scikit-learn LeaveOneGroupOut: https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.LeaveOneGroupOut.html
