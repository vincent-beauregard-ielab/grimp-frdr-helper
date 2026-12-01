"""Inspect and prepare GeoTIFF products (DEMs, orthomosaics) for FRDR deposit.

Used by the UAV products workflow (steps/uav_products.md). Command-line usage:

    uv run python -m utils.geotiff inventory path/to/DEM path/to/DOM --csv inventory.csv
    uv run python -m utils.geotiff cog raw_data/DEM/dem.tif frdr_data/IMA_20260718_DEM.tif
    uv run python -m utils.geotiff footprints frdr_data/ frdr_data/footprints.geojson
"""

from __future__ import annotations

import argparse
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from rasterio.enums import ColorInterp
from rasterio.errors import NodataShadowWarning
from rasterio.io import DatasetReader
from rasterio.shutil import copy as gdal_copy
from rasterio.warp import transform as transform_coords
from rasterio.windows import Window

# Longest side, in pixels, of the decimated mask used to estimate valid pixels.
# Reading a full-resolution mask of a 36 000 x 36 000 DEM would be slow and memory-hungry.
MASK_PREVIEW_SIDE_PX = 2048

# Lossless COG creation options. DEFLATE + PREDICTOR compress without changing any value;
# overviews (reduced-resolution copies used for fast display) are built by averaging.
COG_OPTIONS = {"compress": "DEFLATE", "predictor": "YES", "overview_resampling": "AVERAGE", "bigtiff": "IF_SAFER"}

# Number of rows compared at a time by `assert_same_pixels`, to keep memory low on large rasters
# (512 rows of a 36 729-pixel-wide float32 DEM is about 75 MB).
COMPARE_ROWS = 512

# Points added along each edge of a bounding box before reprojecting it to longitude/latitude,
# so the polygon follows the curved shape a straight projected edge takes in WGS 84.
EDGE_POINTS = 16


def valid_percentage(dataset: DatasetReader) -> float:
    """Estimate the percentage of pixels that hold data (not NoData).

    Parameters
    ----------
    dataset : rasterio.io.DatasetReader
        An open raster. Its NoData value, or its alpha/mask band, defines invalid pixels.
        When both exist (common in DJI Terra orthomosaics), GDAL uses the NoData value.

    Returns
    -------
    float
        Percentage of valid pixels, 0 to 100, rounded to 2 decimals. Computed on a
        decimated mask (at most MASK_PREVIEW_SIDE_PX per side), so it is an estimate
        for large rasters and exact for small ones. The estimate can shift slightly
        (a few hundredths of a percent) once a file has overviews, e.g. after `to_cog`;
        use `assert_same_pixels` to prove two files are identical.
    """
    scale = max(dataset.width, dataset.height) / MASK_PREVIEW_SIDE_PX
    if scale > 1:
        out_shape = (round(dataset.height / scale), round(dataset.width / scale))
    else:
        out_shape = (dataset.height, dataset.width)
    with warnings.catch_warnings():
        # Reported by the `alpha` column of `describe` instead of a warning on every file.
        warnings.simplefilter("ignore", NodataShadowWarning)
        mask = dataset.dataset_mask(out_shape=out_shape)
    return round(float((mask > 0).mean()) * 100, 2)


def describe(path: str | Path) -> dict:
    """Describe one GeoTIFF: georeferencing, pixel format, storage and coverage.

    Parameters
    ----------
    path : str or Path
        Path to a GeoTIFF file.

    Returns
    -------
    dict
        Keys: file, crs (e.g. "EPSG:3413", or the WKT name when no EPSG code applies),
        width and height (pixels), res_x and res_y (pixel size in CRS units, usually m),
        west, south, east, north (bounds in CRS units), bands, alpha (bool, has an
        alpha band), dtype, nodata,
        compression ("none" if uncompressed), tiled (bool), overviews (count),
        valid_pct (percentage of pixels with data), size_mb (file size in MB).
    """
    path = Path(path)
    with rasterio.open(path) as dataset:
        crs = dataset.crs
        bounds = dataset.bounds
        return {
            "file": path.name,
            "crs": crs.to_string() if crs else None,
            "width": dataset.width,
            "height": dataset.height,
            "res_x": dataset.res[0],
            "res_y": dataset.res[1],
            "west": bounds.left,
            "south": bounds.bottom,
            "east": bounds.right,
            "north": bounds.top,
            "bands": dataset.count,
            "alpha": ColorInterp.alpha in dataset.colorinterp,
            "dtype": dataset.dtypes[0],
            "nodata": dataset.nodata,
            "compression": dataset.compression.value.lower() if dataset.compression else "none",
            "tiled": bool(dataset.profile.get("tiled", False)),
            "overviews": len(dataset.overviews(1)),
            "valid_pct": valid_percentage(dataset),
            "size_mb": round(path.stat().st_size / 1e6, 1),
        }


