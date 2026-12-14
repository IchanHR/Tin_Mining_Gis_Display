# Phase Plan

Each phase lists its tasks, its outputs and its exit check. A phase is finished only when its exit check passes.

## Phase 0: Setup

**Tasks**

- [x] Create the project folder and `Dataset/`
- [x] Write `CLAUDE.md`, `ROADMAP.md`, `PHASE_PLAN.md`
- [x] Create the subfolders from `CLAUDE.md` (`data/processed`, `src`, `outputs`, `qgis`, `web`, `report`)
- [ ] Set up the Python environment in VS Code (geopandas, rasterio, rioxarray, pyrosm)

**Exit check:** `python -c "import geopandas, rasterio, rioxarray"` runs without errors.

## Phase 1: Data acquisition

**Tasks**

- [ ] Run `babel_export.js` in the Earth Engine Code Editor; run all 6 tasks
- [ ] Check the console: 1 province and 7 regencies listed
- [ ] Download the exports from Drive folder `GIS_BaBel` into `Dataset/`
- [x] OSM extract `bangka_belitung_islands.pbf`
- [x] GFW tree cover and primary forest loss zips
- [x] BPS tin export and population CSVs
- [ ] Optional: MOMI mining permit polygons

**Outputs:** `hansen_treecover2000_lossyear.tif`, `worldcover_2021.tif`, `ndvi_2019.tif`, `ndvi_2025.tif`, `boundary_province.geojson`, `boundary_regencies.geojson`

**Exit check:** all files open in QGIS and sit in the right place on the map.

## Phase 2: Preparation (`src/01_prepare.py`)

**Tasks**

- [ ] Reproject the boundaries to EPSG:32748
- [ ] Use the Hansen raster as the reference grid; snap the other rasters to it
- [ ] Set NoData values (255 byte, -9999 float)
- [x] Extract from the `.pbf`: mines/quarries, main roads, rivers, settlements, saved as `.gpkg`
- [x] Clean the CSVs (drop the year header row from the export data)

Done so far (`src/01_prepare_vectors.py`): `mining_osm.gpkg` (12 quarries, about 2,100 ha; 20 `industrial=mine` zones, about 11,200 ha), `roads_main.gpkg`, `rivers.gpkg`, `settlements.gpkg`, cleaned CSVs. The `.pbf` has no admin boundaries, so those still come from Earth Engine.

**Outputs:** `data/processed/*.tif`, `data/processed/*.gpkg`, `data/processed/*.csv`

**Exit check:** every raster has the same CRS, extent, pixel size and NoData value (checked by a script assert).

## Phase 3: Analysis

| Script | Method | Output |
|---|---|---|
| `02_ndvi.py` | NDVI change = NDVI 2025 minus NDVI 2019; focal mean (3x3) | `ndvi_change.tif`, `ndvi_change_focal.tif` |
| `03_overlay.py` | Binary loss raster (lossyear > 0); rasterise mines; overlay with mines and with 500 m and 1 km buffers; permits kept separate from observed mines | `loss_binary.tif`, `overlap_stats.csv` |
| `04_zonal.py` | Zonal statistics by regency: loss ha, loss %, mean NDVI change, land cover on lost pixels; block statistics for generalised maps | `zonal_regency.csv` |
| `05_distance_reclass.py` | Euclidean distance from mines to roads, rivers and settlements; reclassify NDVI and land cover into restoration screening classes (high, medium, low) | `distance.tif`, `restoration_classes.tif` |
| `06_figures.py` | Tree loss trend chart and tin export chart | `outputs/figures/*.png` |

**Exit check:** province-wide loss from the raster is in the same range as the GFW statistics; class shares add up to 100%.

## Phase 4: Validation

**Tasks**

- [ ] Spot check about 20 random loss pixels and 10 mine polygons against high-resolution imagery
- [ ] Write down the limitations: OSM mining coverage, 2021-only land cover, 30 m resolution, the export period not overlapping the loss series

**Exit check:** a short validation note in `outputs/stats/validation.md`.

## Phase 5: Maps and QGIS

**Tasks**

- [ ] QGIS project with all layers styled, in the agreed layer order
- [ ] Export 6 maps: tree cover loss, NDVI 2019 and 2025 plus change, land cover, loss x mining overlay, zonal summary by regency, restoration screening
- [ ] Take the QGIS screenshots for the assignment

**Exit check:** each map has a title, legend, scale bar, north arrow and source line.

## Phase 6: Website (`web/`) (dropped Dec 14, skip)

**Tasks**

- [ ] `src/07_export_web.py`: GeoJSON in EPSG:4326 and rasters as PNG overlays
- [ ] `web/index.html` with Leaflet: layer switcher, story panel (problem, data, method, findings, limitations), tin export chart, regency table
- [ ] Layer order top to bottom: regency boundaries and labels, mining (permits vs. observed), tree loss by year, NDVI change, WorldCover, satellite basemap
- [ ] Deploy: push to GitHub and import in Vercel, or run `npx vercel` in `web/`

**Exit check:** the live link works on phone and laptop; no file is over a few MB.

## Phase 7: Technical brief (`report/`)

- **Front side:** title, names and student IDs, background and research questions, study area, data sources table, method pipeline diagram.
- **Back side:** main map, key numbers, limitations, conclusion and restoration priorities, references, QR code to the website.

**Exit check:** fits exactly 2 A4 sides at 11 pt or more; every number matches `outputs/stats/`.

## Phase 8: Submission check

- [ ] Numbers in the brief, on the site and in the QGIS maps all match
- [ ] Limitations stated in both the brief and the site
- [ ] Exports described as context, not as cause
- [ ] Both names on everything
- [ ] Website link and QR code tested
