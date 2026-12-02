from pathlib import Path

import ultralytics
from ultralytics import YOLO


def main():
    root = Path(__file__).resolve().parents[1]
    images = root / "data" / "val2017"
    image = next(iter(sorted(images.glob("*.jpg"))), None)
    if image is None:
        raise SystemExit(f"Không tìm thấy ảnh JPG trong {images}")

    weights = root / "models" / "yolo11n.pt"
    weights.parent.mkdir(exist_ok=True)
    print(f"Ultralytics {ultralytics.__version__} | {weights.name}")
    model = YOLO(str(weights))
    model.predict(
        source=str(image),
        classes=[0],
        conf=0.10,
        imgsz=640,
        save=True,
        project=str(root / "results"),
        name="demo_yolo",
        exist_ok=True,
    )


if __name__ == "__main__":
    main()