def inventory(paths: list[str | Path]) -> pd.DataFrame:
    """Build a table describing several GeoTIFFs, one row per file.

    Parameters
    ----------
    paths : list of str or Path
        GeoTIFF files to describe, in the order the rows should appear.

    Returns
    -------
    pandas.DataFrame
        One row per file, columns as returned by `describe`.
    """
    return pd.DataFrame([describe(path) for path in paths])


def find_geotiffs(paths: list[str | Path]) -> list[Path]:
    """Expand files and folders into a sorted list of GeoTIFF files.

    Parameters
    ----------
    paths : list of str or Path
        Files are kept as given; folders are searched recursively for *.tif and *.tiff.

    Returns
    -------
    list of Path
        GeoTIFF paths, folders' contents sorted by path.
    """
    found = []
    for path in map(Path, paths):
        if path.is_dir():
            found += sorted(p for p in path.rglob("*") if p.suffix.lower() in {".tif", ".tiff"})
        else:
            found.append(path)
    return found


def assert_same_pixels(original: str | Path, copy: str | Path) -> None:
    """Check that two rasters hold exactly the same georeferencing and pixel values.

    Parameters
    ----------
    original : str or Path
        The source raster.
    copy : str or Path
        The raster that must be an exact copy (e.g. its COG version).

    Raises
    ------
    ValueError
        If the CRS, transform, size, band count, data type, NoData value or any pixel differs.
    """
    with rasterio.open(original) as a, rasterio.open(copy) as b:
        for name in ("crs", "transform", "width", "height", "count", "dtypes", "nodata"):
            if getattr(a, name) != getattr(b, name):
                raise ValueError(f"{Path(copy).name}: {name} differs from {Path(original).name}")
        is_float = np.issubdtype(np.dtype(a.dtypes[0]), np.floating)
        for row in range(0, a.height, COMPARE_ROWS):
            window = Window(0, row, a.width, min(COMPARE_ROWS, a.height - row))
            if not np.array_equal(a.read(window=window), b.read(window=window), equal_nan=is_float):
                raise ValueError(f"{Path(copy).name}: pixel values differ from {Path(original).name} near row {row}")


def to_cog(src: str | Path, dst: str | Path) -> Path:
    """Copy a GeoTIFF to a lossless Cloud-Optimized GeoTIFF, then verify the copy.

    A COG is an ordinary GeoTIFF stored as internal tiles with overviews, so GIS software
    can open and zoom large files quickly. Pixel values, CRS and NoData are unchanged;
    no reprojection or resampling of the full-resolution data takes place.

    Parameters
    ----------
    src : str or Path
        Source GeoTIFF (left untouched).
    dst : str or Path
        Output path. Must not exist yet.

    Returns
    -------
    Path
        The verified COG.

    Raises
    ------
    FileExistsError
        If `dst` already exists (outputs are never overwritten).
    ValueError
        If the COG does not match the source exactly (see `assert_same_pixels`).
    """
    dst = Path(dst)
    if dst.exists():
        raise FileExistsError(f"{dst} already exists; delete it first if you want to rebuild it")
    gdal_copy(str(src), str(dst), driver="COG", **COG_OPTIONS)
    assert_same_pixels(src, dst)
    return dst


