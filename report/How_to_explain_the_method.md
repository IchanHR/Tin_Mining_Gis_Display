# How to explain the method (for questions from the lecturer)

**Why Hansen Global Forest Change?** It maps tree-cover loss every year at 30 m for the whole world, and it is the dataset behind the Global Forest Watch numbers we used in GSLC 1. We used version 1.13, which runs to 2025.

**What counts as "tree cover" and "loss"?** Tree cover = a 30 m pixel with 30% canopy or more in 2000 (the same rule Global Forest Watch uses). Loss = that pixel lost its canopy in some year 2001 to 2025. Think of it as "the trees were removed at least once", not "the forest is gone forever": an oil palm or rubber plot that is cut and replanted also counts.

**Why NDVI?** NDVI = (NIR − Red) / (NIR + Red). Healthy plants reflect a lot of near-infrared and absorb red, so green vegetation scores high (0.6 to 0.9) and bare sand or tailings score low (below 0.3). We took a cloud-free median of a whole year of Sentinel-2 images for 2019 and 2025 so clouds and single bad days do not count.

**How were the mining zones made?** We took the mine polygons from OpenStreetMap, turned them into a raster (map algebra), then measured the distance from every pixel to the nearest mine and put each pixel into a ring: inside, 0 to 500 m, 500 m to 1 km, 1 to 5 km, more than 5 km. Comparing the loss rate in each ring shows whether loss is concentrated near mines. Analogy: like checking if litter is denser near a food stall than across the park.

**What are zonal statistics?** Adding up pixel values inside each zone: loss hectares per regency, mean NDVI per regency, loss per distance ring.

**How did you rank restoration priority?** Reclassification of lost-tree-cover pixels: still bare today (NDVI 2025 below 0.35, or WorldCover "bare") = high; grass, shrub or crop = medium; vegetation back (NDVI 0.6 or more) = low. Built-up and water are left out because you cannot replant them.

**Why no spatial interpolation?** Interpolation estimates values between measured points (soil samples, wells). All our inputs are already full-coverage rasters, so there is nothing to fill in.

**Main caveats to say before they ask:** OSM only shows some mines, so "4% of loss near mines" means near *mapped* mines; Hansen loss includes plantation harvest; the tin export data (2026) does not overlap the loss years, so it is context, not proof of cause.

**Where the numbers come from:** `src/03_ee_analysis.js` (Earth Engine, 30 m statistics), `src/04_tables.py` (tables in `outputs/stats/`), `src/05_figures.py` (figures), `src/06_build_brief.js` (the brief).
