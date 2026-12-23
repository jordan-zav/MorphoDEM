# MorphoDEM terrain methods

[Español](METHODS.es.md)

The seven Workbench groups contain 75 single-band methods. Processing offers 89 tools including MSTP RGB and **Batch, recipes and benchmarks** for runs, recipes and timing.

Each card describes the [Python implementation](../pymorphodem/api.py). The first source identifies the original method or its basis. The second provides an implementation, a review or a related component. The stated formulas and conventions determine the MorphoDEM result.

Here z is elevation, d is horizontal distance and L denotes length. Raster axes increase east and south. Physical calculations use a projected grid with compatible horizontal and vertical units. The API rounds even focal window widths up to the next odd integer. The Perona–Malik window counts diffusion iterations. Defaults may differ across interfaces.

[Relief visualization](#group-1) · [Red relief image map (RRIM)](#group-2) · [Slope and aspect](#group-3) · [Curvature](#group-4) · [Topographic position and roughness](#group-5) · [Landforms](#group-6) · [Hydrology](#group-7)

<a id="group-1"></a>

## Relief visualization

<a id="hillshade"></a>

### Hillshade

Simulates directional lighting to reveal scarps.

$$
H=255\max(0,\sin h\cos\beta+\cos h\sin\beta\cos(a-A))
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. First azimuth in degrees (API default 0°, Processing 45°), h = 45°, vertical factor 1.

H is hillshade at compass azimuth a, light altitude h, aspect A and slope β after vertical scaling. Values saturate at 0 and 255. Central differences replace the weighted Horn stencil.

**Original or basis** [Horn, 1981](#ref-horn) · **Implementation or context** [Kokalj & Hesse, 2017](#ref-guide) · [Source](../pymorphodem/core/terrain.py)

<a id="multidirectional-hillshade"></a>

### Multidirectional hillshade

Reduces lighting bias by averaging eight views.

$$
\frac18\sum_{i=0}^7H(45^\circ i)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. h = 45°, vertical factor 1, range 0–255.

H is hillshade at compass azimuth a, light altitude h, aspect A and slope β after vertical scaling. Values saturate at 0 and 255.

**Original or basis** [Horn, 1981](#ref-horn) · **Implementation or context** [Kokalj & Hesse, 2017](#ref-guide) · [Source](../pymorphodem/core/terrain.py)

<a id="hillshade-pca"></a>

### Hillshade PCA

Captures the strongest shared variation in directional shading.

$$
X_{ij}=H_{ij}-\bar H_j,\quad X=U\Sigma V^\top,\quad P=\frac{Xv_1-\min(Xv_1)}{\max(Xv_1)-\min(Xv_1)}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. N ≥ 2 equally spaced lights, altitude (°), vertical factor. Output 0–1.

Centre each band on common valid pixels. Orient PC1 towards mean shade, breaking zero correlation by a positive largest absolute loading. Constant scenes yield NoData. Full grid required.

**Original or basis** [Devereux et al., 2008](#ref-pca) · **Implementation or context** [Kokalj & Hesse, 2017](#ref-guide) · [Source](../pymorphodem/core/rvt.py)

<a id="sky-view-factor"></a>

### Sky-view factor

Estimates visible sky to distinguish enclosed terrain.

$$
V=\frac1{16}\sum_i[1-\sin(\max(h_i,0))]
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Radius floor(W/2) pixels, 16 directions. Dimensionless.

hᵢ = max atan(Δz/d) along each rounded ray at physical distance d. Edges repeat and NoData stops the ray.

**Original or basis** [Zakšek et al., 2011](#ref-svf) · **Implementation or context** [Kokalj & Hesse, 2017](#ref-guide) · [Source](../pymorphodem/core/terrain.py)

<a id="anisotropic-svf"></a>

### Anisotropic sky-view factor

Emphasizes visibility along a chosen axis.

$$
w_i=\cos^2(\theta_i-a),\quad V=\frac{\sum_i w_i[1-\sin(\max(h_i,0))]}{\sum_i w_i}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Radius floor(W/2) pixels, N ≥ 4 rays, azimuth a (°). Output 0–1.

hᵢ = max atan(Δz/d) along each rounded ray at physical distance d. Edges repeat and NoData stops the ray. MorphoDEM weights finite horizons symmetrically about the axis. Zero total weight gives NoData.

**Original or basis** [Zakšek et al., 2011](#ref-svf) · **Implementation or context** [Kokalj & Hesse, 2017](#ref-guide) · [Source](../pymorphodem/core/rvt.py)

<a id="positive-openness"></a>

### Positive openness

Highlights exposed ridges with large sky angles.

$$
O^+(z)=90^\circ-\frac1{16}\sum_i h_i(z)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Radius floor(W/2) pixels, 16 directions.

hᵢ = max atan(Δz/d) along each rounded ray at physical distance d. Edges repeat and NoData stops the ray.

**Original or basis** [Yokoyama et al., 2002](#ref-yoko) · **Implementation or context** [Doneus, 2013](#ref-dom) · [Source](../pymorphodem/core/terrain.py)

<a id="negative-openness"></a>

### Negative openness

Highlights enclosed valleys by reversing the surface.

$$
O^-(z)=90^\circ-\frac1{16}\sum_i h_i(-z)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Radius floor(W/2) pixels, 16 directions.

hᵢ = max atan(Δz/d) along each rounded ray at physical distance d. Edges repeat and NoData stops the ray.

**Original or basis** [Yokoyama et al., 2002](#ref-yoko) · **Implementation or context** [Doneus, 2013](#ref-dom) · [Source](../pymorphodem/core/terrain.py)

<a id="openness-difference"></a>

### Openness difference

Separates convex from concave relief without lighting.

$$
D=\frac{O^+(z)-O^+(-z)}2
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Radius floor(W/2) pixels, 16 directions.

hᵢ = max atan(Δz/d) along each rounded ray at physical distance d. Edges repeat and NoData stops the ray. MorphoDEM combines openness on z and −z in degrees.

**Original or basis** [Yokoyama et al., 2002](#ref-yoko) · **Implementation or context** [Chiba et al., 2008](#ref-chiba) · [Source](../pymorphodem/core/terrain.py)

<a id="local-dominance"></a>

### Local dominance

Measures whether surrounding terrain rises or falls away from the centre.

$$
D=\frac{180}{n\pi}\sum_i\operatorname{atan2}(z_i-z,d_i)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Inner and outer radii in pixels, ray count, result in degrees.

MorphoDEM omits observer height and averages signed angles over distinct offsets per ray inside the inclusive ring. Edges and gaps stop sampling. Positive values indicate higher surroundings.

**Original or basis** [Hesse, 2016](#ref-livt) · **Implementation or context** [Kokalj & Hesse, 2017](#ref-guide) · [Source](../pymorphodem/core/rvt.py)

<a id="slrm"></a>

### Simple local relief model (SLRM)

Removes a smooth trend to expose small elevation anomalies.

$$
S=z-\frac{\sum_i w_i z_i}{\sum_i w_i},\quad w_i=e^{-d_i^2/(2\sigma^2)}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Odd square width W in pixels, including the centre. Output in elevation units. R = floor(W/2) min(dx,dy), σ = R/2.

MorphoDEM uses finite samples in a disk of radius R and omits trend reconstruction.

**Original or basis** [Hesse, 2010](#ref-hesse) · **Implementation or context** [Kokalj & Hesse, 2017](#ref-guide) · [Source](../pymorphodem/core/local_models.py)

<a id="lrm-hesse"></a>

### Local relief model (Hesse)

Reconstructs background elevation to isolate local earthworks.

$$
L=z-\frac{\sum_i z_i/d_i^2}{\sum_i 1/d_i^2}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Odd square width W in pixels, including the centre. Output in elevation units. R = floor(W/2) min(dx,dy), σ = R/2.

MorphoDEM interpolates DEM heights at linear zero crossings of the SLRM residual on horizontal and vertical edges. Exact zeros remain zero. Without anchors within R, SLRM is retained.

**Original or basis** [Hesse, 2010](#ref-hesse) · **Implementation or context** [Kokalj & Hesse, 2017](#ref-guide) · [Source](../pymorphodem/core/local_models.py)

<a id="msrm"></a>

### Multi-scale relief model (MSRM)

Combines residual relief at several feature sizes.

$$
M=\frac1n\sum_{W}(z-\mu_W)
$$

**Parameters and units.** Odd widths ≥ 3 pixels (default 5, 11, 21). Output in elevation units.

Edges repeat. Missing samples invalidate the window. MorphoDEM averages residuals from square moving windows instead of differencing successive smooths.

**Original or basis** [Orengo & Petrie, 2018](#ref-msrm) · **Implementation or context** [Kokalj & Hesse, 2017](#ref-guide) · [Source](../pymorphodem/core/rvt.py)

<a id="mstp"></a>

### Multi-scale topographic position (MSTP)

Retains the strongest signed topographic position across scales.

$$
M=\mathrm{DEV}_{k},\quad k=\min\arg\max_i|\mathrm{DEV}_{W_i}|
$$

**Parameters and units.** Exactly three scales. Odd widths ≥ 3 pixels (default 5, 11, 21). Dimensionless.

MorphoDEM selects one signed DEV band. The first valid scale wins ties. All invalid gives NoData.

**Original or basis** [Weiss, 2001](#ref-weiss) · **Implementation or context** [Lindsay et al., 2015](#ref-mstp) · [Source](../pymorphodem/core/local_models.py)

<a id="vat"></a>

### Visualization for archaeological topography (VAT)

Combines shading and sky exposure for archaeological inspection.

$$
V=\frac14\left(\frac H{255}+1-\frac{\beta}{90^\circ}+\frac{O^+}{180^\circ}+\mathrm{SVF}\right)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Radius floor(W/2) pixels, N ≥ 4 rays, azimuth a (°). Output 0–1. Light altitude (°), vertical factor.

MorphoDEM averages four grayscale components equally. Vertical scaling applies only to hillshade H. Slope β uses original heights. Both sky terms require all rays.

**Original or basis** [Kokalj & Somrak, 2019](#ref-vat) · **Implementation or context** [Zakšek et al., 2011](#ref-svf) · [Source](../pymorphodem/core/rvt.py)

<a id="diurnal-anisotropic-heat"></a>

### Diurnal anisotropic heat (DAH)

Directional terrain exposure for a chosen maximum heat azimuth.

$$
\mathrm{DAH}=\cos(\alpha_{\max}-A)\,\beta,\quad A=\operatorname{atan2}(-g_x,g_y),\quad \beta=\arctan\sqrt{g_x^2+g_y^2}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. p and q are eastward and southward derivatives of elevation z. Central differences become one-sided at edges. g = p² + q². Clockwise azimuth from north, 202.5° by default. Output in radians.

Finite flats yield zero exactly. A missing gradient yields NoData. Use as an exposure proxy. One-pixel halo.

**Original or basis** [Böhner & Antonić, 2009](#ref-boehner2009) · **Implementation or context** [Conrad et al., 2015](#ref-saga2015) · [Source](../pymorphodem/core/morphology.py)

<a id="sky-illumination"></a>

### Sky illumination

Approximates diffuse hemispherical illumination of sloping terrain.

$$
I=\operatorname{clip}_{[0,1]}\left\{\frac{1}{n}\sum_{i=1}^n\max\left[0,\cos\beta\cos^2h_i+\sin\beta\cos(\theta_i-A)\left(\frac{\pi}{2}-h_i-\frac{\sin(2h_i)}{2}\right)\right]\right\},\quad h_i=\max(0,H_i)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Horizons Hᵢ in radians at evenly spaced compass angles θᵢ (16 by default). Radius floor(W/2) pixels. β is slope and A is downhill aspect, both in radians.

An unobstructed horizontal plane yields 1. Rays stop at NoData. If any direction has no valid sample, or the gradient is missing, the output is NoData.

**Original or basis** [Kennelly & Stewart, 2006](#ref-kennelly2006) · **Implementation or context** [Kokalj & Hesse, 2017](#ref-guide) · [Source](../pymorphodem/core/morphology.py)

<a id="mdow-hillshade"></a>

### Multidirectional oblique-weighted hillshade (MDOW)

Analytical hillshade with weights that favor oblique lighting.

$$
\mathrm{MDOW}=\frac{\sum_i w_i HS_i}{\sum_i w_i},\quad w_i=\sin^2(A-a_i)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Azimuths 225°, 270°, 315° and 360°. Default altitude 45° and vertical factor 1.

This implementation uses local aspect and 45° by default. Mark used generalized aspect and 30°. Equal weights on flats. Brightness [0, 255]. One-pixel halo.

**Original or basis** [Mark, 1992](#ref-mark1992) · **Implementation or context** [Kennelly, 2008](#ref-kennelly2008) · [Source](../pymorphodem/core/solar_relief.py)

<a id="cast-shadow"></a>

### Direct insolation with cast shadows

Direct beam incidence after testing terrain occlusion along the solar azimuth.

$$
I=\mathbf{1}_{h_{\rm sun}\le a}\operatorname{clip}_{[0,1]}[\sin a\cos\beta+\cos a\sin\beta\cos(\alpha-A)]
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Solar azimuth α = 315°, altitude a = 45° and W = 9 by default. Physical azimuth with rectangular spacing.

The ray checks intersected cells within floor(W/2) pixels or the raster edge. A missing ray sample invalidates the output.

**Original or basis** [Dozier & Frew, 1990](#ref-dozierfrew) · **Implementation or context** [Mark, 1992](#ref-mark1992) · [Source](../pymorphodem/core/solar_relief.py)

<a id="dem-smoothing-pm"></a>

### Feature-preserving DEM smoothing (Perona-Malik)

Smooth high-frequency DEM noise while retaining sharp elevation steps.

$$
z^{t+1}=z^t+0.15\sum_{j=1}^4\frac{\Delta z_j}{1+(\Delta z_j/(d_j\kappa))^2}
$$

**Parameters and units.** Four cardinal neighbours, physical distance d, κ = max(10⁻⁶, 0.10 × z_factor). Output in elevation units.

Steps and halo are max(2, min(window, 25)). The default slope threshold corresponds to 5.7°. No flux across missing cells or raster edges.

**Original or basis** [Perona & Malik, 1990](#ref-perona_malik) · **Implementation or context** [Passalacqua et al., 2010](#ref-passalacqua2010) · [Source](../pymorphodem/core/wave3_relief.py)

<a id="wind-exposition"></a>

### Wind exposition index

Topographic proxy for wind exposure around a site.

$$
E=\exp\frac{\sum_i w_i[-\arctan(g_x\sin\theta_i-g_y\cos\theta_i)+\max(-h_i,0)-\max(h_i,0)]}{\sum_iw_i}
$$

**Parameters and units.** hᵢ is the signed horizon from north-clockwise rays of radius max(1, W // 2). Default 16 rays. Use uniform weights or wᵢ = max(cos(θᵢ − azimuth), 0)² for wind arriving from an azimuth.

MorphoDEM proxy inspired by topoclimatic exposure. Positive horizons shelter and negative horizons increase exposure. Flat unobstructed terrain equals 1. Rays stop at NoData and any such ray invalidates the pixel. Halo equals the radius.

**Original or basis** [Böhner & Antonić, 2009](#ref-boehner_antonic) · **Implementation or context** [Conrad et al., 2015](#ref-saga2015) · [Source](../pymorphodem/core/wave3_relief.py)

<a id="group-2"></a>

## Red relief image map (RRIM)

<a id="rrim-baseline"></a>

### RRIM baseline

Blends relief range and slope to highlight steep, broken terrain.

$$
B_W=0.6N(\max_W z-\min_W z)+0.4N(\beta)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Odd square width W in pixels, including the centre.

Experimental MorphoDEM scalar composition. Classic RRIM uses slope and differential openness. N(x) = (x − min)/(max − min) uses global finite extrema and maps constants to zero. B = 0.6 N(local range) + 0.4 N(slope in degrees).

**Original or basis** [Chiba et al., 2008](#ref-chiba) · **Implementation or context** [Chiba et al., 2019](#ref-rrim) · [Source](../pymorphodem/core/rrim.py)

<a id="rrim-multiscale"></a>

### RRIM multiscale

Averages relief contrast across feature sizes.

$$
\frac1n\sum_W B_W
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Scale widths in pixels (API default 5, 15, 45).

Experimental MorphoDEM scalar composition. Classic RRIM uses slope and differential openness. N(x) = (x − min)/(max − min) uses global finite extrema and maps constants to zero. B = 0.6 N(local range) + 0.4 N(slope in degrees).

**Original or basis** [Chiba et al., 2008](#ref-chiba) · **Implementation or context** [Chiba et al., 2019](#ref-rrim) · [Source](../pymorphodem/core/rrim.py)

<a id="rrim-anisotropic"></a>

### RRIM anisotropic

Highlights gradients along selected axes.

$$
A_W=(1-w)B_W+wD
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Odd square width W in pixels, including the centre. Angles a in degrees from east towards increasing rows. Directional weight 0 ≤ w ≤ 1.

Experimental MorphoDEM scalar composition. Classic RRIM uses slope and differential openness. N(x) = (x − min)/(max − min) uses global finite extrema and maps constants to zero. B = 0.6 N(local range) + 0.4 N(slope in degrees). D = N(maxₐ |p cos a + q sin a|), zero without angles. p and q are eastward and southward derivatives of elevation z. Central differences become one-sided at edges. g = p² + q².

**Original or basis** [Chiba et al., 2008](#ref-chiba) · **Implementation or context** [Chiba et al., 2019](#ref-rrim) · [Source](../pymorphodem/core/rrim.py)

<a id="rrim-anisotropic-multiscale"></a>

### RRIM anisotropic multiscale

Highlights gradients along selected axes.

$$
\frac1n\sum_W[(1-w)B_W+wD]
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Scale widths in pixels (API default 5, 15, 45). Angles a in degrees from east towards increasing rows. Directional weight 0 ≤ w ≤ 1.

Experimental MorphoDEM scalar composition. Classic RRIM uses slope and differential openness. N(x) = (x − min)/(max − min) uses global finite extrema and maps constants to zero. B = 0.6 N(local range) + 0.4 N(slope in degrees). D = N(maxₐ |p cos a + q sin a|), zero without angles. p and q are eastward and southward derivatives of elevation z. Central differences become one-sided at edges. g = p² + q². The arithmetic mean combines all scales.

**Original or basis** [Chiba et al., 2008](#ref-chiba) · **Implementation or context** [Chiba et al., 2019](#ref-rrim) · [Source](../pymorphodem/core/rrim.py)

<a id="rrim-structural"></a>

### RRIM structural

Detects aligned gradients using tensor coherence.

$$
T_W=N(C_W\max_a|\cos(\phi_W-a)|)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Odd square width W in pixels, including the centre. Angles a in degrees from east towards increasing rows.

Experimental MorphoDEM scalar composition. Classic RRIM uses slope and differential openness. N(x) = (x − min)/(max − min) uses global finite extrema and maps constants to zero. X, Y, Z are window means of p², pq, q². φ = atan2(2Y,X−Z)/2. C = √((X−Z)²+4Y²)/(X+Z+10⁻⁹). Empty angles give alignment 1. p and q are eastward and southward derivatives of elevation z. Central differences become one-sided at edges. g = p² + q².

**Original or basis** [Bigun et al., 1991](#ref-tensor) · **Implementation or context** [Chiba et al., 2019](#ref-rrim) · [Source](../pymorphodem/core/rrim.py)

<a id="rrim-structural-multiscale"></a>

### RRIM structural multiscale

Detects aligned gradients using tensor coherence.

$$
\frac1n\sum_W N(C_W\max_a|\cos(\phi_W-a)|)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Scale widths in pixels (API default 5, 15, 45). Angles a in degrees from east towards increasing rows.

Experimental MorphoDEM scalar composition. Classic RRIM uses slope and differential openness. N(x) = (x − min)/(max − min) uses global finite extrema and maps constants to zero. X, Y, Z are window means of p², pq, q². φ = atan2(2Y,X−Z)/2. C = √((X−Z)²+4Y²)/(X+Z+10⁻⁹). Empty angles give alignment 1. p and q are eastward and southward derivatives of elevation z. Central differences become one-sided at edges. g = p² + q². The arithmetic mean combines all scales.

**Original or basis** [Bigun et al., 1991](#ref-tensor) · **Implementation or context** [Chiba et al., 2019](#ref-rrim) · [Source](../pymorphodem/core/rrim.py)

<a id="rrim-plus"></a>

### RRIM plus

Combines directional contrast, dispersion and alignment for lineament inspection.

$$
N((1-u-v-w)B+u(0.3B+0.7D)+vN(\sigma_W)+wT)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Odd square width W in pixels, including the centre. Angles a in degrees from east towards increasing rows. Weights u, v, w for anisotropy, roughness and structure ≥ 0, sum ≤ 1.

Experimental MorphoDEM scalar composition. Classic RRIM uses slope and differential openness. N(x) = (x − min)/(max − min) uses global finite extrema and maps constants to zero. B = 0.6 N(local range) + 0.4 N(slope in degrees). D = N(maxₐ |p cos a + q sin a|), zero without angles. σ is population deviation. T is the RRIM structural response.

**Original or basis** [Chiba et al., 2008](#ref-chiba) · **Implementation or context** [Bigun et al., 1991](#ref-tensor) · [Source](../pymorphodem/core/rrim.py)

<a id="group-3"></a>

## Slope and aspect

<a id="slope"></a>

### Slope

Measures steepness to locate abrupt breaks in relief.

$$
\beta=\frac{180}{\pi}\arctan\sqrt{g}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Degrees.

p and q are eastward and southward derivatives of elevation z. Central differences become one-sided at edges. g = p² + q².

**Original or basis** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementation or context** [Florinsky, 1998](#ref-flor) · [Source](../pymorphodem/core/terrain.py)

<a id="aspect"></a>

### Aspect

Gives the downslope bearing for exposure analysis.

$$
A=\frac{180}{\pi}\operatorname{atan2}(-p,q)\bmod 360
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Degrees clockwise from north.

p and q are eastward and southward derivatives of elevation z. Central differences become one-sided at edges. g = p² + q². Flat cells have undefined aspect.

**Original or basis** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementation or context** [Florinsky, 1998](#ref-flor) · [Source](../pymorphodem/core/terrain.py)

<a id="northness"></a>

### Northness

Projects downslope aspect onto the north axis to compare exposure.

$$
\cos(A\pi/180)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Dimensionless.

A is clockwise aspect in degrees from north. Flat cells have undefined aspect.

**Original or basis** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementation or context** [Wilson et al., 2007](#ref-wilson) · [Source](../pymorphodem/core/terrain.py)

<a id="eastness"></a>

### Eastness

Projects downslope aspect onto the east axis to compare exposure.

$$
\sin(A\pi/180)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Dimensionless.

A is clockwise aspect in degrees from north. Flat cells have undefined aspect.

**Original or basis** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementation or context** [Wilson et al., 2007](#ref-wilson) · [Source](../pymorphodem/core/terrain.py)

<a id="structural-orientation"></a>

### Structural strike orientation

Axial strike of the local structure tensor.

$$
\theta=\left[\frac{90}{\pi}\operatorname{atan2}(2J_{xy},J_{xx}-J_{yy})\right]\bmod 180^\circ
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Average the east and south gradient products in an odd window (9 pixels by default). One additional halo pixel for derivatives. Any NoData in the stencil propagates.

Clockwise from north, [0°, 180°); N–S = 0°, NE–SW = 45°, E–W = 90°. Trace ≤ 1e−12 or eigenvalue gap ≤ 1e−12 gives NoData.

**Original or basis** [Bigün & Granlund, 1987](#ref-bigun1987) · **Implementation or context** [Zevenbergen & Thorne, 1987](#ref-zt) · [Source](../pymorphodem/core/structure_florinsky.py)

<a id="group-4"></a>

## Curvature

<a id="curvature-profile"></a>

### Profile curvature

Measures bending along the slope. Convex profiles are positive.

$$
-\frac{rp^2+2spq+tq^2}{g(1+g)^{3/2}}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Output L⁻¹.

Central 3×3 differences with linear edge extension. r = zₓₓ, s = zₓᵧ, t = zᵧᵧ. g = p² + q² with p = zₓ east and q = zᵧ south. Returns zero for finite g < 10⁻¹² on valid stencils.

**Original or basis** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementation or context** [Florinsky, 1998](#ref-flor) · [Source](../pymorphodem/core/terrain.py)

<a id="curvature-plan"></a>

### Plan curvature

Measures horizontal contour bending. Positive values indicate convergence.

$$
\frac{rq^2-2spq+tp^2}{g^{3/2}}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Output L⁻¹.

Central 3×3 differences with linear edge extension. r = zₓₓ, s = zₓᵧ, t = zᵧᵧ. g = p² + q² with p = zₓ east and q = zᵧ south. Returns zero for finite g < 10⁻⁶ on valid stencils.

**Original or basis** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementation or context** [Florinsky, 1998](#ref-flor) · [Source](../pymorphodem/core/terrain.py)

<a id="curvature-tangential"></a>

### Tangential curvature

Measures normal curvature along a contour. Divergent slopes are positive.

$$
-\frac{rq^2-2spq+tp^2}{g\sqrt{1+g}}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Output L⁻¹.

Central 3×3 differences with linear edge extension. r = zₓₓ, s = zₓᵧ, t = zᵧᵧ. g = p² + q² with p = zₓ east and q = zᵧ south. Returns zero for finite g < 10⁻¹² on valid stencils.

**Original or basis** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementation or context** [Florinsky, 1998](#ref-flor) · [Source](../pymorphodem/core/terrain.py)

<a id="curvature-mean"></a>

### Mean curvature

Averages principal curvatures to highlight convex ground with positive values.

$$
-\frac{(1+q^2)r-2pqs+(1+p^2)t}{2(1+g)^{3/2}}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Output L⁻¹.

Central 3×3 differences with linear edge extension. r = zₓₓ, s = zₓᵧ, t = zᵧᵧ. g = p² + q² with p = zₓ east and q = zᵧ south.

**Original or basis** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementation or context** [Florinsky, 1998](#ref-flor) · [Source](../pymorphodem/core/terrain.py)

<a id="curvature-gaussian"></a>

### Gaussian curvature

Separates saddles (negative) from elliptic patches (positive).

$$
\frac{rt-s^2}{(1+g)^2}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Output L⁻².

Central 3×3 differences with linear edge extension. r = zₓₓ, s = zₓᵧ, t = zᵧᵧ. g = p² + q² with p = zₓ east and q = zᵧ south.

**Original or basis** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementation or context** [Florinsky, 1998](#ref-flor) · [Source](../pymorphodem/core/terrain.py)

<a id="unsphericity-curvature"></a>

### Unsphericity curvature

A measure of departure from equal principal curvatures.

$$
M=\sqrt{\max(H^2-K,0)}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. p and q are eastward and southward derivatives of elevation z. Central differences become one-sided at edges. g = p² + q².

Inverse length, nonnegative. H is mean curvature and K Gaussian curvature. One-pixel halo, strict 3×3 NoData.

**Original or basis** [Florinsky, 1998](#ref-flor) · **Implementation or context** [Zevenbergen & Thorne, 1987](#ref-zt) · [Source](../pymorphodem/core/structure_florinsky.py)

<a id="difference-curvature"></a>

### Difference curvature

Profile curvature minus mean curvature.

$$
E=k_{\mathrm{profile}}-H
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. p and q are eastward and southward derivatives of elevation z. Central differences become one-sided at edges. g = p² + q².

Inverse length. Below the slope threshold the profile term is zero. One-pixel halo, strict 3×3 NoData.

**Original or basis** [Florinsky, 1998](#ref-flor) · **Implementation or context** [Zevenbergen & Thorne, 1987](#ref-zt) · [Source](../pymorphodem/core/structure_florinsky.py)

<a id="rotor"></a>

### Flow-line torsion (rotor)

Flow-line torsion for the shared terrain-derivative sign convention.

$$
\mathrm{rot}=\frac{(p^2-q^2)s-pq(r-t)}{g^{3/2}}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. p and q are eastward and southward derivatives of elevation z. Central differences become one-sided at edges. g = p² + q².

Inverse length. Finite squared gradients below 1e−6 yield zero. One-pixel halo, strict 3×3 NoData.

**Original or basis** [Florinsky, 1998](#ref-flor) · **Implementation or context** [Zevenbergen & Thorne, 1987](#ref-zt) · [Source](../pymorphodem/core/structure_florinsky.py)

<a id="maximal-curvature"></a>

### Maximal curvature

Largest principal curvature of the surface.

$$
k=H+M,\qquad M=\sqrt{H^2-K}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. H is mean curvature, K Gaussian curvature. Output in inverse length.

One-pixel halo and strict 3×3 NoData. Zero on a valid plane. Stationary points retain curvature.

**Original or basis** [Wood, 1996](#ref-wood1996) · **Implementation or context** [Florinsky, 2016](#ref-florinsky2016) · [Source](../pymorphodem/core/structure_florinsky.py)

<a id="minimal-curvature"></a>

### Minimal curvature

Smallest principal curvature of the surface.

$$
k=H-M,\qquad M=\sqrt{H^2-K}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. H is mean curvature, K Gaussian curvature. Output in inverse length.

One-pixel halo and strict 3×3 NoData. Zero on a valid plane. Stationary points retain curvature.

**Original or basis** [Wood, 1996](#ref-wood1996) · **Implementation or context** [Florinsky, 2016](#ref-florinsky2016) · [Source](../pymorphodem/core/structure_florinsky.py)

<a id="group-5"></a>

## Topographic position and roughness

<a id="tpi"></a>

### Topographic position index (TPI)

Compares elevation with its surroundings to distinguish ridges from hollows.

$$
\mathrm{TPI}=z-\mu_W
$$

**Parameters and units.** Odd square width W in pixels, including the centre. Output in elevation units.

Edges repeat. Missing samples invalidate the window. μ is the square mean, including the centre.

**Original or basis** [Weiss, 2001](#ref-weiss) · **Implementation or context** [Lindsay et al., 2015](#ref-mstp) · [Source](../pymorphodem/core/terrain.py)

<a id="dev"></a>

### Deviation from mean elevation (DEV)

Standardizes local position for comparison across relief amplitudes.

$$
\mathrm{DEV}=\frac{z-\mu_W}{\sigma_W}
$$

**Parameters and units.** Odd square width W in pixels, including the centre. Dimensionless.

Edges repeat. Missing samples invalidate the window. Zero population deviation gives zero.

**Original or basis** [Weiss, 2001](#ref-weiss) · **Implementation or context** [Lindsay et al., 2015](#ref-mstp) · [Source](../pymorphodem/core/terrain.py)

<a id="local-relief"></a>

### Local relief

Maps total local elevation range to highlight uneven terrain.

$$
R_W=\max_W z-\min_W z
$$

**Parameters and units.** Odd square width W in pixels, including the centre. Output in elevation units.

Edges repeat. Missing samples invalidate the window. MorphoDEM uses the same range for local relief and legacy TRI. Riley uses eight differences.

**Original or basis** [Wilson et al., 2007](#ref-wilson) · **Implementation or context** [Grohmann et al., 2011](#ref-rough) · [Source](../pymorphodem/core/terrain.py)

<a id="elevation-std"></a>

### Elevation standard deviation

Measures local elevation dispersion as a roughness indicator.

$$
\sigma=\sqrt{\frac1n\sum_i(z_i-\mu)^2}
$$

**Parameters and units.** Odd square width W in pixels, including the centre. Output in elevation units.

Edges repeat. Missing samples invalidate the window. Population denominator n = W².

**Original or basis** [Wilson et al., 2007](#ref-wilson) · **Implementation or context** [Grohmann et al., 2011](#ref-rough) · [Source](../pymorphodem/core/terrain.py)

<a id="tri"></a>

### Terrain ruggedness index (TRI)

Maps total local elevation range to highlight uneven terrain.

$$
R_W=\max_W z-\min_W z
$$

**Parameters and units.** Odd square width W in pixels, including the centre. Output in elevation units.

Edges repeat. Missing samples invalidate the window. MorphoDEM uses the same range for local relief and legacy TRI. Riley uses eight differences.

**Original or basis** [Wilson et al., 2007](#ref-wilson) · **Implementation or context** [Grohmann et al., 2011](#ref-rough) · [Source](../pymorphodem/core/terrain.py)

<a id="tri-riley"></a>

### Terrain ruggedness index (Riley)

Measures how strongly the centre differs from its eight neighbours.

$$
\mathrm{TRI}=\sqrt{\sum_{i=1}^8(z_i-z)^2}
$$

**Parameters and units.** Fixed 3×3 pixels. Output in elevation units.

Edges repeat. Missing samples invalidate the window.

**Original or basis** [Riley et al., 1999](#ref-riley) · **Implementation or context** [Grohmann et al., 2011](#ref-rough) · [Source](../pymorphodem/core/terrain.py)

<a id="vrm"></a>

### Vector ruggedness measure (VRM)

Measures dispersion of surface normals to detect rough slopes.

$$
\mathrm{VRM}=\operatorname{clip}_{[0,1]}\left(1-\left\|\operatorname{mean}_W\frac{(-p,q,1)}{\sqrt{1+g}}\right\|\right)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Odd square width W in pixels, including the centre. Dimensionless.

p and q are eastward and southward derivatives of elevation z. Central differences become one-sided at edges. g = p² + q². Edges repeat. Missing samples invalidate the window.

**Original or basis** [Sappington et al., 2007](#ref-vrm) · **Implementation or context** [Grohmann et al., 2011](#ref-rough) · [Source](../pymorphodem/core/terrain.py)

<a id="structural-coherence"></a>

### Structural coherence

Relative strength of the dominant local axis.

$$
C=\frac{\sqrt{(J_{xx}-J_{yy})^2+4J_{xy}^2}}{J_{xx}+J_{yy}}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Average the east and south gradient products in an odd window (9 pixels by default). One additional halo pixel for derivatives. Any NoData in the stencil propagates.

Dimensionless [0, 1]. Finite tensor trace ≤ 1e−12 gives 0.

**Original or basis** [Bigün & Granlund, 1987](#ref-bigun1987) · **Implementation or context** [Zevenbergen & Thorne, 1987](#ref-zt) · [Source](../pymorphodem/core/structure_florinsky.py)

<a id="terrain-texture"></a>

### Terrain surface texture

Local density of departures from a 3×3 median.

$$
T=\operatorname{mean}_W\left(\mathbf{1}_{|z-\operatorname{median}_{3\times3}(z)|>10^{-9}}\right)
$$

**Parameters and units.** Odd square width W in pixels, including the centre. Default W = 11 pixels. Replicated raster edges, strict NoData in both windows.

Dimensionless [0, 1]. Halo floor(W/2) + 1.

**Original or basis** [Iwahashi & Pike, 2007](#ref-iwahashi) · **Implementation or context** [Kokalj & Hesse, 2017](#ref-guide) · [Source](../pymorphodem/core/surface_morphology.py)

<a id="jenness-surface-area"></a>

### 3D surface area ratio (Jenness)

Three-dimensional surface area divided by planimetric cell area.

$$
R=\frac{1}{dx\,dy}\sum_{i=1}^8\sqrt{s_i(s_i-a_i)(s_i-b_i)(s_i-c_i)}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Eight triangles with halved edge lengths; s is their semiperimeter.

Ratio ≥ 1 and exactly 1 on horizontal planes. Outer raster edges and incomplete 3×3 stencils give NoData.

**Original or basis** [Jenness, 2004](#ref-jenness2004) · **Implementation or context** [Zevenbergen & Thorne, 1987](#ref-zt) · [Source](../pymorphodem/core/surface_morphology.py)

<a id="surface-convexity"></a>

### Surface convexity

Percentage of locally convex cells around each pixel.

$$
C=100\operatorname{mean}_{W}\mathbf{1}_{z>\operatorname{mean}_{3\times3}(z)}
$$

**Parameters and units.** Odd window W, 11 by default. Output percent [0, 100].

Continuous MorphoDEM measure. NoData anywhere in the support invalidates the cell. Halo W // 2 + 1 with replicated raster edges.

**Original or basis** [Iwahashi & Pike, 2007](#ref-iwahashi) · **Implementation or context** [Conrad et al., 2015](#ref-saga2015) · [Source](../pymorphodem/core/wave3_relief.py)

<a id="surface-area-ratio"></a>

### Surface area ratio

Estimates surface area per unit of horizontal area.

$$
A_s/A_h=\sqrt{1+g}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Dimensionless.

p and q are eastward and southward derivatives of elevation z. Central differences become one-sided at edges. g = p² + q². Local tangent plane approximation.

**Original or basis** [Wilson et al., 2007](#ref-wilson) · **Implementation or context** [Grohmann et al., 2011](#ref-rough) · [Source](../pymorphodem/core/terrain.py)

<a id="convergence-index"></a>

### Convergence index

Measures whether neighbouring downhill directions point toward or away from the centre.

$$
CI=\frac{100}{90}\left(\frac{1}{8}\sum_{i=1}^{8}\frac{180}{\pi}\arccos\frac{-\nabla z_i\cdot\mathbf{v}_i}{\lVert\nabla z_i\rVert\lVert\mathbf{v}_i\rVert}-90\right)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Eight adjacent cells. The vector vᵢ points from neighbour to centre in physical units. A finite flat neighbour contributes 90°. Replicate boundary gradients.

−100 for pure convergence, +100 for pure divergence. A missing centre or gradient sample invalidates the index. Two-pixel halo.

**Original or basis** [Köthe & Lehmeier, 1996](#ref-sara) · **Implementation or context** [Conrad et al., 2015](#ref-saga2015) · [Source](../pymorphodem/core/morphology.py)

<a id="hypsometric-integral"></a>

### Local hypsometric integral

Moving-window elevation-relief ratio.

$$
HI=\begin{cases}(\overline z-z_{\min})/(z_{\max}-z_{\min})&z_{\max}>z_{\min}\\1/2&z_{\max}=z_{\min}\end{cases}
$$

**Parameters and units.** Odd square width W in pixels, including the centre. Edges repeat. Missing samples invalidate the window. Default W = 11. Dimensionless, in [0, 1].

Describes the distribution of elevations within a neighbourhood. The halo is half the window.

**Original or basis** [Strahler, 1952](#ref-strahler1952) · **Implementation or context** [Pike & Wilson, 1971](#ref-pike1971) · [Source](../pymorphodem/core/morphology.py)

<a id="group-6"></a>

## Landforms

<a id="geomorphons"></a>

### Geomorphons

Classifies terrain into ten landforms from lines of sight.

$$
s_i=\operatorname{sgn}(|H_i|-|L_i|)\,\mathbf{1}_{\max(|H_i|,|L_i|)>\theta},\quad F=T(n_-,n_+)
$$

**Parameters and units.** Odd W ≥ 5 pixels, skip initial steps, θ in degrees. d < floor(W/2) max(dx,dy).

On each of eight rays, H and L are maximum and minimum atan2(Δz,d). Ties and max(|H|,|L|) ≤ θ give zero. NoData stops a ray. All eight rays must contribute. Basic anglev1 without extended correction. T uses the counts of negative and positive signs. Classes 1–10 are flat, peak, ridge, shoulder, spur, slope, hollow, footslope, valley and pit.

**Original or basis** [Jasiewicz & Stepinski, 2013](#ref-geom) · **Implementation or context** [Jasiewicz & Stepinski, 2026](#ref-grass) · [Source](../pymorphodem/core/geomorphons.py)

Rows count negative signs and columns count positive signs. A dash indicates an impossible combination.

| − / + | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 1 | 1 | 1 | 8 | 8 | 9 | 9 | 9 | 10 |
| 1 | 1 | 1 | 8 | 8 | 8 | 9 | 9 | 9 | – |
| 2 | 1 | 4 | 6 | 6 | 7 | 7 | 9 | – | – |
| 3 | 4 | 4 | 6 | 6 | 6 | 7 | – | – | – |
| 4 | 4 | 4 | 5 | 6 | 6 | – | – | – | – |
| 5 | 3 | 3 | 5 | 5 | – | – | – | – | – |
| 6 | 3 | 3 | 3 | – | – | – | – | – | – |
| 7 | 3 | 3 | – | – | – | – | – | – | – |
| 8 | 2 | – | – | – | – | – | – | – | – |

<a id="geomorphon-ternary"></a>

### Geomorphon ternary pattern

Groups equivalent landform patterns regardless of orientation.

$$
P=\min_{\pi\in D_8}\sum_{i=0}^7(s_{\pi(i)}+1)3^i
$$

**Parameters and units.** Odd W ≥ 5 pixels, skip initial steps, θ in degrees. d < floor(W/2) max(dx,dy).

On each of eight rays, H and L are maximum and minimum atan2(Δz,d). Ties and max(|H|,|L|) ≤ θ give zero. NoData stops a ray. All eight rays must contribute. Basic anglev1 without extended correction. MorphoDEM takes the minimum over eight rotations and their reflections, giving 498 possible codes.

**Original or basis** [Jasiewicz & Stepinski, 2013](#ref-geom) · **Implementation or context** [Jasiewicz & Stepinski, 2026](#ref-grass) · [Source](../pymorphodem/core/geomorphons.py)

<a id="tpi-landforms"></a>

### TPI landform classification (10 classes)

Classifies slope position from local and broad standardized elevation differences.

$$
D_W=\begin{cases}(z-\overline z_W)/\sigma_W & \sigma_W>0\\0 & \sigma_W=0\end{cases},\qquad C=\begin{pmatrix}1&2&3\\4&5+\mathbf{1}_{\beta>5^\circ}&7\\8&9&10\end{pmatrix}_{b(D_{\rm small}),b(D_{\rm large})},\quad b(d)=\begin{cases}1&d\le -1\\2&-1<d<1\\3&d\ge1\end{cases}
$$

**Parameters and units.** Odd square width W in pixels, including the centre. Edges repeat. Missing samples invalidate the window. First and last odd scales, default 5 and 21 pixels. DEV uses population standard deviation.

Adapts the Weiss/Jenness (2006) classes using local DEV. Classes 1–10 are canyons, midslope drainages, upland drainages, U-shaped valleys, plains, open slopes, upper slopes, local ridges, midslope ridges and mountain tops. Missing DEV or slope invalidates the result.

**Original or basis** [Weiss, 2001](#ref-weiss) · **Implementation or context** [De Reu et al., 2013](#ref-dereu2013) · [Source](../pymorphodem/core/morphology.py)

<a id="iwahashi-pike"></a>

### Iwahashi-Pike landform classification (12 classes)

Twelve scene-relative terrain classes based on slope, convexity and texture.

$$
C=\operatorname{mean}_W(\mathbf{1}_{z>\overline z_{3\times 3}}),\quad k=B+2\mathbf{1}_{T\le\overline T}+\mathbf{1}_{C\le\overline C}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Default W = 11 pixels. Replicated raster edges, strict NoData in both windows. Slope above the valid scene mean is steep. Otherwise the remaining mean separates moderate (> mean) from gentle.

For steep, codes 1, 2, 3, 4 mean fine/high, fine/low, coarse/high, coarse/low (texture/convexity). For moderate, the same order is 5, 6, 7, 8. For gentle it is 9, 10, 11, 12. Higher texture density means finer texture. Convexity and texture use valid scene means for all slope groups. A flat scene is class 12. Full-grid MorphoDEM adaptation.

**Original or basis** [Iwahashi & Pike, 2007](#ref-iwahashi) · **Implementation or context** [Kokalj & Hesse, 2017](#ref-guide) · [Source](../pymorphodem/core/surface_morphology.py)

<a id="group-7"></a>

## Hydrology

MorphoDEM hydrology supports morphological interpretation on moderate grids. For large catchments or full hydrological analysis, use [WhiteboxTools](https://github.com/jblindsay/whitebox-tools), [GRASS GIS](https://grass.osgeo.org/grass-stable/manuals/r.watershed.html) (r.watershed, r.fill.dir, r.stream.*), [SAGA GIS](https://saga-gis.sourceforge.io/en/index.html) or [TauDEM](https://hydrology.usu.edu/taudem/taudem5/).

<a id="fill-depressions"></a>

### Fill depressions

Raises closed depressions to their spill level for routing.

$$
F_j=\max(z_j,F_i)
$$

**Parameters and units.** Eight neighbours. Output in elevation units.

Priority-Flood opens edges and cells touching NoData. Flats drain to the flood parent. The entire grid is used. Pop the lowest filled cell i, breaking ties by row-major index. Mark each unseen neighbour j on insertion. No elevation increment.

**Original or basis** [Wang & Liu, 2006](#ref-wang) · **Implementation or context** [Barnes et al., 2014](#ref-flood) · [Source](../pymorphodem/core/hydrology.py)

<a id="flow-direction-d8"></a>

### Flow direction (D8)

Identifies one downstream receiver per cell.

$$
r(i)=\arg\max_j\frac{F_i-F_j}{d_{ij}}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. 0 outlet, 1–8 clockwise from north.

Priority-Flood opens edges and cells touching NoData. Flats drain to the flood parent. The entire grid is used. F is filled elevation and r is the receiver. D8 selects the steepest positive drop per distance. Ties follow clockwise order from north.

**Original or basis** [O'Callaghan & Mark, 1984](#ref-d8) · **Implementation or context** [Barnes et al., 2014](#ref-flood) · [Source](../pymorphodem/core/hydrology.py)

<a id="flow-accumulation-d8"></a>

### Flow accumulation (D8)

Counts contributing cells, including the centre, to trace channels.

$$
C_i=1+\sum_{j:r(j)=i}C_j
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Cell count.

Priority-Flood opens edges and cells touching NoData. Flats drain to the flood parent. The entire grid is used. F is filled elevation and r is the receiver. D8 selects the steepest positive drop per distance. Ties follow clockwise order from north.

**Original or basis** [O'Callaghan & Mark, 1984](#ref-d8) · **Implementation or context** [Barnes, 2017](#ref-rich) · [Source](../pymorphodem/core/hydrology.py)

<a id="flow-accumulation-mfd"></a>

### Flow accumulation (MFD)

Distributes contributing area among downhill neighbours.

$$
C_i=1+\sum_j C_j\frac{s_{ji}^{1.1}}{\sum_k s_{jk}^{1.1}}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Fractional cells including self.

Priority-Flood opens edges and cells touching NoData. Flats drain to the flood parent. The entire grid is used. Freeman fractions use downhill slopes s = max(0, ΔF/d) raised to 1.1, without contour weights.

**Original or basis** [Freeman, 1991](#ref-mfd) · **Implementation or context** [Barnes et al., 2014](#ref-flood) · [Source](../pymorphodem/core/hydrology.py)

<a id="flow-length-d8"></a>

### Flow length (D8)

Measures downstream path length to the outlet.

$$
L_i=d_{i,r(i)}+L_{r(i)},\quad L_{\rm outlet}=0
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Horizontal units, zero at outlets.

Priority-Flood opens edges and cells touching NoData. Flats drain to the flood parent. The entire grid is used. F is filled elevation and r is the receiver. D8 selects the steepest positive drop per distance. Ties follow clockwise order from north.

**Original or basis** [O'Callaghan & Mark, 1984](#ref-d8) · **Implementation or context** [Barnes et al., 2014](#ref-flood) · [Source](../pymorphodem/core/hydrology.py)

<a id="drainage-basins-d8"></a>

### Drainage basins (D8)

Groups cells draining to the same outlet.

$$
B_i=B_{r(i)}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Outlet IDs start at one in row-major order.

Priority-Flood opens edges and cells touching NoData. Flats drain to the flood parent. The entire grid is used. F is filled elevation and r is the receiver. D8 selects the steepest positive drop per distance. Ties follow clockwise order from north.

**Original or basis** [O'Callaghan & Mark, 1984](#ref-d8) · **Implementation or context** [Barnes et al., 2014](#ref-flood) · [Source](../pymorphodem/core/hydrology.py)

<a id="stream-order-strahler"></a>

### Strahler stream order

Ranks channel branches by tributary hierarchy.

$$
O=\max(1,m+\mathbf{1}_{n_m\ge 2})
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Stream threshold ≥ 1 contributing cell (default 50).

Priority-Flood opens edges and cells touching NoData. Flats drain to the flood parent. The entire grid is used. F is filled elevation and r is the receiver. D8 selects the steepest positive drop per distance. Ties follow clockwise order from north. m is the highest incoming order. Sources start at 1 and non-stream cells are 0.

**Original or basis** [Strahler, 1957](#ref-strahler) · **Implementation or context** [O'Callaghan & Mark, 1984](#ref-d8) · [Source](../pymorphodem/core/hydrology.py)

<a id="hand"></a>

### Height above nearest drainage (HAND)

Measures vertical separation from the first downstream stream cell j.

$$
\mathrm{HAND}_i=\max(0,F_i-F_j)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Stream threshold ≥ 1 contributing cell (default 50). Output in elevation units.

Priority-Flood opens edges and cells touching NoData. Flats drain to the flood parent. The entire grid is used. F is filled elevation and r is the receiver. D8 selects the steepest positive drop per distance. Ties follow clockwise order from north. F is filled elevation. Streams have zero height. Disconnected paths give NoData.

**Original or basis** [Nobre et al., 2011](#ref-hand) · **Implementation or context** [Barnes et al., 2014](#ref-flood) · [Source](../pymorphodem/core/hydrology.py)

<a id="ridge-height"></a>

### Height below nearest divide

Depth below the drainage network of the inverted DEM.

$$
h_{\mathrm{divide}}=\operatorname{HAND}(-z)
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. D8 contributing-cell threshold, default 50.

Zero on the inverted D8 network. Missing and disconnected cells are NoData. Uses filled elevations and a full-grid run.

**Original or basis** [Nobre et al., 2011](#ref-hand) · **Implementation or context** [Barnes et al., 2014](#ref-flood) · [Source](../pymorphodem/core/hydrology.py)

<a id="relative-slope-position"></a>

### Relative slope position (RSP)

Relative position between the D8 drainage and divide networks.

$$
\mathrm{RSP}=\frac{h_{\mathrm{valley}}}{h_{\mathrm{valley}}+h_{\mathrm{divide}}}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Identical D8 contributing-cell thresholds for HAND and inverted HAND, default 50.

D8 adaptation of relative slope position. Zero at drainage, one at divides and 0.5 when both heights vanish. Either missing height gives NoData. Full-grid calculation.

**Original or basis** [Böhner & Selige, 2006](#ref-boehnerselige) · **Implementation or context** [Nobre et al., 2011](#ref-hand) · [Source](../pymorphodem/core/hydrology.py)

<a id="twi-d8"></a>

### Topographic wetness index (D8)

Estimates relative wetness from contributing area and slope.

$$
\mathrm{TWI}=\ln\frac{a}{\max(b,10^{-6})}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. a in horizontal units. Log index.

Priority-Flood opens edges and cells touching NoData. Flats drain to the flood parent. The entire grid is used. F is filled elevation and r is the receiver. D8 selects the steepest positive drop per distance. Ties follow clockwise order from north. Specific area a = C√(dx dy) uses contributing count C including self. b is the gradient magnitude on the filled DEM.

**Original or basis** [Beven & Kirkby, 1979](#ref-twi) · **Implementation or context** [Quinn et al., 1991](#ref-quinn) · [Source](../pymorphodem/core/hydrology.py)

<a id="twi-mfd"></a>

### Topographic wetness index (MFD)

Estimates relative wetness from contributing area and slope.

$$
\mathrm{TWI}=\ln\frac{a}{\max(b,10^{-6})}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. a in horizontal units. Log index.

Priority-Flood opens edges and cells touching NoData. Flats drain to the flood parent. The entire grid is used. Freeman fractions use downhill slopes s = max(0, ΔF/d) raised to 1.1, without contour weights. Specific area a = C√(dx dy) uses contributing count C including self. b is the gradient magnitude on the filled DEM.

**Original or basis** [Beven & Kirkby, 1979](#ref-twi) · **Implementation or context** [Freeman, 1991](#ref-mfd) · [Source](../pymorphodem/core/hydrology.py)

<a id="wetness-proxy"></a>

### Wetness proxy

Highlights low gradients relative to local relief.

$$
\ln\frac{\max_W z-\min_W z+1}{\sqrt{g}+10^{-6}}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Odd square width W in pixels, including the centre.

p and q are eastward and southward derivatives of elevation z. Central differences become one-sided at edges. g = p² + q². MorphoDEM replaces specific area with local range plus one elevation unit. This unit-sensitive log index has no flow routing.

**Original or basis** [Beven & Kirkby, 1979](#ref-twi) · **Implementation or context** [Moore et al., 1991](#ref-moore) · [Source](../pymorphodem/core/terrain.py)

<a id="spi-d8"></a>

### Stream power index (D8)

Maps potential flow concentration on steep slopes.

$$
\mathrm{SPI}=\ln(\max(ab,10^{-6}))
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Log index, a in horizontal units.

Priority-Flood opens edges and cells touching NoData. Flats drain to the flood parent. The entire grid is used. F is filled elevation and r is the receiver. D8 selects the steepest positive drop per distance. Ties follow clockwise order from north. Specific area a = C√(dx dy) uses contributing count C including self. b is the gradient magnitude on the filled DEM. MorphoDEM logs the floored product.

**Original or basis** [Moore et al., 1991](#ref-moore) · **Implementation or context** [O'Callaghan & Mark, 1984](#ref-d8) · [Source](../pymorphodem/core/hydrology.py)

<a id="sti-d8"></a>

### Sediment transport index (D8)

Estimates relative sediment transport potential.

$$
\mathrm{STI}=\left(\frac{a}{22.13}\right)^{0.6}\left(\frac{b}{0.0896\sqrt{1+b^2}}\right)^{1.3}
$$

**Parameters and units.** Spacing and elevations in metres. Dimensionless.

Priority-Flood opens edges and cells touching NoData. Flats drain to the flood parent. The entire grid is used. F is filled elevation and r is the receiver. D8 selects the steepest positive drop per distance. Ties follow clockwise order from north. Specific area a = C√(dx dy) uses contributing count C including self. b is the gradient magnitude on the filled DEM.

**Original or basis** [Moore & Burch, 1986](#ref-sti) · **Implementation or context** [Moore et al., 1991](#ref-moore) · [Source](../pymorphodem/core/hydrology.py)

## Fixed Processing tools

<a id="swath-profile"></a>

#### Swath topographic profile

Summarize elevation along the axis of a metric swath.

s = cumulative segment length + axial projection; relief = max(z) − min(z).

Full width in metres. Step 0 uses the coarser pixel size. The first connected valid line is reprojected to the DEM. Each finite cell centre is assigned once to its nearest eligible segment, with ties going to the first. The UTF-8 CSV reports distance, count, quartiles, mean, range and population standard deviation for occupied bins.

[Telbisz et al., 2013](#ref-telbisz2013) · [Hergarten et al., 2014](#ref-hergarten2014)

<a id="relief-blend-rgb"></a>

#### Multi-layer relief blend RGB

Publication RGB combining local residual, sky visibility and oblique-weighted hillshade.

RGB = round(ramp(SLRM) × (0.70 + 0.30 × scaled SVF) × (1 − w + w × MDOW/255)).

Odd window 31 by default. Cool–neutral–warm palette with symmetric SLRM clip 2 elevation units. Auto clip uses max(|P2|, |P98|) and the whole grid. SVF stretch from 0.65 to 1 and shade weight 0.35. Fixed clip supports tiled processing. Output has an internal validity mask.

[Mark, 1992](#ref-mark1992) · [Zakšek et al., 2011](#ref-svf)

<a id="mstp-rgb"></a>

#### Multi-scale topographic position RGB

Three-band GeoTIFF of signed standardized topographic position.

DEV = (z − mean(z))/SD(z); byte = round(128 + 127 × clip(DEV / cutoff, −1, 1)).

RGB = broad (25,45,65), meso (9,15,21), local (3,5,7) in pixels. Each band takes the first DEV of greatest absolute magnitude. Default cutoff 2.5. Valid bytes 1–255. A missing window may be skipped inside a group. All three groups need a valid DEV.

[Lindsay et al., 2015](#ref-mstp) · [De Reu et al., 2013](#ref-dereu2013)

<a id="rrim-generator"></a>

#### RRIM classic generator

Produces native QGIS slope and differential openness for classic RRIM.

Op(z) = mean(90° − max atan(Δz/d)), D = (Op(z) − Op(−z))/2

Projected north-up DEM, matching units, vertical factor 1. Radius 10 cells, 16 directions. Missing samples are skipped. Optional displays clip slope to 0–90° and D to ±50°. Use distinct new output files.

[Chiba et al., 2008](#ref-chiba) · [Chiba et al., 2019](#ref-rrim)

<a id="rrim-rgb-composer"></a>

#### RRIM classic RGB composer

Combines aligned slope and differential openness rasters into an RGB GeoTIFF.

RGB = round(Reds(β/βmax) × clip((D − Dmin)/(Dmax − Dmin),0,1))

Slope limit and openness bounds in degrees. Linear interpolation on the nine-stop red ramp, 8 bits per channel. Input grids must match.

[Chiba et al., 2008](#ref-chiba) · [Chiba et al., 2019](#ref-rrim)

<a id="mdem-curvature"></a>

#### Curvature set (profile, plan, mean)

[Profile curvature](#curvature-profile) · [Plan curvature](#curvature-plan) · [Mean curvature](#curvature-mean)

<a id="mdem-tpi-twi"></a>

#### TPI and wetness proxy

TPI uses both windows. Wetness uses the smaller window.

[Topographic position index (TPI)](#tpi) · [Wetness proxy](#wetness-proxy)

<a id="mdem-geomorphons"></a>

#### Geomorphons, simplified (legacy)

MorphoDEM legacy model samples eight endpoints. It uses nine classes instead of the line-of-sight table.

P = count(Δz > t), N = count(Δz &lt; −t), confidence = |P − N|/8

Radius in cells, t in elevation units. In order, assign 0 for P=N=0, 1 for P≥6 and N=0, 2 for N≥6 and P=0, 3 for both ≥4, 4 for N≥4 and P≤2, 5 for P≥4 and N≤2, 6 for N>P, 7 for P>N, otherwise 8. Confidence measures imbalance.

[Jasiewicz & Stepinski, 2013](#ref-geom) · [Jasiewicz & Stepinski, 2026](#ref-grass)

<a id="mdem-geomorphons-los"></a>

#### Geomorphons, line of sight (10 forms)

Radius R in cells corresponds to W = 2R + 1.

[Geomorphons](#geomorphons) · [Geomorphon ternary pattern](#geomorphon-ternary)

<a id="mdem-suite-compute"></a>

#### Compute any method

<p>Computes one selected method on a DEM. The GeoTIFF has a metadata sidecar.</p><b>Formula</b><br>Yᵢ = fᵢ(DEM, θᵢ)<p><b>Parameters</b><br>Each method f uses its own parameters θ. Windows and tile sizes are in pixels.</p>

Method sources appear in the cards above.

<a id="mdem-suite-compute-batch"></a>

#### Compute any method on a folder of DEMs

<p>Applies the selected method to each DEM matching the folder pattern.</p><b>Formula</b><br>Yᵢ = fᵢ(DEM, θᵢ)<p><b>Parameters</b><br>Each method f uses its own parameters θ. Windows and tile sizes are in pixels.</p>

Method sources appear in the cards above.

<a id="mdem-suite-benchmark"></a>

#### Benchmark methods

<p>Times seven RRIM variants on a supplied or synthetic grid.</p><b>Formula</b><br>μ = Σtᵢ/n, σ = √(Σ(tᵢ−μ)²/n)<p><b>Parameters</b><br>Repetitions n, runtime t in ms, window and scales in pixels.</p>

Method sources appear in the cards above.

<a id="mdem-suite-benchmark-batch"></a>

#### Benchmark methods on a folder of DEMs

<p>Times seven RRIM variants for each DEM matching the folder pattern.</p><b>Formula</b><br>μ = Σtᵢ/n, σ = √(Σ(tᵢ−μ)²/n)<p><b>Parameters</b><br>Repetitions n, runtime t in ms, window and scales in pixels.</p>

Method sources appear in the cards above.

<a id="run-recipe"></a>

#### Run portable recipe

<p>Runs every JSON product on the original DEM in a fresh folder. The manifest records status and hashes. Cancellation preserves completed products.</p><b>Formula</b><br>Yᵢ = fᵢ(DEM, θᵢ)<p><b>Parameters</b><br>Each method f uses its own parameters θ. Windows and tile sizes are in pixels.</p>

Method sources appear in the cards above.

## Bibliography

<a id="ref-flood"></a>

Barnes, Richard; Lehman, Clarence; Mulla, David (2014). Priority-flood: An optimal depression-filling and watershed-labeling algorithm for digital elevation models. Computers & Geosciences, 62, 117-127. [DOI 10.1016/j.cageo.2013.04.024](<https://doi.org/10.1016/j.cageo.2013.04.024>)

<a id="ref-rich"></a>

Barnes, Richard (2017). Parallel non-divergent flow accumulation for trillion cell digital elevation models on desktops or clusters. Environmental Modelling & Software, 92, 202-212. [DOI 10.1016/j.envsoft.2017.02.022](<https://doi.org/10.1016/j.envsoft.2017.02.022>)

<a id="ref-twi"></a>

Beven, K. J.; Kirkby, M. J. (1979). A physically based, variable contributing area model of basin hydrology / Un modèle à base physique de zone d'appel variable de l'hydrologie du bassin versant. Hydrological Sciences Bulletin, 24, 43-69. [DOI 10.1080/02626667909491834](<https://doi.org/10.1080/02626667909491834>)

<a id="ref-tensor"></a>

Bigun, J.; Granlund, G.H.; Wiklund, J. (1991). Multidimensional orientation estimation with applications to texture analysis and optical flow. IEEE Transactions on Pattern Analysis and Machine Intelligence, 13, 775-790. [DOI 10.1109/34.85668](<https://doi.org/10.1109/34.85668>)

<a id="ref-bigun1987"></a>

Bigün, J.; Granlund, G. H. (1987). Optimal orientation detection of linear symmetry. Proceedings of the First IEEE International Conference on Computer Vision, 433–438. [Source](<https://www2.hh.se/staff/josef/publ/publications/bigun87london.pdf>)

<a id="ref-boehner_antonic"></a>

Böhner, J.; Antonić, O. (2009). Land-surface parameters specific to topo-climatology. Developments in Soil Science, 33, 195–226. [DOI 10.1016/S0166-2481(08)00008-1](<https://doi.org/10.1016/S0166-2481(08)00008-1>)

<a id="ref-boehner2009"></a>

Böhner, J.; Antonić, O. (2009). Land-surface parameters specific to topo-climatology. Developments in Soil Science, 33, 195–226. [DOI 10.1016/S0166-2481(08)00008-1](<https://doi.org/10.1016/S0166-2481(08)00008-1>)

<a id="ref-boehnerselige"></a>

Böhner, J.; Selige, T. (2006). Spatial prediction of soil attributes using terrain analysis and climate regionalisation. Göttinger Geographische Abhandlungen, 115, 13–28. [Source](<https://mediatum.ub.tum.de/doc/1304675/document.pdf>)

<a id="ref-chiba"></a>

Chiba, Tatsuro; Kaneta, Shin-ichi; Suzuki, Yusuke (2008). Red Relief Image Map: New Visualization Method for Three Dimensional Data. International Archives of the Photogrammetry, Remote Sensing and Spatial Information Sciences, XXXVII-B2, 1071-1076. [Source](<https://www.isprs.org/proceedings/XXXVII/congress/2_pdf/11_ThS-6/08.pdf>)

<a id="ref-rrim"></a>

Chiba, Tatsuro; Kaneta, Shin-ichi; Ohashi, Makoto (2019). Digital Terrain Representation Methods and Red Relief Image Map, A New Visualization Approach. Proceedings of the ICA, 2, 1-3. [DOI 10.5194/ica-proc-2-17-2019](<https://doi.org/10.5194/ica-proc-2-17-2019>)

<a id="ref-saga2015"></a>

Conrad, O.; Bechtel, B.; Bock, M.; Dietrich, H.; Fischer, E.; Gerlitz, L.; Wehberg, J.; Wichmann, V.; Böhner, J. (2015). System for Automated Geoscientific Analyses (SAGA) v. 2.1.4. Geoscientific Model Development, 8, 1991–2007. [DOI 10.5194/gmd-8-1991-2015](<https://doi.org/10.5194/gmd-8-1991-2015>)

<a id="ref-dereu2013"></a>

De Reu, J.; Bourgeois, J.; Bats, M.; Zwertvaegher, A.; Gelorini, V.; De Smedt, P.; Chu, W.; Antrop, M.; De Maeyer, P.; Finke, P.; Van Meirvenne, M.; Verniers, J.; Crombé, P. (2013). Application of the topographic position index to heterogeneous landscapes. Geomorphology, 186, 39–49. [DOI 10.1016/j.geomorph.2012.12.015](<https://doi.org/10.1016/j.geomorph.2012.12.015>)

<a id="ref-pca"></a>

Devereux, B.J.; Amable, G.S.; Crow, P. (2008). Visualisation of LiDAR terrain models for archaeological feature detection. Antiquity, 82, 470-479. [DOI 10.1017/s0003598x00096952](<https://doi.org/10.1017/s0003598x00096952>)

<a id="ref-dom"></a>

Doneus, Michael (2013). Openness as Visualization Technique for Interpretative Mapping of Airborne Lidar Derived Digital Terrain Models. Remote Sensing, 5, 6427-6442. [DOI 10.3390/rs5126427](<https://doi.org/10.3390/rs5126427>)

<a id="ref-dozierfrew"></a>

Dozier, J.; Frew, J. (1990). Rapid calculation of terrain parameters for radiation modeling from digital elevation data. IEEE Transactions on Geoscience and Remote Sensing, 28, 963–969. [DOI 10.1109/36.58986](<https://doi.org/10.1109/36.58986>)

<a id="ref-flor"></a>

Florinsky, Igor V. (1998). Accuracy of local topographic variables derived from digital elevation models. International Journal of Geographical Information Science, 12, 47-62. [DOI 10.1080/136588198242003](<https://doi.org/10.1080/136588198242003>)

<a id="ref-florinsky2016"></a>

Florinsky, I. V. (2016). Digital Terrain Analysis in Soil Science and Geology. Academic Press, 2nd ed.. [Source](<https://shop.elsevier.com/books/digital-terrain-analysis-in-soil-science-and-geology/unknown/978-0-12-804632-6>)

<a id="ref-mfd"></a>

Freeman, T.Graham (1991). Calculating catchment area with divergent flow based on a regular grid. Computers & Geosciences, 17, 413-422. [DOI 10.1016/0098-3004(91)90048-i](<https://doi.org/10.1016/0098-3004(91)90048-i>)

<a id="ref-rough"></a>

Grohmann, Carlos Henrique; Smith, Mike J.; Riccomini, Claudio (2011). Multiscale Analysis of Topographic Surface Roughness in the Midland Valley, Scotland. IEEE Transactions on Geoscience and Remote Sensing, 49, 1200-1213. [DOI 10.1109/tgrs.2010.2053546](<https://doi.org/10.1109/tgrs.2010.2053546>)

<a id="ref-hergarten2014"></a>

Hergarten, S.; Robl, J.; Stüwe, K. (2014). Extracting topographic swath profiles across curved geomorphic features. Earth Surface Dynamics, 2, 97–104. [DOI 10.5194/esurf-2-97-2014](<https://doi.org/10.5194/esurf-2-97-2014>)

<a id="ref-hesse"></a>

Hesse, Ralf (2010). LiDAR-derived Local Relief Models – a new tool for archaeological prospection. Archaeological Prospection, 17, 67-72. [DOI 10.1002/arp.374](<https://doi.org/10.1002/arp.374>)

<a id="ref-livt"></a>

Hesse, Ralf (2016). Visualisierung hochauflösender Digitaler Geländemodelle mit LiVT. 3D-Anwendungen in der Archäologie. Berlin Studies of the Ancient World, Edition Topoi, 34, 109-128. [DOI 10.17171/3-34-7](<https://doi.org/10.17171/3-34-7>)

<a id="ref-horn"></a>

Horn, B.K.P. (1981). Hill shading and the reflectance map. Proceedings of the IEEE, 69, 14-47. [DOI 10.1109/proc.1981.11918](<https://doi.org/10.1109/proc.1981.11918>)

<a id="ref-iwahashi"></a>

Iwahashi, J.; Pike, R. J. (2007). Automated classifications of topography from DEMs by an unsupervised nested-means algorithm and a three-part geometric signature. Geomorphology, 86, 409–440. [DOI 10.1016/j.geomorph.2006.09.012](<https://doi.org/10.1016/j.geomorph.2006.09.012>)

<a id="ref-geom"></a>

Jasiewicz, Jarosław; Stepinski, Tomasz F. (2013). Geomorphons — a pattern recognition approach to classification and mapping of landforms. Geomorphology, 182, 147-156. [DOI 10.1016/j.geomorph.2012.11.005](<https://doi.org/10.1016/j.geomorph.2012.11.005>)

<a id="ref-grass"></a>

Jasiewicz, Jarek; Stepinski, Tomek (2026). r.geomorphon. GRASS 8.6 Documentation. [Source](<https://grass.osgeo.org/grass-stable/manuals/r.geomorphon.html>)

<a id="ref-jenness2004"></a>

Jenness, J. S. (2004). Calculating landscape surface area from digital elevation models. Wildlife Society Bulletin, 32, 829–839. [DOI 10.2193/0091-7648(2004)032[0829:CLSAFD]2.0.CO;2](<https://doi.org/10.2193/0091-7648(2004)032[0829:CLSAFD]2.0.CO;2>)

<a id="ref-kennelly2006"></a>

Kennelly, P. J.; Stewart, A. J. (2006). A uniform sky illumination model to enhance shading of terrain and urban areas. Cartography and Geographic Information Science, 33, 21–36. [DOI 10.1559/152304006777323118](<https://doi.org/10.1559/152304006777323118>)

<a id="ref-kennelly2008"></a>

Kennelly, P. J. (2008). Terrain maps displaying hill-shading with curvature. Geomorphology, 102, 567–577. [DOI 10.1016/j.geomorph.2008.05.046](<https://doi.org/10.1016/j.geomorph.2008.05.046>)

<a id="ref-guide"></a>

Kokalj, Žiga; Hesse, Ralf (2017). Airborne laser scanning raster data visualization. A Guide to Good Practice. ZRC SAZU, ISBN 978-961-05-0012-4, 14, 90 pp.. [DOI 10.3986/9789612549848](<https://doi.org/10.3986/9789612549848>)

<a id="ref-vat"></a>

Kokalj, Žiga; Somrak, Maja (2019). Why Not a Single Image? Combining Visualizations to Facilitate Fieldwork and On-Screen Mapping. Remote Sensing, 11, 747. [DOI 10.3390/rs11070747](<https://doi.org/10.3390/rs11070747>)

<a id="ref-sara"></a>

Köthe, R.; Lehmeier, F. (1996). SARA – System zur Automatischen Relief-Analyse. University of Göttingen, manual (2nd ed.), as cited by SAGA. [Source](<https://saga-gis.sourceforge.io/saga_tool_doc/9.10.0/ta_morphometry_1.html>)

<a id="ref-mstp"></a>

Lindsay, J.B.; Cockburn, J.M.H.; Russell, H.A.J. (2015). An integral image approach to performing multi-scale topographic position analysis. Geomorphology, 245, 51-61. [DOI 10.1016/j.geomorph.2015.05.025](<https://doi.org/10.1016/j.geomorph.2015.05.025>)

<a id="ref-mark1992"></a>

Mark, R. K. (1992). Multidirectional, oblique-weighted, shaded-relief image of the Island of Hawaii. U.S. Geological Survey Open-File Report, 92-422. [Source](<https://pubs.usgs.gov/of/1992/of92-422/>)

<a id="ref-sti"></a>

Moore, Ian D.; Burch, Gordon J. (1986). Physical Basis of the Length‐slope Factor in the Universal Soil Loss Equation. Soil Science Society of America Journal, 50, 1294-1298. [DOI 10.2136/sssaj1986.03615995005000050042x](<https://doi.org/10.2136/sssaj1986.03615995005000050042x>)

<a id="ref-moore"></a>

Moore, I. D.; Grayson, R. B.; Ladson, A. R. (1991). Digital terrain modelling: A review of hydrological, geomorphological, and biological applications. Hydrological Processes, 5, 3-30. [DOI 10.1002/hyp.3360050103](<https://doi.org/10.1002/hyp.3360050103>)

<a id="ref-hand"></a>

Nobre, A.D.; Cuartas, L.A.; Hodnett, M.; Rennó, C.D.; Rodrigues, G.; Silveira, A.; Waterloo, M.; Saleska, S. (2011). Height Above the Nearest Drainage – a hydrologically relevant new terrain model. Journal of Hydrology, 404, 13-29. [DOI 10.1016/j.jhydrol.2011.03.051](<https://doi.org/10.1016/j.jhydrol.2011.03.051>)

<a id="ref-d8"></a>

O'Callaghan, John F.; Mark, David M. (1984). The extraction of drainage networks from digital elevation data. Computer Vision, Graphics, and Image Processing, 28, 323-344. [DOI 10.1016/s0734-189x(84)80011-0](<https://doi.org/10.1016/s0734-189x(84)80011-0>)

<a id="ref-msrm"></a>

Orengo, Hector A.; Petrie, Cameron A. (2018). Multi‐scale relief model (MSRM): a new algorithm for the visualization of subtle topographic change of variable size in digital elevation models. Earth Surface Processes and Landforms, 43, 1361-1369. [DOI 10.1002/esp.4317](<https://doi.org/10.1002/esp.4317>)

<a id="ref-passalacqua2010"></a>

Passalacqua, P.; Do Trung, T.; Foufoula-Georgiou, E.; Sapiro, G.; Dietrich, W. E. (2010). A geometric framework for channel network extraction from lidar: Nonlinear diffusion and geodesic paths. Journal of Geophysical Research: Earth Surface, 115, F01002. [DOI 10.1029/2009JF001254](<https://doi.org/10.1029/2009JF001254>)

<a id="ref-perona_malik"></a>

Perona, P.; Malik, J. (1990). Scale-space and edge detection using anisotropic diffusion. IEEE Transactions on Pattern Analysis and Machine Intelligence, 12, 629–639. [DOI 10.1109/34.56205](<https://doi.org/10.1109/34.56205>)

<a id="ref-pike1971"></a>

Pike, R. J.; Wilson, S. E. (1971). Elevation-relief ratio, hypsometric integral, and geomorphic area-altitude analysis. Geological Society of America Bulletin, 82, 1079–1084. [DOI 10.1130/0016-7606(1971)82[1079:ERHIAG]2.0.CO;2](<https://doi.org/10.1130/0016-7606(1971)82[1079:ERHIAG]2.0.CO;2>)

<a id="ref-quinn"></a>

Quinn, P.; Beven, K.; Chevallier, P.; Planchon, O. (1991). The prediction of hillslope flow paths for distributed hydrological modelling using digital terrain models. Hydrological Processes, 5, 59-79. [DOI 10.1002/hyp.3360050106](<https://doi.org/10.1002/hyp.3360050106>)

<a id="ref-riley"></a>

Riley, Shawn J.; DeGloria, Stephen D.; Elliot, Robert (1999). A Terrain Ruggedness Index That Quantifies Topographic Heterogeneity. Intermountain Journal of Sciences, 5, 23-27. [Source](<https://arc.lib.montana.edu/ojs/index.php/IJS/article/view/2914>)

<a id="ref-vrm"></a>

Sappington, J. Mark; Longshore, Kathleen M.; Thompson, Daniel B. (2007). Quantifying Landscape Ruggedness for Animal Habitat Analysis: A Case Study Using Bighorn Sheep in the Mojave Desert. The Journal of Wildlife Management, 71, 1419-1426. [DOI 10.2193/2005-723](<https://doi.org/10.2193/2005-723>)

<a id="ref-strahler1952"></a>

Strahler, A. N. (1952). Hypsometric (area-altitude) analysis of erosional topography. Geological Society of America Bulletin, 63, 1117–1142. [DOI 10.1130/0016-7606(1952)63[1117:HAAGOE]2.0.CO;2](<https://doi.org/10.1130/0016-7606(1952)63[1117:HAAGOE]2.0.CO;2>)

<a id="ref-strahler"></a>

Strahler, Arthur N. (1957). Quantitative analysis of watershed geomorphology. Eos, Transactions American Geophysical Union, 38, 913-920. [DOI 10.1029/tr038i006p00913](<https://doi.org/10.1029/tr038i006p00913>)

<a id="ref-telbisz2013"></a>

Telbisz, T.; Kovács, G.; Székely, B.; Szabó, J. (2013). Topographic swath profile analysis: a generalization and sensitivity evaluation of a digital terrain analysis tool. Zeitschrift für Geomorphologie, 57, 485–513. [DOI 10.1127/0372-8854/2013/0110](<https://doi.org/10.1127/0372-8854/2013/0110>)

<a id="ref-wang"></a>

Wang, L.; Liu, H. (2006). An efficient method for identifying and filling surface depressions in digital elevation models for hydrologic analysis and modelling. International Journal of Geographical Information Science, 20, 193-213. [DOI 10.1080/13658810500433453](<https://doi.org/10.1080/13658810500433453>)

<a id="ref-weiss"></a>

Weiss, Andrew D. (2001). Topographic Position and Landforms Analysis. ESRI User Conference, San Diego (poster). [Source](<https://www.jennessent.com/downloads/TPI-poster-TNC_18x22.pdf>)

<a id="ref-wilson"></a>

Wilson, Margaret F. J.; O’Connell, Brian; Brown, Colin; Guinan, Janine C.; Grehan, Anthony J. (2007). Multiscale Terrain Analysis of Multibeam Bathymetry Data for Habitat Mapping on the Continental Slope. Marine Geodesy, 30, 3-35. [DOI 10.1080/01490410701295962](<https://doi.org/10.1080/01490410701295962>)

<a id="ref-wood1996"></a>

Wood, J. D. (1996). The geomorphological characterisation of digital elevation models. PhD thesis, University of Leicester. [Source](<https://www.staff.city.ac.uk/~jwo/landserf/landserf180/thesis/>)

<a id="ref-yoko"></a>

Yokoyama, Ryuzo; Shirasawa, Michio; Pike, Richard J. (2002). Visualizing Topography by Openness: A New Application of Image Processing to Digital Elevation Models. Photogrammetric Engineering & Remote Sensing, 68, 257-265. [Source](<https://gbank.gsj.jp/ld/resource/geolis/200201001>)

<a id="ref-svf"></a>

Zakšek, Klemen; Oštir, Kristof; Kokalj, Žiga (2011). Sky-View Factor as a Relief Visualization Technique. Remote Sensing, 3, 398-415. [DOI 10.3390/rs3020398](<https://doi.org/10.3390/rs3020398>)

<a id="ref-zt"></a>

Zevenbergen, Lyle W.; Thorne, Colin R. (1987). Quantitative analysis of land surface topography. Earth Surface Processes and Landforms, 12, 47-56. [DOI 10.1002/esp.3290120107](<https://doi.org/10.1002/esp.3290120107>)
