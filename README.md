# Tin Mining, Tree Cover Loss and Tin Exports in the Bangka Belitung Islands

GIS final project, Computer Science, BINUS University (2026).
Hilal Ihsan Ramadhan (2802506761) and Kevin Marvin (2802531366).

**Finding:** between 2001 and 2025, tree cover was lost at least once on about 728,400 ha (56% of the province's 2000 tree cover). 87% of that land had trees again in 2021. Only 4% of the loss lies within 1 km of mines mapped in OpenStreetMap, but forest there was cleared at a higher rate (65 to 68%) than forest more than 5 km away (54%). About 28,700 ha is still bare and is the first target for reclamation.

## Deliverables

| What | Where |
|---|---|
| Two-sided A4 technical brief | `report/Technical_Brief.pdf` (editable: `.docx`) |
| Website (static, Vercel-ready) | `web/` |
| Method explainer for Q&A | `report/How_to_explain_the_method.md` |
| Result tables | `outputs/stats/` |
| Figures | `outputs/figures/` |
| Project guide, roadmap, phase plan | `CLAUDE.md`, `ROADMAP.md`, `PHASE_PLAN.md` |

## Pipeline

| Step | Script | Runs in | Output |
|---|---|---|---|
| 0 | `src/00_ee_export.js` | Earth Engine Code Editor | Boundaries and rasters to Google Drive |
| 1 | `src/01_prepare_vectors.py` | Python | OSM mines, roads, rivers, settlements; cleaned CSVs in `data/processed/` |
| 3 | `src/03_ee_analysis.js` | Earth Engine Code Editor | 30 m statistics (console JSON, saved as `outputs/stats/ee_results_raw.json`) and `map_layers_100m.tif` |
| 4 | `src/04_tables.py` | Python | CSV tables in `outputs/stats/` |
| 5 | `src/05_figures.py` | Python | Figures in `outputs/figures/` |
| 6 | `src/06_build_brief.js` | Node (`npm i docx`) | `report/Technical_Brief.docx` |
| 7 | `src/07_export_web.py` | Python | Web layers and data in `web/data/` |

Run the Python and Node steps from the repository root. Python needs `geopandas pyogrio rasterio pandas matplotlib pillow`.

## Data

Hansen / UMD Global Forest Change v1.13 · Sentinel-2 L2A · ESA WorldCover v200 · OpenStreetMap (Geofabrik extract, `Dataset/bangka_belitung_islands.pbf`) · FAO GAUL 2015 · BPS Kep. Bangka Belitung (tin exports, population) · Global Forest Watch (annual loss, Kabupaten Bangka).

The full-resolution rasters (Hansen, NDVI 2019 and 2025, WorldCover; 20 to 80 MB each) stay in Google Drive (`GIS_BaBel`) and are not committed.

## Deploy the website

Import the repository in Vercel and set **Root Directory** to `web`. No build command is needed.
