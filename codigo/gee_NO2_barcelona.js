// =====================================================================
//  PROYECTO NO2 · Área de Barcelona y Vallès · Sentinel-5P (TROPOMI)
//  Paso 1 de la guía: mapas de NO2 troposférico desde satélite
//  Cómo usarlo: copia TODO este texto en el Code Editor de Google Earth
//  Engine (code.earthengine.google.com), pulsa "Run" y sigue la guía.
// =====================================================================


// ---------- 1. ZONA DE ESTUDIO ----------------------------------------
// Rectángulo [oeste, sur, este, norte] en grados (WGS84). Cubre el
// Barcelonès, el Baix Llobregat, los dos Vallès y el Maresme.
var zona = ee.Geometry.Rectangle([1.70, 41.20, 2.80, 41.85]);
Map.centerObject(zona, 9);
Map.setOptions('HYBRID');


// ---------- 2. DATOS: NO2 troposférico de Sentinel-5P -----------------
// Producto OFFL L3 de Google. Unidades originales: mol/m².
// Google ya ha quitado los píxeles de mala calidad (qa_value < 0.75).
var no2 = ee.ImageCollection('COPERNICUS/S5P/OFFL/L3_NO2')
  .select('tropospheric_NO2_column_number_density')
  .filterBounds(zona);

// Media de un periodo, pasada a µmol/m² (x 1.000.000) para leerla mejor.
// Ojo: la fecha final NO se incluye (por eso se pone el día 1 del mes siguiente).
function mediaPeriodo(inicio, fin, nombre) {
  return no2.filterDate(inicio, fin)
    .mean()
    .multiply(1e6)
    .rename(nombre)
    .clip(zona);
}

var invierno = mediaPeriodo('2024-12-01', '2025-03-01', 'NO2_invierno'); // dic-ene-feb
var verano   = mediaPeriodo('2025-06-01', '2025-09-01', 'NO2_verano');   // jun-jul-ago
var anual    = mediaPeriodo('2025-01-01', '2026-01-01', 'NO2_2025');     // año 2025
var diferencia = invierno.subtract(verano).rename('NO2_inv_menos_ver');

// Número de observaciones válidas en cada píxel durante 2025 (sin nubes).
// Sirve para comentar las limitaciones: en invierno hay menos por las nubes.
var diasValidos = no2.filterDate('2025-01-01', '2026-01-01')
  .map(function (img) { return img.mask().rename('observaciones'); })
  .sum()
  .clip(zona);


// ---------- 3. VER LOS MAPAS ------------------------------------------
// Misma escala de color para los tres mapas: así se pueden comparar.
var paleta = ['#fff5eb', '#fdd0a2', '#fdae6b', '#fd8d3c', '#e6550d', '#a63603', '#7f2704'];
var vis = {min: 20, max: 160, palette: paleta};

Map.addLayer(anual, vis, '1 · NO2 media 2025');
Map.addLayer(invierno, vis, '2 · NO2 invierno', false);
Map.addLayer(verano, vis, '3 · NO2 verano', false);
Map.addLayer(diferencia, {min: -60, max: 60,
  palette: ['#2166ac', '#92c5de', '#f0efec', '#f4a582', '#b2182b']},
  '4 · Invierno menos verano', false);
Map.addLayer(diasValidos, {min: 100, max: 400, palette: ['#f0efec', '#2a78d6']},
  '5 · Observaciones válidas en 2025', false);
Map.addLayer(ee.Image().paint(ee.FeatureCollection([ee.Feature(zona)]), 0, 2),
  {palette: ['#ffffff']}, 'Zona de estudio');


// ---------- 4. NÚMEROS CLAVE (salen en la pestaña "Console") ----------
var tres = anual.addBands(invierno).addBands(verano);

var statsZona = tres.reduceRegion({
  reducer: ee.Reducer.mean().combine(ee.Reducer.minMax(), '', true),
  geometry: zona, scale: 1113.2, maxPixels: 1e9
});
print('A · Toda la zona (µmol/m²): media, mínimo y máximo', statsZona);

// Valores en cuatro lugares (círculos de 3 km de radio)
var lugares = ee.FeatureCollection([
  ee.Feature(ee.Geometry.Point([2.165, 41.390]).buffer(3000), {nombre: 'Barcelona centro'}),
  ee.Feature(ee.Geometry.Point([2.107, 41.548]).buffer(3000), {nombre: 'Sabadell'}),
  ee.Feature(ee.Geometry.Point([2.083, 41.473]).buffer(3000), {nombre: 'Sant Cugat'}),
  ee.Feature(ee.Geometry.Point([2.358, 41.779]).buffer(3000), {nombre: 'Montseny (fondo rural)'})
]);
var statsLugares = tres.reduceRegions({
  collection: lugares, reducer: ee.Reducer.mean(), scale: 1113.2
});
print('B · Valores medios por lugar (µmol/m²)',
  statsLugares.select(['nombre', 'NO2_2025', 'NO2_invierno', 'NO2_verano'], null, false));
Map.addLayer(lugares, {color: '#2a78d6'}, 'Lugares de referencia', false);


// ---------- 5. GRÁFICO: EVOLUCIÓN MES A MES (2024-2025) ---------------
var inicioSerie = ee.Date('2024-01-01');
var mensual = ee.ImageCollection(
  ee.List.sequence(0, 23).map(function (m) {
    var ini = inicioSerie.advance(m, 'month');
    return no2.filterDate(ini, ini.advance(1, 'month'))
      .mean()
      .multiply(1e6)
      .rename('NO2')
      .set('system:time_start', ini.millis());
  })
);

var grafico = ui.Chart.image.seriesByRegion({
  imageCollection: mensual,
  regions: lugares,
  reducer: ee.Reducer.mean(),
  band: 'NO2',
  scale: 1113.2,
  xProperty: 'system:time_start',
  seriesProperty: 'nombre'
}).setOptions({
  title: 'NO2 troposférico mensual (Sentinel-5P), 2024-2025',
  vAxis: {title: 'NO2 troposférico (µmol/m²)'},
  hAxis: {title: 'Mes', format: 'MMM yy'},
  lineWidth: 2,
  pointSize: 4,
  colors: ['#2a78d6', '#eb6834', '#1baf7a', '#898781']
});
print('C · Gráfico mensual (icono ↗ para descargar PNG o CSV)', grafico);


// ---------- 6. EXPORTAR A GOOGLE DRIVE --------------------------------
// Esto NO descarga nada todavía: crea 5 tareas en la pestaña "Tasks".
// Allí tienes que pulsar "RUN" en cada una (y confirmar con "Run").
function exporta(imagen, nombre) {
  Export.image.toDrive({
    image: imagen.toFloat(),
    description: nombre,
    folder: 'Proyecto_NO2',
    fileNamePrefix: nombre,
    region: zona,
    scale: 1113.2,
    crs: 'EPSG:4326',
    maxPixels: 1e9
  });
}
exporta(anual, 'NO2_2025_anual');
exporta(invierno, 'NO2_invierno_2024_25');
exporta(verano, 'NO2_verano_2025');
exporta(diferencia, 'NO2_diferencia_inv_ver');
exporta(diasValidos, 'NO2_observaciones_2025');

print('D · Listo. Ve a la pestaña "Tasks" y pulsa RUN en las 5 tareas.');
