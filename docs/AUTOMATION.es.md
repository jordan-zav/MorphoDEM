# Automatización de MorphoDEM

[English](AUTOMATION.md) | Español

El mismo JSON funciona en el panel QGIS, Processing, la CLI y la API Python.
Todas las interfaces validan y ejecutan las recetas mediante pymorphodem.recipes;
no mantienen motores numéricos ni validadores de parámetros separados.

## API directa de Python

Instala morphodem para calcular con matrices o morphodem[raster] para leer y escribir GeoTIFF fuera de QGIS.

| Firma | Argumentos principales y retorno |
| --- | --- |
| compute_array(dem, *, method="slope", cell_size=(1.0, 1.0), **parameters) | Recibe una matriz 2D y espaciado (dy, dx) en unidades de elevación. Devuelve (matriz float32, lista de escalas aplicadas en píxeles, metadatos de parámetros). Usa NaN para cotas ausentes. |
| compute_raster(dem_path, out_path, *, method="slope", tile_size=0, write_qml=False, **parameters) | Recibe un GeoTIFF monobanda y toma el espaciado de su transformación. Devuelve la ruta Path y escribe un archivo auxiliar .meta.json. Un tile_size positivo solicita bloques, con las excepciones documentadas para métodos globales. |
| compute_batch(dem_dir, out_dir, *, method="slope", pattern="*", recursive=True, write_qml=False, **parameters) | Aplica un método a los MDE que coinciden. Devuelve (lista de rutas de salida, ruta del manifiesto de lote). |
| compute_mstp_rgb(dem_path, out_path, *, local_scales=(3,5,7), meso_scales=(9,15,21), broad_scales=(25,45,65), cutoff=2.5, tile_size=0) | Escribe tres canales uint8 en orden amplio, medio y local, con máscara interna. Devuelve la ruta Path y escribe un archivo auxiliar .meta.json. |
| compute_mstp_rgb_array(dem, *, local_scales=(3,5,7), meso_scales=(9,15,21), broad_scales=(25,45,65), cutoff=2.5) | Devuelve una matriz RGB uint8 (3, H, W) y una máscara booleana (H, W). |

Los parámetros habituales incluyen ventanas impares en píxeles, scales, azimuth_deg y directions. La ventana inicial es 11 para la integral hipsométrica local y 9 para otros métodos con ventana. Geoformas TPI usa la primera y última escalas impares (5 y 21 por defecto). DAH usa 202,5° por defecto. Las funciones compute_rrim conservan rrim_baseline como método inicial.

Ejecuta el ejemplo con un dem.tif proyectado y una carpeta dems que contenga uno o más GeoTIFF proyectados.

    import numpy as np
    from pymorphodem import compute_array, compute_batch, compute_mstp_rgb, compute_raster

    y, x = np.mgrid[:25, :31]
    slope, scales, metadata = compute_array(0.2 * x + 0.1 * y, cell_size=(2.0, 3.0))
    output = compute_raster("dem.tif", "classes.tif", method="tpi_landforms",
                            scales=(5, 21), tile_size=512)
    outputs, manifest = compute_batch("dems", "slopes", pattern="*.tif", recursive=False)
    rgb = compute_mstp_rgb("dem.tif", "position_rgb.tif", tile_size=512)

El comando RGB equivalente se muestra abajo. En una receta usa el método mstp_rgb con los mismos grupos de escalas, límite y tamaño de bloque.

    morphodem mstp-rgb --dem dem.tif --out position_rgb.tif --tile-size 512

### Estilos QGIS desde Python

Activa write_qml=True en compute_raster, compute_batch o execute_recipe para
guardar un archivo del tipo relieve.qml junto a relieve.tif. Los manifiestos
de lote y de receta registran la ruta del estilo de cada producto monobanda.
Los GeoTIFF RGB ya guardan sus colores en tres bandas.

