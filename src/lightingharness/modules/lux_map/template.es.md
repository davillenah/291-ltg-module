# Introducción
@@CLAUSE_PURPOSE@@

# Datos de diseño
Se calcula la iluminancia directa sobre el plano de trabajo de @@ROOM_COUNT@@ locales, a partir de la posición de las
luminarias del cálculo interior y de la tabla de intensidades de cada modelo.

# Metodología general de cálculo
La iluminancia en un punto es E = I·cos θ / r², sumada sobre todas las luminarias, con I la intensidad hacia el punto
tomada de la tabla del modelo, r la distancia y θ el ángulo con la normal de la superficie. Solo se calcula la componente
directa: no incluye la luz reflejada por paredes y techo y es, por tanto, una cota inferior de la iluminancia media del
método del flujo. Las luminarias se consideran orientadas hacia abajo. El plano se divide en celdas de tamaño no mayor
que el paso fijado; el resultado es la iluminancia mantenida, con el factor de mantenimiento del local.

La uniformidad se juzga con las relaciones mínima/media, máxima/media y máxima/mínima, y la coherencia con el método del
flujo exige que la media directa alcance la fracción fijada del objetivo.

# Desarrollo del cálculo
@@FIGURE_LIST@@

# Resultados
| Local | Mínima (lx) | Media (lx) | Máxima (lx) | Mín./media | Máx./media | Máx./mín. | Cumple |
|---|---|---|---|---|---|---|---|
@@RESULT_ROWS@@

Observaciones del cálculo:

@@NOTE_LIST@@

# Conclusiones
@@CLAUSE_CONCLUSIONS@@

# Referencias
@@CLAUSE_REFERENCES@@

# Anexos
Sin anexos.
