# Métodos de terreno de MorphoDEM

[English](METHODS.md)

Los siete grupos del panel reúnen 53 métodos. Processing incluye además **Batch, recipes and benchmarks** para ejecuciones, recetas y tiempos.

Cada ficha describe la [implementación en Python](../pymorphodem/api.py). La primera fuente identifica el método original o su base. La segunda aporta una implementación, revisión o componente relacionado. Las fórmulas y convenciones indicadas determinan el resultado de MorphoDEM.

z es la cota, d la distancia horizontal y L una longitud. Los ejes del ráster crecen hacia el este y el sur. Los cálculos físicos usan una malla proyectada con unidades horizontales y verticales compatibles. La API eleva los anchos pares de ventana al siguiente impar. Los valores iniciales pueden variar entre interfaces.

[Relief visualization](#group-1) · [Red relief image map (RRIM)](#group-2) · [Slope and aspect](#group-3) · [Curvature](#group-4) · [Topographic position and roughness](#group-5) · [Landforms](#group-6) · [Hydrology](#group-7)

<a id="group-1"></a>

## Relief visualization

<a id="hillshade"></a>

### Hillshade

Simula iluminación direccional para revelar escarpes.

$$
H=255\max(0,\sin h\cos\beta+\cos h\sin\beta\cos(a-A))
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Primer acimut en grados (API 0°, Processing 45°), h = 45°, factor vertical 1.

H es el sombreado con acimut a, altura solar h, orientación A y pendiente β tras escalar la vertical. Se limita a 0 y 255. Las diferencias centrales sustituyen al esquema ponderado de Horn.

**Origen o base** [Horn, 1981](#ref-horn) · **Implementación o contexto** [Kokalj & Hesse, 2017](#ref-guide) · [Código](../pymorphodem/core/terrain.py)

<a id="multidirectional-hillshade"></a>

### Multidirectional hillshade

Reduce el sesgo de iluminación al promediar ocho vistas.

$$
\frac18\sum_{i=0}^7H(45^\circ i)
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. h = 45°, factor vertical 1, rango 0–255.

H es el sombreado con acimut a, altura solar h, orientación A y pendiente β tras escalar la vertical. Se limita a 0 y 255.

**Origen o base** [Horn, 1981](#ref-horn) · **Implementación o contexto** [Kokalj & Hesse, 2017](#ref-guide) · [Código](../pymorphodem/core/terrain.py)

<a id="hillshade-pca"></a>

### Hillshade PCA

Extrae la variación dominante de los sombreados direccionales.

$$
X_{ij}=H_{ij}-\bar H_j,\quad X=U\Sigma V^\top,\quad P=\frac{Xv_1-\min(Xv_1)}{\max(Xv_1)-\min(Xv_1)}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. N ≥ 2 luces equidistantes, altura (°), factor vertical. Salida 0–1.

Se centra cada banda sobre píxeles válidos comunes. PC1 se orienta hacia el sombreado medio. Si la correlación es nula, la carga de mayor magnitud queda positiva. Las escenas constantes dan NoData. Se usa toda la malla.

**Origen o base** [Devereux et al., 2008](#ref-pca) · **Implementación o contexto** [Kokalj & Hesse, 2017](#ref-guide) · [Código](../pymorphodem/core/rvt.py)

<a id="sky-view-factor"></a>

### Sky-view factor

Estima el cielo visible para distinguir terreno encajado.

$$
V=\frac1{16}\sum_i[1-\sin(\max(h_i,0))]
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Radio floor(W/2) píxeles, 16 direcciones. Adimensional.

hᵢ = máx atan(Δz/d) en cada rayo redondeado a distancia física d. Se replican los bordes y NoData corta el rayo.

**Origen o base** [Zakšek et al., 2011](#ref-svf) · **Implementación o contexto** [Kokalj & Hesse, 2017](#ref-guide) · [Código](../pymorphodem/core/terrain.py)

<a id="anisotropic-svf"></a>

### Anisotropic sky-view factor

Realza la visibilidad a lo largo de un eje elegido.

$$
w_i=\cos^2(\theta_i-a),\quad V=\frac{\sum_i w_i[1-\sin(\max(h_i,0))]}{\sum_i w_i}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Radio floor(W/2) píxeles, N ≥ 4 rayos, acimut a (°). Salida 0–1.

hᵢ = máx atan(Δz/d) en cada rayo redondeado a distancia física d. Se replican los bordes y NoData corta el rayo. MorphoDEM pondera simétricamente los horizontes válidos respecto al eje. Un peso total nulo da NoData.

**Origen o base** [Zakšek et al., 2011](#ref-svf) · **Implementación o contexto** [Kokalj & Hesse, 2017](#ref-guide) · [Código](../pymorphodem/core/rvt.py)

<a id="positive-openness"></a>

### Positive openness

Resalta crestas expuestas con ángulos de cielo amplios.

$$
O^+(z)=90^\circ-\frac1{16}\sum_i h_i(z)
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Radio floor(W/2) píxeles, 16 direcciones.

hᵢ = máx atan(Δz/d) en cada rayo redondeado a distancia física d. Se replican los bordes y NoData corta el rayo.

**Origen o base** [Yokoyama et al., 2002](#ref-yoko) · **Implementación o contexto** [Doneus, 2013](#ref-dom) · [Código](../pymorphodem/core/terrain.py)

<a id="negative-openness"></a>

### Negative openness

Resalta valles encajados al invertir la superficie.

$$
O^-(z)=90^\circ-\frac1{16}\sum_i h_i(-z)
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Radio floor(W/2) píxeles, 16 direcciones.

hᵢ = máx atan(Δz/d) en cada rayo redondeado a distancia física d. Se replican los bordes y NoData corta el rayo.

**Origen o base** [Yokoyama et al., 2002](#ref-yoko) · **Implementación o contexto** [Doneus, 2013](#ref-dom) · [Código](../pymorphodem/core/terrain.py)

<a id="openness-difference"></a>

### Openness difference

Separa relieve convexo y cóncavo sin iluminación.

$$
D=\frac{O^+(z)-O^+(-z)}2
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Radio floor(W/2) píxeles, 16 direcciones.

hᵢ = máx atan(Δz/d) en cada rayo redondeado a distancia física d. Se replican los bordes y NoData corta el rayo. MorphoDEM combina la apertura sobre z y −z en grados.

**Origen o base** [Yokoyama et al., 2002](#ref-yoko) · **Implementación o contexto** [Chiba et al., 2008](#ref-chiba) · [Código](../pymorphodem/core/terrain.py)

<a id="local-dominance"></a>

### Local dominance

Mide si el terreno circundante asciende o desciende desde el centro.

$$
D=\frac{180}{n\pi}\sum_i\operatorname{atan2}(z_i-z,d_i)
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Radios interior y exterior en píxeles, número de rayos, resultado en grados.

MorphoDEM omite la altura del observador y promedia ángulos con signo en posiciones distintas por rayo dentro del anillo inclusivo. Bordes y vacíos interrumpen el muestreo. Los valores positivos indican un entorno más alto.

**Origen o base** [Hesse, 2016](#ref-livt) · **Implementación o contexto** [Kokalj & Hesse, 2017](#ref-guide) · [Código](../pymorphodem/core/rvt.py)

<a id="slrm"></a>

### Simple local relief model (SLRM)

Elimina una tendencia suave para revelar pequeñas anomalías de cota.

$$
S=z-\frac{\sum_i w_i z_i}{\sum_i w_i},\quad w_i=e^{-d_i^2/(2\sigma^2)}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Ancho cuadrado impar W en píxeles, con el centro incluido. Resultado en unidades de elevación. R = floor(W/2) mín(dx,dy), σ = R/2.

MorphoDEM usa muestras válidas en un disco de radio R y omite la reconstrucción de la tendencia.

**Origen o base** [Hesse, 2010](#ref-hesse) · **Implementación o contexto** [Kokalj & Hesse, 2017](#ref-guide) · [Código](../pymorphodem/core/local_models.py)

<a id="lrm-hesse"></a>

### Local relief model (Hesse)

Reconstruye la cota de fondo para aislar movimientos de tierra locales.

$$
L=z-\frac{\sum_i z_i/d_i^2}{\sum_i 1/d_i^2}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Ancho cuadrado impar W en píxeles, con el centro incluido. Resultado en unidades de elevación. R = floor(W/2) mín(dx,dy), σ = R/2.

MorphoDEM interpola cotas del MDE en cruces lineales por cero del residuo SLRM en aristas horizontales y verticales. Los ceros exactos se conservan. Sin puntos de apoyo dentro de R se mantiene SLRM.

**Origen o base** [Hesse, 2010](#ref-hesse) · **Implementación o contexto** [Kokalj & Hesse, 2017](#ref-guide) · [Código](../pymorphodem/core/local_models.py)

<a id="msrm"></a>

### Multi-scale relief model (MSRM)

Combina relieve residual a varios tamaños de rasgo.

$$
M=\frac1n\sum_{W}(z-\mu_W)
$$

**Parámetros y unidades.** Anchos impares ≥ 3 píxeles (por defecto 5, 11, 21). Resultado en unidades de elevación.

Se replican los bordes. Un dato ausente invalida la ventana. MorphoDEM promedia residuos respecto a la media de cada ventana cuadrada en lugar de restar suavizados sucesivos.

**Origen o base** [Orengo & Petrie, 2018](#ref-msrm) · **Implementación o contexto** [Kokalj & Hesse, 2017](#ref-guide) · [Código](../pymorphodem/core/rvt.py)

<a id="mstp"></a>

### Multi-scale topographic position (MSTP)

Conserva la posición topográfica con signo de mayor magnitud entre escalas.

$$
M=\mathrm{DEV}_{k},\quad k=\min\arg\max_i|\mathrm{DEV}_{W_i}|
$$

**Parámetros y unidades.** Exactamente tres escalas. Anchos impares ≥ 3 píxeles (por defecto 5, 11, 21). Adimensional.

MorphoDEM selecciona una banda DEV con signo. En empates prevalece la primera escala válida. Sin escalas válidas se devuelve NoData.

**Origen o base** [Weiss, 2001](#ref-weiss) · **Implementación o contexto** [Lindsay et al., 2015](#ref-mstp) · [Código](../pymorphodem/core/local_models.py)

<a id="vat"></a>

### Visualization for archaeological topography (VAT)

Combina sombreado y exposición al cielo para la inspección arqueológica.

$$
V=\frac14\left(\frac H{255}+1-\frac{\beta}{90^\circ}+\frac{O^+}{180^\circ}+\mathrm{SVF}\right)
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Radio floor(W/2) píxeles, N ≥ 4 rayos, acimut a (°). Salida 0–1. Altura solar (°), factor vertical.

MorphoDEM promedia cuatro componentes en gris con pesos iguales. El factor vertical solo afecta al sombreado H. La pendiente β usa cotas originales. Ambos términos de cielo requieren todos los rayos.

**Origen o base** [Kokalj & Somrak, 2019](#ref-vat) · **Implementación o contexto** [Zakšek et al., 2011](#ref-svf) · [Código](../pymorphodem/core/rvt.py)

<a id="group-2"></a>

## Red relief image map (RRIM)

<a id="rrim-baseline"></a>

### RRIM baseline

Combina rango local y pendiente para resaltar terreno escarpado.

$$
B_W=0.6N(\max_W z-\min_W z)+0.4N(\beta)
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Ancho cuadrado impar W en píxeles, con el centro incluido.

Composición escalar experimental de MorphoDEM. El RRIM clásico usa pendiente y apertura diferencial. N(x) = (x − mín)/(máx − mín) usa extremos globales válidos y convierte las constantes en cero. B = 0.6 N(rango local) + 0.4 N(pendiente en grados).

**Origen o base** [Chiba et al., 2008](#ref-chiba) · **Implementación o contexto** [Chiba et al., 2019](#ref-rrim) · [Código](../pymorphodem/core/rrim.py)

<a id="rrim-multiscale"></a>

### RRIM multiscale

Promedia el contraste del relieve a distintas escalas.

$$
\frac1n\sum_W B_W
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Anchos de escala en píxeles (API 5, 15, 45).

Composición escalar experimental de MorphoDEM. El RRIM clásico usa pendiente y apertura diferencial. N(x) = (x − mín)/(máx − mín) usa extremos globales válidos y convierte las constantes en cero. B = 0.6 N(rango local) + 0.4 N(pendiente en grados).

**Origen o base** [Chiba et al., 2008](#ref-chiba) · **Implementación o contexto** [Chiba et al., 2019](#ref-rrim) · [Código](../pymorphodem/core/rrim.py)

<a id="rrim-anisotropic"></a>

### RRIM anisotropic

Resalta gradientes en los ejes seleccionados.

$$
A_W=(1-w)B_W+wD
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Ancho cuadrado impar W en píxeles, con el centro incluido. Ángulos a en grados desde el este hacia las filas crecientes. Peso direccional 0 ≤ w ≤ 1.

Composición escalar experimental de MorphoDEM. El RRIM clásico usa pendiente y apertura diferencial. N(x) = (x − mín)/(máx − mín) usa extremos globales válidos y convierte las constantes en cero. B = 0.6 N(rango local) + 0.4 N(pendiente en grados). D = N(máxₐ |p cos a + q sin a|), cero sin ángulos. p y q son derivadas de la cota z hacia el este y el sur. Se usan diferencias centrales y unilaterales en los bordes. g = p² + q².

**Origen o base** [Chiba et al., 2008](#ref-chiba) · **Implementación o contexto** [Chiba et al., 2019](#ref-rrim) · [Código](../pymorphodem/core/rrim.py)

<a id="rrim-anisotropic-multiscale"></a>

### RRIM anisotropic multiscale

Resalta gradientes en los ejes seleccionados.

$$
\frac1n\sum_W[(1-w)B_W+wD]
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Anchos de escala en píxeles (API 5, 15, 45). Ángulos a en grados desde el este hacia las filas crecientes. Peso direccional 0 ≤ w ≤ 1.

Composición escalar experimental de MorphoDEM. El RRIM clásico usa pendiente y apertura diferencial. N(x) = (x − mín)/(máx − mín) usa extremos globales válidos y convierte las constantes en cero. B = 0.6 N(rango local) + 0.4 N(pendiente en grados). D = N(máxₐ |p cos a + q sin a|), cero sin ángulos. p y q son derivadas de la cota z hacia el este y el sur. Se usan diferencias centrales y unilaterales en los bordes. g = p² + q². La media aritmética combina todas las escalas.

**Origen o base** [Chiba et al., 2008](#ref-chiba) · **Implementación o contexto** [Chiba et al., 2019](#ref-rrim) · [Código](../pymorphodem/core/rrim.py)

<a id="rrim-structural"></a>

### RRIM structural

Detecta gradientes alineados mediante la coherencia del tensor.

$$
T_W=N(C_W\max_a|\cos(\phi_W-a)|)
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Ancho cuadrado impar W en píxeles, con el centro incluido. Ángulos a en grados desde el este hacia las filas crecientes.

Composición escalar experimental de MorphoDEM. El RRIM clásico usa pendiente y apertura diferencial. N(x) = (x − mín)/(máx − mín) usa extremos globales válidos y convierte las constantes en cero. X, Y, Z son medias de p², pq, q² en la ventana. φ = atan2(2Y,X−Z)/2. C = √((X−Z)²+4Y²)/(X+Z+10⁻⁹). Sin ángulos, la alineación vale 1. p y q son derivadas de la cota z hacia el este y el sur. Se usan diferencias centrales y unilaterales en los bordes. g = p² + q².

**Origen o base** [Bigun et al., 1991](#ref-tensor) · **Implementación o contexto** [Chiba et al., 2019](#ref-rrim) · [Código](../pymorphodem/core/rrim.py)

<a id="rrim-structural-multiscale"></a>

### RRIM structural multiscale

Detecta gradientes alineados mediante la coherencia del tensor.

$$
\frac1n\sum_W N(C_W\max_a|\cos(\phi_W-a)|)
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Anchos de escala en píxeles (API 5, 15, 45). Ángulos a en grados desde el este hacia las filas crecientes.

Composición escalar experimental de MorphoDEM. El RRIM clásico usa pendiente y apertura diferencial. N(x) = (x − mín)/(máx − mín) usa extremos globales válidos y convierte las constantes en cero. X, Y, Z son medias de p², pq, q² en la ventana. φ = atan2(2Y,X−Z)/2. C = √((X−Z)²+4Y²)/(X+Z+10⁻⁹). Sin ángulos, la alineación vale 1. p y q son derivadas de la cota z hacia el este y el sur. Se usan diferencias centrales y unilaterales en los bordes. g = p² + q². La media aritmética combina todas las escalas.

**Origen o base** [Bigun et al., 1991](#ref-tensor) · **Implementación o contexto** [Chiba et al., 2019](#ref-rrim) · [Código](../pymorphodem/core/rrim.py)

<a id="rrim-plus"></a>

### RRIM plus

Combina contraste direccional, dispersión y alineación para examinar lineamientos.

$$
N((1-u-v-w)B+u(0.3B+0.7D)+vN(\sigma_W)+wT)
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Ancho cuadrado impar W en píxeles, con el centro incluido. Ángulos a en grados desde el este hacia las filas crecientes. Pesos u, v, w de anisotropía, rugosidad y estructura ≥ 0, suma ≤ 1.

Composición escalar experimental de MorphoDEM. El RRIM clásico usa pendiente y apertura diferencial. N(x) = (x − mín)/(máx − mín) usa extremos globales válidos y convierte las constantes en cero. B = 0.6 N(rango local) + 0.4 N(pendiente en grados). D = N(máxₐ |p cos a + q sin a|), cero sin ángulos. σ es la desviación poblacional. T es la respuesta RRIM estructural.

**Origen o base** [Chiba et al., 2008](#ref-chiba) · **Implementación o contexto** [Bigun et al., 1991](#ref-tensor) · [Código](../pymorphodem/core/rrim.py)

<a id="group-3"></a>

## Slope and aspect

<a id="slope"></a>

### Slope

Mide la inclinación para localizar cambios bruscos de relieve.

$$
\beta=\frac{180}{\pi}\arctan\sqrt{g}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Grados.

p y q son derivadas de la cota z hacia el este y el sur. Se usan diferencias centrales y unilaterales en los bordes. g = p² + q².

**Origen o base** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementación o contexto** [Florinsky, 1998](#ref-flor) · [Código](../pymorphodem/core/terrain.py)

<a id="aspect"></a>

### Aspect

Indica el rumbo de máxima bajada para analizar la exposición.

$$
A=\frac{180}{\pi}\operatorname{atan2}(-p,q)\bmod 360
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Grados en sentido horario desde el norte.

p y q son derivadas de la cota z hacia el este y el sur. Se usan diferencias centrales y unilaterales en los bordes. g = p² + q². La orientación queda indefinida en zonas planas.

**Origen o base** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementación o contexto** [Florinsky, 1998](#ref-flor) · [Código](../pymorphodem/core/terrain.py)

<a id="northness"></a>

### Northness

Proyecta la orientación de bajada sobre el eje norte para comparar exposiciones.

$$
\cos(A\pi/180)
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Adimensional.

A es el rumbo en grados desde el norte en sentido horario. La orientación queda indefinida en zonas planas.

**Origen o base** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementación o contexto** [Wilson et al., 2007](#ref-wilson) · [Código](../pymorphodem/core/terrain.py)

<a id="eastness"></a>

### Eastness

Proyecta la orientación de bajada sobre el eje este para comparar exposiciones.

$$
\sin(A\pi/180)
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Adimensional.

A es el rumbo en grados desde el norte en sentido horario. La orientación queda indefinida en zonas planas.

**Origen o base** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementación o contexto** [Wilson et al., 2007](#ref-wilson) · [Código](../pymorphodem/core/terrain.py)

<a id="group-4"></a>

## Curvature

<a id="curvature-profile"></a>

### Profile curvature

Mide la flexión a lo largo de la pendiente. Los perfiles convexos son positivos.

$$
-\frac{rp^2+2spq+tq^2}{g(1+g)^{3/2}}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Salida L⁻¹.

Diferencias centrales 3×3 con extensión lineal en bordes. r = zₓₓ, s = zₓᵧ, t = zᵧᵧ. g = p² + q² con p = zₓ hacia el este y q = zᵧ hacia el sur. Devuelve cero si g < 10⁻¹² en vecindades válidas.

**Origen o base** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementación o contexto** [Florinsky, 1998](#ref-flor) · [Código](../pymorphodem/core/terrain.py)

<a id="curvature-plan"></a>

### Plan curvature

Mide la curvatura horizontal de las curvas de nivel. Los valores positivos indican convergencia.

$$
\frac{rq^2-2spq+tp^2}{g^{3/2}}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Salida L⁻¹.

Diferencias centrales 3×3 con extensión lineal en bordes. r = zₓₓ, s = zₓᵧ, t = zᵧᵧ. g = p² + q² con p = zₓ hacia el este y q = zᵧ hacia el sur. Devuelve cero si g < 10⁻⁶ en vecindades válidas.

**Origen o base** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementación o contexto** [Florinsky, 1998](#ref-flor) · [Código](../pymorphodem/core/terrain.py)

<a id="curvature-tangential"></a>

### Tangential curvature

Mide la curvatura normal a lo largo de una curva de nivel. Las laderas divergentes son positivas.

$$
-\frac{rq^2-2spq+tp^2}{g\sqrt{1+g}}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Salida L⁻¹.

Diferencias centrales 3×3 con extensión lineal en bordes. r = zₓₓ, s = zₓᵧ, t = zᵧᵧ. g = p² + q² con p = zₓ hacia el este y q = zᵧ hacia el sur. Devuelve cero si g < 10⁻¹² en vecindades válidas.

**Origen o base** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementación o contexto** [Florinsky, 1998](#ref-flor) · [Código](../pymorphodem/core/terrain.py)

<a id="curvature-mean"></a>

### Mean curvature

Promedia las curvaturas principales y resalta con valores positivos las superficies convexas.

$$
-\frac{(1+q^2)r-2pqs+(1+p^2)t}{2(1+g)^{3/2}}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Salida L⁻¹.

Diferencias centrales 3×3 con extensión lineal en bordes. r = zₓₓ, s = zₓᵧ, t = zᵧᵧ. g = p² + q² con p = zₓ hacia el este y q = zᵧ hacia el sur. Devuelve cero si g < 10⁻¹² en vecindades válidas.

**Origen o base** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementación o contexto** [Florinsky, 1998](#ref-flor) · [Código](../pymorphodem/core/terrain.py)

<a id="curvature-gaussian"></a>

### Gaussian curvature

Separa las sillas de montar (negativas) de las superficies elípticas (positivas).

$$
\frac{rt-s^2}{(1+g)^2}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Salida L⁻².

Diferencias centrales 3×3 con extensión lineal en bordes. r = zₓₓ, s = zₓᵧ, t = zᵧᵧ. g = p² + q² con p = zₓ hacia el este y q = zᵧ hacia el sur.

**Origen o base** [Zevenbergen & Thorne, 1987](#ref-zt) · **Implementación o contexto** [Florinsky, 1998](#ref-flor) · [Código](../pymorphodem/core/terrain.py)

<a id="group-5"></a>

## Topographic position and roughness

<a id="tpi"></a>

### Topographic position index (TPI)

Compara la cota con su entorno para distinguir crestas y depresiones.

$$
\mathrm{TPI}=z-\mu_W
$$

**Parámetros y unidades.** Ancho cuadrado impar W en píxeles, con el centro incluido. Resultado en unidades de elevación.

Se replican los bordes. Un dato ausente invalida la ventana. μ es la media del cuadrado, incluido el centro.

**Origen o base** [Weiss, 2001](#ref-weiss) · **Implementación o contexto** [Lindsay et al., 2015](#ref-mstp) · [Código](../pymorphodem/core/terrain.py)

<a id="dev"></a>

### Deviation from mean elevation (DEV)

Estandariza la posición local para comparar distintas amplitudes de relieve.

$$
\mathrm{DEV}=\frac{z-\mu_W}{\sigma_W}
$$

**Parámetros y unidades.** Ancho cuadrado impar W en píxeles, con el centro incluido. Adimensional.

Se replican los bordes. Un dato ausente invalida la ventana. Una desviación poblacional nula da cero.

**Origen o base** [Weiss, 2001](#ref-weiss) · **Implementación o contexto** [Lindsay et al., 2015](#ref-mstp) · [Código](../pymorphodem/core/terrain.py)

<a id="local-relief"></a>

### Local relief

Cartografía la amplitud local de cotas para resaltar terreno irregular.

$$
R_W=\max_W z-\min_W z
$$

**Parámetros y unidades.** Ancho cuadrado impar W en píxeles, con el centro incluido. Resultado en unidades de elevación.

Se replican los bordes. Un dato ausente invalida la ventana. MorphoDEM usa el mismo rango para relieve local y TRI heredado. Riley usa ocho diferencias.

**Origen o base** [Wilson et al., 2007](#ref-wilson) · **Implementación o contexto** [Grohmann et al., 2011](#ref-rough) · [Código](../pymorphodem/core/terrain.py)

<a id="elevation-std"></a>

### Elevation standard deviation

Mide la dispersión local de cotas como indicador de rugosidad.

$$
\sigma=\sqrt{\frac1n\sum_i(z_i-\mu)^2}
$$

**Parámetros y unidades.** Ancho cuadrado impar W en píxeles, con el centro incluido. Resultado en unidades de elevación.

Se replican los bordes. Un dato ausente invalida la ventana. Denominador poblacional n = W².

**Origen o base** [Wilson et al., 2007](#ref-wilson) · **Implementación o contexto** [Grohmann et al., 2011](#ref-rough) · [Código](../pymorphodem/core/terrain.py)

<a id="tri"></a>

### Terrain ruggedness index (TRI)

Cartografía la amplitud local de cotas para resaltar terreno irregular.

$$
R_W=\max_W z-\min_W z
$$

**Parámetros y unidades.** Ancho cuadrado impar W en píxeles, con el centro incluido. Resultado en unidades de elevación.

Se replican los bordes. Un dato ausente invalida la ventana. MorphoDEM usa el mismo rango para relieve local y TRI heredado. Riley usa ocho diferencias.

**Origen o base** [Wilson et al., 2007](#ref-wilson) · **Implementación o contexto** [Grohmann et al., 2011](#ref-rough) · [Código](../pymorphodem/core/terrain.py)

<a id="tri-riley"></a>

### Terrain ruggedness index (Riley)

Mide cuánto difiere el centro de sus ocho vecinos.

$$
\mathrm{TRI}=\sqrt{\sum_{i=1}^8(z_i-z)^2}
$$

**Parámetros y unidades.** Ventana fija de 3×3 píxeles. Resultado en unidades de elevación.

Se replican los bordes. Un dato ausente invalida la ventana.

**Origen o base** [Riley et al., 1999](#ref-riley) · **Implementación o contexto** [Grohmann et al., 2011](#ref-rough) · [Código](../pymorphodem/core/terrain.py)

<a id="vrm"></a>

### Vector ruggedness measure (VRM)

Mide la dispersión de las normales para detectar laderas rugosas.

$$
\mathrm{VRM}=\operatorname{clip}_{[0,1]}\left(1-\left\|\operatorname{mean}_W\frac{(-p,q,1)}{\sqrt{1+g}}\right\|\right)
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Ancho cuadrado impar W en píxeles, con el centro incluido. Adimensional.

p y q son derivadas de la cota z hacia el este y el sur. Se usan diferencias centrales y unilaterales en los bordes. g = p² + q². Se replican los bordes. Un dato ausente invalida la ventana.

**Origen o base** [Sappington et al., 2007](#ref-vrm) · **Implementación o contexto** [Grohmann et al., 2011](#ref-rough) · [Código](../pymorphodem/core/terrain.py)

<a id="surface-area-ratio"></a>

### Surface area ratio

Estima la superficie por unidad de área horizontal.

$$
A_s/A_h=\sqrt{1+g}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Adimensional.

p y q son derivadas de la cota z hacia el este y el sur. Se usan diferencias centrales y unilaterales en los bordes. g = p² + q². Aproximación por el plano tangente local.

**Origen o base** [Wilson et al., 2007](#ref-wilson) · **Implementación o contexto** [Grohmann et al., 2011](#ref-rough) · [Código](../pymorphodem/core/terrain.py)

<a id="group-6"></a>

## Landforms

<a id="geomorphons"></a>

### Geomorphons

Clasifica el terreno en diez formas mediante líneas de visión.

$$
s_i=\operatorname{sgn}(|H_i|-|L_i|)\,\mathbf{1}_{\max(|H_i|,|L_i|)>\theta},\quad F=T(n_-,n_+)
$$

**Parámetros y unidades.** W impar ≥ 5 píxeles, pasos iniciales omitidos, θ en grados. d < floor(W/2) máx(dx,dy).

En cada uno de ocho rayos, H y L son el máximo y el mínimo de atan2(Δz,d). Empates y máx(|H|,|L|) ≤ θ dan cero. NoData corta el rayo. Se requieren los ocho rayos. Se usa anglev1 sin corrección extendida. T usa los recuentos de signos negativos y positivos. Las clases 1–10 corresponden, en orden, a llanura, cima, cresta, hombro, espolón, ladera, concavidad, pie de ladera, valle y depresión.

**Origen o base** [Jasiewicz & Stepinski, 2013](#ref-geom) · **Implementación o contexto** [Jasiewicz & Stepinski, 2026](#ref-grass) · [Código](../pymorphodem/core/geomorphons.py)

Las filas cuentan signos negativos y las columnas signos positivos. Un guion indica una combinación imposible.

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

Agrupa patrones equivalentes independientemente de su orientación.

$$
P=\min_{\pi\in D_8}\sum_{i=0}^7(s_{\pi(i)}+1)3^i
$$

**Parámetros y unidades.** W impar ≥ 5 píxeles, pasos iniciales omitidos, θ en grados. d < floor(W/2) máx(dx,dy).

En cada uno de ocho rayos, H y L son el máximo y el mínimo de atan2(Δz,d). Empates y máx(|H|,|L|) ≤ θ dan cero. NoData corta el rayo. Se requieren los ocho rayos. Se usa anglev1 sin corrección extendida. MorphoDEM toma el mínimo de ocho rotaciones y sus reflejos, lo que da 498 códigos posibles.

**Origen o base** [Jasiewicz & Stepinski, 2013](#ref-geom) · **Implementación o contexto** [Jasiewicz & Stepinski, 2026](#ref-grass) · [Código](../pymorphodem/core/geomorphons.py)

<a id="group-7"></a>

## Hydrology

La hidrología de MorphoDEM sirve de apoyo al análisis morfológico en mallas moderadas. Para cuencas grandes o análisis hidrológicos completos se recomienda usar [WhiteboxTools](https://github.com/jblindsay/whitebox-tools), [GRASS GIS](https://grass.osgeo.org/grass-stable/manuals/r.watershed.html) (r.watershed, r.fill.dir, r.stream.*), [SAGA GIS](https://saga-gis.sourceforge.io/en/index.html) o [TauDEM](https://hydrology.usu.edu/taudem/taudem5/).

<a id="fill-depressions"></a>

### Fill depressions

Eleva depresiones cerradas hasta su nivel de desborde para calcular el drenaje.

$$
F_j=\max(z_j,F_i)
$$

**Parámetros y unidades.** Ocho vecinos. Resultado en unidades de elevación.

Priority-Flood abre los bordes y las celdas junto a NoData. Las zonas planas drenan al predecesor del relleno. Se usa toda la malla. Se extrae la celda rellena más baja i, con desempate por índice de fila y columna. Se marca cada vecino nuevo j al insertarlo. Sin incremento de cota.

**Origen o base** [Wang & Liu, 2006](#ref-wang) · **Implementación o contexto** [Barnes et al., 2014](#ref-flood) · [Código](../pymorphodem/core/hydrology.py)

<a id="flow-direction-d8"></a>

### Flow direction (D8)

Identifica un receptor aguas abajo por celda.

$$
r(i)=\arg\max_j\frac{F_i-F_j}{d_{ij}}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. 0 salida, 1–8 en sentido horario desde el norte.

Priority-Flood abre los bordes y las celdas junto a NoData. Las zonas planas drenan al predecesor del relleno. Se usa toda la malla. F es la cota rellena y r el receptor. D8 elige el mayor descenso positivo por distancia. Los empates se resuelven en sentido horario desde el norte.

**Origen o base** [O'Callaghan & Mark, 1984](#ref-d8) · **Implementación o contexto** [Barnes et al., 2014](#ref-flood) · [Código](../pymorphodem/core/hydrology.py)

<a id="flow-accumulation-d8"></a>

### Flow accumulation (D8)

Cuenta celdas aportantes, incluido el centro, para trazar cauces.

$$
C_i=1+\sum_{j:r(j)=i}C_j
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Número de celdas.

Priority-Flood abre los bordes y las celdas junto a NoData. Las zonas planas drenan al predecesor del relleno. Se usa toda la malla. F es la cota rellena y r el receptor. D8 elige el mayor descenso positivo por distancia. Los empates se resuelven en sentido horario desde el norte.

**Origen o base** [O'Callaghan & Mark, 1984](#ref-d8) · **Implementación o contexto** [Barnes, 2017](#ref-rich) · [Código](../pymorphodem/core/hydrology.py)

<a id="flow-accumulation-mfd"></a>

### Flow accumulation (MFD)

Reparte el área aportante entre vecinos descendentes.

$$
C_i=1+\sum_j C_j\frac{s_{ji}^{1.1}}{\sum_k s_{jk}^{1.1}}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Celdas fraccionarias con aporte propio.

Priority-Flood abre los bordes y las celdas junto a NoData. Las zonas planas drenan al predecesor del relleno. Se usa toda la malla. Las fracciones de Freeman usan pendientes de bajada s = máx(0, ΔF/d) elevadas a 1.1, sin pesos de contorno.

**Origen o base** [Freeman, 1991](#ref-mfd) · **Implementación o contexto** [Barnes et al., 2014](#ref-flood) · [Código](../pymorphodem/core/hydrology.py)

<a id="flow-length-d8"></a>

### Flow length (D8)

Mide el recorrido aguas abajo hasta la salida.

$$
L_i=d_{i,r(i)}+L_{r(i)},\quad L_{\rm outlet}=0
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Unidades horizontales, cero en salidas.

Priority-Flood abre los bordes y las celdas junto a NoData. Las zonas planas drenan al predecesor del relleno. Se usa toda la malla. F es la cota rellena y r el receptor. D8 elige el mayor descenso positivo por distancia. Los empates se resuelven en sentido horario desde el norte.

**Origen o base** [O'Callaghan & Mark, 1984](#ref-d8) · **Implementación o contexto** [Barnes et al., 2014](#ref-flood) · [Código](../pymorphodem/core/hydrology.py)

<a id="drainage-basins-d8"></a>

### Drainage basins (D8)

Agrupa celdas que drenan a una misma salida.

$$
B_i=B_{r(i)}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Las salidas se numeran desde uno por filas.

Priority-Flood abre los bordes y las celdas junto a NoData. Las zonas planas drenan al predecesor del relleno. Se usa toda la malla. F es la cota rellena y r el receptor. D8 elige el mayor descenso positivo por distancia. Los empates se resuelven en sentido horario desde el norte.

**Origen o base** [O'Callaghan & Mark, 1984](#ref-d8) · **Implementación o contexto** [Barnes et al., 2014](#ref-flood) · [Código](../pymorphodem/core/hydrology.py)

<a id="stream-order-strahler"></a>

### Strahler stream order

Ordena los tramos por jerarquía de afluentes.

$$
O=\max(1,m+\mathbf{1}_{n_m\ge 2})
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Umbral de cauce ≥ 1 celda aportante (por defecto 50).

Priority-Flood abre los bordes y las celdas junto a NoData. Las zonas planas drenan al predecesor del relleno. Se usa toda la malla. F es la cota rellena y r el receptor. D8 elige el mayor descenso positivo por distancia. Los empates se resuelven en sentido horario desde el norte. m es el máximo orden entrante. Las cabeceras empiezan en 1 y fuera del cauce se asigna 0.

**Origen o base** [Strahler, 1957](#ref-strahler) · **Implementación o contexto** [O'Callaghan & Mark, 1984](#ref-d8) · [Código](../pymorphodem/core/hydrology.py)

<a id="hand"></a>

### Height above nearest drainage (HAND)

Mide la separación vertical respecto a la primera celda de cauce aguas abajo j.

$$
\mathrm{HAND}_i=\max(0,F_i-F_j)
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Umbral de cauce ≥ 1 celda aportante (por defecto 50). Resultado en unidades de elevación.

Priority-Flood abre los bordes y las celdas junto a NoData. Las zonas planas drenan al predecesor del relleno. Se usa toda la malla. F es la cota rellena y r el receptor. D8 elige el mayor descenso positivo por distancia. Los empates se resuelven en sentido horario desde el norte. F es la cota rellena. Los cauces tienen altura cero. Las rutas desconectadas dan NoData.

**Origen o base** [Nobre et al., 2011](#ref-hand) · **Implementación o contexto** [Barnes et al., 2014](#ref-flood) · [Código](../pymorphodem/core/hydrology.py)

<a id="twi-d8"></a>

### Topographic wetness index (D8)

Estima humedad relativa a partir de área aportante y pendiente.

$$
\mathrm{TWI}=\ln\frac{a}{\max(b,10^{-6})}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. a en unidades horizontales. Índice logarítmico.

Priority-Flood abre los bordes y las celdas junto a NoData. Las zonas planas drenan al predecesor del relleno. Se usa toda la malla. F es la cota rellena y r el receptor. D8 elige el mayor descenso positivo por distancia. Los empates se resuelven en sentido horario desde el norte. El área específica a = C√(dx dy) usa el aporte C incluida la propia celda. b es la magnitud del gradiente en el MDE relleno.

**Origen o base** [Beven & Kirkby, 1979](#ref-twi) · **Implementación o contexto** [Quinn et al., 1991](#ref-quinn) · [Código](../pymorphodem/core/hydrology.py)

<a id="twi-mfd"></a>

### Topographic wetness index (MFD)

Estima humedad relativa a partir de área aportante y pendiente.

$$
\mathrm{TWI}=\ln\frac{a}{\max(b,10^{-6})}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. a en unidades horizontales. Índice logarítmico.

Priority-Flood abre los bordes y las celdas junto a NoData. Las zonas planas drenan al predecesor del relleno. Se usa toda la malla. Las fracciones de Freeman usan pendientes de bajada s = máx(0, ΔF/d) elevadas a 1.1, sin pesos de contorno. El área específica a = C√(dx dy) usa el aporte C incluida la propia celda. b es la magnitud del gradiente en el MDE relleno.

**Origen o base** [Beven & Kirkby, 1979](#ref-twi) · **Implementación o contexto** [Freeman, 1991](#ref-mfd) · [Código](../pymorphodem/core/hydrology.py)

<a id="wetness-proxy"></a>

### Wetness proxy

Resalta gradientes bajos en relación con el relieve local.

$$
\ln\frac{\max_W z-\min_W z+1}{\sqrt{g}+10^{-6}}
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Ancho cuadrado impar W en píxeles, con el centro incluido.

p y q son derivadas de la cota z hacia el este y el sur. Se usan diferencias centrales y unilaterales en los bordes. g = p² + q². MorphoDEM sustituye el área específica por el rango local más una unidad de elevación. Este índice logarítmico depende de las unidades y prescinde del enrutamiento.

**Origen o base** [Beven & Kirkby, 1979](#ref-twi) · **Implementación o contexto** [Moore et al., 1991](#ref-moore) · [Código](../pymorphodem/core/terrain.py)

<a id="spi-d8"></a>

### Stream power index (D8)

Representa la concentración potencial de flujo en pendientes fuertes.

$$
\mathrm{SPI}=\ln(\max(ab,10^{-6}))
$$

**Parámetros y unidades.** Pasos dx, dy en unidades de elevación. Índice logarítmico, a en unidades horizontales.

Priority-Flood abre los bordes y las celdas junto a NoData. Las zonas planas drenan al predecesor del relleno. Se usa toda la malla. F es la cota rellena y r el receptor. D8 elige el mayor descenso positivo por distancia. Los empates se resuelven en sentido horario desde el norte. El área específica a = C√(dx dy) usa el aporte C incluida la propia celda. b es la magnitud del gradiente en el MDE relleno. MorphoDEM aplica el logaritmo al producto con límite inferior.

**Origen o base** [Moore et al., 1991](#ref-moore) · **Implementación o contexto** [O'Callaghan & Mark, 1984](#ref-d8) · [Código](../pymorphodem/core/hydrology.py)

<a id="sti-d8"></a>

### Sediment transport index (D8)

Estima el potencial relativo de transporte de sedimentos.

$$
\mathrm{STI}=\left(\frac{a}{22.13}\right)^{0.6}\left(\frac{b}{0.0896\sqrt{1+b^2}}\right)^{1.3}
$$

**Parámetros y unidades.** Pasos y cotas en metros. Adimensional.

Priority-Flood abre los bordes y las celdas junto a NoData. Las zonas planas drenan al predecesor del relleno. Se usa toda la malla. F es la cota rellena y r el receptor. D8 elige el mayor descenso positivo por distancia. Los empates se resuelven en sentido horario desde el norte. El área específica a = C√(dx dy) usa el aporte C incluida la propia celda. b es la magnitud del gradiente en el MDE relleno.

**Origen o base** [Moore & Burch, 1986](#ref-sti) · **Implementación o contexto** [Moore et al., 1991](#ref-moore) · [Código](../pymorphodem/core/hydrology.py)

## Herramientas fijas de Processing

<a id="rrim-generator"></a>

#### RRIM classic generator

Genera pendiente nativa de QGIS y apertura diferencial para RRIM clásico.

Op(z) = mean(90° − max atan(Δz/d)), D = (Op(z) − Op(−z))/2

MDE proyectado con norte arriba, unidades iguales y factor vertical 1. Radio 10 celdas, 16 direcciones. Se omiten muestras ausentes. La visualización opcional limita pendiente a 0–90° y D a ±50°. Se requieren archivos nuevos distintos.

[Chiba et al., 2008](#ref-chiba) · [Chiba et al., 2019](#ref-rrim)

<a id="rrim-rgb-composer"></a>

#### RRIM classic RGB composer

Combina rásteres alineados de pendiente y apertura diferencial en un GeoTIFF RGB.

RGB = round(Reds(β/βmax) × clip((D − Dmin)/(Dmax − Dmin),0,1))

Límite de pendiente y extremos de apertura en grados. Interpolación lineal en nueve tonos de rojo, 8 bits por canal. Las mallas deben coincidir.

[Chiba et al., 2008](#ref-chiba) · [Chiba et al., 2019](#ref-rrim)

<a id="mdem-curvature"></a>

#### Curvature set (profile, plan, mean)

[Profile curvature](#curvature-profile) · [Plan curvature](#curvature-plan) · [Mean curvature](#curvature-mean)

<a id="mdem-tpi-twi"></a>

#### TPI and wetness proxy

TPI usa ambas ventanas. La humedad usa la menor.

[Topographic position index (TPI)](#tpi) · [Wetness proxy](#wetness-proxy)

<a id="mdem-geomorphons"></a>

#### Geomorphons, simplified (legacy)

El modelo heredado de MorphoDEM muestrea ocho extremos. Usa nueve clases en lugar de la matriz de líneas de visión.

P = count(Δz > t), N = count(Δz &lt; −t), confidence = |P − N|/8

Radio en celdas, t en unidades de cota. En orden, 0 si P=N=0, 1 si P≥6 y N=0, 2 si N≥6 y P=0, 3 si ambos ≥4, 4 si N≥4 y P≤2, 5 si P≥4 y N≤2, 6 si N>P, 7 si P>N y 8 en otro caso. La confianza mide desequilibrio.

[Jasiewicz & Stepinski, 2013](#ref-geom) · [Jasiewicz & Stepinski, 2026](#ref-grass)

<a id="mdem-geomorphons-los"></a>

#### Geomorphons, line of sight (10 forms)

El radio R en celdas equivale a W = 2R + 1.

[Geomorphons](#geomorphons) · [Geomorphon ternary pattern](#geomorphon-ternary)

<a id="mdem-suite-compute"></a>

#### Compute any method

<p>Calcula un método sobre el MDE. El GeoTIFF lleva un archivo de metadatos.</p><b>Fórmula</b><br>Yᵢ = fᵢ(DEM, θᵢ)<p><b>Parámetros</b><br>Cada método f usa sus parámetros θ. Ventanas y bloques en píxeles.</p>

Las fuentes de cada método figuran en las fichas anteriores.

<a id="mdem-suite-compute-batch"></a>

#### Compute any method on a folder of DEMs

<p>Aplica el método elegido a cada MDE que coincide con el patrón de carpeta.</p><b>Fórmula</b><br>Yᵢ = fᵢ(DEM, θᵢ)<p><b>Parámetros</b><br>Cada método f usa sus parámetros θ. Ventanas y bloques en píxeles.</p>

Las fuentes de cada método figuran en las fichas anteriores.

<a id="mdem-suite-benchmark"></a>

#### Benchmark methods

<p>Cronometra siete variantes RRIM sobre una malla suministrada o sintética.</p><b>Fórmula</b><br>μ = Σtᵢ/n, σ = √(Σ(tᵢ−μ)²/n)<p><b>Parámetros</b><br>Repeticiones n, tiempo t en ms, ventana y escalas en píxeles.</p>

Las fuentes de cada método figuran en las fichas anteriores.

<a id="mdem-suite-benchmark-batch"></a>

#### Benchmark methods on a folder of DEMs

<p>Cronometra siete variantes RRIM por cada MDE que coincide con el patrón de carpeta.</p><b>Fórmula</b><br>μ = Σtᵢ/n, σ = √(Σ(tᵢ−μ)²/n)<p><b>Parámetros</b><br>Repeticiones n, tiempo t en ms, ventana y escalas en píxeles.</p>

Las fuentes de cada método figuran en las fichas anteriores.

<a id="run-recipe"></a>

#### Run portable recipe

<p>Ejecuta cada producto JSON sobre el MDE original en una carpeta nueva. El manifiesto registra estado y hashes. La cancelación conserva los productos terminados.</p><b>Fórmula</b><br>Yᵢ = fᵢ(DEM, θᵢ)<p><b>Parámetros</b><br>Cada método f usa sus parámetros θ. Ventanas y bloques en píxeles.</p>

Las fuentes de cada método figuran en las fichas anteriores.

## Bibliografía

<a id="ref-flood"></a>

Barnes, Richard; Lehman, Clarence; Mulla, David (2014). Priority-flood: An optimal depression-filling and watershed-labeling algorithm for digital elevation models. Computers & Geosciences, 62, 117-127. [DOI 10.1016/j.cageo.2013.04.024](<https://doi.org/10.1016/j.cageo.2013.04.024>)

<a id="ref-rich"></a>

Barnes, Richard (2017). Parallel non-divergent flow accumulation for trillion cell digital elevation models on desktops or clusters. Environmental Modelling & Software, 92, 202-212. [DOI 10.1016/j.envsoft.2017.02.022](<https://doi.org/10.1016/j.envsoft.2017.02.022>)

<a id="ref-twi"></a>

Beven, K. J.; Kirkby, M. J. (1979). A physically based, variable contributing area model of basin hydrology / Un modèle à base physique de zone d'appel variable de l'hydrologie du bassin versant. Hydrological Sciences Bulletin, 24, 43-69. [DOI 10.1080/02626667909491834](<https://doi.org/10.1080/02626667909491834>)

<a id="ref-tensor"></a>

Bigun, J.; Granlund, G.H.; Wiklund, J. (1991). Multidimensional orientation estimation with applications to texture analysis and optical flow. IEEE Transactions on Pattern Analysis and Machine Intelligence, 13, 775-790. [DOI 10.1109/34.85668](<https://doi.org/10.1109/34.85668>)

<a id="ref-chiba"></a>

Chiba, Tatsuro; Kaneta, Shin-ichi; Suzuki, Yusuke (2008). Red Relief Image Map: New Visualization Method for Three Dimensional Data. International Archives of the Photogrammetry, Remote Sensing and Spatial Information Sciences, XXXVII-B2, 1071-1076. [Fuente](<https://www.isprs.org/proceedings/XXXVII/congress/2_pdf/11_ThS-6/08.pdf>)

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

Jasiewicz, Jarek; Stepinski, Tomek (2026). r.geomorphon. GRASS 8.6 Documentation. [Fuente](<https://grass.osgeo.org/grass-stable/manuals/r.geomorphon.html>)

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

Riley, Shawn J.; DeGloria, Stephen D.; Elliot, Robert (1999). A Terrain Ruggedness Index That Quantifies Topographic Heterogeneity. Intermountain Journal of Sciences, 5, 23-27. [Fuente](<https://arc.lib.montana.edu/ojs/index.php/IJS/article/view/2914>)

<a id="ref-vrm"></a>

Sappington, J. Mark; Longshore, Kathleen M.; Thompson, Daniel B. (2007). Quantifying Landscape Ruggedness for Animal Habitat Analysis: A Case Study Using Bighorn Sheep in the Mojave Desert. The Journal of Wildlife Management, 71, 1419-1426. [DOI 10.2193/2005-723](<https://doi.org/10.2193/2005-723>)

<a id="ref-strahler"></a>

Strahler, Arthur N. (1957). Quantitative analysis of watershed geomorphology. Eos, Transactions American Geophysical Union, 38, 913-920. [DOI 10.1029/tr038i006p00913](<https://doi.org/10.1029/tr038i006p00913>)

<a id="ref-wang"></a>

Wang, L.; Liu, H. (2006). An efficient method for identifying and filling surface depressions in digital elevation models for hydrologic analysis and modelling. International Journal of Geographical Information Science, 20, 193-213. [DOI 10.1080/13658810500433453](<https://doi.org/10.1080/13658810500433453>)

<a id="ref-weiss"></a>

Weiss, Andrew D. (2001). Topographic Position and Landforms Analysis. ESRI User Conference, San Diego (poster). [Fuente](<https://www.jennessent.com/downloads/TPI-poster-TNC_18x22.pdf>)

<a id="ref-wilson"></a>

Wilson, Margaret F. J.; O’Connell, Brian; Brown, Colin; Guinan, Janine C.; Grehan, Anthony J. (2007). Multiscale Terrain Analysis of Multibeam Bathymetry Data for Habitat Mapping on the Continental Slope. Marine Geodesy, 30, 3-35. [DOI 10.1080/01490410701295962](<https://doi.org/10.1080/01490410701295962>)

<a id="ref-yoko"></a>

Yokoyama, Ryuzo; Shirasawa, Michio; Pike, Richard J. (2002). Visualizing Topography by Openness: A New Application of Image Processing to Digital Elevation Models. Photogrammetric Engineering & Remote Sensing, 68, 257-265. [Fuente](<https://gbank.gsj.jp/ld/resource/geolis/200201001>)

<a id="ref-svf"></a>

Zakšek, Klemen; Oštir, Kristof; Kokalj, Žiga (2011). Sky-View Factor as a Relief Visualization Technique. Remote Sensing, 3, 398-415. [DOI 10.3390/rs3020398](<https://doi.org/10.3390/rs3020398>)

<a id="ref-zt"></a>

Zevenbergen, Lyle W.; Thorne, Colin R. (1987). Quantitative analysis of land surface topography. Earth Surface Processes and Landforms, 12, 47-56. [DOI 10.1002/esp.3290120107](<https://doi.org/10.1002/esp.3290120107>)