Para asignar estilo a un GeoTIFF existente o a una matriz en memoria, usa:

    from pymorphodem import write_qml_style

    write_qml_style("slope", "pendiente.qml", raster_path="pendiente.tif")
    write_qml_style("tpi", "tpi.qml", data=resultado_tpi)

La exportación usa NumPy y XML sin iniciar QGIS. Al proporcionar raster_path,
necesita Rasterio o GDAL. Para el contraste continuo se estiman P2 y P98 con
una muestra regular de hasta 128 × 128 celdas válidas, excluyendo NoData.
Las clases de cuencas se obtienen de todos los bloques. Los estilos de
orientación son cíclicos, con 360° para el aspecto y 180° para el rumbo.

## Elegir una vía

| Entorno | Vía recomendada |
| --- | --- |
| QGIS sin programar | Guardar/cargar una receta del panel o usar lotes y Model Designer |
| Consola o script de QGIS | processing.run con morphodem_rrim_suite:run_recipe |
| Terminal y tareas programadas | morphodem run-recipe |
| Programa Python o notebook | API pública execute_recipe |

Son interfaces locales. No hay que iniciar un servicio web ni exponer puertos.
El plugin activado prepara el núcleo Python en QGIS. Fuera de QGIS se necesita
el paquete Python instalado o el entorno de desarrollo del repositorio; el
ZIP del complemento es la distribución principal para usuarios de QGIS.

## Una receta reutilizable

El formato nuevo se identifica con format igual a morphodem-recipe y
schema_version igual a 1.0. Cada producto indica un método del catálogo y sus
parámetros. Cada cálculo parte del MDE original; no encadena productos previos.

    {
      "format": "morphodem-recipe",
      "schema_version": "1.0",
      "input_assumptions": {},
      "products": [
        {"method": "slope", "parameters": {"tile_size": 512}},
        {"method": "geomorphons", "parameters": {"window": 9}}
      ]
    }

Los parámetros omitidos reciben los valores predeterminados del formato 1.0.
Guardar la receta con save_recipe o desde el panel escribe todos los parámetros
explícitos, de modo que se puedan revisar antes de ejecutar. El JSON Schema está
en docs/recipe.schema.json y se incluye como recipe.schema.json en el ZIP.
Los ejemplos completos están en examples/automation y se incluyen en el ZIP.

Las ventanas y escalas están en píxeles. Para exigir una resolución concreta,
se añade pixel_size_m a input_assumptions. La ejecución comprobará ambos ejes en
metros antes de crear productos. Al cambiar de MDE se revisan esa condición y las escalas físicas. Las ventanas mantienen su tamaño en píxeles.
Se requiere un MDE local de una banda, proyectado, y elevaciones en las mismas
unidades que las coordenadas horizontales.

## Desde el panel QGIS

Tras seleccionar el MDE y añadir productos, Save recipe guarda el archivo. Ese archivo puede abrirse en
la CLI o en Processing sin conversión manual. Load recipe acepta también los
documentos antiguos del panel y las recomendaciones generadas por objetivos.
Al importar una recomendación se conservan su resolución exigida, roles y
justificación. Guardarla vuelve a producir el formato común.

El ejemplo distribuido se encuentra en examples/automation/terrain_recipe.json en las fuentes y en examples/terrain_recipe.json dentro del ZIP. Desde la raíz del repositorio se valida con el siguiente comando.

    morphodem validate-recipe --recipe examples/automation/terrain_recipe.json

## Desde Processing

Activa MorphoDEM y ejecuta en la consola Python de QGIS:

    import processing

    result = processing.run("morphodem_rrim_suite:run_recipe", {
        "INPUT_DEM": "/ruta/al/dem.tif",
        "RECIPE": "/ruta/a/terreno.json",
        "OUT_DIR": "/ruta/a/resultados/corrida_001",
    })
    print(result["MANIFEST"])

