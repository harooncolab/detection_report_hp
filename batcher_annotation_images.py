# import os
# import csv
# import shutil
# from pathlib import Path
# from datetime import datetime

# import pandas as pd

# from database_handler import DatabaseHandler
# import enums


# ALT_ROOTS = [
#     Path(r"E:\EVS_Images_Local"),
#     Path(r"F:\EVS_Images_Shared\EVS_LOCAL_IMAGES"),
#     Path(r"\\172.16.50.186\EVSImages_Local2"),
#     Path(r"\\172.16.50.186\EVSImages_Local"),
#     Path(r"\\172.16.53.211\GPU3_Drive\EVS_Images_Local"),
# ]

# INVALID_CHARS = r'/:*?"<>|'

# CSV_HEADERS = [
#     "roll_header_id",
#     "image_path",
#     "fault_name",
#     "boundary_points",
# ]


# def _safe_name(name: str) -> str:
#     name = str(name or "").strip()
#     return "".join("_" if c in INVALID_CHARS else c for c in name)


# def _split_parts(path: str):
#     path = (path or "").strip().replace("/", "\\")

#     if path.startswith("\\\\?\\"):
#         path = path[4:]

#     return [x for x in path.split("\\") if x]


# def _find_batch_tail(original_path: str):
#     parts = _split_parts(original_path)

#     for i, part in enumerate(parts):
#         if part.isdigit() and len(part) >= 12:
#             return "\\".join(parts[i:])

#     return None


# def _resolve_path(original_path: str):
#     original_path = (original_path or "").strip().replace("/", "\\")

#     if os.path.exists(original_path):
#         return original_path

#     tail = _find_batch_tail(original_path)
#     if not tail:
#         return None

#     for alt in ALT_ROOTS:
#         candidate = os.path.join(str(alt), tail).replace("/", "\\")
#         if os.path.exists(candidate):
#             return candidate

#     return None


# def _image_datetime_from_path(path: str):
#     base = os.path.basename(path)

#     import re
#     match = re.search(
#         r"(\d{4}-\d{2}-\d{2})_(\d{2}-\d{2}-\d{2}-\d{3})",
#         base
#     )

#     if match:
#         return f"{match.group(1)}_{match.group(2)}"

#     return datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")[:-3]


# def _get_extension(path: str):
#     ext = os.path.splitext(path)[1]
#     return ext if ext else ".jpg"


# def _build_image_name(
#     roll_header_id: str,
#     camera_name: str,
#     fault_name: str,
#     row_index: int,
#     src_path: str,
# ):
#     safe_camera = _safe_name(camera_name)
#     safe_fault = _safe_name(fault_name)

#     image_dt = _image_datetime_from_path(src_path)
#     ext = _get_extension(src_path)

#     return (
#         f"{roll_header_id}_{safe_camera}_({safe_fault})_"
#         f"{image_dt}_{row_index}{ext}"
#     )


# def _write_csv_row(csv_path: str, row: dict):
#     file_exists = os.path.exists(csv_path)

#     with open(csv_path, "a", newline="", encoding="utf-8") as f:
#         writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)

#         if not file_exists:
#             writer.writeheader()

#         writer.writerow(row)


# def get_batcher_annotation_images(roll_header_ids, output_folder="output"):
#     os.makedirs(output_folder, exist_ok=True)

#     csv_path = os.path.join(output_folder, "batcher_annotation_images.csv")

#     db = DatabaseHandler(
#         enums.MYSQL_HOST,
#         enums.MYSQL_USER_NAME,
#         enums.MYSQL_PASSWORD,
#         enums.MYSQL_DATABASE,
#     )

#     if not db.connect():
#         raise Exception("DB connection failed")

#     try:
#         cursor = db.cursor

#         for roll_header_id in roll_header_ids:
#             print(f"\nProcessing roll_header_id: {roll_header_id}")

#             try:
#                 sql = """
#                     SELECT DISTINCT
#                         image_path,
#                         camera_name,
#                         FAULT_NAME,
#                         boundary_points
#                     FROM evs.evs_annotation_tile_view
#                     WHERE roll_header_id = %s
#                       AND fault_id NOT IN (50, 51)
#                       and boundary_points is not null
#                       limit 20
#                 """

#                 cursor.execute(sql, (roll_header_id,))
#                 rows = cursor.fetchall()

