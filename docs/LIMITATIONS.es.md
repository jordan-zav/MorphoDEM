# Alcance probado y limitaciones conocidas

[English](LIMITATIONS.md) | Español

## Plataforma probada

- La prueba del ZIP en Windows abarca QGIS 3.44.12 (Qt 5) y QGIS 4.4.1 (Qt 6) fuera de pantalla con perfiles aislados. En cada versión se comprueban 89 herramientas en ocho grupos, 75 métodos monobanda sobre una malla proyectada rectangular con NoData, máscaras internas de MSTP RGB y mezcla de relieve RGB, y perfiles en franja sobre una línea vectorial reproyectada. La prueba también cubre cinco familias de renderizadores, cuatro preajustes y 89 etiquetas en español. Rango declarado de 3.28 a 4.99.
- El paquete de Python se prueba en Windows y Ubuntu con Python 3.10, 3.11 y 3.12. Los núcleos opcionales en Rust se compilan y prueban en la integración continua, pero no forman parte de la wheel publicada.

## Comparaciones de referencia

- La pendiente coincide con las diferencias centrales de GDAL con un margen de 0,00002 grados en MDE públicos.
- Los geomorfones básicos coinciden con r.geomorphon de GRASS GIS en todas las celdas interiores comparadas con horizontes completos, en nueve combinaciones de radio, pasos omitidos y planitud sobre tres relieves públicos.
- Se comparó la ejecución en grilla completa y por bloques de los catorce métodos locales de 1.3.0 con píxeles rectangulares y NoData. Los ensayos sintéticos comprueban el comportamiento numérico en las superficies probadas. La interpretación de campo requiere evidencia independiente.

Estas comprobaciones son comparaciones acotadas. No establecen la exactitud en campo ni la equivalencia con otro software en todas las configuraciones.

## Limitaciones conocidas

- **Variantes experimentales de RRIM.** Las siete variantes de RRIM son composiciones visuales de MorphoDEM. Usan el espaciado del MDE para los gradientes y ventanas en píxeles para las estadísticas locales, y no son reproducciones validadas del RRIM clásico. Para el flujo clásico se usan el generador del RRIM clásico y su compositor RGB.
- **Visualizaciones del relieve.** La dominancia local, el factor de visión del cielo anisotrópico, MSRM y VAT siguen fórmulas documentadas de MorphoDEM inspiradas en el Relief Visualization Toolbox y admiten procesamiento por bloques. El sombreado por componentes principales usa una descomposición de toda la grilla, cuya memoria crece con el número de direcciones.
- **Curvatura.** Las curvaturas de perfil, en planta y media usan una plantilla de 3×3 y devuelven cero donde el gradiente al cuadrado queda por debajo del umbral correspondiente (1e-6 para la curvatura en planta, unos 0,057 grados).
- **Apertura y factor de visión del cielo.** Los rayos se detienen en NoData.
- **Geomorfones.** Se implementa la comparación básica de Jasiewicz y Stepinski (2013); la corrección extendida y los modos de comparación alternativos no.
- **Hidrología.** Las herramientas hidrológicas cargan la grilla completa; el tamaño de bloque no limita su memoria. Una comprobación previa conservadora estima 512 bytes por celda y se detiene por encima de 1024 MiB por defecto, valor configurable con la variable de entorno MORPHODEM_MEMORY_LIMIT_MB. La estimación no es un límite exacto de la memoria del proceso. La hidrología de MorphoDEM sirve de apoyo al análisis morfológico en mallas moderadas. Para cuencas grandes o análisis hidrológicos completos se recomienda usar [WhiteboxTools](https://github.com/jblindsay/whitebox-tools), [GRASS GIS](https://grass.osgeo.org/grass-stable/manuals/r.watershed.html) (r.watershed, r.fill.dir, r.stream.*), [SAGA GIS](https://saga-gis.sourceforge.io/en/index.html) o [TauDEM](https://hydrology.usu.edu/taudem/taudem5/).
- **Unidades y grillas.** Las unidades horizontales y verticales deben coincidir. No hay conversión de unidades verticales, inferencia del datum vertical ni soporte para grillas rotadas.
- **Cancelación.** Las ejecuciones se detienen en puntos seguros entre bloques, direcciones y pasos hidrológicos, por lo que una operación nativa puede terminar antes de que la ejecución responda. Las salidas interrumpidas nunca reemplazan rásteres completos. Los archivos intermedios del RRIM clásico y las carpetas reservadas por recetas quedan en disco; no hay limpieza ni reanudación automáticas.

La memoria y el procesamiento por bloques se describen en [Escalabilidad](SCALABILITY.es.md); la fórmula y las referencias de cada método, en [Métodos](METHODS.es.md).

Los umbrales de Iwahashi–Pike dependen de la escena. La altura de divisoria y RSP dependen de la conectividad D8 y el umbral de contribución. La sombra proyectada solo contempla el horizonte dentro del radio configurado y las discontinuidades NoData invalidan el rayo.

- La exposición al viento estima abrigo y exposición topográficos desde horizontes discretos. El viento real depende de condiciones atmosféricas y superficiales adicionales al MDE.
- El perfil en franja usa centros de celdas elegibles y omite intervalos vacíos. El ancho, el paso y el trazado determinan la muestra. La API ráster lee el MDE completo. La mezcla de relieve RGB con contraste automático usa toda la malla. El límite fijo permite procesar por bloques con halo.
