"""Figures for the brief. Run from the project root: python src/05_figures.py"""
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

S, F = 'outputs/stats/', 'outputs/figures/'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9})

# Figure 1: loss rate by distance to a mapped mine
z = pd.read_csv(S + 'loss_by_mining_zone.csv').sort_values('zone')
labels = ['Inside OSM quarries', 'Inside OSM mining zones', '0-500 m from a mine', '500 m-1 km', '1-5 km', 'More than 5 km']
rate = z.loss_pct_of_2000_cover.values
far = rate[-1]
near_share = z.loc[z.zone <= 4, 'loss_ha'].sum() / z.loss_ha.sum() * 100
fig, ax = plt.subplots(figsize=(6.6, 2.0), dpi=300)
cols = ['#2b6fd6' if zz in (3, 4) else '#c4c4bb' for zz in z.zone]
y = range(len(rate))[::-1]
ax.barh(list(y), rate, color=cols, height=0.62)
for yi, v, zz in zip(y, rate, z.zone):
    ax.text(v + 3, yi, f'{v:.0f}%', va='center', fontsize=8.5, fontweight='bold' if zz in (3, 4) else 'normal')
ax.plot([far, far], [-0.6, len(rate) - 0.5], color='#777777', ls=(0, (3, 3)), lw=0.9)
ax.text(far, -0.85, f'{far:.0f}% beyond 5 km (reference)', ha='center', va='top', fontsize=7.5, color='#555555')
ax.set_yticks(list(y)); ax.set_yticklabels(labels, fontsize=8.5)
ax.set_xlim(0, 80); ax.set_xticks([])
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(left=False)
ax.set_ylim(-1.4, len(rate) - 0.5)

fig.tight_layout()
fig.savefig(F + 'fig1_loss_rate_by_mine_distance.png')
print('fig1 ok', round(near_share, 1))

# Figure 2: restoration classes on lost tree cover, with OSM mines and regency boundaries
import numpy as np, rasterio, geopandas as gpd
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
with rasterio.open('Dataset/map_layers_100m.tif') as src:
    wc, cls = src.read(3), src.read(4)
    b = src.bounds
land = wc > 0
img = np.zeros(cls.shape, dtype=np.uint8)           # 0 = sea
img[land] = 1                                       # land without loss
img[cls == 3] = 2                                   # recovering
img[cls == 2] = 3                                   # medium
img[cls == 1] = 4                                   # high
img[cls == 4] = 5                                   # built-up / water
cmap = ListedColormap(['#ffffff', '#e6e6e1', '#b9d3a6', '#f4b35e', '#c8102e', '#8c8c8c'])
reg = gpd.read_file('Dataset/boundary_regencies.geojson').to_crs(32748)
mines = gpd.read_file('data/processed/mining_osm.gpkg')
fig, ax = plt.subplots(figsize=(6.7, 3.0), dpi=300)
ax.imshow(img, cmap=cmap, vmin=0, vmax=5, extent=(b.left, b.right, b.bottom, b.top), interpolation='nearest')
reg.boundary.plot(ax=ax, color='#444444', lw=0.35)
mines.plot(ax=ax, facecolor='none', edgecolor='#111111', lw=0.6)
names = {'Bangka Barat': (0, 8e3), 'Bangka': (0, 0), 'Bangka Tengah': (0, 0), 'Bangka Selatan': (0, -4e3),
         'Belitung': (-6e3, 0), 'Belitung Timur': (4e3, 0), 'Kota Pangkalpinang': (14e3, 9e3)}
for _, r in reg.iterrows():
    p = r.geometry.representative_point(); dx, dy = names.get(r.ADM2_NAME, (0, 0))
    ax.text(p.x + dx, p.y + dy, r.ADM2_NAME.replace('Kota ', ''), fontsize=6, ha='center', color='#222222',
            bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.7))
ax.set_xlim(b.left, b.right); ax.set_ylim(b.bottom, b.top); ax.set_axis_off()
leg = [Patch(color='#c8102e', label='High: still bare or sparse'), Patch(color='#f4b35e', label='Medium: grass, shrub, crop'),
       Patch(color='#b9d3a6', label='Low: vegetation recovering'), Patch(color='#e6e6e1', label='No loss 2001-2025'),
       Line2D([0], [0], color='#111111', lw=0.8, label='Mine mapped in OSM'), Line2D([0], [0], color='#444444', lw=0.5, label='Regency boundary')]
ax.legend(handles=leg, loc='upper right', fontsize=6, frameon=True, framealpha=0.9, title='Lost tree cover, restoration class', title_fontsize=6.5)
x0, y0 = b.left + 10e3, b.bottom + 12e3          # 50 km scale bar
ax.plot([x0, x0 + 50e3], [y0, y0], color='black', lw=1.5); ax.text(x0 + 25e3, y0 + 4e3, '50 km', ha='center', fontsize=6)
ax.annotate('N', xy=(x0 + 3e3, y0 + 40e3), xytext=(x0 + 3e3, y0 + 22e3), ha='center', fontsize=7, fontweight='bold',
            arrowprops=dict(arrowstyle='-|>', color='black', lw=0.8))
fig.tight_layout(pad=0.1)
fig.savefig(F + 'fig2_map.png')
assert (img == 4).sum() > 0 and (img == 2).sum() > (img == 4).sum()
print('fig2 ok', img.shape)
