"""Turn the Earth Engine results (outputs/stats/ee_results_raw.json) into clean CSV tables.
Run from the project root: python src/04_tables.py
"""
import json
import pandas as pd

S = 'outputs/stats/'
r = json.load(open(S + 'ee_results_raw.json'))

reg = pd.DataFrame(r['REG']).merge(pd.DataFrame(r['NDVI']), on='ADM2_NAME').rename(columns={'ADM2_NAME': 'regency'})
reg['loss_pct_of_2000_cover'] = 100 * reg.loss_ha / reg.forest2000_ha
reg.round(3).to_csv(S + 'regency_summary.csv', index=False)

yr = pd.DataFrame(r['YEAR']['groups']).rename(columns={'sum': 'loss_ha'})
ym = pd.DataFrame(r['YEAR_MINE']['groups']).rename(columns={'sum': 'loss_in_mapped_mines_ha'})
yr = yr.merge(ym, on='year', how='left')
yr['year'] += 2000
yr.round(1).to_csv(S + 'loss_by_year.csv', index=False)

ZN = {1: 'Inside OSM quarries', 2: 'Inside OSM mining zones', 3: '0-500 m from a mapped mine',
      4: '500 m-1 km', 5: '1-5 km', 6: 'More than 5 km'}
z = pd.DataFrame([{'zone': g['zone'], 'loss_ha': g['sum'][0], 'forest2000_ha': g['sum'][1], 'area_ha': g['sum'][2]}
                  for g in r['ZONE']['groups']])
z['zone_name'] = z.zone.map(ZN)
z['loss_pct_of_2000_cover'] = 100 * z.loss_ha / z.forest2000_ha
z['share_of_all_loss_pct'] = 100 * z.loss_ha / z.loss_ha.sum()
z.round(2).to_csv(S + 'loss_by_mining_zone.csv', index=False)

WC = {10: 'Tree cover', 20: 'Shrubland', 30: 'Grassland', 40: 'Cropland', 50: 'Built-up', 60: 'Bare / sparse',
      80: 'Water', 90: 'Herbaceous wetland', 95: 'Mangroves'}
w = pd.DataFrame(r['WC']['groups']).rename(columns={'sum': 'ha'})
w['class'] = w.wc.map(WC)
w['pct'] = 100 * w.ha / w.ha.sum()
w.round(2).to_csv(S + 'landcover_2021_on_lost_tree_cover.csv', index=False)

RC = {1: 'High: still bare or sparse', 2: 'Medium: grass, shrub or crop', 3: 'Low: vegetation recovering',
      4: 'Not restorable: built-up or water'}
rs = pd.DataFrame(r['RESTORE']['groups']).rename(columns={'sum': 'ha'})
rs['class_name'] = rs.cls.map(RC)
rs['pct'] = 100 * rs.ha / rs.ha.sum()
rs.round(2).to_csv(S + 'restoration_classes.csv', index=False)

# Self-checks: totals agree across tables
tot = yr.loss_ha.sum()
assert abs(tot - z.loss_ha.sum()) / tot < 0.01
assert abs(tot - w.ha.sum()) / tot < 0.01
assert abs(tot - rs.ha.sum()) / tot < 0.01
assert abs(tot - reg.loss_ha.sum()) / tot < 0.02

print(f"Province 2000 tree cover: {reg.forest2000_ha.sum():,.0f} ha of {reg.area_ha.sum():,.0f} ha ({100*reg.forest2000_ha.sum()/reg.area_ha.sum():.0f}%)")
print(f"Loss 2001-2025: {tot:,.0f} ha ({100*tot/reg.forest2000_ha.sum():.0f}% of 2000 cover); peak {yr.loc[yr.loss_ha.idxmax(),'year']} ({yr.loss_ha.max():,.0f} ha)")
print(reg[['regency', 'loss_ha', 'loss_pct_of_2000_cover', 'loss_2019_2025_ha', 'restore_high_ha', 'ndvi2019', 'ndvi2025']].round(1).to_string(index=False))
print(z[['zone_name', 'loss_ha', 'loss_pct_of_2000_cover', 'share_of_all_loss_pct']].round(1).to_string(index=False))
print(w[['class', 'ha', 'pct']].round(1).to_string(index=False))
print(rs[['class_name', 'ha', 'pct']].round(1).to_string(index=False))
print('mines-only loss total', round(yr.loss_in_mapped_mines_ha.sum()), 'peak', yr.loc[yr.loss_in_mapped_mines_ha.idxmax(), 'year'])
