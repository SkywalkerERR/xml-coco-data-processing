"""Реструктуризация COCO-датасета по классам."""

from __future__ import annotations

import json
import re
import shutil
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

ZIP_NAME = "task_train_coco 1.0.zip"
EXTRACT_DIR = "extracted"
OUTPUT_DIR = "restructured"
UPDATED_JSON = "updated_annotations.json"
UNLABELED = "unlabeled"


def folder_name_from_classes(class_names: list[str]) -> str:
    """Имя папки: base-имена классов без суффикса _N, через _."""
    bases = []
    for name in class_names:
        base = re.sub(r"_\d+$", "", name)
        if base not in bases:
            bases.append(base)
    return "_".join(bases) if bases else UNLABELED


def ensure_extracted(base: Path) -> Path:
    extract_root = base / EXTRACT_DIR
    ann_path = extract_root / "annotations" / "instances_train.json"
    images_dir = extract_root / "images" / "train"

    if ann_path.exists() and images_dir.exists():
        return extract_root

    zip_path = base / ZIP_NAME
    if not zip_path.exists():
        print(f"Архив не найден: {zip_path}", file=sys.stderr)
        sys.exit(1)

    if extract_root.exists():
        shutil.rmtree(extract_root)
    extract_root.mkdir(parents=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(extract_root)
    return extract_root


def find_image_file(images_dir: Path, file_name: str) -> Path | None:
    direct = images_dir / file_name
    if direct.exists():
        return direct
    # на случай, если в JSON только basename
    matches = list(images_dir.rglob(Path(file_name).name))
    return matches[0] if matches else None


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    base = Path(__file__).resolve().parent
    extract_root = ensure_extracted(base)

    ann_path = extract_root / "annotations" / "instances_train.json"
    images_src = extract_root / "images" / "train"

    with ann_path.open(encoding="utf-8") as f:
        coco = json.load(f)

    cat_id_to_name = {c["id"]: c["name"] for c in coco["categories"]}
    image_id_to_cats: dict[int, set[str]] = defaultdict(set)
    for ann in coco["annotations"]:
        cat_name = cat_id_to_name[ann["category_id"]]
        image_id_to_cats[ann["image_id"]].add(cat_name)

    out_root = base / OUTPUT_DIR
    if out_root.exists():
        shutil.rmtree(out_root)
    images_out = out_root / "images"
    images_out.mkdir(parents=True)

    moved = 0
    missing = 0

    for image in coco["images"]:
        classes = sorted(image_id_to_cats.get(image["id"], set()))
        folder = folder_name_from_classes(classes)
        dest_dir = images_out / folder
        dest_dir.mkdir(parents=True, exist_ok=True)

        src = find_image_file(images_src, image["file_name"])
        if src is None:
            print(f"Не найден файл: {image['file_name']}", file=sys.stderr)
            missing += 1
            continue

        dest = dest_dir / src.name
        shutil.copy2(src, dest)
        # путь относительно корня реструктурированного датасета
        image["file_name"] = f"images/{folder}/{src.name}".replace("\\", "/")
        moved += 1

    out_json = out_root / UPDATED_JSON
    with out_json.open("w", encoding="utf-8") as f:
        json.dump(coco, f, ensure_ascii=False, indent=2)

    print("=== Реструктуризация завершена ===")
    print(f"Изображений обработано: {moved}")
    print(f"Не найдено файлов: {missing}")
    print(f"Результат: {out_root}")
    print(f"Аннотации: {out_json.name}")


if __name__ == "__main__":
    main()
