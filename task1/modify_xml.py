"""Модификация XML-аннотаций: инверсия id и очистка путей name."""

from __future__ import annotations

import sys
from pathlib import Path
from xml.etree import ElementTree as ET

XML_FILES = ("annotations.xml", "annotations-2.xml", "annotations-3.xml")


def indent_xml(elem: ET.Element, level: int = 0) -> None:
    """Простая расстановка отступов для читаемости."""
    pad = "\n" + "  " * level
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = pad + "  "
        for child in elem:
            indent_xml(child, level + 1)
            if not child.tail or not child.tail.strip():
                child.tail = pad + "  "
        if not elem[-1].tail or not elem[-1].tail.strip():
            elem[-1].tail = pad
    elif level and (not elem.tail or not elem.tail.strip()):
        elem.tail = pad


def basename_png(name: str) -> str:
    filename = Path(name.replace("\\", "/")).name
    return f"{Path(filename).stem}.png"


def modify_file(src: Path, dst: Path) -> None:
    tree = ET.parse(src)
    root = tree.getroot()
    images = root.findall("image")

    old_ids = [image.get("id") for image in images]
    new_ids = list(reversed(old_ids))

    for image, new_id in zip(images, new_ids):
        image.set("id", new_id)
        image.set("name", basename_png(image.get("name", "")))

    # Сохраняем XML-декларацию и UTF-8
    indent_xml(root)
    tree.write(dst, encoding="utf-8", xml_declaration=True)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    base = Path(__file__).resolve().parent

    for name in XML_FILES:
        src = base / name
        if not src.exists():
            print(f"Файл не найден: {src}", file=sys.stderr)
            sys.exit(1)
        dst = base / f"{src.stem}_modified.xml"
        modify_file(src, dst)
        print(f"Сохранено: {dst.name}")


if __name__ == "__main__":
    main()
