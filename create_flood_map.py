import os
import glob
import json
import rasterio
from rasterio.features import shapes
from rasterio.warp import transform_geom

input_dir = "data/processed/flood_masks"
output_dir = "outputs"

os.makedirs(output_dir, exist_ok=True)

features = []

for file in glob.glob(os.path.join(input_dir, "*.tif")):
    with rasterio.open(file) as src:
        mask = src.read(1)

        for geom, value in shapes(
            mask,
            mask=(mask == 1),
            transform=src.transform
        ):
            if value == 1:
                geom_wgs84 = transform_geom(
                    src.crs,
                    "EPSG:4326",
                    geom
                )

                features.append({
                    "type": "Feature",
                    "properties": {
                        "source": os.path.basename(file),
                        "classification": "Potential water"
                    },
                    "geometry": geom_wgs84
                })

geojson = {
    "type": "FeatureCollection",
    "features": features
}

geojson_path = os.path.join(output_dir, "flood_map.geojson")

with open(geojson_path, "w") as f:
    json.dump(geojson, f)

map_html = """
<!DOCTYPE html>
<html>
<head>
    <title>Flood Detection Dashboard</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">

    <link rel="stylesheet"
    href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">

    <style>
        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #f4f6f9;
        }

        .header {
            background: #12345a;
            color: white;
            padding: 15px;
            text-align: center;
        }

        .header h2 {
            margin: 5px;
        }

        .info {
            background: white;
            padding: 10px;
            text-align: center;
            font-size: 16px;
        }

        #map {
            height: 82vh;
            width: 100%;
        }

        .legend {
            background: white;
            padding: 12px;
            line-height: 25px;
            border-radius: 5px;
        }

        .blue-box {
            display: inline-block;
            width: 13px;
            height: 13px;
            background: blue;
            margin-right: 7px;
        }
    </style>
</head>

<body>

<div class="header">
    <h2>Flood Detection Dashboard</h2>
    <div>Sentinel-1 Satellite Based Water Detection</div>
</div>

<div class="info">
    Detected Potential Water Regions:
    <b id="regionCount">Loading...</b>
</div>

<div id="map"></div>

<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

<script>

var floodData = GEOJSON_DATA;

document.getElementById("regionCount").innerText =
    floodData.features.length;

var map = L.map('map').setView([19.025, 72.875], 12);

L.tileLayer(
    'https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}',
    {
        attribution: 'Tiles © Esri'
    }
).addTo(map);

var floodLayer = L.geoJSON(floodData, {

    style: {
        color: 'blue',
        fillColor: 'blue',
        fillOpacity: 0.7,
        weight: 1
    },

    onEachFeature: function(feature, layer) {

        layer.bindPopup(
            "<b>Potential Water Detection</b><br>" +
            "Classification: " +
            feature.properties.classification +
            "<br>Source: " +
            feature.properties.source
        );

    }

}).addTo(map);

if (floodLayer.getLayers().length > 0) {
    map.fitBounds(floodLayer.getBounds());
}

var legend = L.control({position: 'bottomright'});

legend.onAdd = function(map) {

    var div = L.DomUtil.create('div', 'legend');

    div.innerHTML =
        '<b>Map Legend</b><br>' +
        '<span class="blue-box"></span>' +
        'Potential Water Detected';

    return div;
};

legend.addTo(map);

</script>

</body>
</html>
"""

map_html = map_html.replace(
    "GEOJSON_DATA",
    json.dumps(geojson)
)

html_path = os.path.join(output_dir, "flood_map.html")

with open(html_path, "w") as f:
    f.write(map_html)

print("Geographic flood map created successfully!")
print("Detected regions:", len(features))
print("GeoJSON:", geojson_path)
print("Interactive map:", html_path)