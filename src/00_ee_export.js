// Bangka Belitung GIS project: export boundaries + rasters to Google Drive.
// Paste into https://code.earthengine.google.com, click Run, then click RUN on every task in the "Tasks" tab.
// Everything lands in Google Drive folder GIS_BaBel, in UTM 48S (EPSG:32748), 30 m pixels so all layers line up.

var FOLDER = 'GIS_BaBel';
var CRS = 'EPSG:32748';

// 1. Boundaries (FAO GAUL)
var prov = ee.FeatureCollection('FAO/GAUL/2015/level1')
  .filter(ee.Filter.eq('ADM0_NAME', 'Indonesia'))
  .filter(ee.Filter.stringContains('ADM1_NAME', 'Bangka'));
var regencies = ee.FeatureCollection('FAO/GAUL/2015/level2')
  .filter(ee.Filter.eq('ADM0_NAME', 'Indonesia'))
  .filter(ee.Filter.stringContains('ADM1_NAME', 'Bangka'));
print('Province:', prov.aggregate_array('ADM1_NAME'));   // should print 1 name
print('Regencies:', regencies.aggregate_array('ADM2_NAME'));
var aoi = prov.geometry();
Map.centerObject(aoi, 8);
Map.addLayer(prov, {color: 'red'}, 'Province');

// 2. Hansen Global Forest Change (check the Data Catalog for a newer version id, e.g. ..._2025_v1_13)
var hansen = ee.Image('UMD/hansen/global_forest_change_2024_v1_12');
var gfc = hansen.select(['treecover2000', 'lossyear']).clip(aoi).toByte();

// 3. ESA WorldCover 2021 land cover
var worldcover = ee.ImageCollection('ESA/WorldCover/v200').first().clip(aoi).toByte();

// 4. Sentinel-2 NDVI, yearly cloud-masked median
function maskS2(img) {
  var scl = img.select('SCL');
  // keep vegetation (4), bare soil (5), water (6); drops cloud, shadow, cirrus
  return img.updateMask(scl.eq(4).or(scl.eq(5)).or(scl.eq(6)));
}
function ndviFor(year) {
  return ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
    .filterBounds(aoi)
    .filterDate(year + '-01-01', (year + 1) + '-01-01')
    .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 60))
    .map(maskS2)
    .median()
    .normalizedDifference(['B8', 'B4'])
    .rename('NDVI_' + year)
    .clip(aoi)
    .toFloat();
}
var ndvi2019 = ndviFor(2019);
var ndvi2025 = ndviFor(2025);
Map.addLayer(ndvi2025, {min: 0, max: 0.9, palette: ['brown', 'yellow', 'green']}, 'NDVI 2025');

// 5. Exports
function img(image, name) {
  Export.image.toDrive({image: image, description: name, folder: FOLDER,
    region: aoi, scale: 30, crs: CRS, maxPixels: 1e13});
}
img(gfc, 'hansen_treecover2000_lossyear');
img(worldcover, 'worldcover_2021');
img(ndvi2019, 'ndvi_2019');
img(ndvi2025, 'ndvi_2025');
Export.table.toDrive({collection: prov, description: 'boundary_province', folder: FOLDER, fileFormat: 'GeoJSON'});
Export.table.toDrive({collection: regencies, description: 'boundary_regencies', folder: FOLDER, fileFormat: 'GeoJSON'});
