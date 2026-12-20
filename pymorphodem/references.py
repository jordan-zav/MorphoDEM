"""Scientific sources and bilingual method descriptions shared by all frontends."""

from html import escape

from ._version import __version__
from .catalogue import method_label
from .methods import HYDROLOGY_METHODS


def hydrology_guidance(es=False, *, style="html"):
    """Render the same scope and resources in Processing and the method guides."""
    intro = (
        "La hidrología de MorphoDEM sirve de apoyo al análisis morfológico en mallas moderadas. "
        "Para cuencas grandes o análisis hidrológicos completos se recomienda usar "
        if es else
        "MorphoDEM hydrology supports morphological interpretation on moderate grids. "
        "For large catchments or full hydrological analysis, use "
    )

    def link(name, url):
        if style == "markdown":
            return f"[{name}]({url})"
        if style == "html":
            return f'<a href="{url}">{name}</a>'
        return f"{name} ({url})"

    return (
        intro + link("WhiteboxTools", "https://github.com/jblindsay/whitebox-tools")
        + ", " + link("GRASS GIS", "https://grass.osgeo.org/grass-stable/manuals/r.watershed.html")
        + " (r.watershed, r.fill.dir, r.stream.*), "
        + link("SAGA GIS", "https://saga-gis.sourceforge.io/en/index.html")
        + (" o " if es else " or ")
        + link("TauDEM", "https://hydrology.usu.edu/taudem/taudem5/") + "."
    )


