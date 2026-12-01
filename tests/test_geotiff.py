"""Tests for utils/geotiff.py, run with: uv run pytest

Each test builds tiny GeoTIFFs on the fly, so no data file is needed.
"""

import json
from pathlib import Path

import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin

from utils.geotiff import assert_same_pixels, find_geotiffs, footprints, inventory, to_cog

EPSG_3413 = "EPSG:3413"  # polar stereographic north, used by the Cambridge Bay UAV products


def write_raster(
    path: Path,
    data: np.ndarray,
    nodata: float,
    crs: str = EPSG_3413,
    pixel: float = 0.25,
    origin: tuple[float, float] = (-1971759.75, -1136550.75),
    **options,
) -> Path:
    """Write a small synthetic GeoTIFF.

    Parameters
    ----------
    path : Path
        Output file.
    data : numpy.ndarray
        Pixel values, shape (bands, rows, cols).
    nodata : float
        NoData value written in the file.
    crs : str
        Coordinate reference system.
    pixel : float
        Square pixel size in CRS units (m).
    origin : tuple of float
        (west, north) of the upper-left corner in CRS units (m).
    **options
        Extra GeoTIFF creation options (e.g. compress="deflate").

    Returns
    -------
    Path
        The written file.
    """
    bands, rows, cols = data.shape
    profile = dict(
        driver="GTiff", width=cols, height=rows, count=bands, dtype=data.dtype,
        crs=crs, transform=from_origin(*origin, pixel, pixel), nodata=nodata, **options,
    )
    with rasterio.open(path, "w", **profile) as dst:
        dst.write(data)
    return path


@pytest.fixture
def dem(tmp_path):
    """A 4x4 float DEM in metres where the left half is NoData (like lakes in a real DEM)."""
    data = np.full((1, 4, 4), 20.0, dtype="float32")
    data[0, :, :2] = -9999
    return write_raster(tmp_path / "dem.tif", data, nodata=-9999, compress="deflate")


@pytest.fixture
def ortho(tmp_path):
    """A 4x4 RGB orthomosaic with no NoData pixel."""
    data = np.full((3, 4, 4), 120, dtype="uint8")
    return write_raster(tmp_path / "ortho.tif", data, nodata=0, crs="EPSG:32613", pixel=0.5, origin=(500000, 7680000))


def test_inventory_has_one_row_per_file(dem, ortho):
    table = inventory([dem, ortho])
    assert list(table["file"]) == ["dem.tif", "ortho.tif"]


def test_inventory_reports_georeferencing(dem):
    row = inventory([dem]).iloc[0]
    assert row["crs"] == EPSG_3413
    assert row["res_x"] == 0.25 and row["res_y"] == 0.25
    assert (row["width"], row["height"]) == (4, 4)
    assert row["west"] == -1971759.75 and row["north"] == -1136550.75
    assert row["east"] == -1971759.75 + 4 * 0.25


def test_inventory_reports_pixel_format(dem, ortho):
    table = inventory([dem, ortho]).set_index("file")
    assert table.loc["dem.tif", "bands"] == 1
    assert table.loc["dem.tif", "dtype"] == "float32"
    assert table.loc["dem.tif", "nodata"] == -9999
    assert table.loc["dem.tif", "compression"] == "deflate"
    assert table.loc["ortho.tif", "bands"] == 3
    assert table.loc["ortho.tif", "compression"] == "none"
    assert not table.loc["ortho.tif", "alpha"]


def test_inventory_detects_alpha_band(tmp_path):
    data = np.full((4, 4, 4), 200, dtype="uint8")
    path = write_raster(tmp_path / "rgba.tif", data, nodata=0, photometric="rgb", alpha="yes")
    assert inventory([path]).iloc[0]["alpha"]


def test_inventory_reports_valid_pixel_percentage(dem, ortho):
    table = inventory([dem, ortho]).set_index("file")
    assert table.loc["dem.tif", "valid_pct"] == 50.0
    assert table.loc["ortho.tif", "valid_pct"] == 100.0


