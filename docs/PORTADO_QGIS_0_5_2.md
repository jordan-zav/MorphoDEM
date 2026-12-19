# MorphoDEM 0.5.2 — corrección del portado a QGIS

6 de noviembre de 2026. QGIS es la interfaz principal. El núcleo conserva la
versión 0.1.0 y el complemento pasa a 0.5.2 experimental.

## Cambios

- RRIM clásico conserva dimensiones, transformación, CRS y máscaras, incluidos los píxeles rectangulares y los productos normalizados.
- RGB se calcula por bloques con tres bandas y máscara interna. Un negro válido sigue siendo válido. Se eliminó el layout/PNG intermedio y su diagnóstico de acceso de actualización.
- Se rechazan grillas incompatibles, rangos inválidos y salidas que coincidan con entradas o dependencias VRT. Los archivos auxiliares existentes obligan a elegir otro destino.
- La escritura clásica y la API compartida publican el producto después del cálculo. Las cancelaciones conservan el destino anterior; los archivos incompletos de la API se guardan aparte para revisión.
- Apertura clásica por ventanas con márgenes y bordes reales, conservando su muestreo anterior.
- Cancelación cooperativa en bloques, estadísticas focales, direcciones geomorphon y recorridos hidrológicos. Una operación nativa puede completar antes de responder.
- Descarga del plugin durante una tarea activa sin callbacks hacia widgets eliminados.
- Prevalidación conservadora de memoria completa: 512 bytes por celda; 1024 MiB por defecto, configurable con MORPHODEM_MEMORY_LIMIT_MB. No es un límite exacto del consumo del proceso ni convierte la hidrología en procesamiento fuera de memoria.
- Metadatos con enlaces al repositorio y seguimiento de errores.

Las utilidades clásicas se adaptaron de QGIS-RRIM, revisión
8a452b0c038e1a6d57ea7364e2dbae64fffc15c1, conservando avisos de autoría y GPL.
Los IDs de MorphoDEM se mantienen y no hay dependencia de ese checkout.
No se modificaron los archivos del proyecto hermano.

## DEM público y validación independiente

Se usa el [DEM público de ejemplo de pysheds](https://github.com/pysheds/pysheds/blob/f55659b64394240b5dd640c07c089e748821a93f/data/dem.tif).
El original tiene 367 columnas y 359 filas, WGS84 geográfico y elevaciones entre
147 y 298. Se reproyectó explícitamente a EPSG:32614, 90 metros, con bilineal.
No se emplearon datos privados de otros proyectos ni se incluye el DEM en Git.

SHA-256: b6ed6303945b0d85b59c314df8a265c91a85b9768dc70dff3c5df35970e49b6b.
Archivo compartido: <public-benchmark-data>
scripts/prepare_validation_dem.py obtiene o verifica la misma copia.

| Control | Resultado |
| --- | --- |
| Los 32 métodos sobre el DEM público | Ejecutados; grilla y valores finitos comprobados |
| Generador, normalizados y RGB clásico | Conservación de la grilla |
| Pendiente contra GDAL Zevenbergen–Thorne | Error máximo 0,00000190735 grados; 116.086 celdas comparadas |
| Geomorphons contra GRASS 8.5 | 114.302 coincidencias en 114.302 celdas interiores |
| Parámetros de GRASS | anglev1 básico, radio 4, salto 0, umbral 1 grado, sin corrección extendida |

Estos resultados son acotados. No prueban exactitud de campo ni equivalencia de
todas las opciones de GRASS o de las variantes RRIM experimentales.

## Pruebas reproducibles

- Suite Python: 167 pruebas correctas; 9 omitidas por Rust opcional no compilado.
- Wheel CPython 3.11 Windows con Rust compilado, instalado fuera del checkout en entorno aislado: 176 pruebas correctas, sin omisiones, y CLI instalada comprobada.
- QGIS real 3.44.12 en Windows/Python 3.12, perfil aislado y Qt fuera de pantalla; 43 herramientas, panel, recetas y tareas.
- Regresiones clásicas de grilla, normalización, equivalencia por ventanas, colores independientes, NoData, negro válido, cancelación, conservación de entradas y rechazo de parámetros incompatibles.
- GRASS ejecutado en una ubicación aislada, sin controlar el escritorio ni modificar el perfil QGIS habitual.
- Ensayo sintético de 1.572.864 celdas, píxel 3 × 2 metros y bloques 256: pendiente, geomorphons, RRIM+ y dos aperturas con su diferencia. Grilla/NoData comprobados y tiempos/memoria registrados en JSON. No equivale a un ensayo regional de producción.

Scripts: scripts/validate_qgis_runtime.py, scripts/qgis_classic_checks.py,
scripts/validate_grass_reference.py y scripts/benchmark_qgis_port.py.
MORPHODEM_VALIDATION_DEM permite incluir el DEM público en la integración QGIS.
Cada ejecución guarda evidencia en una carpeta única de
<local-session-artifacts>

Paquete comprobado: [ZIP QGIS 0.5.2](../dist/qgis/morphodem_rrim_suite_0.5.2_20261107T011233372603Z.zip).
SHA-256: 3b8bb966c81e916f60458ac8662f8e9a997c8ba7980c31d601f3c77359ba022b.
Sus 52 archivos de manifiesto coinciden byte a byte con las fuentes.
Resumen: dist/qgis/validation_0.5.2_20261106.json.

Evidencias finales:

- QGIS y DEM público: <local-session-artifacts>
- Comparación GRASS: <local-session-artifacts>
- Ensayo de 1,57 millones de celdas: <local-session-artifacts> Pico observado: 115,83 MiB; pendiente 0,25 s, geomorphons 0,75 s, RRIM+ 11,94 s, aperturas clásicas y diferencia 14,13 s.
- Wheel con Rust: <local-session-artifacts>
- La carpeta de integración QGIS contiene public_dem_overview.png y public_dem_overview.pdf para revisión visual de las salidas del DEM público.

## Límites explícitos

La hidrología conserva contexto global. Las variantes RRIM experimentales
conservan su convención de píxel unitario, identificada en metadatos. Geomorphons
implementa el modo básico; no ofrece anglev2 ni corrección extendida. No se
infieren ni convierten unidades verticales automáticamente.

El anfitrión probado es QGIS 3.44.12 en Windows. No se afirma prueba en QGIS 4,
otros sistemas, una sesión humana manual o validación de campo. Se conservan
históricos, reservas e intermedios; no hay reanudación automática. Esta tarea no
publica una versión en GitHub ni en el portal QGIS.
