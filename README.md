# GRIMP FRDR Helper

Agent-assisted toolkit for preparing and documenting GRIMP research datasets for deposit on the [Federated Research Data Repository (FRDR)](https://www.frdr-dfdr.ca/docs/en/).

LLM agents automate metadata generation, data file inspection, and information retrieval from external sources and knowledge bases — ensuring datasets comply with FAIR principles (Findable, Accessible, Interoperable, Reusable) and FRDR requirements.

## Project structure

```
datasets/              # Dataset folders to be deposited on FRDR
  {id}/                #   One directory per dataset — holds ALL of that dataset's files
    README.txt         #   FRDR README (from template) — review surface #1
    DATA_PREPARATION.md#   Deposit scope, file inventory, transformations — review surface #2
    METADATA.yaml      #   FRDR metadata fields + workflow state
    raw_data/          #   Original unmodified data files
    frdr_data/         #   Deposit-ready files
    notebooks/         #   Reproducible exploration and preparation (Jupyter)
    scripts/           #   Dataset-specific helper scripts (optional)
    artifacts/         #   Research notes, extracted metadata, QC reports
  example/             #   Reference: published Rogers Pass snow profiles dataset (DOI: 10.20383/103.01523)

docs/               # Project-level documentation and templates
  project_context.md      # Research context (GRIMP, MOACC, FRDR, FAIR)
  FRDR-template_README.txt  # FRDR README template
  controlled_vocabulary.md  # GRIMP controlled vocabulary for keywords

papers/             # Domain literature (PDFs)
utils/              # Python helper modules (project-wide)
scripts/            # Project-wide tooling only (e.g. jupyter_mcp.py)
steps/              # Detailed instructions per workflow step
tests/              # Automated tests (uv run pytest)
plans/              # Project planning documents
```

## Workflow

Each dataset follows this pipeline:

1. **Scope definition** — Initialize the dataset directory and define temporal, spatial, measurement, and data boundaries. Iterative — refined as later steps reveal new information.
2. **Research** — Gather context from literature, web sources, and knowledge base to describe the dataset. *Runs in parallel with Explore.*
3. **Explore** — Inspect data files (structure, variables, ranges, missing values) in a notebook. *Runs in parallel with Research.*
4. **Quality control** — Validate data integrity and flag issues with recommended actions.
5. **Data preparation** — Act on QC findings: copy, rename, transform, and subset files from `raw_data/` to `frdr_data/`. Non-destructive. Captured in a Jupyter notebook.
6. **Draft README** — Generate the FRDR README from the template, then validate against it section by section.
7. **Preflight validation** — Automated check that all deliverables are complete, consistent, and ready for deposit.
8. **Deposit** — Upload to FRDR with metadata form + README + data files. Researcher-driven, agent assists.

## Dependencies

Python dependencies are defined in `pyproject.toml` and managed by `uv`.

- **pandas** — Data exploration and manipulation
- **openpyxl** — Read/write Excel files (required by xlsx skill)
- **pypdf** — PDF reading and manipulation (required by pdf skill)
- **pdfplumber** — PDF text and table extraction (required by pdf skill)
- **jupyter** — Notebook environment for reproducible analysis
- **rasterio** — Read and write GeoTIFF rasters (bundles GDAL; used by `utils/geotiff.py`)
- **pytest** (dev) — Test runner
- **datalayer/jupyter-mcp-server** — MCP server for Jupyter integration with Claude Code

Claude Code skills (`~/.claude/plugins/`):

- **[document-skills/xlsx](file:///C:/Users/beav3503/.claude/plugins/cache/anthropic-agent-skills/document-skills/69c0b1a06741/skills/xlsx/)** — Excel file parsing and formula recalculation
- **[document-skills/pdf](file:///C:/Users/beav3503/.claude/plugins/cache/anthropic-agent-skills/document-skills/69c0b1a06741/skills/pdf/)** — PDF reading, text extraction, and form handling

## Setup

**1. Install dependencies**

```bash
uv sync
```

**2. Configure environment**

```bash
cp .env.example .env
```

Edit `.env` if you need to change the token or port. The defaults work for local development. The token must match in three places — `.env`, `.claude/settings.json`, and `.vscode/mcp.json` — so change all three together if you deviate from the default.

**3. Start JupyterLab**

```bash
uv run scripts/jupyter_mcp.py
```

This starts JupyterLab at `http://localhost:8888`. The MCP server (`jupyter-mcp-server`) is launched automatically by Claude Code and GitHub Copilot when needed — you do not start it manually.

**MCP configuration files**

| File | Purpose |
|---|---|
| `.claude/settings.json` | MCP server config for Claude Code |
| `.vscode/mcp.json` | MCP server config for GitHub Copilot (VSCode) |

Both point to `uvx jupyter-mcp-server@latest`, which is fetched and run on demand — no separate install needed.

## Usage

### Fetch metadata from an existing FRDR dataset

```bash
uv run python utils/frdr_metadata.py datasets/example/METADATA.yaml
```

This fetches structured metadata from the published FRDR record and can bootstrap `research.md` and `METADATA.yaml` for datasets that extend existing ones.

### Inspect and prepare raster products (UAV surveys)

`utils/geotiff.py` supports drone survey datasets (DEMs, orthomosaics; see `steps/uav_products.md`):

```bash
# Table of CRS, resolution, bands, NoData, compression, % valid pixels... one row per file
uv run python -m utils.geotiff inventory datasets/{id}/raw_data/DEM datasets/{id}/raw_data/DOM --csv inventory.csv

# Lossless conversion to Cloud-Optimized GeoTIFF, verified pixel by pixel
uv run python -m utils.geotiff cog "datasets/{id}/raw_data/DOM/IMA 1.tif" datasets/{id}/frdr_data/orthomosaics/IMA_20260718_ortho_IMA01.tif

# Bounding box of each file as a WGS 84 GeoJSON (its "bbox" gives the dataset extent)
uv run python -m utils.geotiff footprints datasets/{id}/frdr_data datasets/{id}/frdr_data/footprints.geojson
```

The same functions (`inventory`, `to_cog`, `footprints`) can be imported in notebooks.

### Agent-assisted workflow

Agent orchestration is defined in `AGENTS.md`, with detailed step instructions in `steps/`. Agents can:

- Define dataset scope and boundaries (`README.txt` + `METADATA.yaml`)
- Research dataset context and generate `artifacts/research.md`
- Explore data files and summarize structure in notebooks
- Run quality control checks on data files
- Prepare deposit-ready data in `frdr_data/` via reproducible notebooks
- Draft FRDR README files from the template

## Tests

```bash
uv run pytest
```

Tests live in `tests/` and use small synthetic files, never real field data.

## Resources

- [GRIMP Website](https://grimp.ca/)
- [FRDR Documentation](https://www.frdr-dfdr.ca/docs/en/)
- [FRDR — Describing your data](https://www.frdr-dfdr.ca/docs/en/describing_your_data/)
- [FRDR — Preparing your data](https://www.frdr-dfdr.ca/docs/en/preparing_your_data/)
- [FRDR README template](https://www.frdr-dfdr.ca/docs/txt/README.txt)

### Local references

[**MOACC Data Synthesis**](file:///C:/Users/beav3503/OneDrive%20-%20USherbrooke/work/MOACC_synthese_des_donnees_20250923)

[**MOACC Data Management Plan**](file:///C:/Users/beav3503/OneDrive%20-%20USherbrooke/work/MOACC_data_management_plan_20250129)

**Meeting Notes**
- [MOACC Rencontre FRDR (2025-11-26)](file:///C:/Users/beav3503/OneDrive%20-%20USherbrooke/notes/MOACC%20Rencontre%20FRDR%2020251126.md)
- [MOACC Rencontre d'information avec FRDR](file:///C:/Users/beav3503/OneDrive%20-%20USherbrooke/notes/MOACC%20Rencontre%20d'information%20avec%20FRDR.md)
- [MOACC Présentation FRDR (2025-09-03)](file:///C:/Users/beav3503/OneDrive%20-%20USherbrooke/notes/MOACC_Presentation_FRDR_20250903.md)
- [MOACC Rencontre Jean-Benoit nouveau dataset](file:///C:/Users/beav3503/OneDrive%20-%20USherbrooke/notes/MOACC%20Rencontre%20Jean-Benoit%20nouveau%20dataset.md)