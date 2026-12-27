#!/usr/bin/env python3
"""Build tasks/comm-palimpsest-undertext-001 from Archimedes Palimpsest OPenn band rows.

usage: python3 -I make_palim_task.py OUT_DIR RAW_DIR TEI_XML

RAW_DIR holds the band rows downloaded with byte ranges (page rows ROW0_DL..ROW1_DL, full width 8160,
uncompressed RGB8):  b_<BAND>.raw start exactly at the band's own strip offset; r_<BAND>.raw start at
offset 5906 and need SHIFT bytes dropped.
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
ROW0_DL = 2000               # first page row contained in the raw files
PAGE_ROWS = (2180, 3130)     # crop rows (page coordinates)
PAGE_COLS = (1420, 6170)     # crop columns (page coordinates)
SCALE = 1.0
# band key -> (file name in RAW_DIR, byte shift, description for the instruction)
BANDS = [
    ("365nm", "r_LED365.raw", 0, "365 nm ultraviolet illumination (the parchment fluoresces)"),
    ("445nm", "b_LED445.raw", 0, "445 nm reflectance"),
    ("470nm", "b_LED470.raw", 0, "470 nm reflectance"),
    ("505nm", "r_LED505.raw", 86, "505 nm reflectance"),
    ("530nm", "b_LED530.raw", 0, "530 nm reflectance"),
    ("570nm", "b_LED570.raw", 0, "570 nm reflectance"),
    ("617nm", "b_LED617.raw", 0, "617 nm reflectance"),
    ("625nm", "r_LED625.raw", 86, "625 nm reflectance"),
    ("700nm", "b_LED700.raw", 0, "700 nm reflectance"),
    ("735nm", "b_LED735.raw", 0, "735 nm reflectance"),
    ("870nm", "r_LED870.raw", 86, "870 nm near-infrared reflectance"),
    ("tungsten", "b_TNGSTN.raw", 0, "broadband tungsten (visible) illumination"),
    ("raking_blue_left", "b_RAKBLL.raw", 0, "raking blue light from the left"),
    ("raking_blue_right", "b_RAKBLR.raw", 0, "raking blue light from the right"),
    ("raking_ir_left", "b_RAKIRL.raw", 0, "raking near-infrared light from the left"),
    ("raking_ir_right", "b_RAKIRR.raw", 0, "raking near-infrared light from the right"),
]
# TEI line number on folio column 1 of Hype01r -> label in the crop
LINES = [(6, "L1"), (7, "L2"), (8, "L3"), (9, "L4")]
ASK = ["L1", "L2", "L4"]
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


def load_band(raw_dir, fname, shift):
    n_dl = PAGE_ROWS[1] - ROW0_DL
    a = np.fromfile(raw_dir / fname, dtype=np.uint8)[shift:]
    need = n_dl * 8160 * 3
    if len(a) < need:
        a = np.concatenate([a, np.zeros(need - len(a), np.uint8)])
    a = a[:need].reshape(n_dl, 8160, 3)
    r0, r1 = PAGE_ROWS[0] - ROW0_DL, PAGE_ROWS[1] - ROW0_DL
    crop = a[r0:r1, PAGE_COLS[0]:PAGE_COLS[1]].astype(np.float32).mean(axis=2)
    img = Image.fromarray(np.round(crop).astype(np.uint8))
    if SCALE != 1.0:
        img = img.resize((round(img.width * SCALE), round(img.height * SCALE)), Image.LANCZOS)
    return img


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
    for key, fname, shift, _ in BANDS:
        img = load_band(raw_dir, fname, shift)
        sizes.add(img.size)
        img.save(out / "environment" / "assets" / "bands" / f"band_{key}.png", optimize=True)
    assert len(sizes) == 1
    W, H = sizes.pop()

    # ---------- ground truth
    lines = tei_lines(tei)
    gt_lines, rows = {}, {}
    for n, lab in LINES:
        text, flags, zone = lines[f"zHype01r_137r-136v1_{n:02d}"]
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
    gt = {"task_id": TASK, "lines": gt_lines,
          "normalization": "NFD, drop combining marks, lowercase, final sigma->sigma, keep alpha..omega only",
          "source": {"tei": tei.name, "folio": "137r-136v (Hyperides leaf Hype01r)",
                     "crop_page_rows": list(PAGE_ROWS), "crop_page_cols": list(PAGE_COLS), "scale": SCALE}}
    (out / "tests" / "gt.json").write_text(json.dumps(gt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # ---------- instruction
    band_lines = "\n".join(f"- `band_{k}.png`: {d}" for k, _, _, d in BANDS)
    row_table = "\n".join(f"| {lab} | {rows[lab][0]}–{rows[lab][1]} | {rows[lab][2]}–{rows[lab][3]} |" for _, lab in LINES)
    ask_md = ", ".join(f"**{a}**" for a in ASK[:-1]) + f" and **{ASK[-1]}**"
    example = "{" + ", ".join(f'"{a}": "<greek letters>"' for a in ASK) + "}"
    instr = f"""# Read the erased lower text of a palimpsest

