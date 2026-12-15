
# Data Preparation Report: Rogers Pass Snow Profiles

**Status:** Published on FRDR on 2026-05-07, DOI [10.20383/103.01634](https://doi.org/10.20383/103.01634)
**Date:** 2026-03-24 (researcher review applied 2026-04-28, PR #2; workbook cleaning and SMP documentation update 2026-04-29)
**Prepared package:** `datasets/rogers_pass_snow_profiles/frdr_data/`
**Notebook:** `datasets/rogers_pass_snow_profiles/notebooks/data_preparation.ipynb`

## Deposit scope

| Material class | Decision | Notes |
|---|---|---|
| Snow stratigraphy XLSX workbooks | Include | Seven workbooks kept in Excel format with standardized names; density-template placeholders cleaned in prepared copies |
| IRIS TXT exports | Include | Six daily raw text exports kept unchanged except naming normalization |
| SMP `.pnt` profiles | Include | Four day-site folders preserved as byte-identical binary outputs; invalid GPS header sentinels documented for interpretation |
| SnowScope CSV profiles | Include | Five day-site folders preserved with standardized folder names |
| Radar TXT exports | Include | Five day-site folders preserved with standardized folder names |
| Spatial linkage XLSX / GPS CSV / SHP ZIP | Include | First-class scientific support files linking measurements to coordinates |
| Site and instrument DOCX notes | Include as ancillary support | Converted to plain text in `documentation/` |
| Morning hazard assessment PDFs | Exclude | Out of scope per researcher review (PR #2) |
| HEIC field notebook photos | Exclude | Out of scope per researcher review (PR #2) |
| Logistics, planning, and travel documents | Exclude | Administrative material |

## Change summary

- Raw files reviewed: 633
- Files included in `frdr_data/`: 595
- Files excluded from `frdr_data/`: 38
- Copy and rename operations: 16
- Copy, rename, and clean workbook operations: 7
- Copy and restructure operations: 564
- DOCX to TXT conversions: 8
- Blank density-template formulas cleared: 87
- Observed density formulas materialized as numeric values: 114
- Scientific observational values modified: 0

## File inventory

| Category | Prepared files | Size (MB) | Notes |
|---|---:|---:|---|
| snow_stratigraphy | 7 | 1.47 | Seven snow-pit workbooks, including confirmed Day 6 Fidelity revisit workbook; density placeholders cleaned |
| iris | 6 | 0.01 | Six daily IRIS raw text exports with normalized names |
| snowmicropenetrometer | 79 | 62.35 | Four day-site folders of byte-identical `.pnt` profiles; raw GPS header sentinels documented in QC/README |
| snowscope | 319 | 10.01 | Five standardized SnowScope folder names |
| radar_FMCW_K | 166 | 17.82 | Five day-site radar folders, K-band 24.5 GHz center, sweep 23.5–26 GHz |
| spatial_reference | 10 | 0.12 | Linkage workbooks, RTK CSVs, and zipped shapefiles |
| documentation | 8 | 0.01 | French field and instrument notes converted from DOCX to UTF-8 TXT |

## Structural changes

- Folder structure was reorganized from day-first raw folders into deposit folders grouped by data type: `snow_stratigraphy/`, `iris/`, `snowmicropenetrometer/`, `snowscope/`, `radar_FMCW_K/`, `spatial_reference/`, and `documentation/`.
- File names were normalized to lowercase or to explicit `<YYYYMMDD>_<site>_<content>` names for top-level prepared files.
- Scientific observation values were not changed. Prepared stratigraphy workbook density sheets were cleaned by clearing formula cells with no recorded weight and materializing observed density formulas as numeric density values.
- Prepared SMP `.pnt` files were copied byte-for-byte. Invalid WGS84 latitude, longitude, and height sentinels remain in the binary headers and are documented for interpretation rather than edited.
- The only format conversion was DOCX to plain text for documentation files.
- The Day 6 SnowScope raw folder name typo (`SS4_christridge_20240306`) was corrected in the prepared folder name `20250306_christiana_ridge_snowscope`.

## Transformation log

- `Jour 1 - Fidelity/IRIS data/IRIS_20250301.TXT` -> `frdr_data/iris/20250301_fidelity_iris_raw.txt`
- `Jour 5 - Round Hill/Spatial Survey/radar_ka/` -> `frdr_data/radar_FMCW_K/20250305_round_hill/`
- `Jour 6 - RoundHill and Christiana Ridge/Spatial Survey Christiana Ridge/SS4_christridge_20240306/` -> `frdr_data/snowscope/20250306_christiana_ridge_snowscope/`
- `Jour 4 - Fidelity/20250304_Fidelity.docx` -> `frdr_data/documentation/20250304_fidelity_field_notes_fr.txt`
- `Jour 6 - RoundHill and Christiana Ridge/Fidelity_Strati_20250306.xlsx` -> `frdr_data/snow_stratigraphy/20250306_fidelity_revisit_stratigraphy.xlsx`
- Density sheet template formulas with blank source weights were cleared in all seven prepared stratigraphy workbooks (87 cells total).
- Density sheet formulas with recorded weights were materialized as numeric density values in all seven prepared stratigraphy workbooks (114 cells total).
- SMP `.pnt` files were copied without binary modification; raw GPS header sentinels remain documented as `99999` in 7 latitude fields, 7 longitude fields, and 79 height fields.

## Structural checks on representative file types

- Snow stratigraphy workbooks: 7 files, 4 sheets per workbook, preserved as Excel; density-template formulas cleaned without row or column edits.
- IRIS text files: 6 files, 52-92 rows per file, still two-column raw text.
- SMP `.pnt` files: 79 files, 3-411400 samples per file; binary content unchanged from raw files.
- SnowScope CSV files: 319 files, 81-2266 profile rows per file, metadata header + profile table preserved.
- Radar TXT files: 166 files, 2565 rows per file, metadata header + numeric table preserved.
- GPS CSV files: 3 files, coordinate/elevation values unchanged.

## Excluded data

- 25 HEIC field notebook photos were excluded as out of scope per researcher review (PR #2).
- 6 morning hazard assessment PDFs were excluded as out of scope per researcher review (PR #2).
- The planning DOCX, the parking/travel PDFs, the logistics spreadsheet, and the field-book index were excluded as administrative material.
- `StratiTemplate.xlsx` was excluded as a blank template rather than observed data.
- `IRIS_20250301.TXT.docx` was excluded as a companion duplicate of the IRIS raw text export.

## Issues resolved before deposit

- The prepared package includes `20250306_fidelity_revisit_stratigraphy.xlsx`. Confirmed revisit by researcher (PR #2): same Fidelity site five days after Day 1; kept with `_revisit` filename.
- Raw Day 5 radar files were stored in a folder named `radar_ka`. Band confirmed K-band by researcher (PR #2). Folder standardized to `radar_FMCW_K`.
- The stratigraphy density-template placeholder issue was addressed in prepared copies. SMP GPS header sentinels are intentionally left unchanged in byte-identical `.pnt` files and documented for interpretation.

## Known issues found after publication

Found on 2026-12-15 by comparing the published stratigraphy workbooks with the raw field notebook photos, and by rereading the published field notes. The published files have not been changed.

**What was compared:** every density page, plus the stability tests and date-converted cells listed below. All 115 published sample weights match the notebook. Layers, temperatures, and IRIS measurements were not checked systematically.

### Differences from the field notebook

| # | Published workbook | Cells | Published | Field notebook | Proposed correction |
|---|---|---|---|---|---|
| 1 | `20250304_fidelity_stratigraphy.xlsx` | `Density` C7 | No density for the 45 g sample | 175-165 cm, 45 g | 180 kg/m3 (45 x 4) |
| 2 | `20250306_fidelity_revisit_stratigraphy.xlsx` | `Density` | Empty sheet | 19 samples, 190-0 cm | Add the 19 weights and densities below |
| 3 | `20250306_fidelity_revisit_stratigraphy.xlsx` | `Stability Tests` | Empty sheet | CTM20 down 22 (B); CTH22 down 62 (SP), Jan 30 layer | Add both tests |
| 4 | `20250306_fidelity_revisit_stratigraphy.xlsx` | `AVY profile` D32, D50, D52 | Date 2025-01-02 | Grain size 1-2 | Text value `1-2` |
| 5 | `20250301_fidelity_stratigraphy.xlsx` | `AVY profile` D20 | Date 2025-06-08 | Grain size 6-8 | Text value `6-8` |
| 6 | `20250306_christiana_ridge_stratigraphy.xlsx` | `Stability Tests` D6 | CTH22 down 10 | CTH22 down 100 | 100 |

**Cause of item 1:** in the raw workbook, the density formula was in the wrong row (`C5 = B7*4`). The April 2026 QC noted this formula, but the cleanup treated it as a blank template cell because the weight in row 5 is empty, and cleared it. The missing density also lowers the SWE total calculated in that workbook, from 630.8 to 612.8.

**Items 2 and 3** were already missing from the raw workbook: the notebook pages were never transcribed.

**Transcription for item 2** (Fidelity, 2025-03-06, 12:06, snow height 191 cm; densities assume the 250 cc cutter, factor 4):

| Height (cm) | Weight (g) | Density (kg/m3) |
|---|---|---|
| 190-180 | 32 | 128 |
| 180-170 | 44 | 176 |
| 170-160 | 46 | 184 |
| 160-150 | 48 | 192 |
| 150-140 | 61 | 244 |
| 140-130 | 62 | 248 |
| 130-120 | 64 | 256 |
| 120-110 | 68 | 272 |
| 110-100 | 75 | 300 |
| 100-90 | 87 | 348 |
| 90-80 | 79 | 316 |
| 80-70 | 80 | 320 |
| 70-60 | 86 | 344 |
| 60-50 | 84 | 336 |
| 50-40 | 90 | 360 |
| 40-30 | 103 | 412 |
| 30-20 | 99 | 396 |
| 20-10 | 97 (unclear, see decision 2) | 388 |
| 10-0 | 109 | 436 |

### ⚠️ Point of vigilance: field notes

This applies to reviewers and to the agent, each time field notes are prepared or reviewed for deposit. Read every note in full and separate what helps interpret the data from what only concerns the organization of the field day.

| Keep: useful for the science | Remove: not for deposit |
|---|---|
| Snow, weather, and avalanche conditions | Names and initials of people, and who did what |
| What was measured, where, when, and how many times | Travel, vehicles, lodging, schedules, and group organization |
| Instrument problems and changes of method that affect the data | Personal events and information about people |
| Site characteristics that affect the measurements or their interpretation | Operational events and decisions with no effect on the data |

When an operational event affected the data, keep only the effect. For example: "spatial survey stopped before the end". When in doubt, remove the passage from the prepared copy and mark it 🚩 for the researcher, without quoting it in this public repository.

Example of a cleaned note (translated, site name omitted):

> Team: [removed]
>
> Second field day. [removed]
>
> A snow profile, IRIS, and density measurements were completed. A spatial survey was done with the K-band radar and the SMP. Problems with the K-band radar delayed the start of the survey. In total, 12 GPS points were recorded with SMP and radar measurements (one with and one without the wet surface snow).
>
> [removed]

The field notes in the published `documentation/` folder were not reviewed with this rule. All eight files need to be reviewed.

### Decisions needed

1. 🚩 **Corrections:** do you approve the six corrections in the table above?
2. 🚩 **Fidelity, 2025-03-06, 20-10 cm:** is the weight 97 g or 47 g? The handwriting is unclear. We propose 97 g, because the samples above and below weigh 99 g and 109 g.
3. 🚩 **Fidelity, 2025-03-06, cutter:** was the 250 cc cutter used? The notebook page does not say.
4. 🚩 **Round Hill, 2025-03-05, 20-0 cm:** which cutter was used for the last two samples (88 g and 98 g)? They are written under a "161 cutter" heading, but published with the 250 cc factor. We propose to keep the published values (352 and 392 kg/m3), which are consistent with the samples above. A 161 cc cutter would give about 547 and 609 kg/m3.
5. 🚩 **Christiana Ridge, 2025-03-06:** can we add to the README that heights in this workbook are depths from the snow surface? The pit covers the top 130 cm of a 310 cm snowpack, while the other pits are measured from the ground.
6. 🚩 **Field notes:** do you approve the rule above? If so, we will prepare cleaned versions of the eight notes for your review.
7. 🚩 **Where to publish the corrections:** in a separate corrected version now, or in the planned version 2? We propose a separate version now, so that the data and field note corrections are published together.
8. 🚩 **Further checks:** should the layers, temperatures, and IRIS measurements also be compared with the notebook before version 2? We recommend it, given the differences already found.

### Notebook photos used

These photos are in the raw folder `Rogers Pass March 2024-2025/` and are not part of the deposit.

- Items 1 to 3: `Jour 4 - Fidelity/20250304_Cahier_Density.HEIC`, `Jour 6 - RoundHill and Christiana Ridge/20250306_Density.HEIC`
- Item 4: `Jour 6 - RoundHill and Christiana Ridge/20250306_Profil2.HEIC`
- Item 5: `Jour 1 - Fidelity/20250301_Cahier_Profil1.HEIC`
- Item 6 and decision 5: `Jour 6 - RoundHill and Christiana Ridge/20250306_ProfilChristRidge.HEIC`
- Decision 4: `Jour 5 - Round Hill/20230305_Cahier_Density.HEIC`

## README consistency check

- `README.txt` in this folder is identical to the README published on FRDR.
- The README describes the prepared folders in `frdr_data/`, not the raw directory.
- The README documents the naming convention for standardized folders and representative raw instrument file names.
- The README explains how linkage workbooks, GPS files, shapefile ZIPs, radar exports, SnowScope files, SMP files, and stratigraphy workbooks relate to each other.
- The README explicitly lists excluded materials.