SOURCES = {
    "zt": {
        "authors": "Zevenbergen, Lyle W.; Thorne, Colin R.",
        "year": 1987,
        "title": "Quantitative analysis of land surface topography",
        "container": "Earth Surface Processes and Landforms",
        "volume": "12",
        "pages": "47-56",
        "doi": "10.1002/esp.3290120107",
        "url": "https://doi.org/10.1002/esp.3290120107",
    },
    "horn": {
        "authors": "Horn, B.K.P.",
        "year": 1981,
        "title": "Hill shading and the reflectance map",
        "container": "Proceedings of the IEEE",
        "volume": "69",
        "pages": "14-47",
        "doi": "10.1109/proc.1981.11918",
        "url": "https://doi.org/10.1109/proc.1981.11918",
    },
    "flor": {
        "authors": "Florinsky, Igor V.",
        "year": 1998,
        "title": "Accuracy of local topographic variables derived from digital elevation models",
        "container": "International Journal of Geographical Information Science",
        "volume": "12",
        "pages": "47-62",
        "doi": "10.1080/136588198242003",
        "url": "https://doi.org/10.1080/136588198242003",
    },
    "svf": {
        "authors": "Zakšek, Klemen; Oštir, Kristof; Kokalj, Žiga",
        "year": 2011,
        "title": "Sky-View Factor as a Relief Visualization Technique",
        "container": "Remote Sensing",
        "volume": "3",
        "pages": "398-415",
        "doi": "10.3390/rs3020398",
        "url": "https://doi.org/10.3390/rs3020398",
    },
    "rrim": {
        "authors": "Chiba, Tatsuro; Kaneta, Shin-ichi; Ohashi, Makoto",
        "year": 2019,
        "title": "Digital Terrain Representation Methods and Red Relief Image Map, A New Visualization Approach",
        "container": "Proceedings of the ICA",
        "volume": "2",
        "pages": "1-3",
        "doi": "10.5194/ica-proc-2-17-2019",
        "url": "https://doi.org/10.5194/ica-proc-2-17-2019",
    },
    "mstp": {
        "authors": "Lindsay, J.B.; Cockburn, J.M.H.; Russell, H.A.J.",
        "year": 2015,
        "title": "An integral image approach to performing multi-scale topographic position analysis",
        "container": "Geomorphology",
        "volume": "245",
        "pages": "51-61",
        "doi": "10.1016/j.geomorph.2015.05.025",
        "url": "https://doi.org/10.1016/j.geomorph.2015.05.025",
    },
    "msrm": {
        "authors": "Orengo, Hector A.; Petrie, Cameron A.",
        "year": 2018,
        "title": "Multi‐scale relief model (MSRM): a new algorithm for the visualization of subtle topographic "
        "change of variable size in digital elevation models",
        "container": "Earth Surface Processes and Landforms",
        "volume": "43",
        "pages": "1361-1369",
        "doi": "10.1002/esp.4317",
        "url": "https://doi.org/10.1002/esp.4317",
    },
    "vrm": {
        "authors": "Sappington, J. Mark; Longshore, Kathleen M.; Thompson, Daniel B.",
        "year": 2007,
        "title": "Quantifying Landscape Ruggedness for Animal Habitat Analysis: A Case Study Using Bighorn Sheep in "
        "the Mojave Desert",
        "container": "The Journal of Wildlife Management",
        "volume": "71",
        "pages": "1419-1426",
        "doi": "10.2193/2005-723",
        "url": "https://doi.org/10.2193/2005-723",
    },
    "flood": {
        "authors": "Barnes, Richard; Lehman, Clarence; Mulla, David",
        "year": 2014,
        "title": "Priority-flood: An optimal depression-filling and watershed-labeling algorithm for digital "
        "elevation models",
        "container": "Computers & Geosciences",
        "volume": "62",
        "pages": "117-127",
        "doi": "10.1016/j.cageo.2013.04.024",
        "url": "https://doi.org/10.1016/j.cageo.2013.04.024",
    },
    "d8": {
        "authors": "O'Callaghan, John F.; Mark, David M.",
        "year": 1984,
        "title": "The extraction of drainage networks from digital elevation data",
        "container": "Computer Vision, Graphics, and Image Processing",
        "volume": "28",
        "pages": "323-344",
        "doi": "10.1016/s0734-189x(84)80011-0",
        "url": "https://doi.org/10.1016/s0734-189x(84)80011-0",
    },
    "moore": {
        "authors": "Moore, I. D.; Grayson, R. B.; Ladson, A. R.",
        "year": 1991,
        "title": "Digital terrain modelling: A review of hydrological, geomorphological, and biological "
        "applications",
        "container": "Hydrological Processes",
        "volume": "5",
        "pages": "3-30",
        "doi": "10.1002/hyp.3360050103",
        "url": "https://doi.org/10.1002/hyp.3360050103",
    },
    "rough": {
        "authors": "Grohmann, Carlos Henrique; Smith, Mike J.; Riccomini, Claudio",
        "year": 2011,
        "title": "Multiscale Analysis of Topographic Surface Roughness in the Midland Valley, Scotland",
        "container": "IEEE Transactions on Geoscience and Remote Sensing",
        "volume": "49",
        "pages": "1200-1213",
        "doi": "10.1109/tgrs.2010.2053546",
        "url": "https://doi.org/10.1109/tgrs.2010.2053546",
    },
    "pca": {
        "authors": "Devereux, B.J.; Amable, G.S.; Crow, P.",
        "year": 2008,
        "title": "Visualisation of LiDAR terrain models for archaeological feature detection",
        "container": "Antiquity",
        "volume": "82",
        "pages": "470-479",
        "doi": "10.1017/s0003598x00096952",
        "url": "https://doi.org/10.1017/s0003598x00096952",
    },
    "dom": {
        "authors": "Doneus, Michael",
        "year": 2013,
        "title": "Openness as Visualization Technique for Interpretative Mapping of Airborne Lidar Derived Digital "
        "Terrain Models",
        "container": "Remote Sensing",
        "volume": "5",
        "pages": "6427-6442",
        "doi": "10.3390/rs5126427",
        "url": "https://doi.org/10.3390/rs5126427",
    },
    "rich": {
        "authors": "Barnes, Richard",
        "year": 2017,
        "title": "Parallel non-divergent flow accumulation for trillion cell digital elevation models on desktops "
        "or clusters",
        "container": "Environmental Modelling & Software",
        "volume": "92",
        "pages": "202-212",
        "doi": "10.1016/j.envsoft.2017.02.022",
        "url": "https://doi.org/10.1016/j.envsoft.2017.02.022",
    },
    "wilson": {
        "authors": "Wilson, Margaret F. J.; O’Connell, Brian; Brown, Colin; Guinan, Janine C.; Grehan, Anthony "
        "J.",
        "year": 2007,
        "title": "Multiscale Terrain Analysis of Multibeam Bathymetry Data for Habitat Mapping on the "
        "Continental Slope",
        "container": "Marine Geodesy",
        "volume": "30",
        "pages": "3-35",
        "doi": "10.1080/01490410701295962",
        "url": "https://doi.org/10.1080/01490410701295962",
    },
    "vat": {
        "authors": "Kokalj, Žiga; Somrak, Maja",
        "year": 2019,
        "title": "Why Not a Single Image? Combining Visualizations to Facilitate Fieldwork and On-Screen Mapping",
        "container": "Remote Sensing",
        "volume": "11",
        "pages": "747",
        "doi": "10.3390/rs11070747",
        "url": "https://doi.org/10.3390/rs11070747",
    },
    "mfd": {
        "authors": "Freeman, T.Graham",
        "year": 1991,
        "title": "Calculating catchment area with divergent flow based on a regular grid",
        "container": "Computers & Geosciences",
        "volume": "17",
        "pages": "413-422",
        "doi": "10.1016/0098-3004(91)90048-i",
        "url": "https://doi.org/10.1016/0098-3004(91)90048-i",
    },
    "hand": {
        "authors": "Nobre, A.D.; Cuartas, L.A.; Hodnett, M.; Rennó, C.D.; Rodrigues, G.; Silveira, A.; Waterloo, "
        "M.; Saleska, S.",
        "year": 2011,
        "title": "Height Above the Nearest Drainage – a hydrologically relevant new terrain model",
        "container": "Journal of Hydrology",
        "volume": "404",
        "pages": "13-29",
        "doi": "10.1016/j.jhydrol.2011.03.051",
        "url": "https://doi.org/10.1016/j.jhydrol.2011.03.051",
    },
    "twi": {
        "authors": "Beven, K. J.; Kirkby, M. J.",
        "year": 1979,
        "title": "A physically based, variable contributing area model of basin hydrology / Un modèle à base "
        "physique de zone d'appel variable de l'hydrologie du bassin versant",
        "container": "Hydrological Sciences Bulletin",
        "volume": "24",
        "pages": "43-69",
        "doi": "10.1080/02626667909491834",
        "url": "https://doi.org/10.1080/02626667909491834",
    },
    "sti": {
        "authors": "Moore, Ian D.; Burch, Gordon J.",
        "year": 1986,
        "title": "Physical Basis of the Length‐slope Factor in the Universal Soil Loss Equation",
        "container": "Soil Science Society of America Journal",
        "volume": "50",
        "pages": "1294-1298",
        "doi": "10.2136/sssaj1986.03615995005000050042x",
        "url": "https://doi.org/10.2136/sssaj1986.03615995005000050042x",
    },
    "quinn": {
        "authors": "Quinn, P.; Beven, K.; Chevallier, P.; Planchon, O.",
        "year": 1991,
        "title": "The prediction of hillslope flow paths for distributed hydrological modelling using digital "
        "terrain models",
        "container": "Hydrological Processes",
        "volume": "5",
        "pages": "59-79",
        "doi": "10.1002/hyp.3360050106",
        "url": "https://doi.org/10.1002/hyp.3360050106",
    },
    "tensor": {
        "authors": "Bigun, J.; Granlund, G.H.; Wiklund, J.",
        "year": 1991,
        "title": "Multidimensional orientation estimation with applications to texture analysis and optical flow",
        "container": "IEEE Transactions on Pattern Analysis and Machine Intelligence",
        "volume": "13",
        "pages": "775-790",
        "doi": "10.1109/34.85668",
        "url": "https://doi.org/10.1109/34.85668",
    },
    "wang": {
        "authors": "Wang, L.; Liu, H.",
        "year": 2006,
        "title": "An efficient method for identifying and filling surface depressions in digital elevation models "
        "for hydrologic analysis and modelling",
        "container": "International Journal of Geographical Information Science",
        "volume": "20",
        "pages": "193-213",
        "doi": "10.1080/13658810500433453",
        "url": "https://doi.org/10.1080/13658810500433453",
    },
    "geom": {
        "authors": "Jasiewicz, Jarosław; Stepinski, Tomasz F.",
        "year": 2013,
        "title": "Geomorphons — a pattern recognition approach to classification and mapping of landforms",
        "container": "Geomorphology",
        "volume": "182",
        "pages": "147-156",
        "doi": "10.1016/j.geomorph.2012.11.005",
        "url": "https://doi.org/10.1016/j.geomorph.2012.11.005",
    },
    "strahler": {
        "authors": "Strahler, Arthur N.",
        "year": 1957,
        "title": "Quantitative analysis of watershed geomorphology",
        "container": "Eos, Transactions American Geophysical Union",
        "volume": "38",
        "pages": "913-920",
        "doi": "10.1029/tr038i006p00913",
        "url": "https://doi.org/10.1029/tr038i006p00913",
    },
    "hesse": {
        "authors": "Hesse, Ralf",
        "year": 2010,
        "title": "LiDAR-derived Local Relief Models – a new tool for archaeological prospection",
        "container": "Archaeological Prospection",
        "volume": "17",
        "pages": "67-72",
        "doi": "10.1002/arp.374",
        "url": "https://onlinelibrary.wiley.com/doi/10.1002/arp.374",
    },
    "yoko": {
        "authors": "Yokoyama, Ryuzo; Shirasawa, Michio; Pike, Richard J.",
        "year": 2002,
        "title": "Visualizing Topography by Openness: A New Application of Image Processing to Digital Elevation "
        "Models",
        "container": "Photogrammetric Engineering & Remote Sensing",
        "volume": "68",
        "pages": "257-265",
        "doi": "",
        "url": "https://gbank.gsj.jp/ld/resource/geolis/200201001",
    },
    "chiba": {
        "authors": "Chiba, Tatsuro; Kaneta, Shin-ichi; Suzuki, Yusuke",
        "year": 2008,
        "title": "Red Relief Image Map: New Visualization Method for Three Dimensional Data",
        "container": "International Archives of the Photogrammetry, Remote Sensing and Spatial Information "
        "Sciences",
        "volume": "XXXVII-B2",
        "pages": "1071-1076",
        "doi": "",
        "url": "https://www.isprs.org/proceedings/XXXVII/congress/2_pdf/11_ThS-6/08.pdf",
    },
    "riley": {
        "authors": "Riley, Shawn J.; DeGloria, Stephen D.; Elliot, Robert",
        "year": 1999,
        "title": "A Terrain Ruggedness Index That Quantifies Topographic Heterogeneity",
        "container": "Intermountain Journal of Sciences",
        "volume": "5",
        "pages": "23-27",
        "doi": "",
        "url": "https://arc.lib.montana.edu/ojs/index.php/IJS/article/view/2914",
    },
    "weiss": {
        "authors": "Weiss, Andrew D.",
        "year": 2001,
        "title": "Topographic Position and Landforms Analysis",
        "container": "ESRI User Conference, San Diego (poster)",
        "volume": "",
        "pages": "",
        "doi": "",
        "url": "https://www.jennessent.com/downloads/TPI-poster-TNC_18x22.pdf",
    },
    "grass": {
        "authors": "Jasiewicz, Jarek; Stepinski, Tomek",
        "year": 2026,
        "title": "r.geomorphon",
        "container": "GRASS 8.6 Documentation",
        "volume": "",
        "pages": "",
        "doi": "",
        "url": "https://grass.osgeo.org/grass-stable/manuals/r.geomorphon.html",
    },
    "livt": {
        "authors": "Hesse, Ralf",
        "year": 2016,
        "title": "Visualisierung hochauflösender Digitaler Geländemodelle mit LiVT",
        "container": "3D-Anwendungen in der Archäologie. Berlin Studies of the Ancient World, Edition Topoi",
        "volume": "34",
        "pages": "109-128",
        "doi": "10.17171/3-34-7",
        "url": "https://edition-topoi.org/article/1042-visualisierung-hochauflosender-digitaler-gelandemodelle-mit-livt/",
    },
    "guide": {
        "authors": "Kokalj, Žiga; Hesse, Ralf",
        "year": 2017,
        "title": "Airborne laser scanning raster data visualization. A Guide to Good Practice",
        "container": "ZRC SAZU, ISBN 978-961-05-0012-4",
        "volume": "14",
        "pages": "90 pp.",
        "doi": "10.3986/9789612549848",
        "url": "https://knjigarna.zrc-sazu.si/en/publikacije/airborne-laser-scanning-raster-data-visualization-1",
    },
}

