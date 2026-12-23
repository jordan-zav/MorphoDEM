"""Parser and actions for terrain discovery, profiling and relief composition."""

import argparse
import json
from pathlib import Path

from pymorphodem import (
    PRESETS, build_preset_products, compute_relief_blend_rgb, compute_swath_profile_raster,
    create_recipe, inspect_dem, save_recipe,
)
from pymorphodem.catalogue import CATEGORY_LABELS, CATEGORY_OF, method_label
from pymorphodem.methods import GLOBAL_METHODS, METHODS, WINDOW_METHODS
from pymorphodem.relief_blend_rgb import (
    DEFAULT_SHADE_WEIGHT, DEFAULT_SLRM_CLIP, DEFAULT_SVF_MIN, DEFAULT_WINDOW,
)


def _point(raw):
    try:
        x, y = map(float, raw.split(","))
    except ValueError as error:
        raise argparse.ArgumentTypeError("expected X,Y") from error
    return x, y


def _json(data):
    print(json.dumps(data, indent=2, allow_nan=False))


def _methods(args):
    rows = []
    for method in METHODS:
        category = CATEGORY_OF[method]
        if args.category is not None and category != args.category:
            continue
        if method.startswith("rrim_"):
            mode = "streamed_global"
        elif method in GLOBAL_METHODS:
            mode = "full_grid"
        else:
            mode = "windowed" if method in WINDOW_METHODS else "local_blocks"
        rows.append(dict(id=method, category=category, label=method_label(method), mode=mode))
    if args.json:
        _json(rows)
    else:
        for row in rows:
            print("{id:30} {category:22} {mode:16} {label}".format(**row))


def _presets(args):
    if args.out is not None and args.preset is None:
        raise ValueError("--out requires --preset")
    ids = (args.preset,) if args.preset else PRESETS
    recipes = {}
    for preset in ids:
        recipes[preset] = create_recipe(
            build_preset_products(preset, args.pixel_size_m),
            input_assumptions={"pixel_size_m": args.pixel_size_m},
            metadata={"preset": preset},
        )
    if args.out is not None:
        save_recipe(recipes[args.preset], args.out)
    if args.json:
        _json(recipes[args.preset] if args.preset else recipes)
    elif args.out is not None:
        print(args.out)
    else:
        for preset, recipe in recipes.items():
            products = ", ".join(entry["method"] for entry in recipe["products"])
            print(f"{preset}: {products}")


def _inspect(args):
    result = inspect_dem(args.dem)
    if args.json:
        _json(result)
    else:
        for key, value in result.items():
            print(f"{key}: {value}")


def _swath(args):
    rows = compute_swath_profile_raster(args.dem, args.start, args.end, args.width, args.step, args.out)
    if args.json:
        _json(rows)
    else:
        print(f"{args.out} ({len(rows)} occupied bins)")


def _blend(args):
    print(compute_relief_blend_rgb(
        args.dem, args.out, window=args.window, directions=args.directions, slrm_clip=args.slrm_clip,
        svf_min=args.svf_min, shade_weight=args.shade_weight, tile_size=args.tile_size))


def add_terrain_tools(sub):
    methods = sub.add_parser("methods", help="List terrain methods and execution modes")
    methods.add_argument("--category", choices=CATEGORY_LABELS)
    methods.add_argument("--json", action="store_true")
    methods.set_defaults(terrain_action=_methods)

    presets = sub.add_parser("presets", help="List presets or export a portable recipe")
    presets.add_argument("--pixel-size-m", type=float, help="Adapt windows to this pixel size in metres")
    presets.add_argument("--preset", choices=PRESETS)
    presets.add_argument("--out", type=Path, help="Write a recipe for the selected preset")
    presets.add_argument("--json", action="store_true")
    presets.set_defaults(terrain_action=_presets)

    inspect = sub.add_parser("inspect", help="Report DEM geometry, coverage, elevations and memory estimate")
    inspect.add_argument("--dem", required=True, type=Path)
    inspect.add_argument("--json", action="store_true")
    inspect.set_defaults(terrain_action=_inspect)

    swath = sub.add_parser("swath", help="Export a straight topographic swath profile")
    swath.add_argument("--dem", required=True, type=Path)
    swath.add_argument("--out", required=True, type=Path, help="Output CSV")
    swath.add_argument("--start", required=True, type=_point, metavar="X,Y")
    swath.add_argument("--end", required=True, type=_point, metavar="X,Y")
    swath.add_argument("--width", required=True, type=float, help="Total width in metres")
    swath.add_argument("--step", type=float, help="Bin length in metres (default: coarser pixel dimension)")
    swath.add_argument("--json", action="store_true", help="Also print the profile as JSON")
    swath.set_defaults(terrain_action=_swath)

    blend = sub.add_parser("relief-blend-rgb", help="Blend SLRM, SVF and MDOW into a masked RGB GeoTIFF")
    blend.add_argument("--dem", required=True, type=Path)
    blend.add_argument("--out", required=True, type=Path)
    blend.add_argument("--window", type=int, default=DEFAULT_WINDOW, help="Odd pixel window for SLRM and SVF")
    blend.add_argument("--slrm-clip", type=float, default=DEFAULT_SLRM_CLIP,
                       help="Symmetric clip in elevation units (nonpositive: scene P2/P98)")
    blend.add_argument("--svf-min", type=float, default=DEFAULT_SVF_MIN, help="Lower end of sky brightness stretch")
    blend.add_argument("--shade-weight", type=float, default=DEFAULT_SHADE_WEIGHT, help="MDOW strength in [0,1]")
    blend.add_argument("--directions", type=int, default=16, help="Number of SVF compass rays")
    blend.add_argument("--tile-size", type=int, default=0, help="Block size with fixed contrast (0: full grid)")
    blend.set_defaults(terrain_action=_blend)
