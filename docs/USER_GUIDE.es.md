# Guía de uso de MorphoDEM

[Methods and references](METHODS.md) · [Métodos y referencias](METHODS.es.md)

[English](USER_GUIDE.md) | Español

## Instalación y entrada

El [ZIP del complemento](https://github.com/jordan-zav/MorphoDEM/releases/latest) se instala desde Complementos → Administrar e instalar complementos → Instalar a partir de ZIP. La [guía de desarrollo](DEVELOPMENT.md) describe el empaquetado desde las fuentes. QGIS proporciona NumPy y GDAL. Tras una actualización, el reinicio de QGIS recarga el núcleo. Se declara compatibilidad con 3.28–4.99 y se ha probado QGIS 3.44.12 y 4.4.1 en Windows.

Se utiliza un MDE local de una banda, preferiblemente un GeoTIFF con máscara NoData. Las derivadas físicas requieren una grilla proyectada sin rotación, orientada al norte y con unidades horizontales y verticales coincidentes. Un MDE geográfico requiere reproyección. La asignación de un CRS por sí sola conserva las coordenadas. Las unidades y el datum vertical requieren verificación independiente.

## Panel de terreno

**Ráster → MorphoDEM → MorphoDEM** abre el panel. **Capa del proyecto** muestra los rásteres del proyecto. El panel se abre en **Visualización del relieve → Sombreado**. Al situar el puntero sobre el resumen aparecen la fórmula y las referencias completas.

![Panel antes de seleccionar el MDE](images/qgis_workbench_empty_es.png)

1. En **MDE de entrada** se selecciona la capa. Debajo aparecen las dimensiones, el CRS y el tamaño de píxel.
2. En **Productos** se añaden por separado **Sombreado multidireccional** y **Modelo simple de relieve local (SLRM)** (ventana de 31) en **Visualización del relieve** con **Añadir producto**. Cada entrada conserva sus parámetros y utiliza el MDE original. Para cambiar los valores se retira y se vuelve a añadir la entrada. Con la lista vacía se ejecuta la selección actual.
3. **Guardar receta** guarda JSON portátil. **Cargar receta** también admite formatos anteriores. Una resolución especificada se comprueba en ambos ejes. La distancia física de una ventana en píxeles varía con la resolución.
4. Una vez seleccionada la carpeta de salida, **Ejecutar y añadir capas** inicia una tarea en segundo plano. **Registro** muestra rutas y errores. La cancelación se aplica en puntos seguros y conserva los productos terminados.

![Relieve local del octógono de Newark sobre sombreado multidireccional](images/qgis_workbench_results_es.png)

Terraplenes del octógono de Newark, Ohio. El modelo simple de relieve local (SLRM, ventana de 31 píxeles) se superpone al sombreado multidireccional. MDE LiDAR de [USGS 3DEP](https://www.usgs.gov/3d-elevation-program), de dominio público, reproyectado de WGS 84 (EPSG:4326) a WGS 84 / UTM 17N (EPSG:32617) con celdas de 1 m.

## Processing

**Procesos → Caja de herramientas → MorphoDEM → Formas del terreno → Geomorfones** abre el diálogo individual. Processing reúne 75 métodos individuales y 14 herramientas fijas (89 en total), entre ellas MSTP RGB, mezcla de relieve RGB y perfil topográfico en franja.

En Visualización del relieve, **Posición topográfica multiescala RGB** crea una imagen RGB de 8 bits con máscara. Rojo representa la posición amplia, verde la media y azul la local. El panel también categoriza las geoformas TPI al añadir la capa.

![Grupos Formas del terreno y Pendiente y orientación desplegados](images/qgis_processing_toolbox_es.png)

![Parámetros y salida de geomorfones](images/qgis_geomorphons_dialog_es.png)

El ejemplo utiliza una ventana de 9 píxeles, un umbral de planitud de 1° y cero pasos interiores omitidos. Un tamaño de bloque de 0 procesa la grilla completa. La [guía de geomorphons](GEOMORPHONS.es.md) explica la distancia física y el tratamiento de NoData. La herramienta **Geomorfones por línea de visión (10 formas)** genera también el patrón ternario.

## Carpeta de salida

| Archivo | Contenido |
| --- | --- |
| GeoTIFF numerado | Resultado numérico de cada método |
| .tif.meta.json | Método, parámetros efectivos, dimensiones y modo de cálculo |
| recipe_run_manifest.json | Receta, validación de entrada, hashes, productos terminados y estado |
| workflow.json | Vista del manifiesto para el panel |
| recipe_run.reservation.json | Reserva exclusiva de la carpeta de ejecución |

El RRIM clásico utiliza un flujo propio. Las variantes experimentales pueden conservar varias etapas en disco, descritas en pipeline.json.

## Solución de problemas

| Síntoma | Comprobación |
| --- | --- |
| Selector vacío | Se carga en el proyecto un MDE válido de una banda. |
| Grilla geográfica o rotada | Se reproyecta a una grilla orientada al norte. |
| Resolución incompatible | Se contrastan ambos ejes con pixel_size_m. |
| Bordes sin clase | Se revisan los huecos y la disponibilidad de muestras en las ocho direcciones. |
| Memoria elevada | La hidrología necesita la grilla completa. Para métodos locales se reduce el bloque. Se revisa la RAM disponible antes de cambiar MORPHODEM_MEMORY_LIMIT_MB. |
| Uso elevado de disco | RRIM conserva etapas intermedias para la normalización global. |
| Destino ocupado | Cada receta requiere una carpeta nueva. |
| Cancelación demorada | Las operaciones nativas pueden terminar antes del siguiente punto de control. |
| Versión anterior en memoria | El reinicio de QGIS recarga el complemento. |

[Automatización](AUTOMATION.es.md) · [Memoria y bloques](SCALABILITY.es.md) · [Alcance probado y limitaciones](LIMITATIONS.es.md)

## Convenciones para matrices

En compute_rrim_array(dem, method=..., window=..., cell_size=(dy, dx)) el espaciado predeterminado es (1, 1). Con archivos se obtiene de la grilla proyectada. Las siete variantes experimentales de RRIM usan ese espaciado para gradientes y ventanas en píxeles.

| Métodos | Parámetros e interpretación |
| --- | --- |
| curvature_tangential, curvature_gaussian | Derivadas 3×3. La tangencial es positiva en laderas divergentes y se expresa en longitud inversa. La gaussiana es negativa en collados y se expresa en longitud inversa al cuadrado. |
| northness, eastness | Coseno y seno de la orientación descendente. En superficies planas quedan indefinidos. |
| vrm | Dispersión local de normales unitarias entre cero y uno. |
| dev, elevation_std | Elevación estandarizada respecto a la media local y desviación estándar en unidades de elevación. |
| surface_area_ratio | Área superficial dividida por el área horizontal. Vale uno en un plano horizontal. |
| openness_difference | Semidiferencia de aperturas en grados. NoData detiene los rayos. |
| spi_d8, sti_d8 | Acumulación D8 y pendiente sobre el MDE rellenado. STI requiere metros. |
| local_dominance | Promedio de ángulos con signo entre el centro y los vecinos. Radios iniciales de 10 y 20 píxeles. |
| anisotropic_svf | Media ponderada de visibilidad del cielo, con pesos direccionales normalizados sobre horizontes finitos. |
| hillshade_pca | Primer componente de sombreados centrados, orientado hacia el promedio y escalado globalmente. Una entrada constante produce NoData. |
| msrm | Promedio de residuos respecto a medias focales de 5, 11 y 21 píxeles. Una muestra NoData invalida el resultado. |
| vat | Promedio de sombreado/255, 1 − pendiente/90, apertura positiva/180 y SVF. |
| slrm | Residuo respecto a una gaussiana circular renormalizada con muestras válidas. El radio es la mitad entera de la ventana en unidades del lado menor del píxel. Sigma equivale a medio radio. |
| lrm_hesse | Residuo respecto a la tendencia interpolada en cruces por cero con pesos inversos al cuadrado de la distancia. Sin anclajes se usa la tendencia gaussiana. |
| mstp | DEV de mayor magnitud con signo entre tres ventanas impares. Los empates favorecen la primera escala válida. |
| hand | Desnivel respecto a la primera celda de cauce aguas abajo. Las celdas desconectadas quedan en NoData. |
| stream_order_strahler | Orden en la red D8. Las celdas válidas fuera de la red reciben cero y se conserva NoData. |

Local Dominance, ASVF, Hillshade PCA y VAT usan 16 direcciones por defecto. ASVF y VAT usan 315° y radio window // 2. PCA y VAT usan altura solar de 45° y z_factor=1. Las fórmulas se inspiran en [RVT](https://iaps.zrc-sazu.si/en/rvt).

HAND y Strahler aplican Priority-Flood con un umbral inicial de 50 celdas contribuyentes, incluida la propia celda. El parámetro es stream_threshold en Python y recetas, --stream-threshold en compute y compute-batch y STREAM_THRESHOLD en Processing.

La tendencia local y la selección de escala siguen a [Hesse (2010)](https://doi.org/10.1002/arp.374) y [Lindsay et al. (2015)](https://doi.org/10.1016/j.geomorph.2015.05.025).

## Preajustes y estilo de salida

Elige uno de los cuatro preajustes del panel y pulsa **Cargar preajuste** para reemplazar la lista de productos. Microrrelieve arqueológico combina MDOW, SLRM, dominancia local, VAT y factor de visión del cielo. Lineamientos estructurales combina MDOW, rumbo, coherencia, factor de visión anisótropo y no esfericidad. Geoformas y laderas combina pendiente, geoformas TPI, geomorfones, convergencia y RSP. Geomorfología regional combina MDOW, MSTP, VRM, hipsometría local, HAND y humedad MFD.

Un MDE proyectado en metros ajusta las ventanas objetivo según la media geométrica de ambos lados del píxel. Los preajustes usan ventanas impares de 3–101 píxeles y valores iniciales en píxeles cuando no se conoce la resolución física. **Aplicar estilo cartográfico** está activado por defecto para las capas terminadas de QGIS. Usa categorías, rampas divergentes centradas en cero, ciclos angulares, grises para iluminación o rampas secuenciales. Los intervalos continuos usan P2–P98 muestrales cuando corresponde. El estilo solo modifica la visualización.

Para abrir en QGIS con la misma simbología un resultado generado fuera del panel, usa --write-qml en compute, compute-batch o run-recipe, o llama a write_qml_style desde Python. Conserva el .qml junto al GeoTIFF monobanda y con el mismo nombre base. También puedes cargarlo desde Propiedades de la capa → Simbología → Estilo → Cargar estilo.

## Perfiles en franja y mezcla cartográfica RGB

Abre **Perfil topográfico en franja** en **Posición topográfica y rugosidad**. Selecciona un MDE proyectado en metros, una línea vectorial, el ancho total y un paso opcional. Processing reproyecta la primera línea continua válida al MDE y acumula distancia a lo largo de los segmentos. El CSV contiene los intervalos ocupados con conteo, cuartiles, media, extremos, desviación estándar poblacional y relieve.

En **Visualización del relieve**, **Mezcla multicapa de relieve RGB** modula colores fríos y cálidos de SLRM con SVF y MDOW. Usa contraste de SLRM fijo para procesar por bloques. El GeoTIFF lleva tres bandas de 8 bits y máscara interna. **Posición topográfica multiescala RGB** muestra por separado las escalas amplia, media y local con signo. [Ejemplos de CLI y Python](AUTOMATION.es.md)
