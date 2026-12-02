import csv
import json
from collections import defaultdict
from pathlib import Path


def iou(first, second):
    x1, y1, x2, y2 = first
    a1, b1, a2, b2 = second
    intersection = max(0, min(x2, a2) - max(x1, a1)) * max(0, min(y2, b2) - max(y1, b1))
    union = (x2 - x1) * (y2 - y1) + (a2 - a1) * (b2 - b1) - intersection
    return intersection / union if union > 0 else 0


def main():
    root = Path(__file__).resolve().parents[1]
    with (root / "selections" / "locked.csv").open(encoding="utf-8", newline="") as source:
        selections = list(csv.DictReader(source))
    sample_ids = {row["sample_id"] for row in selections}
    predictions = {}
    with (root / "results" / "predictions.jsonl").open(encoding="utf-8") as source:
        for line in source:
            result = json.loads(line)
            if result["sample_id"] in sample_ids:
                predictions[result["sample_id"]] = result
    if predictions.keys() != sample_ids:
        raise SystemExit("Thiếu dự đoán cho ảnh trong danh sách đã chốt.")

    labels_file = root / "data" / "annotations" / "instances_val2017.json"
    labels = json.loads(labels_file.read_text(encoding="utf-8"))
    person_id = next(category["id"] for category in labels["categories"] if category["name"] == "person")
    valid_ids = {Path(image["file_name"]).stem for image in labels["images"]}
    if not sample_ids <= valid_ids:
        raise SystemExit("Có ảnh đã chọn không xuất hiện trong tập nhãn COCO.")
    people = defaultdict(list)
    for annotation in labels["annotations"]:
        sample_id = f'{annotation["image_id"]:012d}'
        if sample_id in sample_ids and annotation["category_id"] == person_id and not annotation["iscrowd"]:
            x, y, width, height = annotation["bbox"]
            people[sample_id].append((annotation["id"], (x, y, x + width, y + height)))

    misses = {}
    for sample_id, result in predictions.items():
        unmatched = dict(people[sample_id])
        detections = sorted(zip(result["confidence"], result["boxes"]), reverse=True)
        for confidence, box in detections:
            if confidence < 0.30 or not unmatched:
                break
            best_id = max(unmatched, key=lambda label_id: iou(box, unmatched[label_id]))
            if iou(box, unmatched[best_id]) >= 0.50:
                del unmatched[best_id]
        misses[sample_id] = {label_id: box for label_id, box in unmatched.items() if box[3] - box[1] < 32}

    evidence = root / "evidence"
    (evidence / "verification.json").write_text(json.dumps(misses, indent=2) + "\n", encoding="utf-8")
    with (evidence / "selected.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=["method", "rank", "sample_id", "verified", "reference"])
        writer.writeheader()
        for row in selections:
            sample_id = row["sample_id"]
            writer.writerow({**row, "verified": str(bool(misses[sample_id])).lower(),
                             "reference": f"evidence/verification.json ({sample_id})"})
    for method in ("baseline", "proposed"):
        samples = [row["sample_id"] for row in selections if row["method"] == method]
        count = sum(bool(misses[sample_id]) for sample_id in samples)
        print(f"{method}: {count}/{len(samples)} ({count / len(samples):.1%})")


if __name__ == "__main__":
    main()
