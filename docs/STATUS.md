# Status and known issues

The [MorphoDEM Workbench plugin](https://plugins.qgis.org/plugins/morphodem/) is at version 1.1.0 in this checkout. The [user guide](USER_GUIDE.md) shows the current interface.
The Python distribution shares version 1.1.0. [Español](AUDITORIA_Y_ESTADO.md).

## Historical assessment

The expanded campaign passed all acceptance gates for a **QGIS 3.44.12 Windows**
candidate. The November 2026 campaign used the 0.5.2 archive. Version 1.0.1 records file sizes in the ZIP manifest. Numerical methods and the interface are unchanged from 1.0.0.
See the [assessment and evidence](EVALUACION_1_0_20261106.md) and
[acceptance criteria](CRITERIOS_1_0.md). Three public reliefs cover lowland,
Andes and Himalaya, with 96 named Processing runs, fresh ZIP installation,
fresh-process reopen, real Qt panel tasks, recipes and NoData checks.

Nine GRASS configurations matched on all compared complete interior horizons.
The 4096 × 4096 synthetic workload preserved its rectangular grid and NoData,
peaked at 340.14 MiB, and safely rejected an oversized global hydrology request.
This supports a scoped stable product; the seven experimental RRIM variants retain their
label and the result does not establish field accuracy or untested host support.

## Implemented and checked

| Area | Current evidence |
| --- | --- |
| Shared catalogue | 53 methods and 64 QGIS Processing algorithms |
| QGIS interface | Dock, project-layer selection, product recipes, background task and layer loading |
| Portable recipes | Shared panel/API/CLI/Processing executor; readers for two older formats |
| Traceability | Input/output hashes, resolution preflight, complete/cancelled/failed manifests |
| Conservation | Recipe collision checks and an exclusive retained directory reservation |
| Raster I/O | Rasterio backend and native GDAL fallback; QGIS tested without Rasterio |
| Source suite | 221 passed, 9 optional Rust skips and 0 failures in the 1.0.0 campaign |
| Host integration | QGIS 3.44.12, Windows, Python 3.12; isolated profile and offscreen Qt |

The 1.0.0 host integration check registered 64 unique Processing tools and verified the MorphoDEM branding and bundled icon. The 53 named
methods were compared with the shared array core on synthetic data with NoData
and rectangular pixels. Checks also covered block tools, classic RRIM/RGB,
benchmarks, portable recipes, panel background tasks, styles and provider unload.
The final package ran all 53 named methods and classic RRIM/RGB on a 500 × 500
Copernicus GLO-30 cutout in UTM 19S at 30 m. The GLO-30 and pysheds NoData
and near-flat plan-curvature checks passed.

The 0.5.2 checks also execute all 32 methods and classic RRIM on a public DEM.
Slope agrees with independent GDAL central differences within 0.000002 degrees;
basic geomorphons agrees with GRASS 8.5 on 114,302 interior cells of that DEM.
A synthetic 1,572,864-cell workload exercised rectangular grids, tiled methods
and classic openness with approximately 116 MiB peak working set on this host.
These bounded checks do not establish field accuracy or universal equivalence.
A fresh release wheel with Rust was also built, installed into an isolated
environment outside the checkout, and checked with 176 passing tests and the
installed CLI. This CPython 3.11 wheel is separate from the QGIS Python 3.12 ZIP.

## Known limitations

- The five NumPy relief visualizations use documented MorphoDEM formulas
  inspired by RVT. Hillshade PCA uses whole-grid SVD with a direction-dependent
  memory estimate. Local Dominance, ASVF, MSRM and VAT support block processing.

- Experimental RRIM variants use DEM spacing for gradients and pixel windows for
  local statistics. Their equivalence to classical RRIM requires independent validation.
- Profile, plan and mean curvature use a 3×3 stencil and return zero where the
  stencil is finite and slope falls below the applicable squared-gradient threshold.
  Plan curvature uses 1e-6 (about 0.057 degrees). Openness and sky-view rays stop at NoData.
- Classic RRIM preserves the original grid in every normalized output and reapplies the DEM mask to slope.
  RGB is composed directly, with three bands and an internal validity mask;
  valid black remains valid. No PNG/layout renderer is used. Grid/range rejection,
  reference colors, masks, cancellation and input conservation are checked.
- Geomorphons implements the basic documented comparison. Extended correction,
  alternate comparisons and broader independent comparisons remain outside its scope.
- Hydrology uses full-grid memory; block size does not bound its memory use.
  A conservative preflight estimates 512 bytes per cell and defaults to 1024 MiB
  via MORPHODEM_MEMORY_LIMIT_MB. It is not an exact process RAM ceiling.
- No vertical-unit conversion, general rotated-grid support or automatic vertical
  datum inference is implemented.
- Cancellation uses safe tile, direction and hydrology checkpoints. Native
  operations may finish before responding. Interrupted outputs are staged
  separately and do not replace completed destination rasters. Intermediate RRIM stages and recipe directory
  reservations remain on disk; there is no automatic cleanup or resume.
- QGIS 3.28–3.99 is the declared range, but only the 3.44.12 Windows installation
  above has been exercised in the real-host check. QGIS 4 is not declared supported.

## Remaining work

Manual sessions, broader method comparisons, explicit experimental RRIM scale
review, other QGIS versions/platforms and larger regional memory/I/O benchmarks
remain priorities. The public DEM and the million-cell synthetic workload are
limited reproducible checks. CI is configured for Python/Rust on Windows and Linux; the
existence of a workflow is not evidence that this local development passed remote CI.

No official QGIS plugin submission or new public release is represented by
these local package checks. QGIS is the primary desktop product; the standalone
GUI remains a compatibility interface. The manuscript directory is an outline,
not a published scientific validation.
