"""Rebuild fields from the public CAMELYON16 images/ and annotations/ folders.

Usage: python reproduce.py CAMELYON16_ROOT OUTPUT_DIR
Dependencies: Pillow, numpy, tifffile. The large TIFFs are accessed by tile.
"""
import io
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import tifffile
from PIL import Image


def render(fp, tx, ty, x, y):
    canvas = Image.new("RGB", (5120, 5120))
    with tifffile.TiffFile(fp) as slide:
        page = slide.pages[0]
        assert page.tilewidth == page.tilelength == 512
        for j in range(10):
            for i in range(10):
                pos = (ty+j) * (page.imagewidth//512) + tx+i
                fp.seek(page.dataoffsets[pos])
                raw = fp.read(page.databytecounts[pos])
                tile = Image.open(io.BytesIO(page.jpegtables[:-2] + raw[2:]))
                canvas.paste(tile, (512*i, 512*j))
    # Retain the intermediate quality-94 field encoding used during extraction.
    field = canvas.resize((2560, 2560), Image.Resampling.LANCZOS)
    stream = io.BytesIO()
    field.save(stream, "JPEG", quality=94, subsampling=0)
    left, top = (x-512*tx)//2, (y-512*ty)//2
    return Image.open(stream).crop((left, top, left+2048, top+2048))


def enclosed(xml, origin):
    regions = []
    index = 0
    for item in ET.parse(xml).iter("Annotation"):
        points = np.array([[float(p.get(axis)) for axis in ("X", "Y")]
                           for p in item.iter("Coordinate")])
        poly = (points - origin)/2 - 0.25
        if item.get("PartOfGroup") != "Tumor":
            assert (poly.max(0) < 0).any() or (poly.min(0) > 2047).any()
            continue
        if poly.min() >= 0 and poly.max() <= 2047:
            regions.append({"id": index, "polygon": poly.round(3).tolist()})
        index += 1
    return regions


if __name__ == "__main__":
    root, out = map(Path, sys.argv[1:])
    out.mkdir(exist_ok=True, parents=True)
    tiles = [(104,48), (49,86), (113,232), (79,308), (95,40), (90,126)]
    truth = json.loads((Path(__file__).resolve().parents[1]/"tests/gt.json").read_text())
    for key, (tx, ty) in zip(sorted(truth), tiles):
        data = truth[key]
        name = "test_%03d" % data["slide"]
        assert enclosed(root/"annotations"/(name+".xml"), data["origin"]) == data["regions"]
        with (root/"images"/(name+".tif")).open("rb") as fp:
            image = render(fp, tx, ty, *data["origin"])
        image.save(out/(key+".jpg"), quality=94, subsampling=0)
