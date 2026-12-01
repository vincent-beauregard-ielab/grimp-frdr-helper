# UAV Product Datasets (drone DEMs and orthomosaics)

Use this file when `METADATA.yaml` has `dataset_type: uav_products`: a dataset made of map products from a drone (UAV) survey, such as a digital elevation model (DEM) or orthomosaics.

This file does not replace Steps 1–8. For each step, read the normal step file first, then apply the delta below. The review rounds (PR at Step 4 and Step 7), the 🚩/⚠️ markers and `DATA_PREPARATION.md` work exactly as for any other dataset.

## Key concepts

- **Products only.** FRDR receives finished products: DEMs and orthomosaics (other product types only after the curator confirms them). Never deposited: raw images, raw LiDAR data, point clouds, flight logs, GNSS observations, PPP outputs, processing projects.
- **One FRDR record per survey.** A survey is the set of flights over one area, during one campaign, processed together and described by one set of survey settings. A later survey of the same area is a new record, linked to this one through `related_identifiers`.
- **Curation evidence.** `SURVEY_SETTINGS/` and `GNSS/` are required inputs, used to check and document the products, and never deposited. The *facts* extracted from them (flight altitude, overlaps, base coordinates, reference frame, accuracy) are published in the README; the files are not.
- **Curator first, then researcher.** The curator (the person running this workflow) is asked every question first. Questions the curator cannot answer are not blockers: they become 🚩 items in `DATA_PREPARATION.md` and are answered by the researcher tagged on the PR. In UAV surveys the researcher is usually also the pilot and the processing operator.
- **Lossless preparation.** Products are converted to Cloud-Optimized GeoTIFF (COG) without changing any pixel value, CRS or NoData. There is no reprojection or resampling.

## Expected input

The curator provides one folder per survey, copied as delivered (folder and file names unchanged) into `raw_data/`:

