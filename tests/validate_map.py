#!/usr/bin/env python3

from html.parser import HTMLParser
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
import base64
import hashlib
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "index.html").read_text(encoding="utf-8")


def require(condition, message):
    if not condition:
        raise AssertionError(message)


class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.comments = []
        self.lang = None
        self.scripts = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            self.ids.append(values["id"])
        if tag == "html":
            self.lang = values.get("lang")
        if tag == "script":
            self.scripts.append(values)
        if tag == "link":
            self.links.append(values)

    def handle_comment(self, data):
        self.comments.append(data)


def distance_meters(a, b):
    lat1, lon1 = map(radians, a)
    lat2, lon2 = map(radians, b)
    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1
    h = sin(delta_lat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(delta_lon / 2) ** 2
    return 6371008.8 * 2 * asin(sqrt(h))


audit = Audit()
audit.feed(HTML)
audit.close()

require(audit.lang == "es", "The document language must be Spanish")
require(len(audit.ids) == len(set(audit.ids)), "Duplicate HTML IDs")
require(not audit.comments, "Unexpected HTML comments")
required_ids = {
    "map",
    "map-status",
    "place-list",
    "place-count",
    "show-radius",
    "show-places",
    "show-france",
    "toggle-radius",
    "toggle-places",
    "place-photo-dialog",
    "photo-dialog-kicker",
    "photo-dialog-title",
    "photo-dialog-close",
    "place-photo",
    "photo-unavailable",
    "photo-dialog-address",
    "photo-dialog-meta",
    "photo-dialog-credit",
    "photo-show-map",
    "photo-coordinate-source",
}
require(required_ids <= set(audit.ids), "Missing required map controls")
require(len(audit.scripts) == 2, "Unexpected script count")
external_scripts = [script for script in audit.scripts if script.get("src")]
require(len(external_scripts) == 1, "Expected one external script")
require(external_scripts[0].get("integrity"), "Missing script SRI hash")
require("maplibre-gl@5.24.2" in external_scripts[0].get("src", ""), "Unexpected MapLibre version")
maplibre_styles = [link for link in audit.links if "maplibre-gl" in link.get("href", "")]
require(len(maplibre_styles) == 1, "Expected one MapLibre stylesheet")
require(maplibre_styles[0].get("integrity"), "Missing stylesheet SRI hash")
require("leaflet" not in HTML.lower(), "Unexpected Leaflet dependency")

styles = re.findall(r"<style>([\s\S]*?)</style>", HTML)
require(len(styles) == 1, "Expected one inline stylesheet")
require(styles[0].count("{") == styles[0].count("}"), "Unbalanced CSS braces")

scripts = re.findall(r"<script>([\s\S]*?)</script>", HTML)
require(len(scripts) == 1, "Expected one inline script")
script = scripts[0]

with tempfile.TemporaryDirectory() as directory:
    script_path = Path(directory) / "inline.js"
    script_path.write_text(script, encoding="utf-8")
    subprocess.run(["node", "--check", str(script_path)], check=True)

for fragment in (
    "const RADIUS_METERS = 50000;",
    "const MAP_STYLE = 'https://tiles.openfreemap.org/styles/liberty';",
    "circleFeature(REFERENCE, RADIUS_METERS)",
    "new maplibregl.Map({",
    "new maplibregl.NavigationControl",
    "new maplibregl.ScaleControl",
    "new maplibregl.AttributionControl",
    "map.addSource('radius', { type: 'geojson', data: radius })",
    "map.fitBounds(radiusBounds",
    "map.flyTo({ center: [place.lng, place.lat], zoom: 16",
    "map.flyTo({ center: [1.888334, 46.603354], zoom: 5",
    "map.on('error'",
    "function openPlacePhoto(id)",
    "function photoCreditHtml(place)",
    "dialog.showModal()",
    "image.src = place.photo.src",
    "image.removeAttribute('src')",
    "unavailable.hidden = false",
    "document.getElementById('photo-dialog-close')",
    "document.getElementById('photo-show-map')",
    "document.addEventListener('click'",
    "placePopup\n        .setLngLat([place.lng, place.lat])",
):
    require(fragment in script, f"Missing map behavior: {fragment}")

require("tile.openstreetmap.org" not in script, "Unexpected OpenStreetMap raster tiles")
require("L.tileLayer" not in script, "Unexpected Leaflet tile layer")
require("window.L" not in script, "Unexpected Leaflet global")

place_ids = ("ayuntamiento", "ctm", "petit-louvre", "audiffred", "tcm", "espace-argence")
place_blocks = {
    match.group(1): match.group(2)
    for match in re.finditer(r"\{\n        id: '([^']+)',([\s\S]*?)\n      \}", script)
}
require(set(place_blocks) == set(place_ids), "Expected exactly the 6 contractual places")

expected_photos = {
    "ayuntamiento": ("f1413e3fd2322486c7b4c6637a29b352ba2e42df410088e211d6068fccaf084f", "DXR", "CC BY-SA 3.0"),
    "petit-louvre": ("fe6253ea25e5ba603e4dfed6c0634d47fbff5ffa121b67c8d98c8b49704a1bc6", "DXR", "CC BY-SA 4.0"),
    "audiffred": ("fd23955e8d04414313027821d47ed08e05761b005b163967be9c4db9541f6806", "Valentin F.R.", "CC0 1.0"),
    "espace-argence": ("4877f3f99c5d4e5893f25fc7e6d4504f82d11cc91786c3f79c67d6c948d8104f", "Chabe01", "CC BY-SA 4.0"),
}
for place_id, (expected_hash, author, license_name) in expected_photos.items():
    block = place_blocks[place_id]
    match = re.search(r"src: 'data:image/jpeg;base64,([A-Za-z0-9+/=]+)'", block)
    require(match is not None, f"Missing embedded photo: {place_id}")
    image = base64.b64decode(match.group(1), validate=True)
    require(len(image) > 100000, f"Photo is unexpectedly small: {place_id}")
    require(image.startswith(b"\xff\xd8") and image.endswith(b"\xff\xd9"), f"Invalid JPEG: {place_id}")
    require(hashlib.sha256(image).hexdigest() == expected_hash, f"Unexpected photo bytes: {place_id}")
    for fragment in (f"author: '{author}'", f"license: '{license_name}'", "sourceUrl: 'https://commons.wikimedia.org/", "alt: '"):
        require(fragment in block, f"Missing photo attribution or alt text for {place_id}: {fragment}")

for place_id in ("ctm", "tcm"):
    require("photo: null" in place_blocks[place_id], f"Missing unavailable-photo notice: {place_id}")

require(script.count("data:image/jpeg;base64,") == 4, "Expected exactly 4 embedded photos")
require("marker.togglePopup()" not in script, "Unexpected legacy marker popup toggle")
require(".setPopup(" not in script, "Unexpected per-marker popup binding")
require("Fotografía no disponible con licencia libre verificable" in HTML, "Missing unavailable-photo explanation")

for address in (
    "60 rue du Grand Véon",
    "2 rue de la Montée Saint-Pierre",
    "1 rue de la Tour",
    "1 place Robert Galley",
    "20 bis boulevard Gambetta",
):
    require(address in script, f"Missing address: {address}")

pairs = re.findall(
    r"\blat:\s*([0-9]+(?:\.[0-9]+)?),\s*\n\s*lng:\s*([0-9]+(?:\.[0-9]+)?)",
    script,
)
require(len(pairs) == 6, f"Expected 6 coordinate pairs, found {len(pairs)}")
coordinates = [(float(lat), float(lng)) for lat, lng in pairs]
reference = coordinates[0]
distances = [distance_meters(reference, coordinate) for coordinate in coordinates]
require(all(distance <= 50000 for distance in distances), "A marker is outside the 50 km radius")
require(abs(distances[1] - 1745.7) < 1, "Unexpected CTM distance")

print(
    f"PASS: HTML controls, JavaScript syntax, 6 coordinate pairs, 4 verified embedded photos "
    f"and 2 unavailable-photo notices validated; maximum marker distance {max(distances):.1f} m"
)
