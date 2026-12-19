# MorphoDEM

<img src="docs/images/morphodem_logo.png" alt="Logotipo de MorphoDEM" width="96">

**Análisis del terreno y visualización multiescala del relieve en QGIS.**

[English](README.md) | Español

MorphoDEM, anteriormente MorphoDEM, es un complemento de QGIS para explorar modelos digitales
de elevación (DEM). Selecciona una capa del proyecto, prepara productos del
terreno, guarda una receta y añade los resultados al mapa. Un mismo núcleo Python
alimenta el panel, Processing, la API y la automatización por terminal.

**Complemento QGIS 1.0.0, candidato local · Núcleo 0.1.0 · GPL-3.0-or-later**

![Panel histórico de MorphoDEM 0.5.0 con un DEM sintético](docs/images/qgis_workbench_0.5.0.png)

## Instalación

Instala el ZIP de MorphoDEM mediante **Complementos → Administrar e instalar
complementos → Instalar a partir de ZIP** en QGIS. Actívalo y abre **Ráster →
MorphoDEM → MorphoDEM** o su botón de barra de herramientas.

Si tienes las fuentes en lugar de un ZIP, genera uno desde la raíz del
repositorio con Python 3.10 o posterior:

    python scripts/build_qgis_plugin.py --out-dir dist/qgis

Instala el ZIP generado, no una compresión de todo el repositorio. El paquete
incluye el núcleo Python, guías en ambos idiomas, esquema y ejemplos de recetas.
El empaquetador usa la biblioteca estándar de Python y no compila Rust.
Los ZIP generados son archivos locales excluidos de Git.

El complemento utiliza NumPy y GDAL de QGIS. Rasterio es opcional: el adaptador
GDAL nativo realiza el I/O cuando falta Rasterio. No instala dependencias ni
cambia el intérprete de QGIS. Reinicia QGIS al sustituir una versión de MorphoDEM
que ya estuviera cargada.

El rango declarado es **QGIS 3.28–3.x**. La integración se ha comprobado en
**QGIS 3.44.12, Windows y Python 3.12**. Faltan ensayos en otras plataformas y
versiones. El candidato 1.0.0 está pendiente de revisión manual y publicación.

## Empezar con un DEM

1. Añade al proyecto un DEM local de una banda, con CRS proyectado, grilla norte
   arriba y las mismas unidades horizontales y de elevación.
2. Selecciónalo en el panel y elige un método y sus parámetros.
3. Pulsa **Add product** para cada resultado deseado. Cada producto utiliza el
   DEM original; la lista no encadena derivadas.
4. Elige la carpeta de salida y pulsa **Run and add layers**.
5. Revisa las capas, metadatos y **Run log**. Las clases geomorphon reciben una
   leyenda categorizada.

Cada ejecución del panel crea una carpeta con GeoTIFF, metadatos y manifiestos
JSON. Los productos completados se conservan ante fallo o cancelación. Esta se
usa puntos cooperativos en bloques, direcciones y recorridos hidrológicos.
Los productos interrumpidos se guardan aparte y no sustituyen un destino completo anterior.

## Herramientas

| Familia | Productos incluidos |
| --- | --- |
| Visualización del relieve | Generador y compositor RGB de RRIM clásico; siete variantes RRIM experimentales |
| Microrrelieve (NumPy) | Dominancia local, factor de visión del cielo anisotrópico, PCA de sombreados, modelo de relieve multiescala y visualización para topografía arqueológica |
| Iluminación y apertura | Sombreado clásico y multidireccional, aperturas positiva y negativa, diferencia de aperturas y factor de visión del cielo |
| Derivadas del terreno | Pendiente, aspecto, norte y este del aspecto, razón de área superficial y curvaturas de perfil, plana, media, tangencial y gaussiana |
| Contexto local | TPI, DEV, desviación estándar de elevación, VRM, relieve local, TRI de Riley y proxy de humedad |
| Formas del terreno | Diez geomorphons por líneas de visión, patrones canónicos y un modelo simplificado heredado separado |
| Hidrología adicional | Relleno, acumulación y TWI D8/MFD, dirección, cuencas por salida, longitud, SPI y STI D8 |

