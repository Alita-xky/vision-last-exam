"""Recreate the location-cued comparison panels using only the submitted files."""
from pathlib import Path
import json
import sys
from PIL import Image

base = Path(__file__).resolve().parent
panels = json.loads((base / 'quartets.json').read_text())
answer = json.loads((base / 'local-answer.json').read_text())
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
for key, (field, index, expected, coords) in panels.items():
    with Image.open(base.parent / 'environment/assets/images' / (field+'.jpg')) as im:
        for label, (x, y) in zip('ABCD', coords):
            im.crop((x-72,y-72,x+72,y+72)).save(out/f'{key}_{label}.png')
    assert answer[key] == expected