def test_inventory_reports_whether_file_is_cloud_optimized(dem):
    row = inventory([dem]).iloc[0]
    assert not row["tiled"]
    assert row["overviews"] == 0


def test_find_geotiffs_expands_folders_and_skips_other_files(tmp_path, dem, ortho):
    (tmp_path / "dem.tif.aux.xml").write_text("<PAMDataset/>")
    assert find_geotiffs([tmp_path]) == [dem, ortho]


def test_to_cog_writes_a_cloud_optimized_copy(tmp_path):
    data = np.arange(1024 * 1024, dtype="float32").reshape(1, 1024, 1024)
    src = write_raster(tmp_path / "big_dem.tif", data, nodata=-9999)
    row = inventory([to_cog(src, tmp_path / "big_dem_cog.tif")]).iloc[0]
    assert row["tiled"]
    assert row["overviews"] > 0
    assert row["compression"] == "deflate"


def test_to_cog_keeps_georeferencing_and_pixels(tmp_path, dem):
    cog = to_cog(dem, tmp_path / "dem_cog.tif")
    with rasterio.open(dem) as before, rasterio.open(cog) as after:
        assert after.crs == before.crs
        assert after.transform == before.transform
        assert after.nodata == before.nodata
        assert np.array_equal(after.read(), before.read())


def test_to_cog_keeps_alpha_band(tmp_path):
    data = np.full((4, 4, 4), 200, dtype="uint8")
    src = write_raster(tmp_path / "rgba.tif", data, nodata=0, photometric="rgb", alpha="yes")
    assert inventory([to_cog(src, tmp_path / "rgba_cog.tif")]).iloc[0]["alpha"]


def test_to_cog_refuses_to_overwrite(tmp_path, dem):
    existing = tmp_path / "existing.tif"
    existing.write_text("keep me")
    with pytest.raises(FileExistsError):
        to_cog(dem, existing)
    assert existing.read_text() == "keep me"


def test_assert_same_pixels_rejects_changed_values(tmp_path, dem):
    data = np.full((1, 4, 4), 20.0, dtype="float32")
    data[0, :, :2] = -9999
    data[0, 3, 3] = 21.0
    changed = write_raster(tmp_path / "changed.tif", data, nodata=-9999)
    with pytest.raises(ValueError, match="pixel values differ"):
        assert_same_pixels(dem, changed)


def test_assert_same_pixels_rejects_changed_georeferencing(tmp_path, dem):
    data = np.full((1, 4, 4), 20.0, dtype="float32")
    data[0, :, :2] = -9999
    moved = write_raster(tmp_path / "moved.tif", data, nodata=-9999, origin=(0, 0))
    with pytest.raises(ValueError, match="transform"):
        assert_same_pixels(dem, moved)


def test_footprints_writes_one_feature_per_file(tmp_path, dem, ortho):
    out = footprints([dem, ortho], tmp_path / "footprints.geojson")
    collection = json.loads(out.read_text())
    assert collection["type"] == "FeatureCollection"
    assert [f["properties"]["file"] for f in collection["features"]] == ["dem.tif", "ortho.tif"]


def test_footprints_are_closed_polygons_in_wgs84(tmp_path, dem):
    collection = json.loads(footprints([dem], tmp_path / "f.geojson").read_text())
    ring = collection["features"][0]["geometry"]["coordinates"][0]
    assert ring[0] == ring[-1]
    for lon, lat in ring:  # the synthetic DEM sits near Cambridge Bay, Nunavut
        assert -106 < lon < -104 and 69 < lat < 70


def test_footprints_collection_bbox_covers_all_files(tmp_path, dem, ortho):
    collection = json.loads(footprints([dem, ortho], tmp_path / "f.geojson").read_text())
    west, south, east, north = collection["bbox"]
    for feature in collection["features"]:
        for lon, lat in feature["geometry"]["coordinates"][0]:
            assert west <= lon <= east and south <= lat <= north


def test_footprints_refuses_to_overwrite(tmp_path, dem):
    existing = tmp_path / "f.geojson"
    existing.write_text("{}")
    with pytest.raises(FileExistsError):
        footprints([dem], existing)
