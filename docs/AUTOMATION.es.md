# Automatización de MorphoDEM

[English](AUTOMATION.md) | Español

El mismo JSON funciona en el panel QGIS, Processing, la CLI y la API Python.
Todas las interfaces validan y ejecutan las recetas mediante pymorphodem.recipes;
no mantienen motores numéricos ni validadores de parámetros separados.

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
    morphodem run-recipe --recipe terreno.json --dem dem.tif --out-dir corrida_001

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
previos se conservan. El proveedor incluye 64 herramientas, con los 53 métodos del catálogo compartido.

La automatización no cambia los límites científicos: las siete variantes RRIM del núcleo siguen siendo experimentales, geomorphons implementa el modo básico documentado y la hidrología
necesita contexto global en memoria. Se comprueban resultados, escala y unidades
antes de utilizarlos para interpretación. La integración QGIS se verifica con
perfil aislado y Qt fuera de pantalla; no reemplaza la validación de campo.
