"""Web data for the Vercel site (web/data/). Run from the project root: python src/07_export_web.py"""
import json
import numpy as np, pandas as pd, geopandas as gpd, rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling, transform_bounds
from PIL import Image

OUT, S = 'web/data/', 'outputs/stats/'

# Rasters -> Web Mercator PNG overlays (transparent where nothing to show)
with rasterio.open('Dataset/map_layers_100m.tif') as src:
    tr, w, h = calculate_default_transform(src.crs, 'EPSG:3857', src.width, src.height, *src.bounds)
    def band(i):
        dst = np.zeros((h, w), dtype=np.uint8)
        reproject(rasterio.band(src, i), dst, dst_transform=tr, dst_crs='EPSG:3857', resampling=Resampling.nearest)
        return dst
    ly, cls = band(2), band(4)
left, top = tr.c, tr.f
right, bottom = left + tr.a * w, top + tr.e * h
west, south, east, north = transform_bounds('EPSG:3857', 'EPSG:4326', left, bottom, right, top)

def png(rgba, name):
    Image.fromarray(rgba, 'RGBA').save(OUT + name, optimize=False)

rgba = np.zeros((h, w, 4), dtype=np.uint8)
for c, col in {1: (200, 16, 46), 2: (244, 179, 94), 3: (150, 196, 125)}.items():
    rgba[cls == c] = (*col, 255)
png(rgba, 'restoration.png')

# Loss year: light (2001) to dark pink (2025)
rgba = np.zeros((h, w, 4), dtype=np.uint8)
t = np.clip((ly.astype(float) - 1) / 24, 0, 1)
a, b = np.array([255, 214, 226]), np.array([176, 18, 80])
col = (a + (b - a) * t[..., None]).astype(np.uint8)
m = ly > 0
rgba[m, :3] = col[m]; rgba[m, 3] = 255
png(rgba, 'lossyear.png')

# Vectors
reg = gpd.read_file('Dataset/boundary_regencies.geojson')[['ADM2_NAME', 'geometry']].rename(columns={'ADM2_NAME': 'regency'})
st = pd.read_csv(S + 'regency_summary.csv')
reg = reg.merge(st[['regency', 'forest2000_ha', 'loss_ha', 'loss_pct_of_2000_cover', 'restore_high_ha', 'ndvi2019', 'ndvi2025']], on='regency')
reg['geometry'] = reg.to_crs(32748).geometry.simplify(80).to_crs(4326)
reg.round(3).to_file(OUT + 'regencies.geojson', driver='GeoJSON')
mines = gpd.read_file('data/processed/mining_osm.gpkg')[['kind', 'area_ha', 'geometry']]
mines['geometry'] = mines.geometry.simplify(15)
mines.to_crs(4326).round(1).to_file(OUT + 'mines.geojson', driver='GeoJSON')

# Tables the page draws
yr = pd.read_csv(S + 'loss_by_year.csv')
zn = pd.read_csv(S + 'loss_by_mining_zone.csv')
rs = pd.read_csv(S + 'restoration_classes.csv')
wc = pd.read_csv(S + 'landcover_2021_on_lost_tree_cover.csv')
ex = pd.read_csv('data/processed/tin_export_2026.csv')
data = {
    'bounds': [[south, west], [north, east]],
    'years': yr[['year', 'loss_ha']].round(0).to_dict('records'),
    'zones': zn[['zone_name', 'loss_ha', 'forest2000_ha', 'loss_pct_of_2000_cover']].round(2).to_dict('records'),
    'restore': rs[['class_name', 'ha', 'pct']].round(2).to_dict('records'),
    'landcover': wc[['class', 'ha', 'pct']].round(2).to_dict('records'),
    'regencies': st[['regency', 'forest2000_ha', 'loss_ha', 'loss_pct_of_2000_cover', 'restore_high_ha']].round(1).to_dict('records'),
    'exports': ex.to_dict('records'),
}
json.dump(data, open(OUT + 'data.json', 'w'))
assert abs(sum(r['loss_ha'] for r in data['years']) - sum(r['loss_ha'] for r in data['regencies'])) < 0.01 * 728445
print({k: len(v) for k, v in data.items()}, [round(x, 3) for x in (south, west, north, east)])
