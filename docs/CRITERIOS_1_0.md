# Criterios técnicos para un candidato MorphoDEM 1.0.0

Alcance evaluado: complemento QGIS 3.44.12 en Windows con el núcleo Python/GDAL
incluido en el ZIP. La extensión Rust es opcional y se verifica aparte.
No se exige QGIS 4 para esta primera versión estable.

## Condiciones de aceptación

1. Instalar el ZIP sin dependencias adicionales en un perfil aislado y cargarlo mediante el gestor Python de plugins de QGIS.
2. Volver a abrir la misma instalación desde procesos QGIS nuevos, conservando recetas y parámetros.
3. Ejecutar los 32 métodos con relieves públicos de llanura, Andes e Himalaya. Conservar grilla, CRS y los huecos NoData añadidos en copias separadas.
4. Obtener resultados equivalentes entre ejecución completa y por bloques en pendiente, TRI Riley, geomorphons y RRIM+; tolerancia absoluta/relativa 3e-5.
5. Comparar pendiente con GDAL Zevenbergen–Thorne: diferencia máxima inferior a 0,0002 grados en celdas válidas comunes.
6. Comparar geomorphons básico con GRASS anglev1 usando varios radios, saltos y umbrales. Se exige igualdad en celdas interiores con horizonte completo y sin huecos dentro del radio. La política cerca de NoData se documenta por separado.
7. Ejecutar desde el panel una receta con tres productos, cargar las capas y la leyenda, guardar la receta y reproducirla por Processing con igualdad de valores.
8. Exportar RRIM clásico y normalizados/RGB conservando grilla y máscara en los tres relieves.
9. Procesar un DEM sintético de 4096 × 4096 celdas con bloques 256. Verificar grilla y NoData, y registrar tiempo y pico de memoria del proceso; umbral de ensayo de 512 MiB. Este ensayo no promete cubrir cualquier DEM regional.
10. Mantener correctas las pruebas previas de cancelación, conservación de destinos, descarga durante tarea activa, integridad del ZIP y paquete Python instalado con Rust.

## Alcance de una posible versión estable

La estabilidad de 1.0.0 se referiría al flujo QGIS, contratos de recetas/API,
integridad de datos y comportamiento numérico documentado. Las siete variantes
RRIM experimentales conservarían esa etiqueta; no pasarían a ser reproducciones
científicamente validadas del RRIM clásico por cambiar el número de versión.

La hidrología adicional requiere contexto global, con estimación de memoria
previa y convenciones D8/MFD expresas. La consulta geológica de resultados sigue
requiriendo juicio profesional. No se promete validación de campo, equivalencia
de opciones GRASS no implementadas ni soporte probado en otros anfitriones.

Esta campaña comprueba la interfaz con Qt y tareas reales de QGIS de forma
programática. No se presenta como una sesión manual realizada por una persona.
Superar las condiciones permite recomendar un candidato 1.0.0 para ese alcance;
no publica una versión ni modifica automáticamente su numeración.
