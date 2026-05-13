import os
import json
import math
import pandas as pd


def _to_float(value, default=0.0):
    try:
        return float(value)
    except Exception:
        return default


def _safe_json_load(value):
    if value is None:
        return {}

    if isinstance(value, dict):
        return value

    if isinstance(value, list):
        return value

    if isinstance(value, str):
        value = value.strip()
        if not value:
            return {}

        try:
            return json.loads(value)
        except Exception:
            return {}

    return {}


def _rects_overlap(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b

    return not (
        ax2 <= bx1 or
        ax1 >= bx2 or
        ay2 <= by1 or
        ay1 >= by2
    )


def _parse_single_boundary(boundary_value):
    data = _safe_json_load(boundary_value)

    if not isinstance(data, dict):
        return None

    axis = data.get("axis", {}) or {}
    bounds = data.get("bounds", {}) or {}
    points = data.get("points", []) or []

    axis = _safe_json_load(axis) if isinstance(axis, str) else axis
    bounds = _safe_json_load(bounds) if isinstance(bounds, str) else bounds

    if points and isinstance(points, list):
        xs = []
        ys = []

        for p in points:
            if isinstance(p, list) and len(p) >= 2:
                xs.append(_to_float(p[0]))
                ys.append(_to_float(p[1]))

        if xs and ys:
            return min(xs), min(ys), max(xs), max(ys)

    if isinstance(axis, dict) and "x" in axis and "y" in axis:
        x = _to_float(axis.get("x"))
        y = _to_float(axis.get("y"))

        width = axis.get("width", axis.get("w"))
        height = axis.get("height", axis.get("h"))

        if width is not None and height is not None:
            w = _to_float(width)
            h = _to_float(height)

            if w > 0 and h > 0:
                return x, y, x + w, y + h

    if isinstance(bounds, dict):
        required = ["minX", "minY", "maxX", "maxY"]

        if all(k in bounds for k in required):
            min_x = _to_float(bounds.get("minX"))
            min_y = _to_float(bounds.get("minY"))
            max_x = _to_float(bounds.get("maxX"))
            max_y = _to_float(bounds.get("maxY"))

            if max_x > min_x and max_y > min_y:
                return min_x, min_y, max_x, max_y

    return None


def _parse_boundary_rects(boundary_points_value):
    loaded = _safe_json_load(boundary_points_value)

    if isinstance(loaded, list):
        boundaries = loaded
    else:
        boundaries = [loaded]

    rects = []

    for boundary in boundaries:
        rect = _parse_single_boundary(boundary)
        if rect:
            rects.append(rect)

    return rects


def _actual_tile_status(tile_box, boundary_rects):
    for rect in boundary_rects:
        if _rects_overlap(tile_box, rect):
            return "faulty"

    return "normal"


def build_final_tile_prediction_csv(
    df,
    model_result,
    tile_size,
    output_csv_path
):
    final_rows = []

    image_result_map = model_result.get("images", {})

    for _, row in df.iterrows():
        roll_header_id = row.get("roll_header_id", "")
        image_id = row.get("image_id", "")
        image_path = str(row.get("image_path", "")).strip()
        fault_name = row.get("fault_name", "")
        boundary_points = row.get("boundary_points", "")

        boundary_rects = _parse_boundary_rects(boundary_points)

        image_prediction = image_result_map.get(image_path)

        if not image_prediction:
            final_rows.append({
                "roll_header_id": roll_header_id,
                "image_id": image_id,
                "image_path": image_path,
                "fault_name": fault_name,
                "tile_box": "",
                "actual_tile_status": "",
                "predicted_tile_status": "",
                "faulty_probability": "",
                "normal_probability": "",
                "is_correct": "",
                "error": "Image not found in model result",
            })
            continue

        if "error" in image_prediction:
            final_rows.append({
                "roll_header_id": roll_header_id,
                "image_id": image_id,
                "image_path": image_path,
                "fault_name": fault_name,
                "tile_box": "",
                "actual_tile_status": "",
                "predicted_tile_status": "",
                "faulty_probability": "",
                "normal_probability": "",
                "is_correct": "",
                "error": image_prediction["error"],
            })
            continue

        for tile_index, tile in enumerate(image_prediction.get("tiles", []), start=1):
            tile_box = tile.get("box", [])
            tile_box_tuple = tuple(tile_box)

            actual_status = _actual_tile_status(tile_box_tuple, boundary_rects)

            predicted_status = "faulty" if tile.get("is_faulty") else "normal"

            probs = tile.get("probs", [None, None])
            normal_probability = probs[0] if len(probs) > 0 else ""
            faulty_probability = probs[1] if len(probs) > 1 else ""

            final_rows.append({
                "roll_header_id": roll_header_id,
                "image_id": image_id,
                "image_path": image_path,
                "fault_name": fault_name,
                "tile_index": tile_index,
                "tile_box": json.dumps(tile_box),
                "actual_tile_status": actual_status,
                "predicted_tile_status": predicted_status,
                "faulty_probability": faulty_probability,
                "normal_probability": normal_probability,
                "is_correct": actual_status == predicted_status,
                "error": "",
            })

    final_df = pd.DataFrame(final_rows)

    os.makedirs(os.path.dirname(output_csv_path), exist_ok=True)
    final_df.to_csv(output_csv_path, index=False)

    return final_df