def footprint(path: str | Path) -> dict:
    """Return the bounding box of one raster as a GeoJSON polygon feature in WGS 84.

    Parameters
    ----------
    path : str or Path
        A georeferenced raster.

    Returns
    -------
    dict
        GeoJSON Feature whose geometry is the raster's full extent (NoData included),
        as longitude/latitude in decimal degrees, and whose properties hold the file
        name and its native CRS.
    """
    path = Path(path)
    with rasterio.open(path) as dataset:
        west, south, east, north = dataset.bounds
        steps = np.linspace(0, 1, EDGE_POINTS, endpoint=False)
        xs = np.concatenate([west + steps * (east - west), np.full(EDGE_POINTS, east),
                             east - steps * (east - west), np.full(EDGE_POINTS, west)])
        ys = np.concatenate([np.full(EDGE_POINTS, north), north - steps * (north - south),
                             np.full(EDGE_POINTS, south), south + steps * (north - south)])
        lons, lats = transform_coords(dataset.crs, "EPSG:4326", xs, ys)
        crs = dataset.crs.to_string()
    ring = [[round(lon, 7), round(lat, 7)] for lon, lat in zip(lons, lats)]
    ring.append(ring[0])
    return {
        "type": "Feature",
        "properties": {"file": path.name, "crs": crs},
        "geometry": {"type": "Polygon", "coordinates": [ring]},
    }


def footprints(paths: list[str | Path], out: str | Path) -> Path:
    """Write the bounding boxes of several rasters to one GeoJSON file in WGS 84.

    Lets dataset users see at a glance which file covers which area. The collection's
    `bbox` member ([west, south, east, north] in decimal degrees) gives the extent of
    the whole dataset, e.g. for the bounding box in METADATA.yaml.

    Parameters
    ----------
    paths : list of str or Path
        Rasters to include, one feature each, in this order.
    out : str or Path
        Output GeoJSON path. Must not exist yet.

    Returns
    -------
    Path
        The written GeoJSON file.

    Raises
    ------
    FileExistsError
        If `out` already exists (outputs are never overwritten).
    """
    out = Path(out)
    if out.exists():
        raise FileExistsError(f"{out} already exists; delete it first if you want to rebuild it")
    features = [footprint(path) for path in paths]
    lons = [lon for f in features for lon, _ in f["geometry"]["coordinates"][0]]
    lats = [lat for f in features for _, lat in f["geometry"]["coordinates"][0]]
    collection = {
        "type": "FeatureCollection",
        "bbox": [min(lons), min(lats), max(lons), max(lats)],
        "features": features,
    }
    out.write_text(json.dumps(collection, indent=1))
    return out


def main() -> None:
    """Run the command-line interface (see the module docstring)."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)

    inventory_cmd = commands.add_parser("inventory", help="Describe GeoTIFF files, one row per file.")
    inventory_cmd.add_argument("paths", nargs="+", help="GeoTIFF files or folders containing them.")
    inventory_cmd.add_argument("--csv", help="Also save the table to this CSV file.")

    cog_cmd = commands.add_parser("cog", help="Convert one GeoTIFF to a verified lossless COG.")
    cog_cmd.add_argument("src", help="Source GeoTIFF.")
    cog_cmd.add_argument("dst", help="Output COG path (must not exist).")

    footprints_cmd = commands.add_parser("footprints", help="Write file bounding boxes to a WGS 84 GeoJSON.")
    footprints_cmd.add_argument("paths", nargs="+", help="GeoTIFF files or folders containing them.")
    footprints_cmd.add_argument("out", help="Output GeoJSON path (must not exist).")

    args = parser.parse_args()
    if args.command == "inventory":
        table = inventory(find_geotiffs(args.paths))
        print(table.to_string(index=False))
        if args.csv:
            table.to_csv(args.csv, index=False)
    elif args.command == "cog":
        print(f"Verified COG written: {to_cog(args.src, args.dst)}")
    elif args.command == "footprints":
        print(f"Footprints written: {footprints(find_geotiffs(args.paths), args.out)}")


if __name__ == "__main__":
    main()
