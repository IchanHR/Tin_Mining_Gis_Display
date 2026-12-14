# Roadmap

Big picture of the project, from data to submission. Details for each phase are in `PHASE_PLAN.md`.

## Milestones

| # | Milestone | Done when | Status |
|---|---|---|---|
| M0 | Groundwork | GSLC 1 and GSLC 2 submitted; topic, datasets and method agreed | Done |
| M1 | Data in hand | All Earth Engine exports, the OSM `.pbf` and the CSVs are in `Dataset/` | In progress |
| M2 | Data ready | All layers clipped, reprojected to EPSG:32748 and aligned to the 30 m grid | Vectors and CSVs done; rasters waiting on M1 |
| M3 | Analysis done | NDVI change, loss vs. mining overlay, zonal stats, distance and restoration classes produced | Not started |
| M4 | Results checked | Spot checks against satellite imagery done; limitations written down | Not started |
| M5 | Maps and QGIS | Final maps exported; QGIS project and screenshots ready | Not started |
| M6 | Website live | Dropped (Dec 14): going straight to the brief | Skipped |
| M7 | Brief done | Two-sided A4 technical brief finished, with a QR code to the site | Not started |
| M8 | Submitted | Final check passed and everything handed in | Not started |

## Flow

```
Dataset (raw)
   |
   v
Preparation  ->  clip, reproject, align to one 30 m grid
   |
   v
Analysis     ->  NDVI change | loss x mining overlay | zonal stats | distance | restoration classes
   |
   v
Validation   ->  spot checks, limitations
   |
   +-->  QGIS project + map PNGs
   +-->  Web map (Vercel)
   +-->  Technical brief (A4, 2 sides)
```

## Already done

- Topic and research questions set (GSLC 1).
- Raster workflow planned (GSLC 2, Section 5).
- Colab notebook: tree cover loss trend 2001 to 2025 and tin export chart for 2026.
- Earth Engine export script written (`babel_export.js`).

## Open issues

- The GFW loss CSV covers Kabupaten Bangka only. The province-wide numbers will come from the Hansen raster.
- OSM mining: 12 quarries (about 2,100 ha) plus 20 larger `industrial=mine` zones (about 11,200 ha) that may be drawn loosely; check them against imagery in Phase 4. Coverage is still incomplete. Use MOMI permits if they can be downloaded; otherwise state the gap.
- Find out whether the lecturer has a template, rubric, citation style or word limit for the brief.
- Set the deadline and fill in target dates.