METHODS_REFERENCE = {}
# Pinned to the release tag so installed versions keep working links.
DOC_URL = f"https://github.com/jordan-zav/MorphoDEM/blob/v{__version__}/docs/"


def _add(key, summary, text, latex, parameters, sources, notes):
    original, modern = sources.split()
    METHODS_REFERENCE[key] = {
        "summary": summary,
        "formula_text": text,
        "formula_latex": latex,
        "parameters": parameters,
        "original": original,
        "modern": modern,
        "notes": notes,
    }


def _join(*pairs):
    return tuple(" ".join(filter(None, parts)) for parts in zip(*pairs))


_GRID = (
    "Cell spacing dx, dy in elevation units.",
    "Pasos dx, dy en unidades de elevación.",
)
_GRAD = (
    "p and q are eastward and southward derivatives of elevation z. Central differences become one-sided at edges. g = p² + q².",
    "p y q son derivadas de la cota z hacia el este y el sur. Se usan diferencias centrales y unilaterales en los bordes. g = p² + q².",
)
_FLAT = (
    "Flat cells have undefined aspect.",
    "La orientación queda indefinida en zonas planas.",
)
_WINDOW = (
    "Odd square width W in pixels, including the centre.",
    "Ancho cuadrado impar W en píxeles, con el centro incluido.",
)
_EDGE = (
    "Edges repeat. Missing samples invalidate the window.",
    "Se replican los bordes. Un dato ausente invalida la ventana.",
)
_UNIT = ("Output in elevation units.", "Resultado en unidades de elevación.")
_RATIO = ("Dimensionless.", "Adimensional.")
_add(
    "slope",
    (
        "Measures steepness to locate abrupt breaks in relief.",
        "Mide la inclinación para localizar cambios bruscos de relieve.",
    ),
    "β = atan(√g) × 180/π",
    r"\beta=\frac{180}{\pi}\arctan\sqrt{g}",
    _join(_GRID, ("Degrees.", "Grados.")),
    "zt flor",
    _GRAD,
)
_add(
    "aspect",
    (
        "Gives the downslope bearing for exposure analysis.",
        "Indica el rumbo de máxima bajada para analizar la exposición.",
    ),
    "A = (atan2(−p, q) × 180/π) mod 360",
    r"A=\frac{180}{\pi}\operatorname{atan2}(-p,q)\bmod 360",
    _join(
        _GRID,
        ("Degrees clockwise from north.", "Grados en sentido horario desde el norte."),
    ),
    "zt flor",
    _join(_GRAD, _FLAT),
)
for _axis, _fn, _en, _es in [
    ("northness", "cos", "north", "norte"),
    ("eastness", "sin", "east", "este"),
]:
    _add(
        _axis,
        (
            f"Projects downslope aspect onto the {_en} axis to compare exposure.",
            f"Proyecta la orientación de bajada sobre el eje {_es} para comparar exposiciones.",
        ),
        f"{_fn}(Aπ/180)",
        rf"\{_fn}(A\pi/180)",
        _join(_GRID, _RATIO),
        "zt wilson",
        _join(
            (
                "A is clockwise aspect in degrees from north.",
                "A es el rumbo en grados desde el norte en sentido horario.",
            ),
            _FLAT,
        ),
    )

_CURV = (
    "Central 3×3 differences with linear edge extension. r = zₓₓ, s = zₓᵧ, t = zᵧᵧ. g = p² + q² with p = zₓ east and q = zᵧ south.",
    "Diferencias centrales 3×3 con extensión lineal en bordes. r = zₓₓ, s = zₓᵧ, t = zᵧᵧ. g = p² + q² con p = zₓ hacia el este y q = zᵧ hacia el sur.",
)
for _kind, _description, _text, _math in [
    (
        "profile",
        (
            "Measures bending along the slope. Convex profiles are positive.",
            "Mide la flexión a lo largo de la pendiente. Los perfiles convexos son positivos.",
        ),
        "−(rp² + 2spq + tq²) / [g(1 + g)^(3/2)]",
        r"-\frac{rp^2+2spq+tq^2}{g(1+g)^{3/2}}",
    ),
    (
        "plan",
        (
            "Measures horizontal contour bending. Positive values indicate convergence.",
            "Mide la curvatura horizontal de las curvas de nivel. Los valores positivos indican convergencia.",
        ),
        "(rq² − 2spq + tp²) / g^(3/2)",
        r"\frac{rq^2-2spq+tp^2}{g^{3/2}}",
    ),
    (
        "tangential",
        (
            "Measures normal curvature along a contour. Divergent slopes are positive.",
            "Mide la curvatura normal a lo largo de una curva de nivel. Las laderas divergentes son positivas.",
        ),
        "−(rq² − 2spq + tp²) / [g√(1 + g)]",
        r"-\frac{rq^2-2spq+tp^2}{g\sqrt{1+g}}",
    ),
    (
        "mean",
        (
            "Averages principal curvatures to highlight convex ground with positive values.",
            "Promedia las curvaturas principales y resalta con valores positivos las superficies convexas.",
        ),
        "−[(1 + q²)r − 2pqs + (1 + p²)t] / [2(1 + g)^(3/2)]",
        r"-\frac{(1+q^2)r-2pqs+(1+p^2)t}{2(1+g)^{3/2}}",
    ),
    (
        "gaussian",
        (
            "Separates saddles (negative) from elliptic patches (positive).",
            "Separa las sillas de montar (negativas) de las superficies elípticas (positivas).",
        ),
        "(rt − s²) / (1 + g)²",
        r"\frac{rt-s^2}{(1+g)^2}",
    ),
]:
    _limit = "10⁻⁶" if _kind == "plan" else "10⁻¹²"
    _units = "L⁻²" if _kind == "gaussian" else "L⁻¹"
    _add(
        "curvature_" + _kind,
        _description,
        _text,
        _math,
        _join(_GRID, (f"Output {_units}.", f"Salida {_units}.")),
        "zt flor",
        _CURV
        if _kind == "gaussian"
        else _join(
            _CURV,
            (
                f"Returns zero for finite g < {_limit} on valid stencils.",
                f"Devuelve cero si g < {_limit} en vecindades válidas.",
            ),
        ),
    )

_add(
    "tpi",
    (
        "Compares elevation with its surroundings to distinguish ridges from hollows.",
        "Compara la cota con su entorno para distinguir crestas y depresiones.",
    ),
    "TPI = z − μ_W",
    r"\mathrm{TPI}=z-\mu_W",
    _join(_WINDOW, _UNIT),
    "weiss mstp",
    _join(
        _EDGE,
        (
            "μ is the square mean, including the centre.",
            "μ es la media del cuadrado, incluido el centro.",
        ),
    ),
)
_add(
    "dev",
    (
        "Standardizes local position for comparison across relief amplitudes.",
        "Estandariza la posición local para comparar distintas amplitudes de relieve.",
    ),
    "DEV = (z − μ_W)/σ_W",
    r"\mathrm{DEV}=\frac{z-\mu_W}{\sigma_W}",
    _join(_WINDOW, _RATIO),
    "weiss mstp",
    _join(
        _EDGE,
        (
            "Zero population deviation gives zero.",
            "Una desviación poblacional nula da cero.",
        ),
    ),
)
_add(
    "elevation_std",
    (
        "Measures local elevation dispersion as a roughness indicator.",
        "Mide la dispersión local de cotas como indicador de rugosidad.",
    ),
    "σ = √mean((zᵢ − μ)²)",
    r"\sigma=\sqrt{\frac1n\sum_i(z_i-\mu)^2}",
    _join(_WINDOW, _UNIT),
    "wilson rough",
    _join(_EDGE, ("Population denominator n = W².", "Denominador poblacional n = W².")),
)
for _key in ("tri", "local_relief"):
    _add(
        _key,
        (
            "Maps total local elevation range to highlight uneven terrain.",
            "Cartografía la amplitud local de cotas para resaltar terreno irregular.",
        ),
        "R = max(zᵢ) − min(zᵢ)",
        r"R_W=\max_W z-\min_W z",
        _join(_WINDOW, _UNIT),
        "wilson rough",
        _join(
            _EDGE,
            (
                "MorphoDEM uses the same range for local relief and legacy TRI. Riley uses eight differences.",
                "MorphoDEM usa el mismo rango para relieve local y TRI heredado. Riley usa ocho diferencias.",
            ),
        ),
    )
