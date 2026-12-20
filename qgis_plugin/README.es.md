# MorphoDEM para QGIS

[Methods and references](../docs/METHODS.md) · [Métodos y referencias](../docs/METODOS.md)

<img src="icon.png" alt="Icono de MorphoDEM" width="64">

[English](README.md) | Español

El complemento MorphoDEM Workbench utiliza NumPy y GDAL de QGIS. El ZIP incluye el núcleo Python. Dentro del intervalo declarado 3.28–3.99 se ha probado QGIS 3.44.12 en Windows.

## Instalación y panel

Complementos → Administrar e instalar complementos → Instalar a partir de ZIP admite el paquete del complemento. Desde las fuentes se genera con el siguiente comando.

    python scripts/build_qgis_plugin.py --out-dir dist/qgis

Ráster → MorphoDEM → MorphoDEM abre el panel. En Project layer se selecciona un DEM de una banda con CRS proyectado y unidades horizontales y verticales coincidentes. Add product conserva los parámetros. Para cambiarlos se retira y se vuelve a añadir el producto. Cada cálculo parte del DEM original.

Run and add layers crea una carpeta por ejecución y carga las capas terminadas. Run log registra rutas y errores. Save recipe exporta JSON portátil. Load recipe conserva los supuestos de resolución, que se verifican en ambos ejes del píxel.

[Panel vacío](../docs/images/qgis_workbench_empty.png) · [Ejecución terminada](../docs/images/qgis_workbench_results.png) · [Caja de herramientas de Processing](../docs/images/qgis_processing_toolbox.png) · [Parámetros de geomorphons](../docs/images/qgis_geomorphons_dialog.png)

## Visualización del relieve

El grupo reúne dominancia local, factor de visión del cielo anisotrópico,
PCA de sombreados, modelo de relieve multiescala y VAT. Los cinco cálculos usan
solo NumPy. PCA requiere todo el DEM y comprueba la memoria según el número
de direcciones. Los otros cuatro admiten bloques con solape. En los formularios
genérico y por lotes, ASVF y VAT usan RELIEF_AZIMUTH y MSRM usa MSRM_SCALES.

## Processing y automatización

El catálogo incluye SLRM gaussiano, LRM de Hesse con interpolación local en
cruces por cero, MSTP de tres escalas con signo, HAND y orden de Strahler D8.

El ID del proveedor es morphodem_rrim_suite. Sus 64 herramientas incluyen:

- 53 métodos individuales con terrain_ seguido del identificador del método;
- cómputo de suite y carpetas;
- benchmarks individuales y de carpetas;
- bloques de curvatura, TPI/humedad y dos modelos geomorphon;
- generación y composición RGB de RRIM clásico;
- run_recipe, mostrado como Run portable recipe en el grupo **Batch, recipes and benchmarks**.

Se mantienen los diez IDs originales y las 43 posiciones previas del catálogo
para los modelos existentes. La automatización admite lotes y Model Designer. Cada
ejecución de receta necesita una carpeta nueva. El manifiesto registra hashes
de entrada/salida y estados de finalización, cancelación o fallo.

El ZIP incluye AUTOMATION.md en inglés, AUTOMATIZACION.md en español,
recipe.schema.json y ejemplos ejecutables. En las fuentes, las guías están en
docs. Los parámetros de receta admiten una lista explícita de métodos y opciones;
no permiten sustituir las rutas de entrada/salida ni ejecutar código Python.

## Métodos, memoria y límites conocidos

**Slope and aspect** reúne pendiente, orientación y sus componentes. **Curvature** incluye cinco curvaturas. **Topographic position and roughness** reúne las estadísticas locales. **Relief visualization** incluye la diferencia de aperturas. **Landforms** reúne los modelos de geomorfones. Hydrology incluye SPI y STI D8 sobre el DEM rellenado. STI exige
metros. Los gradientes de RRIM usan el espaciado rectangular del DEM.

Las siete variantes RRIM del núcleo son experimentales y distintas del generador y
compositor clásicos. El proxy de humedad heredado es diferente del TWI basado
en acumulación. La hidrología es adicional y todavía carga todo el DEM; el
tamaño de bloque no limita su memoria.

Los productos locales usan márgenes y RRIM por ventanas utiliza normalización
global con etapas en disco conservadas. El adaptador GDAL respeta la caché del
anfitrión. No se convierten automáticamente las unidades verticales.

El ZIP se ejecutó con Processing real y Qt fuera de pantalla en un perfil
aislado. Se comprobaron las 64 herramientas, comparaciones sintéticas, recetas,
tareas, leyendas y descarga, incluso con tarea activa. En 0.5.2 también se
ejecutaron un DEM público, comparaciones con GDAL y GRASS y un ensayo sintético
de 1,57 millones de celdas. RRIM clásico conserva la grilla rectangular y escribe
tres bandas RGB con máscara interna directamente, sin PNG ni layout intermedio.
El cálculo completo tiene una prevalidación conservadora configurable mediante
MORPHODEM_MEMORY_LIMIT_MB (1024 MiB por defecto); es una estimación, no un límite
estricto de RAM del proceso. Quedan pendientes sesiones manuales, otras
plataformas y validación científica más amplia.
