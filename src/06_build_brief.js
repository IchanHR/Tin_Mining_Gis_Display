// Builds the two-sided A4 technical brief (report/Technical_Brief.docx) from outputs/stats and outputs/figures.
// Run from the project root: node src/06_build_brief.js
const fs = require('fs');
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun, AlignmentType,
  WidthType, ShadingType, BorderStyle, LevelFormat,
} = require('docx');

const csv = f => {
  const split = l => (l.match(/("[^"]*"|[^,]*)(,|$)/g) || []).slice(0, -1).map(c => c.replace(/,$/, '').replace(/^"|"$/g, ''));
  const [h, ...rows] = fs.readFileSync(f, 'utf8').trim().split('\n').map(split);
  return rows.map(r => Object.fromEntries(h.map((k, i) => [k, r[i]])));
};
const S = 'outputs/stats/';
const reg = csv(S + 'regency_summary.csv');
const zone = csv(S + 'loss_by_mining_zone.csv');
const yr = csv(S + 'loss_by_year.csv');
const wc = csv(S + 'landcover_2021_on_lost_tree_cover.csv');
const rs = csv(S + 'restoration_classes.csv');

const n = x => Math.round(Number(x)).toLocaleString('en-US');
const r100 = x => (Math.round(Number(x) / 100) * 100).toLocaleString('en-US');
const pct = x => `${Math.round(Number(x))}%`;
const sum = (a, k) => a.reduce((s, r) => s + Number(r[k]), 0);

// Numbers used in the text, all computed from the tables
const forest = sum(reg, 'forest2000_ha'), loss = sum(yr, 'loss_ha');
const nearLoss = sum(zone.filter(z => Number(z.zone) <= 4), 'loss_ha');
const zr = k => Number(zone.find(z => z.zone === String(k)).loss_pct_of_2000_cover);
const byYear = [...yr].sort((a, b) => b.loss_ha - a.loss_ha);
const y = k => yr.find(r => r.year === String(k));
const wcp = k => Number(wc.find(r => r.wc === String(k)).pct);
const rsr = k => rs.find(r => r.cls === String(k));
const regSorted = [...reg].sort((a, b) => b.restore_high_ha - a.restore_high_ha);
const dndvi = reg.map(r => Number(r.dndvi));
const share = 100 * nearLoss / loss;
console.assert(Math.abs(loss - sum(reg, 'loss_ha')) / loss < 0.01, 'regency and year totals differ');

const FONT = 'Arial', BODY = 22, SMALL = 18, GREY = '555555', ACCENT = '1F5FBF';
const run = (t, o = {}) => new TextRun({ text: t, font: FONT, size: BODY, ...o });
const rich = parts => parts.map(p => typeof p === 'string' ? run(p) : run(p[0], p[1]));
const para = (parts, o = {}) => new Paragraph({ children: rich(parts), spacing: { after: 80, line: 252 }, ...o });
const h = t => new Paragraph({ children: [run(t, { bold: true, size: 24, color: ACCENT })], spacing: { before: 120, after: 60 }, keepNext: true });
const bullet = parts => new Paragraph({ children: rich(parts), numbering: { reference: 'b', level: 0 }, spacing: { after: 30, line: 252 } });
const num = (parts, ref = 'n') => new Paragraph({ children: rich(parts), numbering: { reference: ref, level: 0 }, spacing: { after: 30, line: 252 } });
const cap = t => new Paragraph({ children: [run(t, { size: SMALL, color: GREY, italics: true })], spacing: { before: 40, after: 100 } });

const W = 9746; // A4 width 11906 minus 2 x 1080 (0.75 in) margins
const cell = (t, w, o = {}) => new TableCell({
  width: { size: w, type: WidthType.DXA },
  shading: o.head ? { type: ShadingType.CLEAR, fill: 'E8EEF8', color: 'auto' } : undefined,
  margins: { top: 30, bottom: 30, left: 80, right: 80 },
  children: [new Paragraph({ alignment: o.right ? AlignmentType.RIGHT : AlignmentType.LEFT,
    children: [run(t, { size: SMALL, bold: !!(o.head || o.bold) })] })],
});
const line = { style: BorderStyle.SINGLE, size: 4, color: 'BBBBBB' };
const none = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
const table = (cols, rows, rightFrom = 99, boldLast = false) => new Table({
  width: { size: W, type: WidthType.DXA }, columnWidths: cols,
  borders: { top: line, bottom: line, left: none, right: none, insideHorizontal: line, insideVertical: none },
  rows: rows.map((r, i) => new TableRow({ children: r.map((t, j) => cell(t, cols[j], {
    head: i === 0, right: j >= rightFrom, bold: boldLast && i === rows.length - 1 })) })),
});
const img = (f, wIn, hIn) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 60 },
  children: [new ImageRun({ type: 'png', data: fs.readFileSync(f), transformation: { width: wIn * 96, height: hIn * 96 } })] });