_add(
    "tri_riley",
    (
        "Measures how strongly the centre differs from its eight neighbours.",
        "Mide cuánto difiere el centro de sus ocho vecinos.",
    ),
    "TRI = √(Σ(zᵢ − z)²)",
    r"\mathrm{TRI}=\sqrt{\sum_{i=1}^8(z_i-z)^2}",
    _join(("Fixed 3×3 pixels.", "Ventana fija de 3×3 píxeles."), _UNIT),
    "riley rough",
    _EDGE,
)
_add(
    "vrm",
    (
        "Measures dispersion of surface normals to detect rough slopes.",
        "Mide la dispersión de las normales para detectar laderas rugosas.",
    ),
    "VRM = clip(1 − ‖mean((−p,q,1)/√(1+g))‖, 0, 1)",
    r"\mathrm{VRM}=\operatorname{clip}_{[0,1]}\left(1-\left\|\operatorname{mean}_W\frac{(-p,q,1)}{\sqrt{1+g}}\right\|\right)",
    _join(_GRID, _WINDOW, _RATIO),
    "vrm rough",
    _join(_GRAD, _EDGE),
)
_add(
    "surface_area_ratio",
    (
        "Estimates surface area per unit of horizontal area.",
        "Estima la superficie por unidad de área horizontal.",
    ),
    "Aₛ/Aₕ = √(1 + g)",
    r"A_s/A_h=\sqrt{1+g}",
    _join(_GRID, _RATIO),
    "wilson rough",
    _join(
        _GRAD,
        (
            "Local tangent plane approximation.",
            "Aproximación por el plano tangente local.",
        ),
    ),
)


_LIGHT = (
    "H is hillshade at compass azimuth a, light altitude h, aspect A and slope β after vertical scaling. Values saturate at 0 and 255.",
    "H es el sombreado con acimut a, altura solar h, orientación A y pendiente β tras escalar la vertical. Se limita a 0 y 255.",
)
_add(
    "hillshade",
    (
        "Simulates directional lighting to reveal scarps.",
        "Simula iluminación direccional para revelar escarpes.",
    ),
    "H = clip(255[sin h cos β + cos h sin β cos(a − A)], 0, 255)",
    r"H=255\max(0,\sin h\cos\beta+\cos h\sin\beta\cos(a-A))",
    _join(
        _GRID,
        (
            "First azimuth in degrees (API default 0°, Processing 45°), h = 45°, vertical factor 1.",
            "Primer acimut en grados (API 0°, Processing 45°), h = 45°, factor vertical 1.",
        ),
    ),
    "horn guide",
    _join(
        _LIGHT,
        (
            "Central differences replace the weighted Horn stencil.",
            "Las diferencias centrales sustituyen al esquema ponderado de Horn.",
        ),
    ),
)
_add(
    "multidirectional_hillshade",
    (
        "Reduces lighting bias by averaging eight views.",
        "Reduce el sesgo de iluminación al promediar ocho vistas.",
    ),
    "Σ(i=0…7) H(45°i)/8",
    r"\frac18\sum_{i=0}^7H(45^\circ i)",
    _join(
        _GRID,
        (
            "h = 45°, vertical factor 1, range 0–255.",
            "h = 45°, factor vertical 1, rango 0–255.",
        ),
    ),
    "horn guide",
    _LIGHT,
)
_add(
    "hillshade_pca",
    (
        "Captures the strongest shared variation in directional shading.",
        "Extrae la variación dominante de los sombreados direccionales.",
    ),
    "X = H − mean(H), X = UΣVᵀ, PC1 = minmax(Xv₁)",
    r"X_{ij}=H_{ij}-\bar H_j,\quad X=U\Sigma V^\top,\quad P=\frac{Xv_1-\min(Xv_1)}{\max(Xv_1)-\min(Xv_1)}",
    _join(
        _GRID,
        (
            "N ≥ 2 equally spaced lights, altitude (°), vertical factor. Output 0–1.",
            "N ≥ 2 luces equidistantes, altura (°), factor vertical. Salida 0–1.",
        ),
    ),
    "pca guide",
    (
        "Centre each band on common valid pixels. Orient PC1 towards mean shade, breaking zero correlation by a positive largest absolute loading. Constant scenes yield NoData. Full grid required.",
        "Se centra cada banda sobre píxeles válidos comunes. PC1 se orienta hacia el sombreado medio. Si la correlación es nula, la carga de mayor magnitud queda positiva. Las escenas constantes dan NoData. Se usa toda la malla.",
    ),
)
_RAYS = (
    "hᵢ = max atan(Δz/d) along each rounded ray at physical distance d. Edges repeat and NoData stops the ray.",
    "hᵢ = máx atan(Δz/d) en cada rayo redondeado a distancia física d. Se replican los bordes y NoData corta el rayo.",
)
_RAD = _join(
    _GRID,
    (
        "Radius floor(W/2) pixels, 16 directions.",
        "Radio floor(W/2) píxeles, 16 direcciones.",
    ),
)
_add(
    "positive_openness",
    (
        "Highlights exposed ridges with large sky angles.",
        "Resalta crestas expuestas con ángulos de cielo amplios.",
    ),
    "O⁺ = 90° − mean(hᵢ)",
    r"O^+(z)=90^\circ-\frac1{16}\sum_i h_i(z)",
    _RAD,
    "yoko dom",
    _RAYS,
)
_add(
    "negative_openness",
    (
        "Highlights enclosed valleys by reversing the surface.",
        "Resalta valles encajados al invertir la superficie.",
    ),
    "O⁻ = 90° − mean(hᵢ(−z))",
    r"O^-(z)=90^\circ-\frac1{16}\sum_i h_i(-z)",
    _RAD,
    "yoko dom",
    _RAYS,
)
_add(
    "openness_difference",
    (
        "Separates convex from concave relief without lighting.",
        "Separa relieve convexo y cóncavo sin iluminación.",
    ),
    "D = (O⁺ − O⁻)/2",
    r"D=\frac{O^+(z)-O^+(-z)}2",
    _RAD,
    "yoko chiba",
    _join(
        _RAYS,
        (
            "MorphoDEM combines openness on z and −z in degrees.",
            "MorphoDEM combina la apertura sobre z y −z en grados.",
        ),
    ),
)
_add(
    "sky_view_factor",
    (
        "Estimates visible sky to distinguish enclosed terrain.",
        "Estima el cielo visible para distinguir terreno encajado.",
    ),
    "SVF = mean(1 − sin(max(hᵢ, 0)))",
    r"V=\frac1{16}\sum_i[1-\sin(\max(h_i,0))]",
    _join(_RAD, _RATIO),
    "svf guide",
    _RAYS,
)
_FLEX = _join(
    _GRID,
    (
        "Radius floor(W/2) pixels, N ≥ 4 rays, azimuth a (°). Output 0–1.",
        "Radio floor(W/2) píxeles, N ≥ 4 rayos, acimut a (°). Salida 0–1.",
    ),
)
_add(
    "anisotropic_svf",
    (
        "Emphasizes visibility along a chosen axis.",
        "Realza la visibilidad a lo largo de un eje elegido.",
    ),
    "wᵢ = cos²(θᵢ − a), V = Σwᵢ[1 − sin(max(hᵢ,0))]/Σwᵢ",
    r"w_i=\cos^2(\theta_i-a),\quad V=\frac{\sum_i w_i[1-\sin(\max(h_i,0))]}{\sum_i w_i}",
    _FLEX,
    "svf guide",
    _join(
        _RAYS,
        (
            "MorphoDEM weights finite horizons symmetrically about the axis. Zero total weight gives NoData.",
            "MorphoDEM pondera simétricamente los horizontes válidos respecto al eje. Un peso total nulo da NoData.",
        ),
    ),
)
_add(
    "local_dominance",
    (
        "Measures whether surrounding terrain rises or falls away from the centre.",
        "Mide si el terreno circundante asciende o desciende desde el centro.",
    ),
    "D = mean(atan2(zᵢ − z, dᵢ)) × 180/π",
    r"D=\frac{180}{n\pi}\sum_i\operatorname{atan2}(z_i-z,d_i)",
    _join(
        _GRID,
        (
            "Inner and outer radii in pixels, ray count, result in degrees.",
            "Radios interior y exterior en píxeles, número de rayos, resultado en grados.",
        ),
    ),
    "livt guide",
    (
        "MorphoDEM omits observer height and averages signed angles over distinct offsets per ray inside the inclusive ring. Edges and gaps stop sampling. Positive values indicate higher surroundings.",
        "MorphoDEM omite la altura del observador y promedia ángulos con signo en posiciones distintas por rayo dentro del anillo inclusivo. Bordes y vacíos interrumpen el muestreo. Los valores positivos indican un entorno más alto.",
    ),
)
_GAUSS = _join(
    _GRID,
    _WINDOW,
    _UNIT,
    ("R = floor(W/2) min(dx,dy), σ = R/2.", "R = floor(W/2) mín(dx,dy), σ = R/2."),
)
_add(
    "slrm",
    (
        "Removes a smooth trend to expose small elevation anomalies.",
        "Elimina una tendencia suave para revelar pequeñas anomalías de cota.",
    ),
    "S = z − Σwᵢzᵢ/Σwᵢ, wᵢ = exp(−dᵢ²/(2σ²))",
    r"S=z-\frac{\sum_i w_i z_i}{\sum_i w_i},\quad w_i=e^{-d_i^2/(2\sigma^2)}",
    _GAUSS,
    "hesse guide",
    (
        "MorphoDEM uses finite samples in a disk of radius R and omits trend reconstruction.",
        "MorphoDEM usa muestras válidas en un disco de radio R y omite la reconstrucción de la tendencia.",
    ),
)
_add(
    "lrm_hesse",
    (
        "Reconstructs background elevation to isolate local earthworks.",
        "Reconstruye la cota de fondo para aislar movimientos de tierra locales.",
    ),
    "L = z − Σ(zᵢ/dᵢ²)/Σ(1/dᵢ²)",
    r"L=z-\frac{\sum_i z_i/d_i^2}{\sum_i 1/d_i^2}",
    _GAUSS,
    "hesse guide",
    (
        "MorphoDEM interpolates DEM heights at linear zero crossings of the SLRM residual on horizontal and vertical edges. Exact zeros remain zero. Without anchors within R, SLRM is retained.",
        "MorphoDEM interpola cotas del MDE en cruces lineales por cero del residuo SLRM en aristas horizontales y verticales. Los ceros exactos se conservan. Sin puntos de apoyo dentro de R se mantiene SLRM.",
    ),
)
_SCALES = (
    "Odd widths ≥ 3 pixels (default 5, 11, 21).",
    "Anchos impares ≥ 3 píxeles (por defecto 5, 11, 21).",
)
_add(
    "msrm",
    (
        "Combines residual relief at several feature sizes.",
        "Combina relieve residual a varios tamaños de rasgo.",
    ),
    "M = mean_W(z − μ_W)",
    r"M=\frac1n\sum_{W}(z-\mu_W)",
    _join(_SCALES, _UNIT),
    "msrm guide",
    _join(
        _EDGE,
        (
            "MorphoDEM averages residuals from square moving windows instead of differencing successive smooths.",
            "MorphoDEM promedia residuos respecto a la media de cada ventana cuadrada en lugar de restar suavizados sucesivos.",
        ),
    ),
)
_add(
    "mstp",
    (
        "Retains the strongest signed topographic position across scales.",
        "Conserva la posición topográfica con signo de mayor magnitud entre escalas.",
    ),
    "M = DEV(k), k = argmax |DEV(W)|",
    r"M=\mathrm{DEV}_{k},\quad k=\min\arg\max_i|\mathrm{DEV}_{W_i}|",
    _join(("Exactly three scales.", "Exactamente tres escalas."), _SCALES, _RATIO),
    "weiss mstp",
    (
        "MorphoDEM selects one signed DEV band. The first valid scale wins ties. All invalid gives NoData.",
        "MorphoDEM selecciona una banda DEV con signo. En empates prevalece la primera escala válida. Sin escalas válidas se devuelve NoData.",
    ),
)
_add(
    "vat",
    (
        "Combines shading and sky exposure for archaeological inspection.",
        "Combina sombreado y exposición al cielo para la inspección arqueológica.",
    ),
    "V = clip((H/255 + 1 − β/90° + O⁺/180° + SVF)/4, 0, 1)",
    r"V=\frac14\left(\frac H{255}+1-\frac{\beta}{90^\circ}+\frac{O^+}{180^\circ}+\mathrm{SVF}\right)",
    _join(
        _FLEX,
        ("Light altitude (°), vertical factor.", "Altura solar (°), factor vertical."),
    ),
    "vat svf",
    (
        "MorphoDEM averages four grayscale components equally. Vertical scaling applies only to hillshade H. Slope β uses original heights. Both sky terms require all rays.",
        "MorphoDEM promedia cuatro componentes en gris con pesos iguales. El factor vertical solo afecta al sombreado H. La pendiente β usa cotas originales. Ambos términos de cielo requieren todos los rayos.",
    ),
)


