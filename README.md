# Тестовое задание: Python / Data Engineering

Решение состоит из двух папок: `task1` (XML-аннотации) и `task2` (COCO-датасет).

## Требования

- Python 3.10+
- Внешние зависимости не нужны (только стандартная библиотека)

## Task 1. Анализ и модификация XML

Входные файлы в `task1/`:

- `annotations.xml`
- `annotations-2.xml`
- `annotations-3.xml`

Запуск из корня репозитория или из `task1/`:

```bash
python task1/stats_general.py
python task1/stats_classes.py
python task1/stats_shapes.py
python task1/modify_xml.py
```

| Скрипт | Назначение | Вывод |
|--------|------------|-------|
| `stats_general.py` | Общая статистика по изображениям и фигурам | В консоль |
| `stats_classes.py` | Количество фигур по классам (`label`) | В консоль |
| `stats_shapes.py` | Количество фигур по типам (`box` / `polygon` / `points`) | В консоль |
| `modify_xml.py` | Инверсия `id` изображений и замена `name` на basename с `.png` | `*_modified.xml` в `task1/` |

Исходные XML не перезаписываются. Результаты модификации:

- `annotations_modified.xml`
- `annotations-2_modified.xml`
- `annotations-3_modified.xml`

## Task 2. Обработка COCO-датасета

Входной архив: `task2/task_train_coco 1.0.zip`.

Порядок запуска:

```bash
python task2/restructure_dataset.py
python task2/validate_dataset.py
python task2/convert_to_yolo.py
```

### 1. Реструктуризация (`restructure_dataset.py`)

- Распаковывает архив в `task2/extracted/`
- Копирует изображения в `task2/restructured/images/<класс>/`
- Если на изображении несколько классов, имя папки - комбинация через `_` (суффиксы `_N` у имен классов отбрасываются, как в примерах ТЗ)
- Изображения без аннотаций попадают в `images/unlabeled/`
- Сохраняет обновленные аннотации: `task2/restructured/updated_annotations.json`

### 2. Валидация (`validate_dataset.py`)

Проверяет:

- наличие файлов по путям из `file_name`
- что все `image_id` из аннотаций есть в `images`
- что все `category_id` из аннотаций есть в `categories`

Отчеты:

- `task2/restructured/dataset_report.json`
- `task2/restructured/dataset_report.md`

### 3. YOLO (`convert_to_yolo.py`, опционально)

Создает `task2/yolo_dataset/` со структурой:

```text
yolo_dataset/
  classes.txt
  aalst/
    1.png
    1.txt
  playhood/
    ...
```

Формат строки в `.txt`:

```text
<class_id> <x_center> <y_center> <width> <height>
```

Координаты нормализованы в диапазон `[0, 1]`. `class_id` - 0-based индекс категории (по возрастанию исходного `category_id`).

## Структура репозитория

```text
.
├── README.md
├── task1/
│   ├── annotations.xml
│   ├── annotations-2.xml
│   ├── annotations-3.xml
│   ├── stats_general.py
│   ├── stats_classes.py
│   ├── stats_shapes.py
│   └── modify_xml.py
└── task2/
    ├── task_train_coco 1.0.zip
    ├── restructure_dataset.py
    ├── validate_dataset.py
    └── convert_to_yolo.py
```

Папки `task2/extracted/`, `task2/restructured/` и `task2/yolo_dataset/` появляются после запуска скриптов.
