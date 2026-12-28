#!/usr/bin/env python3

from html.parser import HTMLParser
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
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
}
require(required_ids <= set(audit.ids), "Missing required map controls")
require(len(audit.scripts) == 2, "Unexpected script count")
external_scripts = [script for script in audit.scripts if script.get("src")]
require(len(external_scripts) == 1, "Expected one external script")
require(external_scripts[0].get("integrity"), "Missing script SRI hash")
leaflet_styles = [link for link in audit.links if "leaflet" in link.get("href", "")]
require(len(leaflet_styles) == 1, "Expected one Leaflet stylesheet")
require(leaflet_styles[0].get("integrity"), "Missing stylesheet SRI hash")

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
    "radius: RADIUS_METERS",
    "L.circle([REFERENCE.lat, REFERENCE.lng]",
    "map.flyTo([place.lat, place.lng], 16",
    "map.flyTo([46.603354, 1.888334], 6",
    "L.control.layers",
    "L.control.scale",
    "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
):
    require(fragment in script, f"Missing map behavior: {fragment}")

for place_id in ("ayuntamiento", "ctm", "petit-louvre", "audiffred", "tcm", "espace-argence"):
    require(f"id: '{place_id}'" in script, f"Missing place: {place_id}")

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
    f"PASS: HTML controls, JavaScript syntax and 6 coordinate pairs validated; "
    f"maximum marker distance {max(distances):.1f} m"
)
