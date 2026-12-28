#!/usr/bin/env python3
"""Build tasks/comm-palimpsest-undertext-001 from Archimedes Palimpsest OPenn band rows.

usage: python3 -I make_palim_task.py OUT_DIR RAW_DIR TEI_XML

RAW_DIR holds one <BAND>.raw per capture: page rows 2384-3195, columns 1160-6039 of the uncompressed
8160 x 10880 RGB8 TIFF, fetched with HTTP byte ranges from the strip offset in each file's own header.
"""
import json
import shutil
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image

TASK = "comm-palimpsest-undertext-001"
PAGE_ROWS = (2384, 3196)     # crop rows (page coordinates)
PAGE_COLS = (1160, 6040)     # crop columns (page coordinates)
SCALE = 1.0
# band key -> (file name in RAW_DIR, description for the instruction)
BANDS = [
    ("365nm", "LED365.raw", "365 nm ultraviolet illumination (the parchment fluoresces)"),
    ("445nm", "LED445.raw", "445 nm reflectance"),
    ("470nm", "LED470.raw", "470 nm reflectance"),
    ("505nm", "LED505.raw", "505 nm reflectance"),
    ("530nm", "LED530.raw", "530 nm reflectance"),
    ("570nm", "LED570.raw", "570 nm reflectance"),
    ("617nm", "LED617.raw", "617 nm reflectance"),
    ("625nm", "LED625.raw", "625 nm reflectance"),
    ("700nm", "LED700.raw", "700 nm reflectance"),
    ("735nm", "LED735.raw", "735 nm reflectance"),
    ("870nm", "LED870.raw", "870 nm near-infrared reflectance"),
    ("tungsten", "TNGSTN.raw", "broadband tungsten (visible) illumination"),
    ("raking_blue_left", "RAKBLL.raw", "raking blue light from the left"),
    ("raking_blue_right", "RAKBLR.raw", "raking blue light from the right"),
    ("raking_ir_left", "RAKIRL.raw", "raking near-infrared light from the left"),
    ("raking_ir_right", "RAKIRR.raw", "raking near-infrared light from the right"),
]
# TEI line number on folio column 1 of Hype05r -> label in the crop
LINES = [(7, "L1"), (8, "L2"), (9, "L3")]
ASK = ["L2", "L3"]
MAX_EDITS = 4                # allowed letter errors per line (Levenshtein)
NS = {"t": "http://www.tei-c.org/ns/1.0"}