const keyBox = new Table({
  width: { size: W, type: WidthType.DXA }, columnWidths: [W],
  borders: { top: none, bottom: none, left: { style: BorderStyle.SINGLE, size: 24, color: ACCENT }, right: none, insideHorizontal: none, insideVertical: none },
  rows: [new TableRow({ children: [new TableCell({ width: { size: W, type: WidthType.DXA },
    shading: { type: ShadingType.CLEAR, fill: 'F1F5FC', color: 'auto' }, margins: { top: 80, bottom: 80, left: 160, right: 160 },
    children: [para([['Key finding. ', { bold: true }],
      `Between 2001 and 2025, tree cover was lost at least once on about ${r100(loss)} ha, ${pct(100 * loss / forest)} of the province's tree cover in 2000. `,
      `Most of that land carries trees again. Only ${share.toFixed(0)}% of the loss lies within 1 km of the mines mapped in OpenStreetMap, `,
      `but forest there was cleared at a higher rate (${pct(zr(3))} to ${pct(zr(4))}) than forest more than 5 km away (${pct(zr(6))}).`], { spacing: { after: 0, line: 252 } })] })] })],
});

const page1 = [
  new Paragraph({ children: [run('Tin Mining, Tree Cover Loss and Tin Exports in the Bangka Belitung Islands', { bold: true, size: 32 })], spacing: { after: 40 } }),
  new Paragraph({ children: [run('Technical brief  |  Hilal Ihsan Ramadhan (2802506761)  |  Kevin Marvin (2802531366)  |  Geographic Information Systems, Computer Science, BINUS University  |  December 2026', { size: SMALL, color: GREY })], spacing: { after: 120 } }),
  keyBox,
  h('1. Background and questions'),
  para(['Bangka Belitung is one of the world\'s main tin regions. Open-pit tin mining strips vegetation and topsoil and leaves sand tailings and pit lakes (', ['kolong', { italics: true }],
    '). From January to August 2026 the province exported about 26,200 t of tin worth about US$1.33 billion (BPS). We ask:']),
  num(['Does tree-cover loss occur within or near tin-mining areas?']),
  num(['What land cover replaces the lost tree cover?']),
  num(['Where should reclamation or reforestation be prioritised?']),
  h('2. Study area and data'),
  para([`Kepulauan Bangka Belitung Province (about ${n(sum(reg, 'area_ha') / 100)} km² as mapped): six regencies and Kota Pangkalpinang (FAO GAUL 2015 boundaries). All layers were analysed in UTM zone 48S on one 30 m grid.`]),
  table([2200, 2800, 2250, 2496], [
    ['Layer', 'Source', 'Detail', 'Role'],
    ['Tree cover 2000, loss year', 'Hansen / UMD Global Forest Change v1.13', '30 m, 2001 to 2025', 'Where and when cover was lost'],
    ['Vegetation index (NDVI)', 'Sentinel-2 surface reflectance', 'Cloud-masked yearly median, 2019 and 2025', 'Vegetation condition'],
    ['Land cover', 'ESA WorldCover v200', '10 m, 2021', 'What replaced lost cover'],
    ['Mines, roads, rivers, settlements', 'OpenStreetMap (Geofabrik extract)', '12 quarries, 20 mining zones', 'Observed mine footprints'],
    ['Tin exports', 'BPS Kep. Bangka Belitung', 'Monthly, Jan to Aug 2026', 'Economic context only'],
  ]),
  h('3. Method'),
  num([['Preparation: ', { bold: true }], 'clip, reproject and align all layers to the Hansen 30 m grid (Google Earth Engine; vectors in Python GeoPandas).'], 'm'),
  num([['Map algebra: ', { bold: true }], 'tree cover 2000 = canopy of 30% or more (Global Forest Watch definition); loss = a loss year 2001 to 2025 on it.'], 'm'),
  num([['Overlay and distance: ', { bold: true }], 'zones inside OSM mines and at 0 to 0.5, 0.5 to 1, 1 to 5 and over 5 km from them.'], 'm'),
  num([['NDVI: ', { bold: true }], '(B8 − B4) / (B8 + B4) from cloud-masked yearly Sentinel-2 medians, 2019 and 2025.'], 'm'),
  num([['Zonal statistics: ', { bold: true }], 'loss area, loss rate and mean NDVI per regency and per zone.'], 'm'),
  num([['Reclassification: ', { bold: true }], 'lost cover is ranked for restoration: high = still bare (NDVI 2025 below 0.35 or WorldCover bare), medium = grass, shrub or crop, low = recovering (NDVI 0.6 or more).'], 'm'),
  img('outputs/figures/fig1_loss_rate_by_mine_distance.png', 6.4, 1.94),
  cap(`Figure 1. Share of 2000 tree cover lost 2001-2025 by distance to an OSM-mapped mine (zones within 1 km: ${share.toFixed(1)}% of all loss).`),
];

