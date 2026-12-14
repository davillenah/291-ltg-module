# Introducción
@@CLAUSE_PURPOSE@@

# Datos de diseño
Se calculan @@AREA_COUNT@@ áreas exteriores:

| Código | Nombre | Superficie (m²) | Proyector | Iluminancia mantenida objetivo (lx) | Factor de mantenimiento | Aprovechamiento del haz | Revisión |
|---|---|---|---|---|---|---|---|
@@DESIGN_ROWS@@

# Metodología general de cálculo
El número de proyectores es N = Em · S / (Φ · CBU · fm), con Em la iluminancia media mantenida objetivo, S la superficie
del área, Φ el flujo del haz del proyector, CBU el coeficiente de aprovechamiento del haz (la parte del flujo del haz que
llega al área, que se toma de las curvas isocandela y los puntos de apuntamiento, no se calcula aquí) y fm el factor de
mantenimiento. Se redondea hacia arriba y se verifica la iluminancia media con los proyectores instalados. Los
proyectores se cuentan, no se ubican.

# Desarrollo del cálculo
| Área | Flujo del haz (lm) | Proyectores exactos | Instalados | Iluminancia media (lx) | Objetivo (lx) | Margen (%) | Cumple | Potencia instalada (W) |
|---|---|---|---|---|---|---|---|---|
@@RESULT_ROWS@@

# Resultados
Total: @@LUMINAIRE_COUNT@@ proyectores. Designaciones:

| Área | Designaciones |
|---|---|
@@TAG_ROWS@@

Observaciones del cálculo:

@@NOTE_LIST@@

# Conclusiones
@@CLAUSE_CONCLUSIONS@@

# Referencias
@@CLAUSE_REFERENCES@@

# Anexos
Sin anexos.
