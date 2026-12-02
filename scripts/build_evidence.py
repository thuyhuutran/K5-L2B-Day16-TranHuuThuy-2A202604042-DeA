import csv
import hashlib
import json
from pathlib import Path


EXAMPLES = ("000000364884", "000000356387", "000000005001")
FIELDS = (
    "sample_id", "source_name", "source_url", "source_version", "source_item_id",
    "access_date", "license_ref", "rights_status", "approved_use", "rights_checked_on",
    "rights_checked_by", "share_allowed", "transformations", "checksum", "role", "group_id",
)


def main():
    root = Path(__file__).resolve().parents[1]
    images_dir = root / "data" / "val2017"
    annotations = root / "data" / "annotations" / "instances_val2017.json"
    labels = json.loads(annotations.read_text(encoding="utf-8"))
    licenses = {entry["id"]: entry for entry in labels["licenses"]}
    images = {f'{entry["id"]:012d}': entry for entry in labels["images"]}
    with (root / "data_manifest.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for sample_id, image in sorted(images.items()):
            license_info = licenses[image["license"]]
            excluded = image["license"] == 7
            writer.writerow(dict(
                sample_id=sample_id, source_name="MS COCO / Flickr",
                source_url=image["flickr_url"].replace("http://", "https://", 1),
                source_version="2017 val2017", source_item_id=image["id"],
                access_date="2026-12-02", license_ref=f'{license_info["name"]} | {license_info["url"]}',
                rights_status="review" if excluded else "allowed",
                approved_use="" if excluded else "Phân tích ảnh cục bộ cho Lab Day 16",
                rights_checked_on="2026-12-02", rights_checked_by="Codex (đối chiếu metadata COCO)",
                share_allowed="no", transformations="none",
                checksum=hashlib.sha256((images_dir / image["file_name"]).read_bytes()).hexdigest(),
                role="excluded" if excluded else "pool", group_id="unknown",
            ))

    evidence = root / "evidence"
    misses = json.loads((evidence / "verification.json").read_text(encoding="utf-8"))
    person = next(category["id"] for category in labels["categories"] if category["name"] == "person")
    for sample_id in EXAMPLES:
        image = images[sample_id]
        width, height = image["width"], image["height"]
        count = len(misses[sample_id])
        rectangles = []
        for entry in labels["annotations"]:
            if entry["image_id"] != image["id"] or entry["category_id"] != person or entry["iscrowd"]:
                continue
            x, y, w, h = entry["bbox"]
            color = "#e34c43" if str(entry["id"]) in misses[sample_id] else "#489ac4"
            rectangles.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" stroke="{color}"/>')
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
            f'aria-label="COCO {sample_id}: {count} missed small people">\n'
            '<rect width="100%" height="100%" fill="#182535"/>\n'
            '<g fill="none" stroke-width="2">\n' + "\n".join(rectangles) + '\n</g>\n</svg>\n'
        )
        (evidence / f"case-{sample_id}.svg").write_text(svg, encoding="utf-8")
        print(f"{sample_id}: {count} missed small people")


if __name__ == "__main__":
    main()
