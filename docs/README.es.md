# Documentación de MorphoDEM

[Methods and references](METHODS.md) · [Métodos y referencias](METODOS.md)

[English](README.md) | Español

La introducción figura en el [README en español](../README.es.md). QGIS es la interfaz principal
de escritorio; la CLI y el núcleo compartido permiten automatización. La versión
1.0.1 incluye 53 métodos y 64 herramientas de Processing.

[Panel vacío](images/qgis_workbench_empty_es.png) · [Ejecución terminada](images/qgis_workbench_results_es.png) · [Caja de herramientas de Processing](images/qgis_processing_toolbox_es.png) · [Parámetros de geomorfones](images/qgis_geomorphons_dialog_es.png)

Terraplenes del octógono de Newark, Ohio. El modelo simple de relieve local (SLRM, ventana de 31 píxeles) se superpone al sombreado multidireccional. MDE LiDAR de [USGS 3DEP](https://www.usgs.gov/3d-elevation-program), de dominio público, reproyectado de WGS 84 (EPSG:4326) a WGS 84 / UTM 17N (EPSG:32617) con celdas de 1 m.

## Guías para usuarios

| Documento | Propósito |
| --- | --- |
| [Guía del complemento](../qgis_plugin/README.es.md) | Instalación, panel, Processing y límites; también incluida en el ZIP |
| [Automatización](AUTOMATIZACION.md) | Recetas, API, CLI, Processing y estados de ejecución |
| [Esquema de recetas](recipe.schema.json) | JSON Schema de morphodem-recipe 1.0 |
| [Geomorphons](GEOMORPHONS.es.md) | Parámetros, clases, bordes, NoData y límites |
| [Escalabilidad](ESCALABILIDAD_Y_HIDROLOGIA.md) | Bloques, disco temporal, caché e hidrología adicional |
| [Guía de uso](USER_GUIDE.es.md) | Preparación del DEM, resultados y solución de problemas |
| [Estado, en inglés](STATUS.md) | Qué se ha comprobado, problemas conocidos y pendientes |

## Desarrollo e históricos

| Documento | Propósito |
| --- | --- |
| [Desarrollo, en inglés](DEVELOPMENT.md) | Entorno, empaquetado y verificaciones |
| [Plan de implementación](IMPLEMENTATION_PLAN.md) | Trabajo completado y prioridades pendientes |
| [Cobertura funcional](COBERTURA.md) | Funciones implementadas y límites |
| [Auditoría local](AUDITORIA_Y_ESTADO.md) | Pruebas históricas |
| [Brief original](PROJECT_BRIEF.md) | Contexto histórico de planificación |
| [Requisitos iniciales](REQUIREMENTS.md) | Alcance original y evolución del producto |

## Organización

| Carpeta | Responsabilidad |
| --- | --- |
| qgis_plugin | Interfaz principal, tareas y adaptadores Processing |
| pymorphodem | API, catálogo, recetas, streaming y validación |
| pymorphodem/core | Métodos numéricos e I/O ráster |
| core_rs | Kernels Rust opcionales |
| pymorphodem/cli | Interfaz de comandos |
| pymorphodem/app | Interfaz secundaria de compatibilidad |
| examples/automation | Ejemplos Python/Processing y JSON |
| tests | Verificaciones numéricas y de integración |
| notebooks | Notebook sintético reproducible |
| benchmarks | Herramientas e históricos de rendimiento |
| paper | Esquema de manuscrito; publicación pendiente |

Las guías de usuario principales están en inglés. Los identificadores, etiquetas
de interfaz y claves JSON se conservan en ambos idiomas. Esta documentación en
español no implica una traducción adicional de la interfaz de QGIS.
