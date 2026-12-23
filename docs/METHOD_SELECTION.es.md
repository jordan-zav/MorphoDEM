# Elegir un método de terreno

[English](METHOD_SELECTION.md) · [Catálogo de los 75 métodos monobanda](METHODS.es.md)

Parte del ancho en metros del rasgo y del tamaño de píxel del MDE. Mapea el mismo objetivo con una escala menor, una cercana a su ancho y una mayor. Compara las salidas con el MDE y conserva las escalas en las que el rasgo se mantiene al variar la vecindad.

| Muestreo del MDE | Objetivos y vecindades iniciales | Conversión de ancho de ventana |
| --- | --- | --- |
| 0,25–2 m, lidar o fotogrametría | Terraplenes, zanjas, caminos y terrazas. Prueba 3–20 m para microrrelieve y 20–60 m para contexto. | A 0,5 m, un ancho de 10 m da 21 píxeles (10,5 m). |
| 5–15 m, intermedio | Quiebres de ladera, bancos, crestas y valles someros. Prueba 50–300 m de ancho. | A 10 m, un ancho de 100 m da 11 píxeles (110 m). |
| 30–90 m, regional | Valles amplios, divisorias y tierras altas. Prueba 0,5–5 km de ancho. | A 30 m, un ancho de 1 km da 35 píxeles (1050 m). |

Para una ventana cuadrada impar usa W = max(3, 2 × ceil((ancho / tamaño de píxel − 1) / 2) + 1). Para un radio de horizonte o búsqueda de geomorfones de R píxeles usa W = 2R + 1 si la entrada es una ventana. Convierte el radio con R = ceil(distancia / tamaño de píxel). Con píxeles rectangulares registra la huella de W × dx por W × dy. Usa un CRS proyectado en metros y unidades compatibles con las cotas. Un rasgo que ocupa uno o dos píxeles requiere datos más finos para interpretar su forma.

| Objetivo | Punto de partida | Comparación o complemento |
| --- | --- | --- |
| Arqueología y microrrelieve | SLRM o MSRM para depresiones, escarpes y terraplenes. Usa VAT, sombreado multidireccional, iluminación celeste o apertura para comparar orientaciones. | Prueba LRM de Hesse, dominancia local o relieve local para aislar el rasgo. Usa MSTP RGB para leer la posición amplia (rojo), media (verde) y local (azul) en una imagen. Compara con MSTP monobanda con signo. |
| Lineamientos y estructura | Compara azimuts perpendiculares de sombreado. Contrasta con sombreado multidireccional y PCA de sombreados. | Las variantes RRIM estructurales y anisotrópicas resaltan contrastes direccionales. Contrasta con el MDE y cartografía independiente para distinguir franjas del levantamiento e infraestructura. |
| Laderas y curvatura | Pendiente y orientación para describir inclinación y dirección. Norte, este y DAH para exposición. Curvatura de perfil para cambios longitudinales y curvaturas en planta o tangencial para cambios transversales. | Usa curvatura media y gaussiana para forma combinada. Compara TRI, TRI de Riley, VRM, desviación de elevación y razón de área superficial para distintas definiciones de rugosidad. |
| Clasificación de geoformas | Geomorfones clasifica la forma local según líneas de visión. Varía el radio, el salto y el umbral de planitud. | Geoformas TPI clasifica la posición de ladera con dos ventanas impares de DEV y un umbral de pendiente suave de 5°. Empieza con ventanas que cubran el rasgo y su entorno amplio. Usa TPI o DEV para revisar los umbrales y el patrón ternario para inspeccionar respuestas direccionales. |
| Apoyo hidromorfológico | El índice de convergencia indica dónde las direcciones de descenso se reúnen o dispersan. La integral hipsométrica local resume la distribución de cotas de la ventana. | Compara acumulación D8 y MFD, TWI, HAND, SPI, STI, orden de Strahler, cuencas y longitudes de flujo según el objetivo. Para drenajes calibrados o estudios de cuenca usa herramientas hidrológicas dedicadas. |

Revisa NoData en bordes, máscaras y vacíos del levantamiento antes de interpretar celdas oscuras o sin clase. Usa MDE regionales para formas regionales. Contrasta las interpretaciones geológicas o arqueológicas con observaciones independientes.

## Elección por resultado

Usa MDOW y sombra proyectada para preguntas de iluminación, rumbo y coherencia para lineamientos, Jenness para razón de área, textura e Iwahashi–Pike para formas del terreno, y profundidad bajo la divisoria y RSP para posición hidrológica. Los cuatro preajustes reúnen productos de microrrelieve arqueológico, lineamientos, geoformas de ladera y geomorfología regional.

## Suavizado, curvaturas y perfiles

Aplica Perona–Malik antes de las derivadas si el ruido de alta frecuencia oculta escarpes. Usa las curvaturas principales para medir las flexiones mayor y menor, y explora la convexidad junto a textura y pendiente para ver los ejes continuos de Iwahashi–Pike. La exposición al viento describe el abrigo topográfico relativo. La franja mide la dispersión de cotas en un transecto. La mezcla RGB combina forma residual e iluminación para mapas de publicación.
