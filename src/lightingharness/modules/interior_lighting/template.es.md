# Introducción
@@CLAUSE_PURPOSE@@

# Datos de diseño
Se calculan @@ROOM_COUNT@@ locales. Los valores de partida de cada uno son:

| Código | Nombre | Superficie (m²) | Altura (m) | Plano de trabajo (m) | Luminaria | Método | Iluminancia mantenida objetivo (lx) | Factor de mantenimiento | Reflectancias techo/paredes/suelo | Revisión |
|---|---|---|---|---|---|---|---|---|---|---|
@@DESIGN_ROWS@@

# Metodología general de cálculo
El flujo luminoso que necesita un local es Φ = Em · S / (Cu · Cm), con Em la iluminancia media mantenida objetivo, S la
superficie, Cu el coeficiente de utilización y Cm el factor de mantenimiento. El número de luminarias es ese flujo
dividido por el flujo de cada luminaria y por su rendimiento, redondeado hacia arriba.

El coeficiente de utilización se toma del valor declarado para el local o la luminaria, o se lee de la tabla de la
luminaria según el índice del local k = a·b / (h·(a+b)) (o su variante para iluminación indirecta) y las reflectancias.
En el método zonal se usa la relación de cavidad RCR = 5·h·(a+b) / (a·b) y las reflectancias efectivas de las cavidades
del techo y del suelo. Fuera de la tabla no se extrapola.

Las luminarias se distribuyen en una cuadrícula uniforme paralela a los ejes del local; la distancia a la pared es la
mitad de la separación y la separación máxima es la relación declarada por la altura de montaje. Se verifica la
iluminancia media mantenida con las luminarias instaladas, Em = N · Φ · η · Cu · Cm / S.

# Desarrollo del cálculo
| Local | Altura de montaje (m) | Índice k | RCR | ρ efectiva techo | ρ efectiva suelo | Cu | Origen del Cu | Flujo necesario (lm) | Luminarias exactas | Luminarias necesarias |
|---|---|---|---|---|---|---|---|---|---|---|
@@FLUX_ROWS@@

| Local | Filas | Columnas | Instaladas | Separación / máxima a lo largo (m) | Separación / máxima a lo ancho (m) |
|---|---|---|---|---|---|
@@LAYOUT_ROWS@@

# Resultados
| Local | Iluminancia media (lx) | Objetivo (lx) | Margen (%) | Cumple | UGR | Potencia instalada (W) | Densidad (W/m²) |
|---|---|---|---|---|---|---|---|
@@RESULT_ROWS@@

Total: @@LUMINAIRE_COUNT@@ luminarias. Observaciones del cálculo:

@@NOTE_LIST@@

# Conclusiones
@@CLAUSE_CONCLUSIONS@@

# Referencias
@@CLAUSE_REFERENCES@@

# Anexos
Sin anexos.
