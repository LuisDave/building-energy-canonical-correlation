# Qué contiene el CSV

Una fila representa una configuración simulada. No hay identificador original; `row_id` es el índice de Python desde cero. `geometry` es un identificador derivado agrupando la combinación X1–X5 en orden ascendente. No es una entrada del modelo.

| Columna | Medición | Tipo / unidad | Uso |
|---|---|---|---|
| X1 | Compacidad relativa | Cuantitativa, adimensional | X principal |
| X2 | Superficie total | Cuantitativa, m² | Excluida por dependencia exacta; sensibilidad |
| X3 | Superficie de paredes | Cuantitativa, m² | X principal |
| X4 | Superficie de techo | Cuantitativa, m² | X principal |
| X5 | Altura total | Cuantitativa, m | X principal |
| X6 | Orientación | Categórica (2, 3, 4, 5) | Indicadores en sensibilidad |
| X7 | Proporción de acristalamiento | Cuantitativa (0, 0.10, 0.25, 0.40) | X principal |
| X8 | Distribución de acristalamiento | Categórica (0–5) | Indicadores en sensibilidad |
| Y1 | Carga de calefacción | Cuantitativa | Y |
| Y2 | Carga de refrigeración | Cuantitativa | Y |

Las cargas se mantienen en la escala numérica original. El CSV no incluye unidades explícitas para Y1/Y2; no se convierten a consumo anual, potencia ni costo. X8=0 corresponde a ausencia de vidrio en este archivo; los otros códigos se tratan como etiquetas, no como una escala ordenada. Se conserva la codificación original de orientación sin asumir equivalencias cardinales no documentadas en el CSV.

Fuentes: [UCI Energy Efficiency](https://archive.ics.uci.edu/dataset/242/energy+efficiency) y archivo original.