def normalize(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.lower().replace("\u03c2", "\u03c3")
    return "".join(c for c in s if "\u03b1" <= c <= "\u03c9" and c != "\u03c2")


def tei_lines(path):
    """Return {line_no: (text_as_written, flags, zone)} for folio column 1."""
    root = ET.parse(path).getroot()
    zones = {z.get("{http://www.w3.org/XML/1998/namespace}id"): tuple(int(z.get(k)) for k in ("ulx", "uly", "lrx", "lry"))
             for z in root.iter("{http://www.tei-c.org/ns/1.0}zone")}
    body = root.find(".//t:body", NS)
    out, cur, buf, flags = {}, None, [], set()

    def emit():
        if cur is not None:
            out[cur[0]] = ("".join(buf), sorted(flags), zones.get(cur[1]))

    def inner(el):
        if el.text:
            buf.append(el.text)
        for ch in el:
            t = ch.tag.split("}")[1]
            if t not in ("am", "g", "ex"):
                inner(ch)
            if ch.tail:
                buf.append(ch.tail)

    def walk(el):
        nonlocal cur, buf, flags
        tag = el.tag.split("}")[1]
        if tag == "lb":
            emit()
            facs = (el.get("facs") or "").lstrip("#")
            cur = (facs, facs)
            buf, flags = [], set()
            if el.tail:
                buf.append(el.tail)
            return
        if tag in ("unclear", "supplied", "gap", "choice", "sic", "corr", "abbr", "del", "add", "damage", "hi"):
            flags.add(tag)
        if tag == "choice":
            for ch in el:
                if ch.tag.split("}")[1] in ("abbr", "sic"):
                    inner(ch)
        elif tag in ("pc", "am", "g", "ex", "expan", "corr") or (tag == "hi" and el.get("rend") == "margin"):
            pass
        else:
            if el.text:
                buf.append(el.text)
            for ch in el:
                walk(ch)
        if el.tail:
            buf.append(el.tail)

    for ch in body:
        walk(ch)
    emit()
    return out


def load_band(raw_dir, fname):
    h, w = PAGE_ROWS[1] - PAGE_ROWS[0], PAGE_COLS[1] - PAGE_COLS[0]
    a = np.fromfile(raw_dir / fname, dtype=np.uint8).reshape(h, w, 3).astype(np.float32).mean(axis=2)
    return Image.fromarray(np.round(a).astype(np.uint8))


def main():
    out = Path(sys.argv[1]) / TASK
    raw_dir = Path(sys.argv[2])
    tei = Path(sys.argv[3])
    tools = Path(__file__).resolve().parent
    if out.exists():
        shutil.rmtree(out)
    (out / "environment" / "assets" / "bands").mkdir(parents=True)
    (out / "solution").mkdir()
    (out / "tests").mkdir()
    (out / "authoring").mkdir()

    # ---------- media
    sizes = set()
    for key, fname, _ in BANDS:
        img = load_band(raw_dir, fname)
        sizes.add(img.size)
        img.save(out / "environment" / "assets" / "bands" / f"band_{key}.png", optimize=True)
    assert len(sizes) == 1
    W, H = sizes.pop()

    # ---------- ground truth
    lines = tei_lines(tei)
    gt_lines, rows = {}, {}
    for n, lab in LINES:
        text, flags, zone = lines[f"zHype05r_138r-135v1_{n:02d}"]
        ulx, uly, lrx, lry = zone
        y0 = max(0, round((uly - PAGE_ROWS[0]) * SCALE))
        y1 = min(H, round((lry - PAGE_ROWS[0]) * SCALE))
        x0 = max(0, round((ulx - PAGE_COLS[0]) * SCALE))
        x1 = min(W, round((lrx - PAGE_COLS[0]) * SCALE))
        rows[lab] = (y0, y1, x0, x1)
        if lab in ASK:
            assert not flags, (lab, flags)
            gt_lines[lab] = {"normalized": normalize(text), "reading": " ".join(text.split()),
                             "tei_line": n, "tei_zone": list(zone)}
    gt = {"task_id": TASK, "max_edits_per_line": MAX_EDITS, "lines": gt_lines,
          "normalization": "NFD, drop combining marks, lowercase, final sigma->sigma, keep alpha..omega only",
          "source": {"tei": tei.name, "folio": "138r-135v (Hyperides leaf Hype05r)",
                     "crop_page_rows": list(PAGE_ROWS), "crop_page_cols": list(PAGE_COLS), "scale": SCALE}}
    (out / "tests" / "gt.json").write_text(json.dumps(gt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # ---------- instruction
    band_lines = "\n".join(f"- `band_{k}.png`: {d}" for k, _, d in BANDS)
    row_table = "\n".join(f"| {lab} | {rows[lab][0]}–{rows[lab][1]} | {rows[lab][2]}–{rows[lab][3]} |" for _, lab in LINES)
    ask_md = ", ".join(f"**{a}**" for a in ASK[:-1]) + f" and **{ASK[-1]}**"
    example = "{" + ", ".join(f'"{a}": "<greek letters>"' for a in ASK) + "}"
    instr = f"""# Read the erased lower text of a palimpsest

`/workspace/bands/` holds {len(BANDS)} grayscale images of the same {W} × {H} pixel region of one parchment leaf. The images are pixel-registered: same size, same geometry, one pixel is the same spot of parchment in every image. Each was photographed under a different illumination:

{band_lines}

The leaf is a palimpsest. An earlier Greek text was written in horizontal lines running left to right across these images, then scraped off. The leaf was reused for a later Greek text that runs vertically (rotated 90°) and dominates every image. The erased lower text survives only as faint traces.

The region contains three lines of the erased lower text, numbered L1–L3 from top to bottom. The edges may also show traces of the neighbouring lines; ignore them. Each line lies inside this box (pixels, origin at the top-left; neighbouring boxes overlap slightly):

| line | rows (y) | columns (x) |
| --- | --- | --- |
{row_table}

Transcribe lines {ask_md} of the erased lower text, letter by letter, exactly as written on the leaf:
- Include every letter written on the line, including an iota written on the line after a long vowel.
- Include a heading word if it stands on the same line.
- If a word continues on the next line, give only the letters that are on this line. Do not complete, expand or correct anything.

Write `/workspace/answer.json`:

```json
{example}
```

**Grading.** Each value is normalized as follows: keep only Greek letters (drop spaces, punctuation, apostrophes, accents, breathings and every other diacritic), lowercase everything, and write final sigma ς as σ. A line is correct if its edit distance (Levenshtein: letters inserted, deleted or substituted) to the reference reading is at most {MAX_EDITS}. The reward is 1 only if every requested line is correct. Otherwise it is 0. The keys must be exactly {", ".join(f"`{a}`" for a in ASK)}, with no duplicates and no extra keys, and every value must be a string.
"""
    (out / "instruction.md").write_text(instr, encoding="utf-8")

    # ---------- task.toml
    toml = f'''schema_version = "1.4"

artifacts = [
    {{ source = "/workspace/answer.json", destination = "answer.json" }},
]

[task]
name = "vle/{TASK}"
version = "0.1.0"
description = "Transcribe two lines of erased Greek undertext from 16 registered multispectral images of a palimpsest leaf"
keywords = ["vle", "superhuman-vision", "palimpsest", "multispectral-imaging", "manuscript", "greek", "undertext"]

[metadata]
benchmark = "Vision's Last Exam (VLE)"
domain = "D11 Human Communication"
capability = "I. Micro-Perception"
modality = "multi_image"
source_platform = "OPenn (University of Pennsylvania Libraries), Archimedes Palimpsest data set"
source_id = "Data/0014/ArchimedesPalimpsest/Data/138r-135v (Hype05r)"
source_license = "CC-BY-3.0"
face_policy = "strict_zero_face"
audio_removed = true
image_count = {len(BANDS)}
image_resolution = "{W}x{H}"
reward_rule = "binary pass/fail {{0, 1}}: 1 iff each requested line, normalized to bare lowercase Greek letters, is within {MAX_EDITS} letter edits of the published reading"

[agent]
timeout_sec = 5400

[environment]
build_timeout_sec = 600
cpus = 4
memory_mb = 8192
storage_mb = 10240
workdir = "/workspace"
network_mode = "public"

[verifier]
timeout_sec = 120
environment_mode = "shared"
user = "root"
'''
    (out / "task.toml").write_text(toml, encoding="utf-8")

    # ---------- environment
    (out / "environment" / "Dockerfile").write_text(
        "FROM python:3.11-slim\n\n"
        "RUN pip install --no-cache-dir numpy pillow opencv-python-headless scipy\n\n"
        "WORKDIR /workspace\n"
        "COPY assets/bands/ /workspace/bands/\n\n"
        'CMD ["sleep", "infinity"]\n', encoding="utf-8")

    # ---------- solution
    ans = {k: v["reading"] for k, v in gt_lines.items()}
    (out / "solution" / "solve.sh").write_text(
        "#!/usr/bin/env bash\n# Oracle: writes the published readings of the requested lines.\nset -euo pipefail\n"
        'workspace="${VLE_WORKSPACE_DIR:-/workspace}"\nmkdir -p "$workspace"\n'
        f"cat > \"$workspace/answer.json\" <<'EOF'\n{json.dumps(ans, ensure_ascii=False)}\nEOF\n", encoding="utf-8")

    # ---------- tests
    shutil.copy(tools / "palim_evaluate.py", out / "tests" / "evaluate.py")
    test_sh = (tools / "tpl_test.sh").read_text(encoding="utf-8").replace("phys-schlieren-tone-001", TASK)
    (out / "tests" / "test.sh").write_text(test_sh, encoding="utf-8")
    for p in (out / "solution" / "solve.sh", out / "tests" / "test.sh"):
        p.chmod(0o755)

    # ---------- NOTICE
    (out / "NOTICE").write_text(
        "Images and transcription: The Archimedes Palimpsest Project.\n"
        "Images (c) The Owner of the Archimedes Palimpsest. Released under the Creative Commons Attribution 3.0\n"
        "Unported license (https://creativecommons.org/licenses/by/3.0/), distributed by OPenn, University of\n"
        "Pennsylvania Libraries: https://openn.library.upenn.edu/Data/0014/ArchimedesPalimpsest/\n"
        "Leaf 138r-135v (Hyperides leaf Hype05r), Sinar multispectral captures (11 LED bands, tungsten, 4 raking).\n"
        "Reference readings: TEI transcription 138r-135v_Hype05r_TEI_ZPE.xml from the same data set, after\n"
        "N. Tchernetska, 'New fragments of Hyperides from the Archimedes Palimpsest', ZPE 154 (2005) 1-6, and\n"
        "N. Tchernetska, E. W. Handley, C. Austin, L. Horvath, 'New readings in the Fragment of Hyperides' Against\n"
        "Timandros from the Archimedes Palimpsest', ZPE 162 (2007) 1-4.\n"
        "Changes: rows/columns cropped, each capture converted from 8-bit RGB to 8-bit grayscale (channel mean), PNG.\n",
        encoding="utf-8")

    # ---------- authoring
    shutil.copy(Path(__file__).resolve(), out / "authoring" / "make_palim_task.py")
    print(json.dumps({"size": [W, H], "max_edits": MAX_EDITS, "lines": {k: (v["normalized"], len(v["normalized"])) for k, v in gt_lines.items()},
                      "rows": rows}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
