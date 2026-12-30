"""Fetch official public build inputs only. Keep Mojang binaries out of the mod."""
from pathlib import Path
from urllib.request import urlopen
import hashlib,zipfile,json
project=Path(__file__).resolve().parent
deps=project/'.deps'
deps.mkdir(exist_ok=True)
for f,(url,sha) in json.loads((project/'dependencies.json').read_text()).items():
    target=deps/f
    if not target.exists():
        with urlopen(url,timeout=150) as response:
            data=response.read()
        if hashlib.sha256(data).hexdigest()!=sha:raise RuntimeError('checksum '+f)
        target.write_bytes(data)
    if hashlib.sha256(target.read_bytes()).hexdigest()!=sha:raise RuntimeError('checksum '+f)
with zipfile.ZipFile(deps/'server.jar') as bundle:
    for name in bundle.namelist():
        if name.startswith(('META-INF/libraries/','META-INF/versions/')) and name.endswith('.jar'):
            bundle.extract(name,deps)
