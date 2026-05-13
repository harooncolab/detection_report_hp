import os
import json
import math

from PIL import Image, ImageDraw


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
        return None, "normal"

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
            return (min(xs), min(ys), max(xs), max(ys)), "polygon"

    if isinstance(axis, dict) and "x" in axis and "y" in axis:
        x = _to_float(axis.get("x"))
        y = _to_float(axis.get("y"))

        width = axis.get("width", axis.get("w"))
        height = axis.get("height", axis.get("h"))

        if width is not None and height is not None:
            w = _to_float(width)
            h = _to_float(height)

            if w > 0 and h > 0:
                boundary_type = "perfect_rectangle" if w == 448 and h == 448 else "rectangle"
                return (x, y, x + w, y + h), boundary_type

    if isinstance(bounds, dict):
        required = ["minX", "minY", "maxX", "maxY"]

        if all(k in bounds for k in required):
            min_x = _to_float(bounds.get("minX"))
            min_y = _to_float(bounds.get("minY"))
            max_x = _to_float(bounds.get("maxX"))
            max_y = _to_float(bounds.get("maxY"))

            if max_x > min_x and max_y > min_y:
                return (min_x, min_y, max_x, max_y), "rectangle"

    return None, "normal"


def _parse_boundary_list(boundary_points_value):
    loaded = _safe_json_load(boundary_points_value)

    if isinstance(loaded, list):
        boundaries = loaded
    else:
        boundaries = [loaded]

    parsed = []

    for boundary in boundaries:
        rect, boundary_type = _parse_single_boundary(boundary)

        if rect:
            parsed.append({
                "rect": rect,
                "type": boundary_type,
            })

    return parsed


def analyze_batched_images_dataframe(
    df,
    tile_size=896,
    annotated_output_folder=None,
):
    if tile_size not in [448, 896]:
        raise ValueError("tile_size must be 448 or 896")

    if "boundary_points" not in df.columns:
        raise Exception("DataFrame must contain boundary_points column")

    df = df.copy()

    if annotated_output_folder is None:
        first_valid_path = df["image_path"].dropna().astype(str).iloc[0]
        annotated_output_folder = os.path.join(
            os.path.dirname(first_valid_path),
            "annotated_images"
        )

    os.makedirs(annotated_output_folder, exist_ok=True)

    image_information_list = []
    total_tiles_list = []
    faulty_tiles_list = []
    normal_tiles_list = []
    boundary_type_list = []
    total_boundaries_list = []
    annotated_image_path_list = []

    for _, row in df.iterrows():
        image_path = str(row.get("image_path", "")).strip()
        boundary_value = row.get("boundary_points", "")

        try:
            if not os.path.exists(image_path):
                raise FileNotFoundError(f"Image not found: {image_path}")

            image = Image.open(image_path).convert("RGBA")
            image_width, image_height = image.size

            parsed_boundaries = _parse_boundary_list(boundary_value)

            cols = math.ceil(image_width / tile_size)
            rows = math.ceil(image_height / tile_size)
            total_tiles = cols * rows

            faulty_tile_rects = set()
            clamped_boundary_rects = []
            boundary_types = []

            for boundary in parsed_boundaries:
                bx1, by1, bx2, by2 = boundary["rect"]

                boundary_rect = (
                    max(0, bx1),
                    max(0, by1),
                    min(image_width, bx2),
                    min(image_height, by2),
                )

                clamped_boundary_rects.append(boundary_rect)
                boundary_types.append(boundary["type"])

                for r in range(rows):
                    for c in range(cols):
                        tile_rect = (
                            c * tile_size,
                            r * tile_size,
                            min((c + 1) * tile_size, image_width),
                            min((r + 1) * tile_size, image_height),
                        )

                        if _rects_overlap(tile_rect, boundary_rect):
                            faulty_tile_rects.add(tile_rect)

            faulty_tiles = len(faulty_tile_rects)
            normal_tiles = total_tiles - faulty_tiles

            overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)

            for rect in faulty_tile_rects:
                draw.rectangle(
                    rect,
                    fill=(255, 0, 0, 70),
                    outline=(255, 0, 0, 255),
                    width=4,
                )

            for rect in clamped_boundary_rects:
                draw.rectangle(
                    rect,
                    outline=(255, 0, 0, 255),
                    width=6,
                )

            annotated = Image.alpha_composite(image, overlay).convert("RGB")

            annotated_image_path = os.path.join(
                annotated_output_folder,
                f"annotated_{os.path.basename(image_path)}"
            )

            annotated.save(annotated_image_path, quality=95)

            boundary_type = " | ".join(sorted(set(boundary_types))) if boundary_types else "normal"

            image_information = (
                f"{len(parsed_boundaries)} boundary annotation(s) found. "
                f"Boundary type(s): {boundary_type}. "
                f"Image size: {image_width}x{image_height}. "
                f"Tile size: {tile_size}. "
                f"Total tiles: {total_tiles}. "
                f"Faulty tiles: {faulty_tiles}. "
                f"Normal tiles: {normal_tiles}."
            )

            total_boundaries = len(parsed_boundaries)

        except Exception as e:
            image_information = f"Exception: {str(e)}"
            total_tiles = 0
            faulty_tiles = 0
            normal_tiles = 0
            boundary_type = "error"
            total_boundaries = 0
            annotated_image_path = ""

        image_information_list.append(image_information)
        total_tiles_list.append(total_tiles)
        faulty_tiles_list.append(faulty_tiles)
        normal_tiles_list.append(normal_tiles)
        boundary_type_list.append(boundary_type)
        total_boundaries_list.append(total_boundaries)
        annotated_image_path_list.append(annotated_image_path)

    df["image_information"] = image_information_list
    df["total_tiles"] = total_tiles_list
    df["faulty_tiles"] = faulty_tiles_list
    df["normal_tiles"] = normal_tiles_list
    df["boundary_type"] = boundary_type_list
    df["total_boundaries"] = total_boundaries_list
    df["annotated_image_path"] = annotated_image_path_list

    return df