_RR = (
    "Experimental MorphoDEM scalar composition. Classic RRIM uses slope and differential openness. N(x) = (x − min)/(max − min) uses global finite extrema and maps constants to zero.",
    "Composición escalar experimental de MorphoDEM. El RRIM clásico usa pendiente y apertura diferencial. N(x) = (x − mín)/(máx − mín) usa extremos globales válidos y convierte las constantes en cero.",
)
_BASE = (
    "B = 0.6 N(local range) + 0.4 N(slope in degrees).",
    "B = 0.6 N(rango local) + 0.4 N(pendiente en grados).",
)
_AXIS = (
    "Angles a in degrees from east towards increasing rows.",
    "Ángulos a en grados desde el este hacia las filas crecientes.",
)
_MULTI = (
    "Scale widths in pixels (API default 5, 15, 45).",
    "Anchos de escala en píxeles (API 5, 15, 45).",
)
_TENSOR = (
    "X, Y, Z are window means of p², pq, q². φ = atan2(2Y,X−Z)/2. C = √((X−Z)²+4Y²)/(X+Z+10⁻⁹). Empty angles give alignment 1.",
    "X, Y, Z son medias de p², pq, q² en la ventana. φ = atan2(2Y,X−Z)/2. C = √((X−Z)²+4Y²)/(X+Z+10⁻⁹). Sin ángulos, la alineación vale 1.",
)
_DIRECT = (
    "D = N(maxₐ |p cos a + q sin a|), zero without angles.",
    "D = N(máxₐ |p cos a + q sin a|), cero sin ángulos.",
)
_add(
    "rrim_baseline",
    (
        "Blends relief range and slope to highlight steep, broken terrain.",
        "Combina rango local y pendiente para resaltar terreno escarpado.",
    ),
    "B = 0.6 N(max z − min z) + 0.4 N(β)",
    r"B_W=0.6N(\max_W z-\min_W z)+0.4N(\beta)",
    _join(_GRID, _WINDOW),
    "chiba rrim",
    _join(_RR, _BASE),
)
_add(
    "rrim_multiscale",
    (
        "Averages relief contrast across feature sizes.",
        "Promedia el contraste del relieve a distintas escalas.",
    ),
    "mean_W(B_W)",
    r"\frac1n\sum_W B_W",
    _join(_GRID, _MULTI),
    "chiba rrim",
    _join(_RR, _BASE),
)
for _multi in (False, True):
    _suffix = "_multiscale" if _multi else ""
    _size = _MULTI if _multi else _WINDOW
    _avg = (
        (
            "The arithmetic mean combines all scales.",
            "La media aritmética combina todas las escalas.",
        )
        if _multi
        else ("", "")
    )
    _add(
        "rrim_anisotropic" + _suffix,
        (
            "Highlights gradients along selected axes.",
            "Resalta gradientes en los ejes seleccionados.",
        ),
        "mean_W((1−w)B_W + wD)" if _multi else "A = (1−w)B + wD",
        r"\frac1n\sum_W[(1-w)B_W+wD]" if _multi else r"A_W=(1-w)B_W+wD",
        _join(
            _GRID,
            _size,
            _AXIS,
            ("Directional weight 0 ≤ w ≤ 1.", "Peso direccional 0 ≤ w ≤ 1."),
        ),
        "chiba rrim",
        _join(_RR, _BASE, _DIRECT, _GRAD, _avg),
    )
    _add(
        "rrim_structural" + _suffix,
        (
            "Detects aligned gradients using tensor coherence.",
            "Detecta gradientes alineados mediante la coherencia del tensor.",
        ),
        "mean_W(N(C_W maxₐ |cos(φ_W − a)|))"
        if _multi
        else "T = N(C maxₐ |cos(φ − a)|)",
        r"\frac1n\sum_W N(C_W\max_a|\cos(\phi_W-a)|)"
        if _multi
        else r"T_W=N(C_W\max_a|\cos(\phi_W-a)|)",
        _join(_GRID, _size, _AXIS),
        "tensor rrim",
        _join(_RR, _TENSOR, _GRAD, _avg),
    )