La herramienta Run portable recipe devuelve una carpeta de salida y un
manifiesto. El panel añade además las capas al proyecto. Aparece en **Batch, recipes and benchmarks**. También
puedes incorporarla a Model Designer o ejecutarla por lotes con una tabla de
MDE, recetas y carpetas de salida. Usa una carpeta distinta por ejecución.

## Desde la terminal

Con la CLI de MorphoDEM disponible en el entorno:

    morphodem validate-recipe --recipe terreno.json
    morphodem run-recipe --recipe terreno.json --dem dem.tif --out-dir corrida_001 --write-qml

    morphodem compute --dem dem.tif --method slope --out pendiente.tif --write-qml
    morphodem compute-batch --dem-dir mdes --out-dir pendientes --method slope --write-qml

Para generar una receta por objetivo o convertir una antigua al formato común:

    morphodem recommend --objective landforms --pixel-size-m 2 --out formas.json
    morphodem validate-recipe --recipe antigua.json --out portable.json

validate-recipe comprueba el documento completo sin abrir el MDE ni calcular
productos. La resolución real se comprueba cuando se ejecuta run-recipe.
El código de salida es cero en una ejecución normal y distinto de cero si
el proceso falla; conserva los registros de tu programador de tareas.
Desde un checkout de desarrollo, python -m pymorphodem.cli admite los mismos
argumentos sin instalar el comando pymorphodem.

## Desde Python

    from pymorphodem import create_recipe, save_recipe, execute_recipe

    recipe = create_recipe([
        {"method": "slope", "parameters": {"tile_size": 512}},
        {"method": "tri_riley"},
    ])
    save_recipe(recipe, "terreno.json")
    outputs, manifest = execute_recipe(
        "terreno.json", dem_path="dem.tif", out_dir="corrida_001",
    )

La API pública también expone load_recipe y normalize_recipe. Esta última
devuelve una copia validada con valores predeterminados y no crea archivos.
Para integración en una aplicación, execute_recipe admite progress como función
que recibe un porcentaje y cancelled como función que devuelve un booleano.
La cancelación se comprueba entre productos y en puntos cooperativos del cálculo:
bloques, direcciones y recorridos hidrológicos. Una operación nativa en curso
puede terminar antes de responder. Las salidas interrumpidas se conservan como
archivos de etapa separados y no sustituyen un producto completo anterior.

recommend conserva su estructura original para mantener los programas
existentes. save_recipe la transforma al formato común; execute_recipe y el panel
aceptan ambos formatos directamente. La entrada anterior
pymorphodem.recommendations.execute_recipe continúa disponible como adaptador.

## Valores predeterminados

El formato de receta usa window=9, scales=[5,15,45], azimuth_deg=0, tile_size=0,
flatness_deg=1 y geomorphon_skip=0. Los pesos directional, anisotropy, roughness
y structural son 0.5, 0.35, 0.25 y 0.15, respectivamente.

El panel comienza con azimut 45 y bloque 512, y guarda esos valores explícitos.
Las herramientas de cómputo directo de Processing conservan sus propios valores predeterminados:
azimut 45 y pesos directional=0.6, anisotropy=0.3 y structural=0.2. Al comparar
una llamada directa con una receta, se fijan los parámetros explícitamente. Las
interfaces comparten motor numérico, pero no todos sus valores iniciales de GUI.
run_recipe usa los valores del archivo.

### Parámetros de microrrelieve inspirados en RVT

Dominancia local usa min_radius y max_radius (10 y 20 píxeles). Dominancia local,
ASVF, PCA y VAT aceptan directions (16). ASVF y VAT usan window // 2 como radio
y azimuth_deg=315. PCA y VAT aceptan altitude_deg=45 y z_factor=1. MSRM conserva
las unidades de elevación y usa escalas impares (scales=[5, 11, 21]). PCA necesita
todo el DEM.

Los comandos compute y compute-batch aceptan --min-radius, --max-radius,
--directions, --altitude-deg y --z-factor. ASVF y VAT utilizan --azimuth y MSRM utiliza --scales.

## Resultados, errores y conservación