El cat?logo incluye SLRM gaussiano, LRM de Hesse con interpolaci?n local en
cruces por cero, MSTP de tres escalas con signo, HAND y orden de Strahler D8.

Processing ofrece **64 herramientas**, incluidos los 53 métodos compartidos como algoritmos
individuales y 11 herramientas de suite, bloques, RRIM clásico, benchmarks y
recetas. Funcionan en lotes y Model Designer. Se conservan los identificadores
previos y los índices de los primeros 43 métodos.

## Automatizar el mismo flujo

Una receta JSON funciona en el panel, Processing, la CLI y la API. Se siguen
leyendo las recetas antiguas del panel y las recomendaciones por objetivo.
Por ejemplo, en la consola Python de QGIS con MorphoDEM activado:

    import processing

    result = processing.run("morphodem_rrim_suite:run_recipe", {
        "INPUT_DEM": "/ruta/al/dem.tif",
        "RECIPE": "/ruta/a/terreno.json",
        "OUT_DIR": "/ruta/a/resultados/corrida_001",
    })

Usa una carpeta nueva por ejecución. La [guía de automatización](docs/AUTOMATIZACION.md)
explica Python, CLI, formatos anteriores, cancelación, manifiestos y ejemplos.

## Estado científico y límites

- Las ventanas y escalas están en píxeles. No se deducen ni convierten unidades
  de elevación: comprueba que coincidan con las horizontales.
- Los productos locales usan bloques con márgenes. RRIM experimental utiliza
  normalización global e intermedios conservados. La hidrología todavía carga
  el DEM completo, incluso si se pide un tamaño de bloque.
- Las siete variantes RRIM del núcleo son composiciones experimentales con
  gradientes que usan el espaciado del DEM y ventanas en píxeles para los estadísticos
  focales. El generador y el compositor clásicos son herramientas separadas.
- Las curvaturas de perfil, plana y media devuelven cero en celdas válidas casi planas.
  NoData detiene los rayos de apertura y visión del cielo. STI exige metros.
- Geomorphons implementa la comparación básica documentada, no todas las
  opciones de GRASS. El modo básico se comparó con GRASS 8.5 sobre un DEM público;
  esa comprobación no demuestra exactitud de campo ni equivalencia de todas las opciones.

La suite y las regresiones se registran en [Estado](docs/STATUS.md), con **9 pruebas Rust opcionales omitidas**
por falta de la extensión en ese árbol. QGIS real se comprobó con un perfil
aislado y Qt fuera de pantalla. El smoke sintético de 1.0.0 cubre las 64 herramientas
y recetas comunes. Los ensayos previos usaron un DEM público y comparaciones
independientes con GDAL y GRASS.
RRIM clásico conserva la grilla y escribe RGB con máscara directamente, sin
renderizar un PNG mediante layout. Estos controles no equivalen a validación de campo.

Hillshade PCA requiere el DEM completo. Las otras cuatro visualizaciones de microrrelieve admiten bloques con solape.

## Documentación y desarrollo

- [Guía del complemento en español](qgis_plugin/README.es.md)
- [Automatización y recetas](docs/AUTOMATIZACION.md)
- [Método geomorphon y clases](docs/GEOMORPHONS.es.md)
- [Memoria, bloques e hidrología adicional](docs/ESCALABILIDAD_Y_HIDROLOGIA.md)
- [Desarrollo y empaquetado, en inglés](docs/DEVELOPMENT.md)
- [Índice en español](docs/README.es.md) · [English documentation](docs/README.md)

QGIS es la interfaz principal de escritorio. La API y la CLI se mantienen para
automatización; la GUI independiente queda como compatibilidad secundaria.
Rust acelera algunos kernels del paquete Python opcional. Consulta
[LICENSE](LICENSE) para la licencia del software.
