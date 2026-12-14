"""Phase 2 (vectors + tables): OSM layers from the .pbf and cleaned BPS/GFW CSVs.
Run from the project root:  python src/01_prepare_vectors.py
"""
import glob, os, zipfile
import geopandas as gpd
import pandas as pd

RAW, OUT = 'Dataset', 'data/processed'
CRS = 'EPSG:32748'
PBF = os.path.join(RAW, 'bangka_belitung_islands.pbf')
os.makedirs(OUT, exist_ok=True)


def osm(layer, cols):
    return gpd.read_file(PBF, layer=layer, columns=cols)


# --- Mines (observed footprints) ---
mp = osm('multipolygons', ['osm_id', 'osm_way_id', 'name', 'landuse', 'man_made', 'other_tags'])
tags = mp.other_tags.fillna('')
mine = mp[(mp.landuse.isin(['quarry', 'mine'])) | tags.str.contains('"industrial"=>"mine"')].copy()
mine['source'] = 'OSM'
# quarry = small mapped pits; industrial=mine = larger, loosely drawn mining zones. Report both separately.
mine['kind'] = mine.landuse.where(mine.landuse != 'industrial', 'industrial_mine')
mine = mine.to_crs(CRS)
mine['area_ha'] = mine.area / 1e4
mine.to_file(os.path.join(OUT, 'mining_osm.gpkg'))

# --- Main roads and rivers ---
ln = osm('lines', ['osm_id', 'name', 'highway', 'waterway'])
roads = ln[ln.highway.isin(['trunk', 'primary', 'secondary', 'tertiary'])].to_crs(CRS)
rivers = ln[ln.waterway.isin(['river', 'stream', 'canal'])].to_crs(CRS)
roads.to_file(os.path.join(OUT, 'roads_main.gpkg'))
rivers.to_file(os.path.join(OUT, 'rivers.gpkg'))

# --- Settlements ---
pt = osm('points', ['osm_id', 'name', 'place'])
settle = pt[pt.place.isin(['city', 'town', 'village', 'hamlet', 'suburb'])].to_crs(CRS)
settle.to_file(os.path.join(OUT, 'settlements.gpkg'))

# --- Tin exports 2026 (drop the year header row) ---
exp_csv = glob.glob(os.path.join(RAW, 'Ekspor Timah*.csv'))[0]
raw = pd.read_csv(exp_csv, header=None)
exp = raw.iloc[3:15, [0, 1, 2]].copy()
exp.columns = ['month', 'value_usd', 'weight_kg']
for c in ['value_usd', 'weight_kg']:
    exp[c] = pd.to_numeric(exp[c].astype(str).str.replace(',', ''), errors='coerce')
exp = exp.dropna(subset=['month', 'value_usd', 'weight_kg'])
exp.to_csv(os.path.join(OUT, 'tin_export_2026.csv'), index=False)

# --- Population by regency 2026 (keep only the regency/city rows) ---
pop_csv = glob.glob(os.path.join(RAW, 'Penduduk*.csv'))[0]
pop = pd.read_csv(pop_csv)
pop = pop[pd.to_numeric(pop.iloc[:, 1], errors='coerce').notna()]
pop.to_csv(os.path.join(OUT, 'population_2026.csv'), index=False)

# --- GFW annual loss (Kabupaten Bangka only, adm2 = 4) ---
def gfw(zip_name, csv_name):
    with zipfile.ZipFile(glob.glob(os.path.join(RAW, zip_name))[0]) as z:
        name = [n for n in z.namelist() if n.endswith(csv_name)][0]
        return pd.read_csv(z.open(name))

loss = gfw('Primary Forest loss*.zip', 'treecover_loss__ha.csv')
prim = gfw('Primary Forest loss*.zip', 'treecover_loss_in_primary_forests_2001_tropics_only__ha.csv')
annual = (loss.groupby('umd_tree_cover_loss__year').umd_tree_cover_loss__ha.sum().rename('loss_ha').to_frame()
          .join(prim.groupby('umd_tree_cover_loss__year').umd_tree_cover_loss__ha.sum().rename('primary_loss_ha')))
annual.index.name = 'year'
annual.to_csv(os.path.join(OUT, 'gfw_annual_loss_kab_bangka.csv'))

# --- Self-checks ---
assert len(exp) == 8 and exp.month.iloc[0] == 'Januari', 'export table should be Jan..Aug'
assert abs(exp.weight_kg.sum() / 1000 - 26199) < 5, 'export weight should be about 26,199 t'
assert len(pop) == 8, '7 regencies/cities + province row'
assert annual.index.min() == 2001 and abs(annual.loss_ha.sum() - 140517) < 50
assert len(mine) > 0 and mine.crs.to_epsg() == 32748

print(mine.groupby('kind').area_ha.agg(['count', 'sum']).round(0))
print(f'roads: {len(roads)} | rivers: {len(rivers)} | settlements: {len(settle)}')
print(f'exports: {exp.weight_kg.sum()/1000:,.0f} t, US${exp.value_usd.sum()/1e9:.2f} bn')
print(f'GFW loss Kab. Bangka 2001-{annual.index.max()}: {annual.loss_ha.sum():,.0f} ha')
