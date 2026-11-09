"""Satellite zoom stack for the `map` set: Sentinel-2 cloudless tiles (EOX, CC BY 4.0) stitched around one point.

    python3 src/hyperframes/kits/explainatory-motion/maptiles.py <project> <name> <lat> <lon> \
        [--levels 5,7,9,11,13] [--states Nevada,Utah] [--pin cape:38.48:-112.93 ...]

Writes <project>/assets/img/map/<name>-z<z>.jpg (SIZE px square, the point exactly at the centre) and
<project>/build/map-<name>.json: {"levels", "size", "states": {state: svg path in level-0 px}, "pins": {pin: [x, y] level-0 px}}.
Levels two zooms apart nest 4x, which is what the map set's exponential zoom assumes.
Tiles and the state outlines are cached under input/<slug>/src-img/{eox,geo}/ (downloaded data, never executed).
Credit: "Sentinel-2 cloudless - https://s2maps.eu by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2021)".
"""
import argparse, io, json, math, urllib.request
from pathlib import Path
from PIL import Image

TILE = "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2021_3857/default/GoogleMapsCompatible/{z}/{y}/{x}.jpg"
STATES = "https://raw.githubusercontent.com/PublicaMundi/MappingAPI/master/data/geojson/us-states.json"
SIZE = 1536
UA = {"User-Agent": "CodeNik-video/1.0 (claude@mindcres.com)"}

ap = argparse.ArgumentParser()
ap.add_argument("project"); ap.add_argument("name"); ap.add_argument("lat", type=float); ap.add_argument("lon", type=float)
ap.add_argument("--levels", default="5,7,9,11,13"); ap.add_argument("--states", default=""); ap.add_argument("--pin", nargs="*", default=[])
a = ap.parse_args()
P = Path(a.project).resolve()
REPO = P.parents[3]
cache = REPO / "input" / P.name / "src-img"
levels = [int(z) for z in a.levels.split(",")]

def world_px(lat, lon, z):
    n = 256 * 2 ** z
    s = math.sin(math.radians(lat))
    return (lon + 180) / 360 * n, (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n

def fetch(url, path):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read())
    return path.read_bytes()

out_dir = P / "assets/img/map"; out_dir.mkdir(parents=True, exist_ok=True)
for z in levels:
    cx, cy = world_px(a.lat, a.lon, z)
    x0, y0 = cx - SIZE / 2, cy - SIZE / 2
    canvas = Image.new("RGB", (SIZE, SIZE))
    for ty in range(int(y0 // 256), int((y0 + SIZE) // 256) + 1):
        for tx in range(int(x0 // 256), int((x0 + SIZE) // 256) + 1):
            raw = fetch(TILE.format(z=z, x=tx % 2 ** z, y=ty), cache / "eox" / f"{z}-{tx}-{ty}.jpg")
            canvas.paste(Image.open(io.BytesIO(raw)).convert("RGB"), (round(tx * 256 - x0), round(ty * 256 - y0)))
    canvas.save(out_dir / f"{a.name}-z{z}.jpg", quality=88)
    print(f"z{z}: {out_dir / f'{a.name}-z{z}.jpg'}")

z0 = levels[0]
cx0, cy0 = world_px(a.lat, a.lon, z0)
def to_l0(lat, lon):
    x, y = world_px(lat, lon, z0)
    return round(x - cx0 + SIZE / 2, 1), round(y - cy0 + SIZE / 2, 1)

meta = {"levels": levels, "size": SIZE, "center": [a.lat, a.lon], "states": {}, "pins": {}}
if a.states:
    geo = json.loads(fetch(STATES, cache / "geo" / "us-states.json"))
    for f in geo["features"]:
        if f["properties"]["name"] in a.states.split(","):
            g = f["geometry"]
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            d = ""
            for poly in polys:
                ring = poly[0]
                d += "M" + " L".join(f"{x} {y}" for x, y in (to_l0(lat, lon) for lon, lat in ring)) + " Z "
            meta["states"][f["properties"]["name"]] = d.strip()
for p in a.pin:
    name, lat, lon = p.split(":")
    meta["pins"][name] = list(to_l0(float(lat), float(lon)))
(P / "build").mkdir(exist_ok=True)
(P / f"build/map-{a.name}.json").write_text(json.dumps(meta))
print(f"build/map-{a.name}.json: {len(meta['states'])} states, {len(meta['pins'])} pins")