_add(
    "rrim_plus",
    (
        "Combines directional contrast, dispersion and alignment for lineament inspection.",
        "Combina contraste direccional, dispersión y alineación para examinar lineamientos.",
    ),
    "N((1−u−v−w)B + u(0.3B+0.7D) + vN(σ) + wT)",
    r"N((1-u-v-w)B+u(0.3B+0.7D)+vN(\sigma_W)+wT)",
    _join(
        _GRID,
        _WINDOW,
        _AXIS,
        (
            "Weights u, v, w for anisotropy, roughness and structure ≥ 0, sum ≤ 1.",
            "Pesos u, v, w de anisotropía, rugosidad y estructura ≥ 0, suma ≤ 1.",
        ),
    ),
    "chiba tensor",
    _join(
        _RR,
        _BASE,
        _DIRECT,
        (
            "σ is population deviation. T is the RRIM structural response.",
            "σ es la desviación poblacional. T es la respuesta RRIM estructural.",
        ),
    ),
)

_LOS = (
    "On each of eight rays, H and L are maximum and minimum atan2(Δz,d). Ties and max(|H|,|L|) ≤ θ give zero. NoData stops a ray. All eight rays must contribute. Basic anglev1 without extended correction.",
    "En cada uno de ocho rayos, H y L son el máximo y el mínimo de atan2(Δz,d). Empates y máx(|H|,|L|) ≤ θ dan cero. NoData corta el rayo. Se requieren los ocho rayos. Se usa anglev1 sin corrección extendida.",
)
_SEARCH = (
    "Odd W ≥ 5 pixels, skip initial steps, θ in degrees. d < floor(W/2) max(dx,dy).",
    "W impar ≥ 5 píxeles, pasos iniciales omitidos, θ en grados. d < floor(W/2) máx(dx,dy).",
)
_add(
    "geomorphons",
    (
        "Classifies terrain into ten landforms from lines of sight.",
        "Clasifica el terreno en diez formas mediante líneas de visión.",
    ),
    "s = sign(|H| − |L|), F = T(n−, n+)",
    r"s_i=\operatorname{sgn}(|H_i|-|L_i|)\,\mathbf{1}_{\max(|H_i|,|L_i|)>\theta},\quad F=T(n_-,n_+)",
    _SEARCH,
    "geom grass",
    _join(
        _LOS,
        (
            "T uses the counts of negative and positive signs. Classes 1–10 are flat, peak, ridge, shoulder, spur, slope, hollow, footslope, valley and pit.",
            "T usa los recuentos de signos negativos y positivos. Las clases 1–10 corresponden, en orden, a llanura, cima, cresta, hombro, espolón, ladera, concavidad, pie de ladera, valle y depresión.",
        ),
    ),
)
_add(
    "geomorphon_ternary",
    (
        "Groups equivalent landform patterns regardless of orientation.",
        "Agrupa patrones equivalentes independientemente de su orientación.",
    ),
    "s = sign(|H| − |L|), code = min Σ(i=0…7) (sᵢ + 1)3ⁱ",
    r"P=\min_{\pi\in D_8}\sum_{i=0}^7(s_{\pi(i)}+1)3^i",
    _SEARCH,
    "geom grass",
    _join(
        _LOS,
        (
            "MorphoDEM takes the minimum over eight rotations and their reflections, giving 498 possible codes.",
            "MorphoDEM toma el mínimo de ocho rotaciones y sus reflejos, lo que da 498 códigos posibles.",
        ),
    ),
)

