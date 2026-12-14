# CLAUDE.md

Guidance for Claude (and for us) when working in this project folder.

## Project

- **Title:** Tin Mining, Tree Cover Loss and Tin Exports in the Bangka Belitung Islands
- **Course:** GIS (BINUS, Semester 5), group project
- **Team:** Hilal Ihsan Ramadhan (2802506761), Kevin Marvin (2802531366)

**Research questions**

1. Does tree cover loss occur within or near tin mining areas?
2. What land cover replaces the lost tree cover?
3. Where should reclamation or reforestation be prioritised?

**Study area:** Kepulauan Bangka Belitung Province (about 16,758 km²): Bangka, Belitung, Bangka Barat, Bangka Tengah, Bangka Selatan, Belitung Timur, Kota Pangkal Pinang.

## Deliverables

1. ~~Web presentation~~: dropped (Dec 14); the brief is the main deliverable.
2. **Technical brief**: one A4 sheet, printed on both sides (front: background, data, method; back: map, results, limitations, conclusion, QR code to the site).
3. **QGIS project** (`qgis/project.qgz`) with styled layers, used for the screenshots the assignment requires.

## Folder layout

```
Project/
  CLAUDE.md  ROADMAP.md  PHASE_PLAN.md  Project_Plan.docx
  Dataset/              raw inputs, never edited or overwritten
  data/processed/       clipped, reprojected, aligned layers
  src/                  numbered pipeline scripts (01_..., 02_...)
  outputs/maps/         PNG maps for the brief
  outputs/stats/        CSV tables (zonal stats, overlap numbers)
  outputs/figures/      charts (tree loss trend, tin exports)
  qgis/                 QGIS project and styles
  web/                  Vercel site: index.html + data/ (GeoJSON, PNG overlays)
  report/               technical brief
```

## Data rules

- **CRS:** UTM zone 48S, `EPSG:32748`, for all analysis (areas in hectares). The web map uses `EPSG:4326`.
- **Reference grid:** the Hansen raster (30 m). Every other raster is resampled onto it (nearest neighbour for categories, bilinear for NDVI).
- **NoData:** `255` for byte rasters, `-9999` for float rasters.
- **File names:** lowercase with underscores, e.g. `ndvi_2019.tif`, `loss_binary.tif`, `mining_osm.gpkg`.
- **Vectors:** GeoPackage (`.gpkg`) for analysis, GeoJSON only for the web export.
- `Dataset/` is read-only. Write results to `data/processed/` or `outputs/`.

## Datasets

| Layer | Source | File / status |
|---|---|---|
| Province and regency boundaries | FAO GAUL via Earth Engine | to export (`babel_export.js`) |
| Tree cover 2000 + loss year | Hansen / UMD via Earth Engine | to export |
| Annual loss statistics | Global Forest Watch | `Dataset/*.zip` (Kabupaten Bangka only, adm2 = 4) |
| Land cover 2021 | ESA WorldCover via Earth Engine | to export |
| NDVI 2019 and 2025 | Sentinel-2 SR via Earth Engine | to export |
| Mines, roads, rivers, settlements | OpenStreetMap | `Dataset/bangka_belitung_islands.pbf` |
| Mining permits | MOMI (ESDM) | optional, if downloadable |
| Tin exports Jan to Aug 2026 | BPS Babel | `Dataset/Ekspor Timah ... .csv` |
| Population by regency 2026 | BPS Babel | `Dataset/Penduduk ... .csv` |

## Known facts so far

- Tree cover in 2000: about 1.33 million ha of 1.68 million ha (about 80%).
- Kabupaten Bangka, 2001 to 2025: about 140,500 ha of tree cover loss (peak about 12,400 ha in 2016); about 5,150 ha of it primary forest.
- OSM maps only 19 mining sites (about 2,300 ha), in Bangka Barat and Bangka Selatan.
- Tin exports Jan to Aug 2026: about 26,199 tonnes, about US$1.33 billion, dip in April.

## Interpretation rules

- Tin exports are **context only**. Their period (2026) does not overlap the loss series (2001 to 2025). Never present them as proof that mining caused forest loss.
- Keep **permit boundaries** (MOMI) and **observed mine footprints** (OSM) as separate layers and results.
- WorldCover is a single 2021 snapshot: it shows what replaced lost tree cover, not change over time.
- WorldCover has no plantation class; use the GFW plantation extent file for that.
- Every overlap or restoration number is reported together with its data coverage limits.
- Spatial interpolation is out of scope (no point sample data).

## Writing style

- English, plain language.
- No em dashes.
- Every number in the web page and the brief comes from `outputs/stats/`, so both always match.

## Tools

Python 3 (geopandas, rasterio, rioxarray, numpy, pandas, matplotlib, pyrosm or osmium for the `.pbf`), QGIS, Google Earth Engine, Leaflet for the web map, Vercel for hosting. Edit in VS Code.
