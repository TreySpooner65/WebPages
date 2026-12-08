"""Prepare the public ResQ browser build from its published game bundle."""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path
import re
from urllib.request import urlopen

BASE = "https://resq-backend--resq-8c54f.us-east4.hosted.app/updates/v1/"
OUTPUT = Path("resq/play")
parser = argparse.ArgumentParser()
parser.add_argument("--release", type=Path, help="Directory containing the selected browser release")
release = parser.parse_args().release

def read_release(name):
    if release is not None:
        return (release / name).read_bytes()
    with urlopen(BASE + name, timeout=60) as response:
        return response.read()

manifest = json.loads(read_release("manifest.json"))
digest = manifest["sha256"]
if manifest["protocol"] != 1 or not re.fullmatch("[a-f0-9]{64}", digest):
    raise ValueError("Unsupported ResQ manifest")
bundle = read_release("game-" + digest + ".json.gz")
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
