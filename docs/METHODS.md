# MorphoDEM terrain methods

[Español](METHODS.es.md)

The seven Workbench groups below contain 53 methods. Processing also includes **Batch, recipes and benchmarks** for runs, recipes and timing.

Each card describes the [Python implementation](../pymorphodem/api.py). The first source identifies the original method or its basis. The second provides an implementation, a review or a related component. The stated formulas and conventions determine the MorphoDEM result.

Here z is elevation, d is horizontal distance and L denotes length. Raster axes increase east and south. Physical calculations use a projected grid with compatible horizontal and vertical units. The API rounds even window widths up to the next odd integer. Defaults may differ across interfaces.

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

Central 3×3 differences with linear edge extension. r = zₓₓ, s = zₓᵧ, t = zᵧᵧ. g = p² + q² with p = zₓ east and q = zᵧ south. Returns zero for finite g < 10⁻¹² on valid stencils.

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

<a id="surface-area-ratio"></a>

### Surface area ratio

Estimates surface area per unit of horizontal area.

$$
A_s/A_h=\sqrt{1+g}
$$

**Parameters and units.** Cell spacing dx, dy in elevation units. Dimensionless.

p and q are eastward and southward derivatives of elevation z. Central differences become one-sided at edges. g = p² + q². Local tangent plane approximation.

