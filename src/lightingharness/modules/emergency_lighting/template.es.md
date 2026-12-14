# Introducción
@@CLAUSE_PURPOSE@@

# Datos de diseño
Se calculan @@ROOM_COUNT@@ locales con iluminación de emergencia antipánico:

| Código | Nombre | Largo (m) | Ancho (m) | Altura (m) | Luminaria | Iluminancia mínima (lx) | Relación máxima/mínima | Factor de mantenimiento | Origen de los criterios | Revisión |
|---|---|---|---|---|---|---|---|---|---|---|
@@DESIGN_ROWS@@

# Metodología general de cálculo
Se busca la cuadrícula regular más pequeña de luminarias de emergencia con la que el suelo conserva la iluminancia
mínima y una relación entre la máxima y la mínima no superior al valor fijado. La luminaria se toma como una fuente
puntual lambertiana (I = I0·cos θ, con I0 = Φ/π) y solo cuenta la componente directa, de modo que las cifras son
conservadoras: E = (Φ/π)·h² / d⁴, con d² = dx² + dy² + h². Se excluye del control una banda a lo largo de las paredes.
El flujo es el de la luminaria por su rendimiento y por el factor de mantenimiento. En las vías de evacuación se obtiene
la iluminancia a lo largo de su eje.

# Desarrollo del cálculo
| Local | Luminarias | Columnas | Filas | Mínima (lx) | Media (lx) | Máx./mín. | Cumple |
|---|---|---|---|---|---|---|---|
@@RESULT_ROWS@@

# Resultados
Vías de evacuación:

| Local | Vía | Mínima (lx) | Media (lx) | Exigida (lx) | Cumple |
|---|---|---|---|---|---|
@@ROUTE_ROWS@@

Total: @@LUMINAIRE_COUNT@@ luminarias de emergencia. Designaciones:

| Local | Designaciones |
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