Cada producto genera un GeoTIFF y su archivo meta.json. recipe_run_manifest.json
registra la receta normalizada, validación y SHA-256 del MDE, productos completados,
parámetros, hashes de salidas y estado complete, cancelled o failed.
El panel conserva además workflow.json como acceso compatible a ese registro.

Se validan todos los productos antes del primer cálculo. Una receta inválida o
una resolución incompatible no produce resultados mediante la API. Si falla un
producto después de empezar, se guardan el manifiesto de fallo y los productos
que ya terminaron, y la API vuelve a lanzar el error. Si se cancela, devuelve
las salidas completadas y el manifiesto con estado cancelled; comprueba ese
estado antes de considerar completa la tarea.

No se sobrescriben resultados ni manifiestos anteriores. Una reserva creada de
forma exclusiva, recipe_run.reservation.json, impide que dos trabajos usen la
misma carpeta simultáneamente. Se conserva incluso tras un fallo: usa una carpeta
nueva para reintentar. No se limpian resultados automáticamente ni se reanuda
una corrida incompleta.
Esta protección contra sobrescritura pertenece al ejecutor de recetas; no debe
atribuirse automáticamente a todas las funciones de cómputo de bajo nivel.

## Compatibilidad y límites

Se leen morphodem-workbench versión 1 y recomendaciones schema_version 1.0;
los archivos nuevos se escriben como morphodem-recipe 1.0. Otros formatos o
versiones se rechazan. Los nombres de métodos y sus identificadores Processing
previos se conservan. El proveedor incluye 89 herramientas, con los 75 métodos del catálogo compartido.

La automatización no cambia los límites científicos: las siete variantes RRIM del núcleo siguen siendo experimentales, geomorphons implementa el modo básico documentado y la hidrología
necesita contexto global en memoria. Se comprueban resultados, escala y unidades
antes de utilizarlos para interpretación. La integración QGIS se verifica con
perfil aislado y Qt fuera de pantalla; no reemplaza la validación de campo.

Los productos de los cuatro preajustes se pueden crear en Python con pymorphodem.build_preset_products y guardar mediante create_recipe. Usa pixel_size_m para adaptar sus ventanas. Los parámetros de relieve incluyen altitude_deg para MDOW y sombra proyectada, z_factor para MDOW y stream_threshold para profundidad bajo la divisoria y RSP. Al cargar los resultados en el panel se puede aplicar estilo cartográfico.

## Consulta y productos desde la CLI

    morphodem --version
    morphodem methods --category curvature --json
    morphodem presets --preset archaeology_microrelief --pixel-size-m 1 --out recipe.json
    morphodem inspect --dem dem.tif --json
    morphodem swath --dem dem.tif --start 500000,4400000 --end 500300,4399700 --width 100 --out profile.csv
    morphodem mstp-rgb --dem dem.tif --out position_rgb.tif --tile-size 512
    morphodem relief-blend-rgb --dem dem.tif --out relief_rgb.tif --tile-size 512

Ejecuta la receta exportada morphodem-recipe 1.0 con morphodem run-recipe. Methods muestra grupo, etiqueta y modo de ejecución. Presets enumera los cuatro preajustes si se omite el ID. Inspect informa estadísticas exactas de celdas válidas, geometría de malla, ventanas métricas sugeridas y límite de memoria hidrológica en MiB. Swath admite --step para la longitud del intervalo y --json para imprimir sus filas. Usa QGIS para perfiles con varios segmentos vectoriales. La mezcla RGB usa un límite fijo de 2 unidades de cota. Con --slrm-clip no positivo, usa P2/P98 de toda la escena y requiere --tile-size 0. Las recetas ráster portátiles admiten los dos compositores RGB.

La API de Python incluye inspect_dem, compute_swath_profile, compute_swath_profile_raster, compute_relief_blend_rgb_array y compute_relief_blend_rgb. El [catálogo](METHODS.es.md) describe las fórmulas y máscaras.