#                 if not rows:
#                     _write_csv_row(csv_path, {
#                         "roll_header_id": roll_header_id,
#                         "image_path": "No images found",
#                         "fault_name": "",
#                         "boundary_points": "",
#                     })
#                     continue

#                 for row_index, row in enumerate(rows, start=1):
#                     image_path, camera_name, fault_name, boundary_points = row

#                     try:
#                         src = _resolve_path(image_path)

#                         if not src:
#                             _write_csv_row(csv_path, {
#                                 "roll_header_id": roll_header_id,
#                                 "image_path": f"Missing image: {image_path}",
#                                 "fault_name": fault_name,
#                                 "boundary_points": boundary_points,
#                             })
#                             continue

#                         dest_name = _build_image_name(
#                             roll_header_id=roll_header_id,
#                             camera_name=camera_name,
#                             fault_name=fault_name,
#                             row_index=row_index,
#                             src_path=src,
#                         )

#                         dest_path = os.path.join(output_folder, dest_name)

#                         os.makedirs(os.path.dirname(dest_path), exist_ok=True)

#                         shutil.copy2(src, dest_path)

#                         _write_csv_row(csv_path, {
#                             "roll_header_id": roll_header_id,
#                             "image_path": dest_path,
#                             "fault_name": fault_name,
#                             "boundary_points": boundary_points,
#                         })

#                     except Exception as image_error:
#                         _write_csv_row(csv_path, {
#                             "roll_header_id": roll_header_id,
#                             "image_path": f"Exception: {str(image_error)}",
#                             "fault_name": fault_name,
#                             "boundary_points": boundary_points,
#                         })

#             except Exception as roll_error:
#                 _write_csv_row(csv_path, {
#                     "roll_header_id": roll_header_id,
#                     "image_path": f"Exception: {str(roll_error)}",
#                     "fault_name": "",
#                     "boundary_points": "",
#                 })

#     finally:
#         db.close()

#     print(f"\nCSV saved at: {csv_path}")

#     df = pd.read_csv(csv_path)
#     return df
import os
import csv
import json
import shutil
from pathlib import Path
from datetime import datetime

import pandas as pd

from database_handler import DatabaseHandler
import enums


ALT_ROOTS = [
    Path(r"E:\EVS_Images_Local"),
    Path(r"F:\EVS_Images_Shared\EVS_LOCAL_IMAGES"),
    Path(r"\\172.16.50.186\EVSImages_Local2"),
    Path(r"\\172.16.50.186\EVSImages_Local"),
    Path(r"\\172.16.53.211\GPU3_Drive\EVS_Images_Local"),
]

INVALID_CHARS = r'/:*?"<>|'

CSV_HEADERS = [
    "roll_header_id",
    "image_id",
    "image_path",
    "fault_name",
    "boundary_points",
]


def _safe_name(name: str) -> str:
    name = str(name or "").strip()
    return "".join("_" if c in INVALID_CHARS else c for c in name)


def _split_parts(path: str):
    path = (path or "").strip().replace("/", "\\")

    if path.startswith("\\\\?\\"):
        path = path[4:]

    return [x for x in path.split("\\") if x]


def _find_batch_tail(original_path: str):
    parts = _split_parts(original_path)

    for i, part in enumerate(parts):
        if part.isdigit() and len(part) >= 12:
            return "\\".join(parts[i:])

    return None


def _resolve_path(original_path: str):
    original_path = (original_path or "").strip().replace("/", "\\")

    if os.path.exists(original_path):
        return original_path

    tail = _find_batch_tail(original_path)
    if not tail:
        return None

    for alt in ALT_ROOTS:
        candidate = os.path.join(str(alt), tail).replace("/", "\\")
        if os.path.exists(candidate):
            return candidate

    return None


def _image_datetime_from_path(path: str):
    import re

    base = os.path.basename(path)

    match = re.search(
        r"(\d{4}-\d{2}-\d{2})_(\d{2}-\d{2}-\d{2}-\d{3})",
        base
    )

    if match:
        return f"{match.group(1)}_{match.group(2)}"

    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")[:-3]


def _get_extension(path: str):
    ext = os.path.splitext(path)[1]
    return ext if ext else ".jpg"


def _build_image_name(
    roll_header_id: str,
    camera_name: str,
    fault_name: str,
    image_id: str,
    src_path: str,
):
    safe_camera = _safe_name(camera_name)
    safe_fault = _safe_name(fault_name)
    safe_image_id = _safe_name(image_id)

    image_dt = _image_datetime_from_path(src_path)
    ext = _get_extension(src_path)

    return (
        f"{roll_header_id}_{safe_camera}_({safe_fault})_"
        f"{image_dt}_{safe_image_id}{ext}"
    )