const page2 = [
  new Paragraph({ children: [run('4. Results', { bold: true, size: 24, color: ACCENT })], spacing: { after: 60 }, keepNext: true, pageBreakBefore: true }),
  img('outputs/figures/fig2_map.png', 6.7, 3.0),
  cap('Figure 2. Lost tree cover 2001 to 2025 by restoration class, with mines mapped in OSM and regency boundaries (100 m display resolution).'),
  bullet([['When: ', { bold: true }], `loss happened every year, peaking in ${byYear[0].year} (${r100(byYear[0].loss_ha)} ha) and ${byYear[1].year} (${r100(byYear[1].loss_ha)} ha); 2023 reached ${r100(y(2023).loss_ha)} ha.`]),
  bullet([['What replaced it: ', { bold: true }], `in 2021, ${pct(wcp(10))} of lost cover had trees again, ${pct(wcp(30))} grass, ${pct(wcp(60))} bare ground. NDVI rose in every regency 2019-2025 (+${Math.min(...dndvi).toFixed(2)} to +${Math.max(...dndvi).toFixed(2)}): regrowth and replanting.`]),
  bullet([['Where to act: ', { bold: true }], `high priority ${r100(rsr(1).ha)} ha (${pct(rsr(1).pct)}), medium ${r100(rsr(2).ha)} ha (${pct(rsr(2).pct)}), recovering ${r100(rsr(3).ha)} ha (${pct(rsr(3).pct)}).`]),
  table([2446, 1850, 1850, 1600, 2000], [
    ['Regency', 'Tree cover 2000 (ha)', 'Lost 2001–2025 (ha)', 'Lost (% of 2000)', 'High priority (ha)'],
    ...regSorted.map(r => [r.regency, n(r.forest2000_ha), n(r.loss_ha), pct(r.loss_pct_of_2000_cover), n(r.restore_high_ha)]),
    ['Province', n(forest), n(sum(reg, 'loss_ha')), pct(100 * sum(reg, 'loss_ha') / forest), n(sum(reg, 'restore_high_ha'))],
  ], 1, true),
  h('5. Limitations'),
  bullet([['Mining coverage is incomplete: ', { bold: true }], 'OSM maps 32 mine polygons (about 13,300 ha) and MOMI permits were not available, so overlap figures describe mapped mines only.']),
  bullet([['Loss is not deforestation: ', { bold: true }], 'Hansen counts any canopy removal, plantation harvest included; WorldCover is 2021 only; GAUL gives Kab. Bangka 154,800 ha of loss vs 140,500 ha on GFW.']),
  bullet([['Exports are context, not cause: ', { bold: true }], 'the 2026 export months do not overlap the 2001 to 2025 loss series.']),
  h('6. Conclusion and priorities'),
  para([`Tree-cover loss is widespread and mostly temporary. Mapped mines explain little of it, but forest near them is cleared more often: mining is one driver among several. The ${r100(rsr(1).ha)} ha still bare is the first target:`]),
  bullet([['Start in ' + regSorted[0].regency, { bold: true }], ` (${r100(regSorted[0].restore_high_ha)} ha), then ${regSorted.slice(1, 4).map(r => `${r.regency} (${r100(r.restore_high_ha)} ha)`).join(', ')}.`]),
  bullet(['Complete the mine map with MOMI permits and high-resolution imagery, then repeat the overlay; check high-priority patches in the field before planting.']),
  new Paragraph({ children: [run('References: ', { bold: true, size: SMALL }), run('Hansen et al. (2013), Science 342, 850–853, data v1.13; Zanaga et al. (2022), ESA WorldCover v200; ESA Copernicus Sentinel-2 L2A; OpenStreetMap contributors (2026); FAO GAUL (2015); BPS Kep. Bangka Belitung (2026), Ekspor timah menurut HS.', { size: SMALL, color: GREY })], spacing: { before: 100 } }),
];

const doc = new Document({
  numbering: { config: [
    { reference: 'b', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 300, hanging: 220 } } } }] },
    { reference: 'n', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 340, hanging: 260 } } } }] },
    { reference: 'm', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 340, hanging: 260 } } } }] },
  ] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1080, bottom: 1080, left: 1080, right: 1080 } } },
    children: [...page1, ...page2] }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync('report/Technical_Brief.docx', b); console.log('written'); });
