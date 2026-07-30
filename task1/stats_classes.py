"""Статистика по классам в XML-аннотациях."""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

SHAPE_TAGS = ("box", "polygon", "points")
XML_FILES = ("annotations.xml", "annotations-2.xml", "annotations-3.xml")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    base = Path(__file__).resolve().parent
    counts: Counter[str] = Counter()

    for name in XML_FILES:
        path = base / name
        if not path.exists():
            print(f"Файл не найден: {path}", file=sys.stderr)
            sys.exit(1)
        root = ET.parse(path).getroot()
        for image in root.findall("image"):
            for child in image:
                if child.tag in SHAPE_TAGS:
                    label = child.get("label") or "<empty>"
                    counts[label] += 1

    print("=== Статистика по классам ===")
    for label, count in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
        print(f"{label}: {count}")


if __name__ == "__main__":
    main()