**Original or basis** [Wilson et al., 2007](#ref-wilson) · **Implementation or context** [Grohmann et al., 2011](#ref-rough) · [Source](../pymorphodem/core/terrain.py)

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

<a id="ref-chiba"></a>

Chiba, Tatsuro; Kaneta, Shin-ichi; Suzuki, Yusuke (2008). Red Relief Image Map: New Visualization Method for Three Dimensional Data. International Archives of the Photogrammetry, Remote Sensing and Spatial Information Sciences, XXXVII-B2, 1071-1076. [Source](<https://www.isprs.org/proceedings/XXXVII/congress/2_pdf/11_ThS-6/08.pdf>)

<a id="ref-rrim"></a>

Chiba, Tatsuro; Kaneta, Shin-ichi; Ohashi, Makoto (2019). Digital Terrain Representation Methods and Red Relief Image Map, A New Visualization Approach. Proceedings of the ICA, 2, 1-3. [DOI 10.5194/ica-proc-2-17-2019](<https://doi.org/10.5194/ica-proc-2-17-2019>)

<a id="ref-pca"></a>

Devereux, B.J.; Amable, G.S.; Crow, P. (2008). Visualisation of LiDAR terrain models for archaeological feature detection. Antiquity, 82, 470-479. [DOI 10.1017/s0003598x00096952](<https://doi.org/10.1017/s0003598x00096952>)

<a id="ref-dom"></a>

Doneus, Michael (2013). Openness as Visualization Technique for Interpretative Mapping of Airborne Lidar Derived Digital Terrain Models. Remote Sensing, 5, 6427-6442. [DOI 10.3390/rs5126427](<https://doi.org/10.3390/rs5126427>)

<a id="ref-flor"></a>

Florinsky, Igor V. (1998). Accuracy of local topographic variables derived from digital elevation models. International Journal of Geographical Information Science, 12, 47-62. [DOI 10.1080/136588198242003](<https://doi.org/10.1080/136588198242003>)

<a id="ref-mfd"></a>

Freeman, T.Graham (1991). Calculating catchment area with divergent flow based on a regular grid. Computers & Geosciences, 17, 413-422. [DOI 10.1016/0098-3004(91)90048-i](<https://doi.org/10.1016/0098-3004(91)90048-i>)

<a id="ref-rough"></a>

Grohmann, Carlos Henrique; Smith, Mike J.; Riccomini, Claudio (2011). Multiscale Analysis of Topographic Surface Roughness in the Midland Valley, Scotland. IEEE Transactions on Geoscience and Remote Sensing, 49, 1200-1213. [DOI 10.1109/tgrs.2010.2053546](<https://doi.org/10.1109/tgrs.2010.2053546>)

<a id="ref-hesse"></a>

Hesse, Ralf (2010). LiDAR-derived Local Relief Models – a new tool for archaeological prospection. Archaeological Prospection, 17, 67-72. [DOI 10.1002/arp.374](<https://doi.org/10.1002/arp.374>)

<a id="ref-livt"></a>

Hesse, Ralf (2016). Visualisierung hochauflösender Digitaler Geländemodelle mit LiVT. 3D-Anwendungen in der Archäologie. Berlin Studies of the Ancient World, Edition Topoi, 34, 109-128. [DOI 10.17171/3-34-7](<https://doi.org/10.17171/3-34-7>)

<a id="ref-horn"></a>

Horn, B.K.P. (1981). Hill shading and the reflectance map. Proceedings of the IEEE, 69, 14-47. [DOI 10.1109/proc.1981.11918](<https://doi.org/10.1109/proc.1981.11918>)

<a id="ref-geom"></a>

Jasiewicz, Jarosław; Stepinski, Tomasz F. (2013). Geomorphons — a pattern recognition approach to classification and mapping of landforms. Geomorphology, 182, 147-156. [DOI 10.1016/j.geomorph.2012.11.005](<https://doi.org/10.1016/j.geomorph.2012.11.005>)

<a id="ref-grass"></a>

Jasiewicz, Jarek; Stepinski, Tomek (2026). r.geomorphon. GRASS 8.6 Documentation. [Source](<https://grass.osgeo.org/grass-stable/manuals/r.geomorphon.html>)

<a id="ref-guide"></a>

Kokalj, Žiga; Hesse, Ralf (2017). Airborne laser scanning raster data visualization. A Guide to Good Practice. ZRC SAZU, ISBN 978-961-05-0012-4, 14, 90 pp.. [DOI 10.3986/9789612549848](<https://doi.org/10.3986/9789612549848>)

<a id="ref-vat"></a>

Kokalj, Žiga; Somrak, Maja (2019). Why Not a Single Image? Combining Visualizations to Facilitate Fieldwork and On-Screen Mapping. Remote Sensing, 11, 747. [DOI 10.3390/rs11070747](<https://doi.org/10.3390/rs11070747>)

<a id="ref-mstp"></a>

Lindsay, J.B.; Cockburn, J.M.H.; Russell, H.A.J. (2015). An integral image approach to performing multi-scale topographic position analysis. Geomorphology, 245, 51-61. [DOI 10.1016/j.geomorph.2015.05.025](<https://doi.org/10.1016/j.geomorph.2015.05.025>)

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

<a id="ref-quinn"></a>

Quinn, P.; Beven, K.; Chevallier, P.; Planchon, O. (1991). The prediction of hillslope flow paths for distributed hydrological modelling using digital terrain models. Hydrological Processes, 5, 59-79. [DOI 10.1002/hyp.3360050106](<https://doi.org/10.1002/hyp.3360050106>)

<a id="ref-riley"></a>

Riley, Shawn J.; DeGloria, Stephen D.; Elliot, Robert (1999). A Terrain Ruggedness Index That Quantifies Topographic Heterogeneity. Intermountain Journal of Sciences, 5, 23-27. [Source](<https://arc.lib.montana.edu/ojs/index.php/IJS/article/view/2914>)

<a id="ref-vrm"></a>

Sappington, J. Mark; Longshore, Kathleen M.; Thompson, Daniel B. (2007). Quantifying Landscape Ruggedness for Animal Habitat Analysis: A Case Study Using Bighorn Sheep in the Mojave Desert. The Journal of Wildlife Management, 71, 1419-1426. [DOI 10.2193/2005-723](<https://doi.org/10.2193/2005-723>)

<a id="ref-strahler"></a>

Strahler, Arthur N. (1957). Quantitative analysis of watershed geomorphology. Eos, Transactions American Geophysical Union, 38, 913-920. [DOI 10.1029/tr038i006p00913](<https://doi.org/10.1029/tr038i006p00913>)

<a id="ref-wang"></a>

Wang, L.; Liu, H. (2006). An efficient method for identifying and filling surface depressions in digital elevation models for hydrologic analysis and modelling. International Journal of Geographical Information Science, 20, 193-213. [DOI 10.1080/13658810500433453](<https://doi.org/10.1080/13658810500433453>)

<a id="ref-weiss"></a>

Weiss, Andrew D. (2001). Topographic Position and Landforms Analysis. ESRI User Conference, San Diego (poster). [Source](<https://www.jennessent.com/downloads/TPI-poster-TNC_18x22.pdf>)

<a id="ref-wilson"></a>

Wilson, Margaret F. J.; O’Connell, Brian; Brown, Colin; Guinan, Janine C.; Grehan, Anthony J. (2007). Multiscale Terrain Analysis of Multibeam Bathymetry Data for Habitat Mapping on the Continental Slope. Marine Geodesy, 30, 3-35. [DOI 10.1080/01490410701295962](<https://doi.org/10.1080/01490410701295962>)

<a id="ref-yoko"></a>

Yokoyama, Ryuzo; Shirasawa, Michio; Pike, Richard J. (2002). Visualizing Topography by Openness: A New Application of Image Processing to Digital Elevation Models. Photogrammetric Engineering & Remote Sensing, 68, 257-265. [Source](<https://gbank.gsj.jp/ld/resource/geolis/200201001>)

<a id="ref-svf"></a>

Zakšek, Klemen; Oštir, Kristof; Kokalj, Žiga (2011). Sky-View Factor as a Relief Visualization Technique. Remote Sensing, 3, 398-415. [DOI 10.3390/rs3020398](<https://doi.org/10.3390/rs3020398>)

<a id="ref-zt"></a>

Zevenbergen, Lyle W.; Thorne, Colin R. (1987). Quantitative analysis of land surface topography. Earth Surface Processes and Landforms, 12, 47-56. [DOI 10.1002/esp.3290120107](<https://doi.org/10.1002/esp.3290120107>)
