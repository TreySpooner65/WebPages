"""Prepare the public ResQ browser build from its published game bundle."""
import base64
import gzip
import hashlib
import json
from pathlib import Path
import re
from urllib.request import urlopen

BASE = "https://resq-backend--resq-8c54f.us-east4.hosted.app/updates/v1/"
OUTPUT = Path("resq/play")
with urlopen(BASE + "manifest.json", timeout=60) as response:
    manifest = json.load(response)
digest = manifest["sha256"]
if manifest["protocol"] != 1 or not re.fullmatch("[a-f0-9]{64}", digest):
    raise ValueError("Unsupported ResQ manifest")
with urlopen(BASE + "game-" + digest + ".json.gz", timeout=60) as response:
    bundle = response.read()
if hashlib.sha256(bundle).hexdigest() != digest:
    raise ValueError("ResQ bundle checksum mismatch")
payload = json.loads(gzip.decompress(bundle))
if payload["protocol"] != 1:
    raise ValueError("Unsupported ResQ bundle")
for name, encoded in payload["files"].items():
    if not re.fullmatch(r"(?:[a-z0-9_-]+/)*[a-z0-9_-]+\.(?:html|js|css|webp|png|svg|jpg|json)", name):
        raise ValueError("Unexpected asset path")
    target = OUTPUT / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(base64.b64decode(encoded, validate=True))
index = OUTPUT / "index.html"
html = index.read_text()
policy = "connect-src 'self'"
if html.count(policy) != 1:
    raise ValueError("Check the browser game's connection policy")
index.write_text(html.replace(policy, policy + " https://storage.googleapis.com https://overpass-api.de https://overpass.private.coffee"))
