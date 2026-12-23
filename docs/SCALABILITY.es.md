# Memoria, procesamiento por bloques e hidrología

[English](SCALABILITY.md) | Español

La mayoría de los métodos de MorphoDEM trabajan por bloques del MDE, de modo que el tamaño de bloque acota la memoria de trabajo de cada producto. El sombreado por componentes principales y las herramientas hidrológicas necesitan la grilla completa. El tamaño de bloque nunca limita la memoria total del proceso.

## Productos locales del terreno

El procesamiento por bloques lee cada ventana con un margen propio de cada método. Las derivadas, las estadísticas focales, las visualizaciones del relieve y las búsquedas de geomorfones leen suficientes celdas alrededor para reproducir el resultado de la grilla completa. Los bordes del ráster siguen siendo bordes reales; los límites internos entre bloques no se tratan como bordes del MDE.

La memoria de trabajo depende del tamaño de bloque, del margen y del número de matrices abiertas a la vez. Las ventanas grandes pueden seguir requiriendo bastante memoria. Python, GDAL, los núcleos opcionales en Rust, los conjuntos de datos abiertos y las cachés del anfitrión se suman al total.

La dominancia local, el factor de visión del cielo anisotrópico, MSRM y VAT usan márgenes por bloque. El sombreado por componentes principales carga toda la grilla y su estimación de memoria crece con el número de direcciones.

## RRIM con normalización global

Las siete variantes experimentales de RRIM ejecutan varias pasadas por ventanas. Los componentes intermedios se escriben en disco, sus rangos se reúnen sobre todo el MDE y se aplica un único rango de normalización en toda la superficie. Así se evita estirar cada bloque por separado.

    morphodem compute --dem dem.tif --out outputs/rrim.tif --method rrim_plus --window 15 --tile-size 512 --scratch-dir scratch/rrim

Un tamaño de bloque igual a cero solicita el cálculo con la matriz completa. Las herramientas de Processing Calcular cualquier método y Calcular cualquier método en una carpeta de MDE admiten una carpeta temporal. En otro caso, MorphoDEM usa la carpeta indicada en la variable de entorno MORPHODEM_SESSION_DIR, si existe, o la carpeta temporal del sistema.

El espacio temporal puede crecer hasta varias veces el tamaño de la entrada. Cada ejecución crea una carpeta de etapas propia, cuyas etapas y cuyo pipeline.json se conservan para su revisión. El manifiesto registra las entradas y salidas de cada operación, los márgenes, los rangos globales, la mayor ventana leída y si la ejecución terminó o falló.

Con Rasterio, la evaluación por flujo solicita una caché de GDAL de 32 MiB. El motor nativo de GDAL conserva la configuración de caché del anfitrión, como QGIS. Ninguno de los dos fija un límite exacto de memoria del proceso. Asignar gdal a MORPHODEM_RASTER_BACKEND fuerza el motor nativo de GDAL.

## Hidrología