`/workspace/bands/` holds {len(BANDS)} grayscale images of the same {W} × {H} pixel region of one parchment leaf. The images are pixel-registered: same size, same geometry, one pixel is the same spot of parchment in every image. Each was photographed under a different illumination:

{band_lines}

The leaf is a palimpsest. An earlier Greek text was written in horizontal lines running left to right across these images, then scraped off. The leaf was reused for a later Greek text that runs vertically (rotated 90°) and dominates every image. The erased lower text survives only as faint traces.

The region contains four lines of the erased lower text, numbered L1–L4 from top to bottom. The top edge may also show traces of the line above L1; ignore them. Each line lies inside this box (pixels, origin at the top-left; neighbouring boxes overlap slightly):

| line | rows (y) | columns (x) |
| --- | --- | --- |
{row_table}

Transcribe lines {ask_md} of the erased lower text, letter by letter, exactly as written on the leaf:
- Include every letter written on the line, including an iota written on the line after a long vowel.
- If a word continues on the next line, give only the letters that are on this line. Do not complete, expand or correct anything.

Write `/workspace/answer.json`:

```json
{example}
```

**Grading.** Each value is normalized as follows: keep only Greek letters (drop spaces, punctuation, apostrophes, accents, breathings and every other diacritic), lowercase everything, and write final sigma ς as σ. The reward is 1 only if every requested line, after normalization, exactly equals the reference reading of that line. Otherwise it is 0. The keys must be exactly {", ".join(f"`{a}`" for a in ASK)}, with no duplicates and no extra keys, and every value must be a string.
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
description = "Transcribe three lines of erased Greek undertext from 16 registered multispectral images of a palimpsest leaf"
keywords = ["vle", "superhuman-vision", "palimpsest", "multispectral-imaging", "manuscript", "greek", "undertext"]

[metadata]
benchmark = "Vision's Last Exam (VLE)"
domain = "D11 Human Communication"
capability = "I. Micro-Perception"
modality = "multi_image"
source_platform = "OPenn (University of Pennsylvania Libraries), Archimedes Palimpsest data set"
source_id = "Data/0014/ArchimedesPalimpsest/Data/137r-136v (Hype01r)"
source_license = "CC-BY-3.0"
face_policy = "strict_zero_face"
audio_removed = true
image_count = {len(BANDS)}
image_resolution = "{W}x{H}"
reward_rule = "binary pass/fail {{0, 1}}: 1 iff each requested line, normalized to bare lowercase Greek letters, exactly equals the published reading"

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
        "Leaf 137r-136v (Hyperides leaf Hype01r), Sinar multispectral captures (11 LED bands, tungsten, 4 raking).\n"
        "Reference readings: TEI transcription 137r-136v_Hype01r_TEI_ZPE.xml from the same data set, after\n"
        "C. Carey, M. Edwards, Z. Farkas, J. Herrman, L. Horvath, G. Mayer, T. Meszaros, P. J. Rhodes and\n"
        "N. Tchernetska, 'Fragments of Hyperides' Against Diondas from the Archimedes Palimpsest', ZPE 165 (2008) 1-19.\n"
        "Changes: rows/columns cropped, each capture converted from 8-bit RGB to 8-bit grayscale (channel mean), PNG.\n",
        encoding="utf-8")

    # ---------- authoring
    shutil.copy(Path(__file__).resolve(), out / "authoring" / "make_palim_task.py")
    print(json.dumps({"size": [W, H], "lines": {k: (v["normalized"], len(v["normalized"])) for k, v in gt_lines.items()},
                      "rows": rows}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
