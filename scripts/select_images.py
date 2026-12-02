import argparse
import csv
import json
import random
from pathlib import Path

from ultralytics import YOLO


EXCLUDED_IDS = {"000000078565", "000000274219", "000000427077", "000000560880", "000000567197"}


def score_image(boxes, confidence):
    return sum(
        box[3] - box[1] < 32 and 0.10 <= score < 0.30
        for box, score in zip(boxes, confidence)
    )


def predict_images(root, sample_ids, predictions_path):
    predictions_path.parent.mkdir(exist_ok=True)
    temporary_path = predictions_path.with_suffix(".tmp")
    model = YOLO(str(root / "models" / "yolo11n.pt"))
    image_list = predictions_path.with_name("pool_images.txt")
    images = [str(root / "data" / "val2017" / f"{sample_id}.jpg") for sample_id in sample_ids]
    image_list.write_text("\n".join(images) + "\n", encoding="utf-8")
    results = model.predict(source=str(image_list), classes=[0], conf=0.10, imgsz=640,
                            stream=True, verbose=False, batch=1, rect=True)
    with temporary_path.open("w", encoding="utf-8") as output:
        for index, result in enumerate(results, start=1):
            output.write(json.dumps({"sample_id": Path(result.path).stem,
                                     "boxes": result.boxes.xyxy.cpu().tolist(),
                                     "confidence": result.boxes.conf.cpu().tolist()}) + "\n")
            if index % 500 == 0:
                print(f"{index}/{len(sample_ids)} ảnh", flush=True)
    temporary_path.replace(predictions_path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reuse-predictions", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    protocol = json.loads((root / "submission.json").read_text(encoding="utf-8-sig"))["protocol"]
    images = root / "data" / "val2017"
    sample_ids = sorted({image.stem for image in images.glob("*.jpg")} - EXCLUDED_IDS)
    k = protocol["k"]
    if not 0 < k <= len(sample_ids):
        raise SystemExit("Kho ảnh phải có ít nhất K ảnh.")

    predictions_path = root / "results" / "predictions.jsonl"
    if not args.reuse_predictions:
        predict_images(root, sample_ids, predictions_path)
    pool_ids = set(sample_ids)
    scores = {}
    with predictions_path.open(encoding="utf-8") as source:
        for line in source:
            result = json.loads(line)
            sample_id = result["sample_id"]
            if sample_id in pool_ids:
                scores[sample_id] = score_image(result["boxes"], result["confidence"])
    if sorted(scores) != sample_ids:
        raise SystemExit("Danh sách ảnh đã chạy khác danh sách ảnh trong kho.")
    baseline = random.Random(protocol["baseline"]["seed"]).sample(sample_ids, k)
    proposed = sorted(sample_ids, key=lambda sample_id: (-scores[sample_id], sample_id))[:k]
    selection_path = root / "selections" / "locked.csv"
    selection_path.parent.mkdir(exist_ok=True)
    temporary_path = selection_path.with_suffix(".tmp")
    with temporary_path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["method", "rank", "sample_id"])
        for method, samples in (("baseline", baseline), ("proposed", proposed)):
            for rank, sample_id in enumerate(samples, start=1):
                writer.writerow([method, rank, sample_id])
    temporary_path.replace(selection_path)
    print(f"Đã lưu {len(scores)} dự đoán và chốt {k} ảnh mỗi cách.")


if __name__ == "__main__":
    main()
