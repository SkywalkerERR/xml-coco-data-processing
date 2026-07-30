"""Общая статистика по XML-аннотациям."""

from __future__ import annotations

import sys
from pathlib import Path
from xml.etree import ElementTree as ET

SHAPE_TAGS = ("box", "polygon", "points")
XML_FILES = ("annotations.xml", "annotations-2.xml", "annotations-3.xml")


def load_images(xml_path: Path) -> list[ET.Element]:
    root = ET.parse(xml_path).getroot()
    return root.findall("image")


def count_shapes(image: ET.Element) -> int:
    return sum(1 for child in image if child.tag in SHAPE_TAGS)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    base = Path(__file__).resolve().parent
    all_images: list[ET.Element] = []

    for name in XML_FILES:
        path = base / name
        if not path.exists():
            print(f"Файл не найден: {path}", file=sys.stderr)
            sys.exit(1)
        all_images.extend(load_images(path))

    total = len(all_images)
    labeled = 0
    total_shapes = 0
    for image in all_images:
        n = count_shapes(image)
        total_shapes += n
        if n > 0:
            labeled += 1
    unlabeled = total - labeled

    areas: dict[int, list[ET.Element]] = {}
    for image in all_images:
        width = int(image.get("width", 0))
        height = int(image.get("height", 0))
        areas.setdefault(width * height, []).append(image)

    min_area = min(areas)
    max_area = max(areas)
    smallest = areas[min_area][0]
    largest = areas[max_area][0]

    print("=== Общая статистика ===")
    print(f"1. Общее количество изображений: {total}")
    print(f"2. Размеченных изображений: {labeled}")
    print(f"3. Неразмеченных изображений: {unlabeled}")
    print(f"4. Всего фигур: {total_shapes}")
    print("5. Размеры изображений:")
    print(
        f"   Самое большое: {largest.get('width')}x{largest.get('height')}, "
        f"name={largest.get('name')}, id={largest.get('id')}"
        + (f" (таких: {len(areas[max_area])})" if len(areas[max_area]) > 1 else "")
    )
    print(
        f"   Самое маленькое: {smallest.get('width')}x{smallest.get('height')}, "
        f"name={smallest.get('name')}, id={smallest.get('id')}"
        + (f" (таких: {len(areas[min_area])})" if len(areas[min_area]) > 1 else "")
    )


if __name__ == "__main__":
    main()
