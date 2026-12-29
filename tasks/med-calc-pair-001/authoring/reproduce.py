"""Verify the local Kaggle v1 tree and regenerate inputs and labels outside the task."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
TASK = HERE.parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def table(path, expected):
    assert digest(path) == expected, path
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    src, out = args.source, args.output
    out.mkdir(parents=True, exist_ok=False)
    rows = table(src / "csv/calc_case_description_train_set.csv",
                 "3c7b07e8202f66709f446b9695e96c5d17484a65fda6a24d0170a0c1b81d56e3")
    info = table(src / "csv/dicom_info.csv",
                 "c07de9bb22bf5b85d20cf54f41729a7f8c4f20d3f34a6afdc3c3e5f1c3029829")
    lookup = {r["image_path"].split("/", 1)[1]: r for r in info}
    manifest = json.loads((HERE / "manifest.json").read_text())
    boxes, views = {}, {"CC": {}, "MLO": {}}
    for label, item in manifest.items():
        paths = item["paths"]
        assert [digest(src / path) for path in paths] == item["sha256"]
        image, mask = (lookup[path] for path in paths)
        assert image["SeriesDescription"] == "full mammogram images"
        assert mask["SeriesDescription"] == "ROI mask images"
        assert mask["PatientID"] == image["PatientID"] + "_1"
        record = [r for r in rows if r["image file path"].split("/")[0] == image["PatientID"]]
        assert len(record) == 1
        r = record[0]
        assert image["SeriesInstanceUID"] == r["image file path"].split("/")[2]
        assert mask["SeriesInstanceUID"] == r["ROI mask file path"].split("/")[2]
        assert r["calc distribution"] == "CLUSTERED" and r["abnormality id"] == "1"
        view = r["image view"]
        assert view == ("CC" if label.startswith("C") else "MLO")
        key = (r["patient_id"], r["left or right breast"], r["abnormality id"],
               r["calc type"], r["pathology"])
        assert key not in views[view] and item["case"] == key[0][2:] + key[1][0]
        views[view][key] = label
        mammogram, roi = (Image.open(src / path).convert("L") for path in paths)
        assert mammogram.size == roi.size
        x, y, u, v = roi.point(lambda value: 255 if value > 127 else 0).getbbox()
        i, j = item["origin"]
        assert 0 <= i <= x < u <= i + 1792 <= mammogram.width
        assert 0 <= j <= y < v <= j + 1792 <= mammogram.height
        boxes[label] = [x-i, y-j, u-i-1, v-j-1]
        target = out / (label + ".jpg")
        mammogram.crop((i, j, i+1792, j+1792)).save(target, quality=97, optimize=True)
        assert digest(target) == digest(TASK / "environment/assets/images" / target.name), label
    assert len(views["CC"]) == len(views["MLO"]) == 20
    assert len({key[0] for v in views.values() for key in v}) == 26
    pairs = {c: views["MLO"][k] for k, c in views["CC"].items() if k in views["MLO"]}
    assert len(pairs) == 14
    boxes = {k: v for k, v in boxes.items() if k in pairs or k in pairs.values()}
    result = dict(pairs=pairs, boxes=boxes)
    (out / "gt.json").write_text(json.dumps(result, indent=2) + "\n")
    assert result == json.loads((TASK / "tests/gt.json").read_text())
    print(f"Verified {len(manifest)} crops, {len(boxes)} scored boxes, {len(pairs)} associations.")


if __name__ == "__main__":
    main()