_FLOW = (
    "Priority-Flood opens edges and cells touching NoData. Flats drain to the flood parent. The entire grid is used.",
    "Priority-Flood abre los bordes y las celdas junto a NoData. Las zonas planas drenan al predecesor del relleno. Se usa toda la malla.",
)
_D8 = _join(
    _FLOW,
    (
        "F is filled elevation and r is the receiver. D8 selects the steepest positive drop per distance. Ties follow clockwise order from north.",
        "F es la cota rellena y r el receptor. D8 elige el mayor descenso positivo por distancia. Los empates se resuelven en sentido horario desde el norte.",
    ),
)
_MFD = _join(
    _FLOW,
    (
        "Freeman fractions use downhill slopes s = max(0, ΔF/d) raised to 1.1, without contour weights.",
        "Las fracciones de Freeman usan pendientes de bajada s = máx(0, ΔF/d) elevadas a 1.1, sin pesos de contorno.",
    ),
)
_add(
    "fill_depressions",
    (
        "Raises closed depressions to their spill level for routing.",
        "Eleva depresiones cerradas hasta su nivel de desborde para calcular el drenaje.",
    ),
    "Fⱼ = max(zⱼ,Fᵢ)",
    r"F_j=\max(z_j,F_i)",
    _join(("Eight neighbours.", "Ocho vecinos."), _UNIT),
    "wang flood",
    _join(
        _FLOW,
        (
            "Pop the lowest filled cell i, breaking ties by row-major index. Mark each unseen neighbour j on insertion. No elevation increment.",
            "Se extrae la celda rellena más baja i, con desempate por índice de fila y columna. Se marca cada vecino nuevo j al insertarlo. Sin incremento de cota.",
        ),
    ),
)
_add(
    "flow_direction_d8",
    (
        "Identifies one downstream receiver per cell.",
        "Identifica un receptor aguas abajo por celda.",
    ),
    "r(i) = argmaxⱼ (Fᵢ − Fⱼ)/dᵢⱼ",
    r"r(i)=\arg\max_j\frac{F_i-F_j}{d_{ij}}",
    _join(
        _GRID,
        (
            "0 outlet, 1–8 clockwise from north.",
            "0 salida, 1–8 en sentido horario desde el norte.",
        ),
    ),
    "d8 flood",
    _D8,
)
_add(
    "flow_accumulation_d8",
    (
        "Counts contributing cells, including the centre, to trace channels.",
        "Cuenta celdas aportantes, incluido el centro, para trazar cauces.",
    ),
    "Cᵢ = 1 + Σ[r(j)=i] Cⱼ",
    r"C_i=1+\sum_{j:r(j)=i}C_j",
    _join(_GRID, ("Cell count.", "Número de celdas.")),
    "d8 rich",
    _D8,
)
_add(
    "flow_accumulation_mfd",
    (
        "Distributes contributing area among downhill neighbours.",
        "Reparte el área aportante entre vecinos descendentes.",
    ),
    "Cᵢ = 1 + Σⱼ Cⱼ wⱼᵢ, wⱼᵢ = sⱼᵢ^1.1/Σₖ sⱼₖ^1.1",
    r"C_i=1+\sum_j C_j\frac{s_{ji}^{1.1}}{\sum_k s_{jk}^{1.1}}",
    _join(
        _GRID,
        ("Fractional cells including self.", "Celdas fraccionarias con aporte propio."),
    ),
    "mfd flood",
    _MFD,
)
_add(
    "flow_length_d8",
    (
        "Measures downstream path length to the outlet.",
        "Mide el recorrido aguas abajo hasta la salida.",
    ),
    "Lᵢ = d(i,r) + Lᵣ",
    r"L_i=d_{i,r(i)}+L_{r(i)},\quad L_{\rm outlet}=0",
    _join(
        _GRID,
        (
            "Horizontal units, zero at outlets.",
            "Unidades horizontales, cero en salidas.",
        ),
    ),
    "d8 flood",
    _D8,
)
_add(
    "drainage_basins_d8",
    (
        "Groups cells draining to the same outlet.",
        "Agrupa celdas que drenan a una misma salida.",
    ),
    "Bᵢ = B[r(i)]",
    r"B_i=B_{r(i)}",
    _join(
        _GRID,
        (
            "Outlet IDs start at one in row-major order.",
            "Las salidas se numeran desde uno por filas.",
        ),
    ),
    "d8 flood",
    _D8,
)
_STREAM = _join(
    _GRID,
    (
        "Stream threshold ≥ 1 contributing cell (default 50).",
        "Umbral de cauce ≥ 1 celda aportante (por defecto 50).",
    ),
)
_add(
    "stream_order_strahler",
    (
        "Ranks channel branches by tributary hierarchy.",
        "Ordena los tramos por jerarquía de afluentes.",
    ),
    "order = max(1, m + I(count(m) ≥ 2))",
    r"O=\max(1,m+\mathbf{1}_{n_m\ge 2})",
    _STREAM,
    "strahler d8",
    _join(
        _D8,
        (
            "m is the highest incoming order. Sources start at 1 and non-stream cells are 0.",
            "m es el máximo orden entrante. Las cabeceras empiezan en 1 y fuera del cauce se asigna 0.",
        ),
    ),
)
_add(
    "hand",
    (
        "Measures vertical separation from the first downstream stream cell j.",
        "Mide la separación vertical respecto a la primera celda de cauce aguas abajo j.",
    ),
    "HAND = max(0,Fᵢ − Fⱼ)",
    r"\mathrm{HAND}_i=\max(0,F_i-F_j)",
    _join(_STREAM, _UNIT),
    "hand flood",
    _join(
        _D8,
        (
            "F is filled elevation. Streams have zero height. Disconnected paths give NoData.",
            "F es la cota rellena. Los cauces tienen altura cero. Las rutas desconectadas dan NoData.",
        ),
    ),
)
_AREA = (
    "Specific area a = C√(dx dy) uses contributing count C including self. b is the gradient magnitude on the filled DEM.",
    "El área específica a = C√(dx dy) usa el aporte C incluida la propia celda. b es la magnitud del gradiente en el MDE relleno.",
)
for _routing in ("d8", "mfd"):
    _add(
        "twi_" + _routing,
        (
            "Estimates relative wetness from contributing area and slope.",
            "Estima humedad relativa a partir de área aportante y pendiente.",
        ),
        "TWI = ln(a/max(b,10⁻⁶))",
        r"\mathrm{TWI}=\ln\frac{a}{\max(b,10^{-6})}",
        _join(
            _GRID,
            (
                "a in horizontal units. Log index.",
                "a en unidades horizontales. Índice logarítmico.",
            ),
        ),
        "twi quinn" if _routing == "d8" else "twi mfd",
        _join(_D8 if _routing == "d8" else _MFD, _AREA),
    )
_add(
    "wetness_proxy",
    (
        "Highlights low gradients relative to local relief.",
        "Resalta gradientes bajos en relación con el relieve local.",
    ),
    "ln((max z − min z + 1)/(√g + 10⁻⁶))",
    r"\ln\frac{\max_W z-\min_W z+1}{\sqrt{g}+10^{-6}}",
    _join(_GRID, _WINDOW),
    "twi moore",
    _join(
        _GRAD,
        (
            "MorphoDEM replaces specific area with local range plus one elevation unit. This unit-sensitive log index has no flow routing.",
            "MorphoDEM sustituye el área específica por el rango local más una unidad de elevación. Este índice logarítmico depende de las unidades y prescinde del enrutamiento.",
        ),
    ),
)
_add(
    "spi_d8",
    (
        "Maps potential flow concentration on steep slopes.",
        "Representa la concentración potencial de flujo en pendientes fuertes.",
    ),
    "SPI = ln(max(ab,10⁻⁶))",
    r"\mathrm{SPI}=\ln(\max(ab,10^{-6}))",
    _join(
        _GRID,
        (
            "Log index, a in horizontal units.",
            "Índice logarítmico, a en unidades horizontales.",
        ),
    ),
    "moore d8",
    _join(
        _D8,
        _AREA,
        (
            "MorphoDEM logs the floored product.",
            "MorphoDEM aplica el logaritmo al producto con límite inferior.",
        ),
    ),
)
_add(
    "sti_d8",
    (
        "Estimates relative sediment transport potential.",
        "Estima el potencial relativo de transporte de sedimentos.",
    ),
    "STI = (a/22.13)^0.6 [b/(0.0896√(1+b²))]^1.3",
    r"\mathrm{STI}=\left(\frac{a}{22.13}\right)^{0.6}\left(\frac{b}{0.0896\sqrt{1+b^2}}\right)^{1.3}",
    _join(("Spacing and elevations in metres.", "Pasos y cotas en metros."), _RATIO),
    "sti moore",
    _join(_D8, _AREA),
)


def citation_text(key):
    """Format a complete bibliographic record with a resolvable link."""
    ref = SOURCES[key]
    publication = ", ".join(
        filter(None, (ref["container"], ref["volume"], ref["pages"]))
    )
    url = "https://doi.org/" + ref["doi"] if ref["doi"] else ref["url"]
    return f"{ref['authors']} ({ref['year']}). {ref['title']}. {publication}. {url}"


def citation_html(key):
    """Format a safe citation for the Qt rich text viewer."""
    body, url = citation_text(key).rsplit(" ", 1)
    return f'{escape(body)} <a href="{escape(url)}">{escape(SOURCES[key]["doi"] or "URL")}</a>'


def short_citation(key):
    """Return a short source label for limited screen space."""
    ref = SOURCES[key]
    names = [a.split(",")[0] for a in ref["authors"].split("; ")]
    label = " & ".join(names) if len(names) < 3 else names[0] + " et al."
    return f"{label}, {ref['year']}"


def method_help(method, es=False, *, html=True):
    """Render one card in English or Spanish for Qt or plain text."""
    entry = METHODS_REFERENCE[method]
    labels = (
        ("Fórmula", "Parámetros", "Origen o base", "Implementación o contexto")
        if es
        else ("Formula", "Parameters", "Original or basis", "Implementation or context")
    )
    lines = [
        entry["summary"][es],
        entry["formula_text"],
        entry["parameters"][es],
        entry["notes"][es],
    ]
    if not html:
        if method in HYDROLOGY_METHODS:
            lines[3] += "\n\n" + hydrology_guidance(es, style="text")
        return "\n\n".join(
            [
                lines[0],
                labels[0] + " — " + lines[1],
                labels[1] + " — " + lines[2],
                lines[3],
                *(
                    labels[i + 2] + " — " + citation_text(entry[k])
                    for i, k in enumerate(("original", "modern"))
                ),
            ]
        )
    summary, formula, params, notes = map(escape, lines)
    if method in HYDROLOGY_METHODS:
        notes += "</p><p>" + hydrology_guidance(es)
    return (
        f"<p>{summary}</p><p><b>{labels[0]}</b><br>{formula}</p><p><b>{labels[1]}</b><br>{params}</p>"
        f"<p>{notes}</p>" + _citations(entry["original"], entry["modern"], es)
    )


