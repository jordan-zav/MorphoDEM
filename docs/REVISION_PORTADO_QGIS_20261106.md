# Revisión del portado a QGIS — 6 de noviembre de 2026

## Resultado

MorphoDEM 0.5.1 tiene un portado funcional a QGIS: panel acoplable, selección de DEM, productos independientes, tareas en segundo plano, recetas comunes, carga de capas y proveedor Processing. Sigue siendo experimental y el flujo RRIM clásico presenta un problema de conservación de la grilla. No debe declararse cerrado ni validado científicamente.

Revisión sobre main, commit 90324f1, sin cambios de implementación. El checkout y origin/main estaban alineados. No se instaló el complemento en el perfil habitual del usuario ni se modificaron datos reales.

## Comprobaciones ejecutadas hoy

- Suite Python: 162 pruebas correctas y 9 omitidas por ausencia de la extensión Rust compilada.
- Integración real mediante scripts/validate_qgis_runtime.py: proceso terminado con código 0 en QGIS 3.44.12-Solothurn, Windows, perfil aislado y Qt fuera de pantalla.
- ZIP generado, extraído y ejecutado fuera del checkout, con backend GDAL del anfitrión.
- Registradas 43 herramientas; comparados 32 métodos con el núcleo compartido usando un DEM sintético con NoData, CRS proyectado y píxeles rectangulares.
- Ejecutados lotes, bloques, RRIM clásico, benchmarks, recetas mediante API/Processing/panel, tarea de fondo, carga de dos productos, estilo geomorphon, manifiestos de cancelación/error y descarga del proveedor.

Evidencia de integración:

<local-session-artifacts>

La misma carpeta contiene el ZIP nuevo, las salidas sintéticas y capturas del panel. Estas comprobaciones no son una sesión manual con DEM real ni una comparación científica independiente.

## Hallazgo prioritario: el RRIM clásico cambia la grilla

La inspección directa de los archivos producidos por el ensayo mostró:

| Archivo | Columnas × filas | Resolución X × Y, metros | Bandas |
| --- | --- | --- | --- |
| inputs/synthetic_dem.tif | 27 × 25 | 3 × 2 | 1 |
| classic_slope.tif | 27 × 25 | 3 × 2 | 1 |
| classic_openness.tif | 41 × 25 | 1,975609756 × 2 | 1 |
| classic_rgb.tif | 41 × 25 | 1,975609756 × 2 | 4 |

Los cuatro conservan EPSG:32718 y la misma extensión. Sin embargo, la pendiente y la apertura diferencial ya no comparten grilla. El flujo clásico usa operaciones native:rastercalc con un único CELL_SIZE; _copy_output y _clamp_output también seleccionan el mínimo de las resoluciones X/Y. El compositor toma las dimensiones de la apertura y renderiza las capas mediante un layout.

La prueba actual solo exige que el RGB tenga al menos tres bandas: no comprueba la igualdad de las grillas ni la conservación de resolución del flujo clásico. Por ello puede finalizar correctamente aunque exista este problema. Los 32 métodos individuales sí se comparan con el núcleo y este hallazgo no invalida por sí solo esas comparaciones.

Prioridad: preservar dimensiones, transformación, máscara y CRS de la entrada en el flujo clásico; comprobar explícitamente la compatibilidad de las capas antes de componer; añadir una regresión con píxeles rectangulares y verificar el RGB numéricamente.

## Otros límites vigentes

- El compositor clásico sigue emitiendo el diagnóstico de GDAL sobre acceso de actualización del driver PNG. El archivo GeoTIFF se genera, pero eso no certifica su fidelidad visual ni su tratamiento de NoData.
- La hidrología requiere el DEM completo en memoria; el tamaño de bloque no limita esa memoria.
- La cancelación se aplica entre productos; no interrumpe necesariamente el cálculo en curso.
- La equivalencia científica de las variantes RRIM experimentales y de geomorphons con implementaciones independientes permanece pendiente.
- Solo se volvió a probar QGIS 3.44.12 en Windows. No se comprobó QGIS 4, otras versiones ni otros sistemas.
- Los metadatos del plugin declaran versión 0.5.1 experimental; el paquete del núcleo tiene versión 0.1.0. Son componentes con numeración distinta.

## Evaluación

El portado de la interfaz y del núcleo compartido está implementado y funciona en el anfitrión probado. Para considerarlo una entrega consolidada faltan la corrección del flujo clásico, sesiones completas con DEM reales, comparaciones independientes y pruebas de tamaño regional. No se realizó publicación ni se modificó la implementación en esta revisión.
