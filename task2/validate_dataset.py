"""Валидация реструктурированного COCO-датасета и отчет."""

from __future__ import annotations

import json
import sys
from pathlib import Path

DATASET_DIR = "restructured"
ANNOTATIONS_FILE = "updated_annotations.json"
REPORT_JSON = "dataset_report.json"
REPORT_MD = "dataset_report.md"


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

    images = coco.get("images", [])
    annotations = coco.get("annotations", [])
    categories = coco.get("categories", [])

    image_ids = {img["id"] for img in images}
    category_ids = {cat["id"] for cat in categories}

    images_with_anns = {ann["image_id"] for ann in annotations}
    empty_images = sum(1 for img in images if img["id"] not in images_with_anns)

    errors: list[str] = []

    for img in images:
        file_name = img.get("file_name", "")
        path = dataset_dir / file_name
        if not path.exists():
            errors.append(f"Файл не найден: {file_name} (image_id={img.get('id')})")

    for ann in annotations:
        ann_id = ann.get("id")
        image_id = ann.get("image_id")
        category_id = ann.get("category_id")
        if image_id not in image_ids:
            errors.append(
                f"annotation id={ann_id}: image_id={image_id} отсутствует в images"
            )
        if category_id not in category_ids:
            errors.append(
                f"annotation id={ann_id}: category_id={category_id} отсутствует в categories"
            )

    report = {
        "images_count": len(images),
        "annotations_count": len(annotations),
        "categories_count": len(categories),
        "empty_images_count": empty_images,
        "errors_count": len(errors),
        "errors": errors,
        "status": "ok" if not errors else "failed",
    }

    json_path = dataset_dir / REPORT_JSON
    with json_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    md_lines = [
        "# Dataset validation report",
        "",
        f"- Images: {report['images_count']}",
        f"- Annotations: {report['annotations_count']}",
        f"- Categories: {report['categories_count']}",
        f"- Empty images: {report['empty_images_count']}",
        f"- Errors: {report['errors_count']}",
        f"- Status: {report['status']}",
        "",
    ]
    if errors:
        md_lines.append("## Errors")
        md_lines.append("")
        for err in errors:
            md_lines.append(f"- {err}")
        md_lines.append("")

    md_path = dataset_dir / REPORT_MD
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    print("=== Валидация датасета ===")
    print(f"Изображений: {report['images_count']}")
    print(f"Аннотаций: {report['annotations_count']}")
    print(f"Категорий: {report['categories_count']}")
    print(f"Пустых изображений: {report['empty_images_count']}")
    print(f"Ошибок: {report['errors_count']}")
    print(f"Статус: {report['status']}")
    print(f"Отчет JSON: {json_path}")
    print(f"Отчет MD: {md_path}")


if __name__ == "__main__":
    main()