La hidrología de MorphoDEM sirve de apoyo al análisis morfológico en mallas moderadas. Para cuencas grandes o análisis hidrológicos completos se recomienda usar [WhiteboxTools](https://github.com/jblindsay/whitebox-tools), [GRASS GIS](https://grass.osgeo.org/grass-stable/manuals/r.watershed.html) (r.watershed, r.fill.dir, r.stream.*), [SAGA GIS](https://saga-gis.sourceforge.io/en/index.html) o [TauDEM](https://hydrology.usu.edu/taudem/taudem5/).

Las herramientas hidrológicas y el sombreado por componentes principales (PCA) cargan la grilla completa. Antes de calcular, una estimación conservadora de memoria de trabajo (512 bytes por celda para hidrología) se compara con un presupuesto de 1024 MiB por defecto, configurable con MORPHODEM_MEMORY_LIMIT_MB. Una ejecución rechazada no pasa a procesarse por bloques. Antes de aumentar el presupuesto conviene revisar la RAM disponible; la estimación no es un límite exacto de la memoria residente.

En el **Panel de MorphoDEM en QGIS**, si se supera este presupuesto aparece un diálogo interactivo con un gráfico de barras apiladas que muestra la RAM usada actual, la memoria estimada del proceso y la RAM libre restante, permitiendo aprobar un límite mayor para esa ejecución o para toda la sesión actual y reintentar de inmediato.

Para subir el límite manualmente desde **QGIS → Complementos → Consola de Python** (solo durante la sesión actual):

    import os; os.environ["MORPHODEM_MEMORY_LIMIT_MB"] = "4096"

Para configurarlo de forma permanente en QGIS, abre **Configuración → Opciones → Sistema → Entorno**, añade la variable `MORPHODEM_MEMORY_LIMIT_MB` con valor `4096` y reinicia QGIS. En equipos con poca RAM conviene preferir productos por bloques como Sombreado multidireccional o Sombreado MDOW.

Durante el relleno de depresiones y el cálculo del drenaje hay puntos de cancelación, y los productos interrumpidos nunca reemplazan una salida completa.

| Método | Convención |
| --- | --- |
| fill_depressions | Relleno Priority-Flood de depresiones cerradas |
| flow_direction_d8 | 0 salida; 1 N, 2 NE, 3 E, 4 SE, 5 S, 6 SO, 7 O, 8 NO |
| flow_accumulation_d8 | Celdas aportantes, incluida la propia celda |
| flow_accumulation_mfd | Celdas aportantes fraccionarias, incluida la propia celda |
| flow_length_d8 | Distancia aguas abajo hasta la salida, en unidades horizontales del SRC |
| drainage_basins_d8 | Etiquetas de salida D8 desde 1, en orden de salidas por filas |
| stream_order_strahler | Orden de Strahler de las celdas cuya acumulación alcanza el umbral de cauce (50 por defecto); el resto vale 0 |
| hand | Altura sobre la primera celda de cauce aguas abajo, en unidades de elevación; los cauces valen 0 |
| twi_d8, twi_mfd | Índice topográfico de humedad a partir del área aportante D8 o MFD y la pendiente del MDE rellenado |
| spi_d8 | Logaritmo del índice de potencia del cauce a partir del área específica D8 y la pendiente |
| sti_d8 | Índice adimensional de transporte de sedimentos con la misma área y pendiente, en metros |

El drenaje rellena las depresiones con Priority-Flood. D8 elige el vecino descendente de mayor pendiente; MFD pondera los vecinos descendentes por la pendiente elevada a 1,1 y normaliza sus aportes. Las zonas planas drenan siguiendo el árbol del relleno. Los bordes del ráster y los huecos con NoData actúan como salidas abiertas. Este tratamiento determinista no localiza cauces reales.

Ambos índices de humedad usan como ancho de contorno la raíz cuadrada del área del píxel y una tangente de pendiente mínima de 1e-6. No se afirma que las implementaciones coincidan con todas las opciones de SAGA GIS o RichDEM; su documentación de [métricas de flujo](https://richdem.readthedocs.io/en/latest/flow_metrics.html) y de [acumulación de flujo](https://saga-gis.sourceforge.io/saga_tool_doc/9.9.1/ta_hydrology_1.html) aporta contexto.

Las salidas float32 pierden la exactitud de los conteos enteros por encima de 2^24, y se rechazan las ejecuciones que producirían demasiadas etiquetas de cuenca para evitar colisiones. No se implementan redes de cauces vectoriales ni la delimitación de cuencas a partir de puntos de salida externos.

## Recetas

Las recetas validan métodos, parámetros y la resolución real del ráster antes de calcular. Los manifiestos registran los hashes de entrada y salida y vuelven a comprobar la fuente al final. [Automatización](AUTOMATION.es.md) describe la cancelación, los fallos y las carpetas reservadas.

Las pruebas automáticas comparan resultados por bloques y de grilla completa, incluidos NoData y los bordes del ráster. Son comprobaciones numéricas, no mediciones de rendimiento regional ni validaciones en campo. [Alcance probado y limitaciones](LIMITATIONS.es.md) indica la plataforma probada.
