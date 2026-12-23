# Choose a terrain method

[Español](METHOD_SELECTION.es.md) · [Catalogue of all 75 single-band methods](METHODS.md)

Start with the feature width in metres and the DEM pixel size. Map the same target with a scale below, near and above its width. Compare outputs against the source DEM and keep the scales that preserve the feature across reasonable changes in support.

| DEM sampling | Starting targets and neighbourhoods | Example whole-window conversion |
| --- | --- | --- |
| 0.25–2 m, lidar or photogrammetry | Banks, ditches, tracks and terraces. Try 3–20 m across for micro-relief and 20–60 m for context. | At 0.5 m, a 10 m width gives 21 pixels (10.5 m). |
| 5–15 m, intermediate | Hillslope breaks, benches, ridges and shallow valleys. Try 50–300 m across. | At 10 m, a 100 m width gives 11 pixels (110 m). |
| 30–90 m, regional | Broad valleys, divides and uplands. Try 0.5–5 km across. | At 30 m, a 1 km width gives 35 pixels (1050 m). |

For an odd square window use W = max(3, 2 × ceil((width / pixel size − 1) / 2) + 1). A horizon radius or a geomorphon search of R pixels uses W = 2R + 1 when the input is a window. Convert the radius using R = ceil(distance / pixel size). For rectangular pixels report the actual footprint W × dx by W × dy. Use a projected metric CRS and compatible elevation units. A feature sampled by only one or two pixels needs finer data for shape interpretation.

| Objective | Start with | Compare or add |
| --- | --- | --- |
| Archaeology and micro-relief | SLRM or MSRM for pits, scarps and banks. Use VAT, multidirectional hillshade, sky illumination or openness for context across aspects. | Try Hesse LRM, local dominance or local relief to isolate the feature. Use MSTP RGB to read broad (red), meso (green) and local (blue) position in one image. Compare with the signed single-band MSTP. |
| Lineaments and structure | Compare perpendicular hillshade azimuths, then check multidirectional hillshade and hillshade PCA. | RRIM structural and anisotropic variants highlight departures by direction. Check against the elevation grid and independent linework to distinguish survey stripes and infrastructure. |
| Hillslopes and curvature | Slope and aspect describe steepness and direction. Northness, eastness and DAH target orientation. Use profile curvature for along-slope changes and plan or tangential curvature for across-slope shape. | Use mean and Gaussian curvature for combined shape. Compare TRI, Riley TRI, VRM, elevation standard deviation and surface area ratio for different roughness definitions. |
| Landform classification | Geomorphons classify local shape from directional lines of sight. Vary the search radius, skip and flatness. | TPI landforms classifies relative slope position with two odd DEV windows and a 5° gentle-slope threshold. Start with windows covering the local feature and its broader setting. Use TPI or DEV to inspect threshold effects and the ternary geomorphon raster to inspect directional patterns. |
| Hydro-morphological support | Convergence index maps downhill directions gathering toward or spreading from a cell. Local hypsometric integral describes the elevation distribution in a window. | Compare D8 and MFD flow accumulation, TWI, HAND, SPI, STI, Strahler order and basin or flow length products when useful. Use dedicated watershed tools for calibrated drainage or catchment analysis. |

Inspect NoData near edges, masking or survey gaps before interpreting dark or unclassified cells. Regional DEMs suit regional landforms. Use independent observations to verify geological or archaeological interpretations.

## Choosing by output

Use MDOW and cast shadow for illumination, strike and coherence for lineaments, Jenness for area ratio, texture and Iwahashi–Pike for terrain units, and divide height and RSP for hydrologic position. The four presets group products for archaeological microrelief, lineaments, hillslope landforms and regional geomorphology.

## Smoothing, curvature and profiles

Apply Perona–Malik before derivatives when high-frequency noise masks sharp scarps. Use the principal curvatures for the strongest and weakest bending, and view surface convexity alongside texture and slope to inspect the continuous Iwahashi–Pike axes. Wind exposition describes relative topographic shelter. A swath measures elevation spread along a transect. Relief Blend RGB combines residual shape and illumination for publication maps.