def _write_grouped_csv(csv_path: str, rows: list):
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        writer.writeheader()
        writer.writerows(rows)


def get_batcher_annotation_images(roll_header_ids, output_folder="output"):
    os.makedirs(output_folder, exist_ok=True)

    csv_path = os.path.join(output_folder, "batcher_annotation_images.csv")

    db = DatabaseHandler(
        enums.MYSQL_HOST,
        enums.MYSQL_USER_NAME,
        enums.MYSQL_PASSWORD,
        enums.MYSQL_DATABASE,
    )

    final_rows = []
    grouped_images = {}

    if not db.connect():
        raise Exception("DB connection failed")

    try:
        cursor = db.cursor

        for roll_header_id in roll_header_ids:
            print(f"\nProcessing roll_header_id: {roll_header_id}")

            try:
                sql = """
                    SELECT DISTINCT
                        image_id,
                        image_path,
                        camera_name,
                        FAULT_NAME,
                        boundary_points
                    FROM evs.evs_annotation_tile_view
                    WHERE roll_header_id = %s
                      AND fault_id NOT IN (32, 34, 40, 43, 44,50, 51, 52, 53, 54, 56, 57, 58, 59, 60, 60, 99, 1000)
                      
                """

                cursor.execute(sql, (roll_header_id,))
                rows = cursor.fetchall()

                if not rows:
                    final_rows.append({
                        "roll_header_id": roll_header_id,
                        "image_id": "",
                        "image_path": "No images found",
                        "fault_name": "",
                        "boundary_points": "",
                    })
                    continue

                for row in rows:
                    image_id, image_path, camera_name, fault_name, boundary_points = row

                    group_key = f"{roll_header_id}_{image_id}"

                    if group_key not in grouped_images:
                        grouped_images[group_key] = {
                            "roll_header_id": str(roll_header_id),
                            "image_id": str(image_id),
                            "source_image_path": image_path,
                            "camera_name": camera_name,
                            "fault_names": [],
                            "boundary_points": [],
                        }

                    grouped_images[group_key]["fault_names"].append(str(fault_name))
                    grouped_images[group_key]["boundary_points"].append(boundary_points)

            except Exception as roll_error:
                final_rows.append({
                    "roll_header_id": roll_header_id,
                    "image_id": "",
                    "image_path": f"Exception: {str(roll_error)}",
                    "fault_name": "",
                    "boundary_points": "",
                })

        for item in grouped_images.values():
            roll_header_id = item["roll_header_id"]
            image_id = item["image_id"]
            source_image_path = item["source_image_path"]
            camera_name = item["camera_name"]
            fault_names = item["fault_names"]
            boundary_points = item["boundary_points"]

            try:
                src = _resolve_path(source_image_path)

                if not src:
                    final_rows.append({
                        "roll_header_id": roll_header_id,
                        "image_id": image_id,
                        "image_path": f"Missing image: {source_image_path}",
                        "fault_name": " | ".join(sorted(set(fault_names))),
                        "boundary_points": json.dumps(boundary_points),
                    })
                    continue

                main_fault_name = sorted(set(fault_names))[0]

                dest_name = _build_image_name(
                    roll_header_id=roll_header_id,
                    camera_name=camera_name,
                    fault_name=main_fault_name,
                    image_id=image_id,
                    src_path=src,
                )

                dest_path = os.path.join(output_folder, dest_name)
                shutil.copy2(src, dest_path)

                final_rows.append({
                    "roll_header_id": roll_header_id,
                    "image_id": image_id,
                    "image_path": dest_path,
                    "fault_name": " | ".join(sorted(set(fault_names))),
                    "boundary_points": json.dumps(boundary_points),
                })

            except Exception as image_error:
                final_rows.append({
                    "roll_header_id": roll_header_id,
                    "image_id": image_id,
                    "image_path": f"Exception: {str(image_error)}",
                    "fault_name": " | ".join(sorted(set(fault_names))),
                    "boundary_points": json.dumps(boundary_points),
                })

    finally:
        db.close()

    _write_grouped_csv(csv_path, final_rows)

    print(f"\nCSV saved at: {csv_path}")

    return pd.DataFrame(final_rows)