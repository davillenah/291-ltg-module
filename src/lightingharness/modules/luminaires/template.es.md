# Introducción
@@CLAUSE_PURPOSE@@

# Datos de diseño
El diseño emplea @@MODEL_COUNT@@ modelos de luminaria, cuyos datos declarados se resumen a continuación.

| Código | Nombre | Tipo | Lámparas | Flujo por lámpara (lm) | Rendimiento de la luminaria | Potencia (W) |
|---|---|---|---|---|---|---|
@@DESIGN_ROWS@@

# Metodología general de cálculo
El flujo de una luminaria es el número de lámparas por el flujo de cada una. El flujo útil es ese flujo por el
rendimiento de la luminaria. Cuando el modelo trae su tabla de intensidades (cd por klm de flujo de lámpara), se integra
sobre el hemisferio inferior para obtener la parte del flujo de lámpara que la tabla emite: una luminaria no puede emitir
más que sus lámparas, de modo que un valor por encima del límite fijado en los datos indica una tabla o una unidad
equivocadas.

# Desarrollo del cálculo
| Código | Flujo de la luminaria (lm) | Flujo útil (lm) | Flujo emitido por la tabla (fracción) | Supera el límite |
|---|---|---|---|---|
@@RESULT_ROWS@@

# Resultados
Avisos del catálogo:

@@WARNING_LIST@@

# Conclusiones
@@CLAUSE_CONCLUSIONS@@

# Referencias
@@CLAUSE_REFERENCES@@

# Anexos
Sin anexos.
