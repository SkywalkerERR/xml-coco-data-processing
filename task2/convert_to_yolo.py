"""Преобразование COCO-аннотаций в формат YOLO (опционально)."""

from __future__ import annotations

import json
import shutil
import sys
from collections import defaultdict
from pathlib import Path

DATASET_DIR = "restructured"
ANNOTATIONS_FILE = "updated_annotations.json"
YOLO_DIR = "yolo_dataset"


def coco_bbox_to_yolo(
    bbox: list[float], img_width: int, img_height: int
) -> tuple[float, float, float, float]:
    x, y, w, h = bbox
    x_center = (x + w / 2) / img_width
    y_center = (y + h / 2) / img_height
    width = w / img_width
    height = h / img_height

    # клип в [0, 1] на случай выхода за границы
    x_center = min(max(x_center, 0.0), 1.0)
    y_center = min(max(y_center, 0.0), 1.0)
    width = min(max(width, 0.0), 1.0)
    height = min(max(height, 0.0), 1.0)
    return x_center, y_center, width, height


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    base = Path(__file__).resolve().parent
    dataset_dir = base / DATASET_DIR
    ann_path = dataset_dir / ANNOTATIONS_FILE

    if not ann_path.exists():
        print(
            f"Не найден {ann_path}. Сначала запустите restructure_dataset.py",
            file=sys.stderr,
        )
        sys.exit(1)

    with ann_path.open(encoding="utf-8") as f:
        coco = json.load(f)

    # YOLO class_id: 0-based по порядку category id
    categories = sorted(coco["categories"], key=lambda c: c["id"])
    cat_to_yolo = {c["id"]: idx for idx, c in enumerate(categories)}

    images = {img["id"]: img for img in coco["images"]}
    anns_by_image: dict[int, list] = defaultdict(list)
    for ann in coco["annotations"]:
        anns_by_image[ann["image_id"]].append(ann)

    yolo_root = base / YOLO_DIR
    if yolo_root.exists():
        shutil.rmtree(yolo_root)
    yolo_root.mkdir(parents=True)

    # classes.txt для удобства
    (yolo_root / "classes.txt").write_text(
        "\n".join(c["name"] for c in categories) + "\n",
        encoding="utf-8",
    )

    written = 0
    for image_id, image in images.items():
        file_name = image["file_name"]  # например images/aalst/1.png
        src = dataset_dir / file_name
        if not src.exists():
            print(f"Пропуск, нет файла: {file_name}", file=sys.stderr)
            continue

        # images/<folder>/<name> -> yolo_dataset/<folder>/<name>
        parts = Path(file_name).parts
        if len(parts) >= 3 and parts[0] == "images":
            folder = parts[1]
            fname = parts[-1]
        else:
            folder = "unknown"
            fname = Path(file_name).name

        dest_dir = yolo_root / folder
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest_img = dest_dir / fname
        shutil.copy2(src, dest_img)

        lines = []
        for ann in anns_by_image.get(image_id, []):
            yolo_id = cat_to_yolo[ann["category_id"]]
            xc, yc, w, h = coco_bbox_to_yolo(
                ann["bbox"], image["width"], image["height"]
            )
            lines.append(f"{yolo_id} {xc:.6f} {yc:.6f} {w:.6f} {h:.6f}")

        txt_path = dest_dir / f"{Path(fname).stem}.txt"
        txt_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
        written += 1

    print("=== Конвертация в YOLO завершена ===")
    print(f"Изображений: {written}")
    print(f"Результат: {yolo_root}")
    print(f"Список классов: {yolo_root / 'classes.txt'}")


if __name__ == "__main__":
    main()
