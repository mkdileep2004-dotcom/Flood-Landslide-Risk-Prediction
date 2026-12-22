"""Embed the fitted parameters into both dashboard copies."""
import json
from pathlib import Path
model=json.loads(Path('model.json').read_text())
html=Path('templates/index.html').read_text().replace('__MODEL__',json.dumps(model))
for p in ['Dashboard.html','../docs/index.html']:
    Path(p).write_text(html)