| Folder in `raw_data/` | Required | Content | Deposited |
|---|---|---|---|
| `SURVEY_SETTINGS/` | yes | Photos of the drone controller screens showing the survey settings. File names are not standardized. The settings describe the whole survey (all products). | No — curation evidence |
| `GNSS/` | yes | Base station observations and the PPP processing outputs (e.g. NRCan CSRS-PPP `.sum`, `.pdf`, `.pos`). | No — curation evidence |
| `DEM/` | at least one product folder | Digital elevation model(s), GeoTIFF. | Yes |
| `DOM/` | at least one product folder | Orthomosaic(s), GeoTIFF ("DOM", digital orthophoto map, is DJI Terra's name). May be split into tiles or blocks. | Yes |
| any other folder | — | Ask the curator what it contains and whether it is a product. | Curator decides |

GDAL sidecar files (`*.tif.aux.xml`, cached statistics) are never deposited: any GIS software recreates them.

### What the pilot should photograph on the controller

Share this list with pilots before future surveys, so each survey arrives with the same information (screen names from DJI Pilot 2; adapt to other controllers):

1. Route summary: route name, aircraft and sensor, collection mode, ortho GSD, point cloud density.
2. Payload settings: return mode, sampling rate, scanning mode, RGB colouring.
3. Altitude and speed: altitude mode, route altitude, elevation optimization, safe takeoff altitude, IMU calibration, speed.
4. Advanced settings: target surface to takeoff point, side and forward overlaps, margin, photo mode.
5. The route map, showing the area covered.

## `METADATA.yaml` additions

Add these fields at Scope and fill them as the steps progress. Unknown values stay `""` and are listed as open questions.

```yaml
dataset_type: uav_products

uav:
  survey_name: ""                # e.g. "IMA" (route or area name)
  flight_dates: []               # ["YYYY-MM-DD", ...]
  platform: ""                   # e.g. "DJI Matrice 300 RTK"
  sensor: ""                     # e.g. "DJI Zenmuse L2 (LiDAR + RGB camera)"
  survey_settings: {}            # from artifacts/survey_settings.md, e.g. route_altitude_m: 120
  positioning:
    method: ""                   # e.g. "RTK, base position corrected by PPP"
    base_receiver: ""            # e.g. "Emlid Reach RS2"
    ppp_service: ""              # e.g. "NRCan CSRS-PPP 5.15.5"
    base_frame: ""               # e.g. "NAD83(CSRS), epoch 2026.54"
    base_height_reference: ""    # e.g. "CGVD2013 (CGG2013a)"
  processing_software: ""        # e.g. "DJI Terra 5.0.2"
  products:
    # - name: ""                 # e.g. "DEM", "orthomosaic"
    #   type: ""                 # DTM (bare ground) | DSM (surface incl. vegetation) | orthomosaic
    #   horizontal_crs: ""       # e.g. "EPSG:3413"
    #   vertical_datum: ""       # DEMs only, e.g. "CGVD2013 (CGG2013a)"
    #   resolution_m: ""
    #   units: ""                # e.g. "m" for a DEM, "8-bit RGB" for an orthomosaic
    #   nodata: ""               # value and meaning, e.g. "-9999 (water bodies, no LiDAR return)"
  accuracy: ""                   # stated accuracy and its source, or "not assessed"
```

## Step deltas

### 1. Scope Definition

Read the files before asking anything: most survey facts are in `SURVEY_SETTINGS/`, `GNSS/` and the products themselves. The curator is only asked what the files cannot tell.

1. **Check the input structure** against the table above. A missing required folder or an unknown folder is raised with the curator; if unresolved, it becomes a 🚩 item at Step 4. It does not stop the workflow.
2. **Copy** the folders into `raw_data/` as delivered. `raw_data/` is git-ignored; never rename or edit these files.
3. **Read the evidence:**
   - **Survey settings:** read every photo in `SURVEY_SETTINGS/` and transcribe the settings into `artifacts/survey_settings.md`: one table for the whole survey (setting, value, unit, source photo). If the photos show several routes or conflicting values, ask the curator.
   - **GNSS:** for each PPP session (e.g. CSRS-PPP `.sum` file), record start and end time, duration, antenna, PPP service and version, estimated coordinates, reference frame and epoch, ellipsoidal height, orthometric height and geoid model, and the 95 % uncertainties.
   - **Products:** run `uv run python -m utils.geotiff inventory raw_data/DEM raw_data/DOM --csv artifacts/inventory_raw.csv` (CRS, resolution, bands, NoData, extent). Look at file names for block or tile names.

   Record the GNSS facts and the inventory in a first section of `artifacts/data_exploration.md` ("Evidence read at Scope"); Step 3 completes the file.
4. **Confirm with the curator:** show a short table of the inferred facts (value and source file) and ask the curator to confirm or correct it. Flag ambiguities (e.g. photos showing "M350/M300 RTK" when only one aircraft flew).
5. **Ask only what is still unknown**, using the "Ask the curator" column below. Record answers in `METADATA.yaml`. Questions the curator cannot answer go to a list at the end of `artifacts/data_exploration.md` ("Open questions for the researcher"); they are carried to `DATA_PREPARATION.md` at Step 4.
6. Set `dataset_type: uav_products` and fill the `uav:` block in `METADATA.yaml`. Agree on the dataset ID with the curator.

| Topic | Read from the files first | Ask the curator |
|---|---|---|
| Survey | Route or survey name (settings photos); approximate flight dates (GNSS session times). | Site and area names (including local and Indigenous place names); what each block or tile name refers to (e.g. "Hills", "Mount"); exact flight dates; pilot(s); purpose of the survey; ground conditions (snow-free? water levels? weather). |
| Platform and sensor | Aircraft, sensor, LiDAR or photogrammetry mode, RGB colouring (settings photos). | Which sensor produced each product, when not obvious (e.g. orthomosaic from the LiDAR unit's RGB camera). |
| Survey settings | Altitude and altitude mode, speed, overlaps, LiDAR return mode, sampling rate, scanning mode, planned GSD and point density (settings photos). | Only settings missing from the photos. |
| Positioning | Base antenna, occupation durations, PPP service and version, base frame, epoch, heights, geoid model, uncertainties (PPP outputs). | RTK or PPK; how the corrected base coordinates were entered in the processing software (frame, epoch, height type); ground control or check points, if any. |
| Processing | Software name, sometimes, in the GeoTIFF tags. | Software and version; DTM (bare ground, after ground classification) or DSM (top surface); interpolation and resolution choices; how orthomosaics were generated; merging, tiling or clipping and the tool used; any post-processing (e.g. what a `_corrected` file suffix means). |
| Products | Horizontal CRS, resolution, bands, NoData value (inventory). | Vertical datum or geoid model of each DEM; meaning of NoData areas. |
| Accuracy | PPP uncertainties of the base. | Any accuracy assessment of the products (checkpoints, comparison with other data), or "not assessed". |

### 2. Research

- Sensor and platform specifications from the manufacturer (ranging accuracy, camera resolution, IMU), cited with a URL.
- The PPP service documentation (e.g. NRCan CSRS-PPP) and the definitions of every CRS and datum involved (EPSG pages; CGVD2013 and the CGG2013a geoid for Canadian orthometric heights).
- Site context from `papers/` and previous surveys of the same area (link candidates for `related_identifiers`).

### 3. Explore Data

Complete `artifacts/data_exploration.md`, started at Scope. The survey settings, GNSS facts and inventory are already recorded there and in `artifacts/survey_settings.md`; Step 3 goes deeper.

- **Product details:** from the inventory, note for every product the band layout (alpha band?), valid-pixel percentage and storage (tiled, overviews).
- **Coverage:** run `uv run python -m utils.geotiff footprints raw_data/DEM raw_data/DOM artifacts/footprints_raw.geojson`. Its `bbox` gives the WGS 84 bounding box for `METADATA.yaml`. Describe how products relate (e.g. one DEM covering all orthomosaic blocks).
- **GNSS warnings:** report warnings and errors from the PPP output (e.g. decimation, missing antenna calibrations, rejected files).
- **Planned vs delivered:** compare the survey settings with the products (e.g. planned GSD 3.2 cm vs. delivered 25 cm pixels) and note differences for the README.
- **Temporal extent:** flight dates from the curator, cross-checked against the GNSS session times.

### 4. Quality Control

Run these checks in addition to the normal ones; each failed check is an issue in `artifacts/qc_report.md`.

| Check | Why it matters |
|---|---|
| All products share the CRS declared by the curator | A mixed or mislabelled CRS misplaces data. |
| The base reference frame (from PPP) is consistent with the product CRS | E.g. a base in NAD83(CSRS) and products labelled WGS 84 differ by about 1 m in the Canadian Arctic: 4 pixels at 25 cm. |
| Each DEM has a named vertical datum and is identified as DTM or DSM | "Orthometric" alone is not enough to reuse heights. |
| DEM values are plausible against the base's orthometric height and the terrain | Catches datum or unit errors. |
| Resolution is as declared, and consistent across tiles | Small deviations (e.g. 0.24999 m) are reported, not corrected. |
| NoData is set, and large NoData areas are explained | E.g. water bodies give no LiDAR return; the README must say so. |
| Orthomosaic band layout (RGB, alpha) and NoData agree | Some software ignores the alpha band when NoData is also set. |
| Products overlap as expected; no missing tile | Compare footprints with the survey area. |

Always raise these questions (the curator answers, or leaves them as 🚩 for the researcher):

- **Tiles:** keep the products split as delivered, or merge them? Merging is not always possible or desirable: large orthomosaics stay split.
- **Naming:** the proposed renaming (see Step 5), when the pattern does not fit cleanly.

**Projected `DATA_PREPARATION.md`:** list the Step 5 standard actions explicitly (COG conversion, renaming with the full old → new name table, footprints file, excluded curation evidence), so the curator and the researcher know what will happen before it happens.

**Researcher review PR (end of Step 4).** As in the normal Step 4, this step ends with a PR that asks the researcher to review the projected `DATA_PREPARATION.md` (template "PR description — review round" in `AGENTS.md`). Its questions are the 🚩 items: the open questions carried from Scope ("Open questions for the researcher" in `artifacts/data_exploration.md`), the QC issues the curator could not settle, and the tile and naming questions above. Step 5 starts once the researcher has answered; unanswered questions that do not affect preparation (e.g. accuracy) may stay open until Step 7.

### 5. Data Preparation

These actions are always applied. Before running them, summarize them to the curator (file mapping, expected sizes) as projected in `DATA_PREPARATION.md`.

1. **Convert every product to COG** with `utils.geotiff.to_cog` (lossless DEFLATE, internal tiles, overviews). Each conversion is verified pixel by pixel against the raw file; a failed check stops the notebook. Log it in the Transformation Log as `to_cog` (Before: "GeoTIFF, no overviews"; After: "COG, pixels identical").
2. **Rename** without spaces, following `{site}_{YYYYMMDD}_{product}[_{block}{NN}].tif`, e.g. `IMA_20260718_DEM.tif`, `IMA_20260718_ortho_Hills01.tif`. The date is the first flight day; the README gives all dates. Use `ortho`, not DJI's `DOM`. The pattern is a suggestion: when a dataset does not fit it, ask the curator.
3. **Write `footprints.geojson`** at the top of `frdr_data/` with `utils.geotiff.footprints`: one bounding box per product file.

Proposed layout:

```
frdr_data/
├── README.txt
├── footprints.geojson
├── DEM/
│   └── {site}_{date}_DEM.tif
└── orthomosaics/
    └── {site}_{date}_ortho_{block}{NN}.tif
```

**Excluded files:** `SURVEY_SETTINGS/` and `GNSS/` ("curation evidence, not deposited"), `*.aux.xml` ("GDAL statistics cache, regenerated by GIS software").

End the notebook with `inventory` on `frdr_data/` and assert that every file is tiled, has overviews, and has the same CRS, resolution and NoData as its raw source.

### 6. Documentation Preparation

Add these README sections (after METHODOLOGICAL INFORMATION, using the facts gathered at Steps 1–3):

- **Acquisition:** platform, sensor, flight dates, survey settings table (altitude, speed, overlaps, LiDAR settings), ground conditions.
- **Positioning:** base receiver, occupation durations, PPP service, final base coordinates with frame, epoch and height reference, and their uncertainty.
- **Processing:** software and version, DTM or DSM, how orthomosaics were made, merging or tiling, the COG conversion (lossless).
- **Products:** one table row per product: file pattern, type, horizontal CRS, vertical datum, resolution, units, bands, NoData value and meaning.
- **Accuracy:** stated accuracy and its source, or "not assessed".
- **How to open the files:** any GIS software (e.g. QGIS: drag the file in), GDAL or Python (`rasterio`); `footprints.geojson` shows which file covers which area.

`METADATA.yaml`: `geographic_coverage.bounding_box` from the footprints `bbox`; `collection_period` from the flight dates. Keyword suggestions: UAV, drone, LiDAR, digital elevation model, orthomosaic, plus the site and region names and the GRIMP axis (`docs/controlled_vocabulary.md`).

### 7. Review

The second researcher review PR, as in the normal Step 7: `README.txt`, `METADATA.yaml` and `DATA_PREPARATION.md`, with every remaining 🚩 item. Preflight adds these checks:

- Every raster in `frdr_data/` is a COG (tiled, with overviews) and has a feature in `footprints.geojson`.
- No file from `SURVEY_SETTINGS/` or `GNSS/`, and no `*.aux.xml`, is in `frdr_data/`.
- No file name contains a space.
- The README product table matches the `frdr_data/` inventory (CRS, resolution, NoData, bands).
- Every DEM's vertical datum and DTM/DSM type are stated, or remain an explicit 🚩 item.

### 8. Deposit

No UAV-specific change. Products are large: upload with Globus.
