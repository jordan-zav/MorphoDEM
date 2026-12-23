# MorphoDEM para QGIS

<img src="icon.png" alt="Icono de MorphoDEM" width="64">

[English](README.md) | Español

MorphoDEM Workbench es un plugin de QGIS para visualización del relieve, micro-relieve y geomorfometría: 75 métodos de terreno y 89 herramientas de Processing. Funciona con las bibliotecas NumPy y GDAL que incluye QGIS y no instala nada más. La interfaz sigue el idioma de QGIS, inglés o español.

En Visualización del relieve, **Posición topográfica multiescala RGB** crea una imagen RGB de 8 bits con máscara. Rojo representa la posición amplia, verde la media y azul la local. El panel también categoriza las geoformas TPI al añadir la capa.

## Instalación

En QGIS se abre **Complementos → Administrar e instalar complementos**, se busca MorphoDEM y se instala. Para instalar una versión concreta, se descarga su ZIP desde las [versiones publicadas en GitHub](https://github.com/jordan-zav/MorphoDEM/releases) y se usa **Instalar a partir de ZIP**. Tras sustituir una versión anterior conviene reiniciar QGIS.

El plugin declara QGIS 3.28–4.99 y está probado en QGIS 3.44.12 y 4.4.1 para Windows.

## Panel de trabajo

**Ráster → MorphoDEM → MorphoDEM** abre el panel.

1. **MDE de entrada**: un MDE de una banda en un SRC proyectado cuyas unidades horizontales y de elevación coincidan.
2. **Productos del terreno**: se elige un grupo y un método. La línea informativa muestra una descripción breve y su referencia.
3. **Parámetros**: se ajustan los parámetros del método y se pulsa **Añadir producto**. Cada producto conserva sus propios parámetros y se calcula a partir del MDE original; la lista no es una cadena de filtros.
4. **Salidas**: elige una carpeta (o déjala vacía / marca **Guardar en carpeta temporal** para usar la carpeta temporal de la sesión de QGIS) y pulsa **Ejecutar y añadir capas**. Cada corrida dentro de una carpeta de trabajo crea su propia subcarpeta con fecha/hora, GeoTIFF y manifiestos JSON. Usa **Abrir carpeta de última corrida** en la pestaña **Registro** para inspeccionarla.

**Guardar receta** y **Cargar receta** guardan y reutilizan la lista de productos como JSON portable. La pestaña **Registro** anota las salidas y los errores.

![Ejecución terminada](../docs/images/qgis_workbench_results_es.png)

Terraplenes del octógono de Newark, Ohio: modelo simple de relieve local (SLRM, ventana de 31 píxeles) sobre sombreado multidireccional. MDE LiDAR de 1 m de USGS 3DEP (dominio público), reproyectado a WGS 84 / UTM zona 17N.

## Caja de herramientas de Processing

El proveedor **MorphoDEM** agrupa sus herramientas por tarea: Visualización del relieve; Mapa de relieve rojo (RRIM); Pendiente y orientación; Curvatura; Posición topográfica y rugosidad; Formas del terreno; Hidrología; y Lotes, recetas y pruebas de rendimiento. Cada herramienta muestra su descripción, fórmula, parámetros y referencias en el panel de ayuda de su diálogo.

![Caja de herramientas de Processing](../docs/images/qgis_processing_toolbox_es.png)

![Diálogo de geomorfones con su ayuda](../docs/images/qgis_geomorphons_dialog_es.png)

Las herramientas funcionan en el modo por lotes de Processing y en el Modelador gráfico. Sus identificadores se mantienen entre versiones, de modo que los modelos guardados siguen funcionando. La herramienta **Ejecutar receta portable** ejecuta una receta guardada desde el panel.

![Panel vacío](../docs/images/qgis_workbench_empty_es.png)

## A tener en cuenta

- Las siete variantes de RRIM son composiciones visuales experimentales. El **Generador del RRIM clásico** y el **Compositor RGB del RRIM clásico** reproducen el flujo clásico.
- Las herramientas hidrológicas y Hillshade PCA cargan todo el MDE. Una comprobación de memoria detiene las ejecuciones estimadas por encima de 1024 MiB, valor configurable con la variable de entorno MORPHODEM_MEMORY_LIMIT_MB. En el panel Workbench aparece un diálogo interactivo con gráfico de RAM disponible vs. estimada y tope seguro para aprobar más memoria en un clic (o desplegar **Opciones avanzadas…** para MiB manuales, presets y persistencia de sesión). Ver [Escalabilidad](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/SCALABILITY.es.md).
- No se aplica conversión de unidades verticales.

## Documentación

- [Guía de uso](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/USER_GUIDE.es.md)
- [Métodos y referencias](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/METHODS.es.md)
- [Automatización: recetas, API de Python y CLI](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/AUTOMATION.es.md), incluida también en este ZIP como AUTOMATION.es.md junto con recipe.schema.json y ejemplos
- [Alcance probado y limitaciones](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/LIMITATIONS.es.md)
- [Incidencias](https://github.com/jordan-zav/MorphoDEM/issues)

## Preajustes y estilo de salida

Elige uno de los cuatro preajustes del panel y pulsa **Cargar preajuste** para reemplazar la lista de productos. Microrrelieve arqueológico combina MDOW, SLRM, dominancia local, VAT y factor de visión del cielo. Lineamientos estructurales combina MDOW, rumbo, coherencia, factor de visión anisótropo y no esfericidad. Geoformas y laderas combina pendiente, geoformas TPI, geomorfones, convergencia y RSP. Geomorfología regional combina MDOW, MSTP, VRM, hipsometría local, HAND y humedad MFD.

Un MDE proyectado en metros ajusta las ventanas objetivo según la media geométrica de ambos lados del píxel. Los preajustes usan ventanas impares de 3–101 píxeles y valores iniciales en píxeles cuando no se conoce la resolución física. **Aplicar estilo cartográfico** está activado por defecto para las capas terminadas de QGIS. Usa categorías, rampas divergentes centradas en cero, ciclos angulares, grises para iluminación o rampas secuenciales. Los intervalos continuos usan P2–P98 muestrales cuando corresponde. El estilo solo modifica la visualización.

**Perfil topográfico en franja** guarda estadísticas de elevación a lo largo de una línea vectorial continua. **Mezcla multicapa de relieve RGB** combina SLRM, factor de visión del cielo y sombreado MDOW en un GeoTIFF con máscara interna. [Automatización CLI](AUTOMATION.es.md)
