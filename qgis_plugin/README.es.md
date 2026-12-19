# MorphoDEM para QGIS

<img src="icon.png" alt="Icono de MorphoDEM" width="64">

[English](README.md) | Español

MorphoDEM, anteriormente MorphoDEM, versión 1.0.0, es un candidato local. QGIS es la interfaz principal de escritorio.
El ZIP incluye el núcleo Python y utiliza NumPy/GDAL de QGIS; Rasterio y Rust
son opcionales. No instala dependencias ni modifica el intérprete anfitrión.

## Instalar y abrir

Instala el ZIP mediante Complementos → Administrar e instalar complementos →
Instalar a partir de ZIP. Activa MorphoDEM y abre Ráster → MorphoDEM → MorphoDEM. Reinicia QGIS al sustituir una versión que ya estuviera cargada.

Desde las fuentes, genera un ZIP con:

    python scripts/build_qgis_plugin.py --out-dir dist/qgis

Instala el ZIP generado por el empaquetador. El rango declarado es QGIS 3.28–3.99.
Los ensayos se realizaron en QGIS 3.44.12 en Windows con Python 3.12. El candidato
está pendiente de revisión manual y publicación.

## Panel

Selecciona un DEM local de una banda con CRS proyectado y las mismas unidades
horizontales y de elevación. Elige un método, ajusta parámetros y pulsa Add
product. Cada producto conserva los parámetros con los que se añadió; para
sustituirlo, quítalo y añádelo de nuevo. Todos parten del DEM original.

Elige la carpeta de salida y pulsa Run and add layers. Una tarea de fondo crea
una carpeta de corrida y carga los productos completados. Las clases geomorphon
reciben una leyenda categorizada. Run log muestra resultados y errores; Guide
explica el flujo. La cancelación usa puntos seguros dentro del procesamiento.

Save recipe guarda JSON morphodem-recipe 1.0, válido para panel, API, Processing
y CLI. Load recipe también acepta los dos formatos anteriores. Se conservan
los supuestos de resolución y el contexto importados. Revisa las ventanas en
píxeles si vas a utilizar otro DEM con distinta resolución.

## Visualización del relieve

El grupo reúne dominancia local, factor de visión del cielo anisotrópico,
PCA de sombreados, modelo de relieve multiescala y VAT. Los cinco cálculos usan
solo NumPy. PCA requiere todo el DEM y comprueba la memoria según el número
de direcciones. Los otros cuatro admiten bloques con solape. En los formularios
genérico y por lotes, ASVF y VAT usan RELIEF_AZIMUTH y MSRM usa MSRM_SCALES.

## Processing y automatización

El cat?logo incluye SLRM gaussiano, LRM de Hesse con interpolaci?n local en
cruces por cero, MSTP de tres escalas con signo, HAND y orden de Strahler D8.

El proveedor conserva el ID morphodem_rrim_suite. Sus 64 herramientas incluyen:

- 53 métodos individuales con terrain_ seguido del identificador del método;
- cómputo de suite y carpetas;
- benchmarks individuales y de carpetas;
- bloques de curvatura, TPI/humedad y dos modelos geomorphon;
- generación y composición RGB de RRIM clásico;
- run_recipe, mostrado como Run portable recipe en el grupo Automation.

Se mantienen los diez IDs originales y las 43 posiciones previas del catálogo
para los modelos existentes. Usa lotes o Model Designer para automatizar. Cada
ejecución de receta necesita una carpeta nueva. El manifiesto registra hashes
de entrada/salida y estados de finalización, cancelación o fallo.

El ZIP incluye AUTOMATION.md en inglés, AUTOMATIZACION.md en español,
recipe.schema.json y ejemplos ejecutables. En las fuentes, las guías están en
docs. Los parámetros de receta admiten una lista explícita de métodos y opciones;
no permiten sustituir las rutas de entrada/salida ni ejecutar código Python.

## Métodos, memoria y límites conocidos

Geomorfometría incluye curvatura tangencial y gaussiana, norte y este del aspecto,
VRM, DEV, desviación estándar de elevación, razón de área superficial y diferencia
de aperturas. Hidrología incluye SPI y STI D8 sobre el DEM rellenado. STI exige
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
