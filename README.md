# NO₂ en el entorno de Barcelona: satélite y estaciones (2025)

**¿Dónde se concentra el dióxido de nitrógeno (NO₂) en el área de Barcelona, cuánto cambia entre invierno y verano, y coincide lo que ve el satélite Sentinel-5P con lo que miden las estaciones de superficie?**

Proyecto personal de Guillem Pagès (Grau en Enginyeria Ambiental, UPC · ETSECCPB), noviembre de 2026. Todo con datos abiertos y software gratuito: Google Earth Engine, Python y QGIS.

📄 **[Informe completo (PDF, 14 páginas)](informe/Informe_NO2_Barcelona_Guillem_Pages.pdf)**

![Lámina L1: NO₂ medio de 2025 por satélite y en las 33 estaciones](laminas/L1_anual.png)

## Resultados principales

| | Resultado |
|---|---|
| **Dónde** | El NO₂ se concentra en Barcelona, el delta del Llobregat y el corredor Besòs–Vallès. La columna de Barcelona centro es **2,1 veces** la del Montseny (80,4 frente a 37,7 µmol/m²). |
| **Cuándo** | En invierno hay **1,96 veces** más NO₂ que en verano (media de la zona); en Barcelona centro, 2,2 veces. Ningún píxel tiene más NO₂ en verano que en invierno. |
| **Límites legales** | Ninguna de las 33 estaciones supera el límite anual vigente de la UE (40 µg/m³), pero **20 superarían el de 2030** (20 µg/m³) y 30 superan la guía de la OMS (10 µg/m³). |
| **Tráfico** | Las estaciones de tráfico promedian 26,0 µg/m³, **1,5 veces** las de fondo (17,6 µg/m³). |
| **Satélite frente a estaciones** | Correlación moderada, **r = 0,57** (R² = 0,32; n = 33; IC 95 % 0,17–0,81). Sin el Montseny, 0,41; entre estaciones de tráfico, 0,20. El satélite ve las zonas, no las calles. |

## Datos y método

1. **Satélite.** Sentinel-5P / TROPOMI, producto L3 OFFL de NO₂ troposférico, procesado en Google Earth Engine: medias de 2025, invierno (dic 2024 – feb 2025), verano (jun – ago 2025), diferencia y número de observaciones válidas; serie mensual 2024–2025 en cuatro puntos de control.
2. **Estaciones.** Datos horarios de la Xarxa de Vigilància i Previsió de la Contaminació Atmosfèrica (XVPCA), descargados del portal de datos abiertos de la Generalitat. Control de calidad: valores horarios de 0 a 1.000 µg/m³, días válidos con ≥ 18 horas y periodos válidos con ≥ 75 % de días. Quedan 33 estaciones.
3. **Cruce.** Valor del píxel del satélite en la posición de cada estación (QGIS, «Muestra de valores ráster»).
4. **Estadística.** Correlación de Pearson con intervalo de confianza por bootstrap, Spearman, recta de mínimos cuadrados con residuos, y repetición sin los puntos extremos.

Las medias de las estaciones son indicativas: están calculadas con los criterios anteriores y no son los valores oficiales de evaluación de la Generalitat.

## Estructura del repositorio

```
informe/    Informe_NO2_Barcelona_Guillem_Pages.pdf
laminas/    L1_anual · L2_invierno_verano · L3_diferencia (PNG, 300 ppp)
figuras/    fig1_mensual · fig2_estaciones · fig3_dispersion
datos/      estaciones_NO2_2025.csv       medias por estación (invierno, verano, 2025, cobertura)
            estaciones_con_satelite.csv   lo mismo + valor del satélite en cada estación (columna SAT_1, µmol/m²)
            serie_mensual_satelite.csv    serie mensual 2024–2025 en los cuatro puntos de control
            datos_clave.xlsx              todas las cifras del informe con fórmulas y las 29 conclusiones
codigo/     gee_NO2_barcelona.js          Google Earth Engine: composiciones y serie mensual
            proyecto_NO2_estaciones.ipynb Python (Colab): descarga XVPCA, control de calidad, medias y correlaciones
            figuras_informe.py            regenera las tres figuras del informe a partir de datos/
qgis/       NO2_Barcelona.qgz · estilo_NO2.qml · comarcas_zona.gpkg
satelite/   GeoTIFF de 2025: anual, invierno, verano, diferencia y observaciones
```

## Cómo reproducirlo

1. **Satélite:** abre el [Code Editor de Earth Engine](https://code.earthengine.google.com/), pega `codigo/gee_NO2_barcelona.js` y ejecútalo. Exporta los GeoTIFF a Google Drive.
2. **Estaciones:** abre `codigo/proyecto_NO2_estaciones.ipynb` en Google Colab y ejecuta las celdas en orden.
3. **Mapas:** abre `qgis/NO2_Barcelona.qgz` en QGIS 3.42 o posterior. Si QGIS no encuentra los archivos, indícale la carpeta `satelite/`.
4. **Figuras:** desde la carpeta `codigo/`, ejecuta `python figuras_informe.py` (requiere `pandas` y `matplotlib`).

## Limitaciones

- El satélite mide la columna troposférica (µmol/m²) y las estaciones la concentración en superficie (µg/m³): se comparan por correlación, no valor a valor.
- Un píxel de unos 3,5 × 5,5 km suaviza los máximos urbanos (ver el caso del Observatori Fabra en el informe).
- El satélite pasa hacia las 13:30 y solo mide con cielo despejado: entre 198 y 336 observaciones válidas por píxel en 2025.
- Con 33 estaciones la incertidumbre de la correlación es grande, y un solo año no permite hablar de tendencias.

## Fuentes y atribución

- Contiene datos modificados de Copernicus Sentinel (2024–2025), procesados en Google Earth Engine: [Sentinel-5P OFFL NO₂](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S5P_OFFL_L3_NO2).
- Datos de calidad del aire: Generalitat de Catalunya, [Qualitat de l’aire als punts de mesurament automàtics de la XVPCA](https://analisi.transparenciacatalunya.cat/d/tasf-thgu) (Dades Obertes).
- Límites comarcales: Institut Cartogràfic i Geològic de Catalunya (ICGC). Mapa base de las láminas: © colaboradores de OpenStreetMap.
- Valores de referencia: [Directiva (UE) 2024/2881](https://eur-lex.europa.eu/eli/dir/2024/2881/oj) y [guías de calidad del aire de la OMS (2021)](https://www.who.int/publications/i/item/9789240034228).

El código de este repositorio se publica bajo licencia MIT, y el informe, las láminas y las figuras bajo CC BY 4.0. Los datos originales mantienen las condiciones de uso de sus fuentes.

---

### English summary

Where is nitrogen dioxide (NO₂) concentrated around Barcelona, how much does it change between winter and summer, and does the Sentinel-5P satellite agree with ground stations? Using Google Earth Engine, Python and QGIS with open data for 2025: NO₂ concentrates in Barcelona, the Llobregat delta and the Besòs–Vallès corridor (city centre 2.1× the Montseny background); winter levels are 1.96× summer levels; no station exceeds the current EU annual limit (40 µg/m³), but 20 of 33 would exceed the 2030 limit (20 µg/m³); satellite and stations correlate moderately (r = 0.57, n = 33), with the satellite capturing regional patterns but not street-level traffic. Full report (in Spanish) in `informe/`.

**Author:** Guillem Pagès · Environmental Engineering, Universitat Politècnica de Catalunya (UPC)