def _citations(original, modern, es):
    a, b = (
        ("Origen o base", "Implementación o contexto")
        if es
        else ("Original or basis", "Implementation or context")
    )
    return f"<p><b>{a}</b><br>{citation_html(original)}</p><p><b>{b}</b><br>{citation_html(modern)}</p>"


def help_url(method=None, es=False):
    """Return the reference chapter or its stable method anchor."""
    return (
        DOC_URL
        + ("METHODS.es.md" if es else "METHODS.md")
        + ("#" + method.replace("_", "-") if method else "")
    )


TOOL_LABELS = {
    "rrim_generator": "RRIM classic generator",
    "rrim_rgb_composer": "RRIM classic RGB composer",
    "mdem_curvature": "Curvature set (profile, plan, mean)",
    "mdem_tpi_twi": "TPI and wetness proxy",
    "mdem_geomorphons": "Geomorphons, simplified (legacy)",
    "mdem_geomorphons_los": "Geomorphons, line of sight (10 forms)",
    "mdem_suite_compute": "Compute any method",
    "mdem_suite_compute_batch": "Compute any method on a folder of DEMs",
    "mdem_suite_benchmark": "Benchmark methods",
    "mdem_suite_benchmark_batch": "Benchmark methods on a folder of DEMs",
    "run_recipe": "Run portable recipe",
}

_SETS = {
    "mdem_curvature": ("curvature_profile", "curvature_plan", "curvature_mean"),
    "mdem_tpi_twi": ("tpi", "wetness_proxy"),
    "mdem_geomorphons_los": ("geomorphons", "geomorphon_ternary"),
}
_FIXED = {
    "rrim_generator": (
        "chiba",
        "rrim",
        (
            "Produces native QGIS slope and differential openness for classic RRIM.",
            "Genera pendiente nativa de QGIS y apertura diferencial para RRIM clásico.",
        ),
        "Op(z) = mean(90° − max atan(Δz/d)), D = (Op(z) − Op(−z))/2",
        (
            "Projected north-up DEM, matching units, vertical factor 1. Radius 10 cells, 16 directions. Missing samples are skipped. Optional displays clip slope to 0–90° and D to ±50°. Use distinct new output files.",
            "MDE proyectado con norte arriba, unidades iguales y factor vertical 1. Radio 10 celdas, 16 direcciones. Se omiten muestras ausentes. La visualización opcional limita pendiente a 0–90° y D a ±50°. Se requieren archivos nuevos distintos.",
        ),
    ),
    "rrim_rgb_composer": (
        "chiba",
        "rrim",
        (
            "Combines aligned slope and differential openness rasters into an RGB GeoTIFF.",
            "Combina rásteres alineados de pendiente y apertura diferencial en un GeoTIFF RGB.",
        ),
        "RGB = round(Reds(β/βmax) × clip((D − Dmin)/(Dmax − Dmin),0,1))",
        (
            "Slope limit and openness bounds in degrees. Linear interpolation on the nine-stop red ramp, 8 bits per channel. Input grids must match.",
            "Límite de pendiente y extremos de apertura en grados. Interpolación lineal en nueve tonos de rojo, 8 bits por canal. Las mallas deben coincidir.",
        ),
    ),
    "mdem_geomorphons": (
        "geom",
        "grass",
        (
            "MorphoDEM legacy model samples eight endpoints. It uses nine classes instead of the line-of-sight table.",
            "El modelo heredado de MorphoDEM muestrea ocho extremos. Usa nueve clases en lugar de la matriz de líneas de visión.",
        ),
        "P = count(Δz > t), N = count(Δz < −t), confidence = |P − N|/8",
        (
            "Radius in cells, t in elevation units. In order, assign 0 for P=N=0, 1 for P≥6 and N=0, 2 for N≥6 and P=0, 3 for both ≥4, 4 for N≥4 and P≤2, 5 for P≥4 and N≤2, 6 for N>P, 7 for P>N, otherwise 8. Confidence measures imbalance.",
            "Radio en celdas, t en unidades de cota. En orden, 0 si P=N=0, 1 si P≥6 y N=0, 2 si N≥6 y P=0, 3 si ambos ≥4, 4 si N≥4 y P≤2, 5 si P≥4 y N≤2, 6 si N>P, 7 si P>N y 8 en otro caso. La confianza mide desequilibrio.",
        ),
    ),
}
_RUNS = {
    "mdem_suite_compute": (
        "Computes one selected method on a DEM. The GeoTIFF has a metadata sidecar.",
        "Calcula un método sobre el MDE. El GeoTIFF lleva un archivo de metadatos.",
    ),
    "mdem_suite_compute_batch": (
        "Applies the selected method to each DEM matching the folder pattern.",
        "Aplica el método elegido a cada MDE que coincide con el patrón de carpeta.",
    ),
    "run_recipe": (
        "Runs every JSON product on the original DEM in a fresh folder. The manifest records status and hashes. Cancellation preserves completed products.",
        "Ejecuta cada producto JSON sobre el MDE original en una carpeta nueva. El manifiesto registra estado y hashes. La cancelación conserva los productos terminados.",
    ),
    "mdem_suite_benchmark": (
        "Times seven RRIM variants on a supplied or synthetic grid.",
        "Cronometra siete variantes RRIM sobre una malla suministrada o sintética.",
    ),
    "mdem_suite_benchmark_batch": (
        "Times seven RRIM variants for each DEM matching the folder pattern.",
        "Cronometra siete variantes RRIM por cada MDE que coincide con el patrón de carpeta.",
    ),
}


def tool_help(tool, es=False, *, overview=False):
    """Describe fixed tools without attributing orchestration to scientific authors."""
    if tool in _SETS:
        prefix = {
            "mdem_tpi_twi": (
                "TPI uses both windows. Wetness uses the smaller window.",
                "TPI usa ambas ventanas. La humedad usa la menor.",
            ),
            "mdem_geomorphons_los": (
                "Radius R in cells corresponds to W = 2R + 1.",
                "El radio R en celdas equivale a W = 2R + 1.",
            ),
        }.get(tool, ("", ""))
        if overview:
            return prefix[es]
        return prefix[es] + "".join(
            f"<h3>{escape(method_label(m))}</h3>" + method_help(m, es)
            for m in _SETS[tool]
        )
    if tool in _FIXED:
        a, b, summary, formula, params = _FIXED[tool]
        return (
            f"<p>{summary[es]}</p><b>{'Fórmula' if es else 'Formula'}</b><br>{escape(formula)}<p><b>{'Parámetros' if es else 'Parameters'}</b><br>{params[es]}</p>"
            + _citations(a, b, es)
        )
    bench = "benchmark" in tool
    formula = "μ = Σtᵢ/n, σ = √(Σ(tᵢ−μ)²/n)" if bench else "Yᵢ = fᵢ(DEM, θᵢ)"
    params = (
        (
            "Repetitions n, runtime t in ms, window and scales in pixels.",
            "Repeticiones n, tiempo t en ms, ventana y escalas en píxeles.",
        )
        if bench
        else (
            "Each method f uses its own parameters θ. Windows and tile sizes are in pixels.",
            "Cada método f usa sus parámetros θ. Ventanas y bloques en píxeles.",
        )
    )
    intro = (
        "References below describe the terrain methods.",
        "Las referencias describen los métodos de terreno.",
    )
    header = f"<p>{_RUNS[tool][es]}</p><b>{'Fórmula' if es else 'Formula'}</b><br>{formula}<p><b>{'Parámetros' if es else 'Parameters'}</b><br>{params[es]}</p>"
    if overview:
        return header
    cards = []
    for m, e in METHODS_REFERENCE.items():
        if bench and not m.startswith("rrim_"):
            continue
        cites = " · ".join(
            f'<a href="{escape(SOURCES[k]["url"])}">{escape(short_citation(k))}</a>'
            for k in (e["original"], e["modern"])
        )
        cards.append(
            f"<p><b>{escape(method_label(m))}</b><br>{escape(e['formula_text'])}<br>{cites}</p>"
        )
    return (
        header
        + f"<p>{intro[es]} {'Origen y contexto' if es else 'Original and context'}</p>"
        + "".join(cards)
    )
