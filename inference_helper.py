# ================= OPENMP FIX =================
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import torch
import torch.nn as nn
from pathlib import Path
from typing import List, Dict, Any, Tuple, Union
from PIL import Image, UnidentifiedImageError
from timm import create_model
from torchvision.transforms import v2
import time
from contextlib import nullcontext
import logging
from datetime import datetime
import uuid
import pickle

# -------------------------------
# Constants
# -------------------------------
IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD  = (0.229, 0.224, 0.225)
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
VALID_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}

# INPUT_SIZE = 896
DEFAULT_TILE_SIZE = 896
DEFAULT_BATCH_SIZE = 16
DEFAULT_THRESHOLD = 0.5

# -------------------------------
# Model (UPDATED TO MATCH YOUR NEW MODEL)
# -------------------------------
class BinaryOnly(nn.Module):
    def __init__(self):
        super().__init__()
        self.backbone = create_model("convnext_tiny", pretrained=False)
        self.shared = nn.Sequential(
            nn.Conv2d(768, 256, 3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten()
        )
        self.bin = nn.Linear(256, 2)

    def forward(self, x):
        x = self.backbone.forward_features(x)
        x = self.shared(x)
        return self.bin(x)

# -------------------------------
# Transform
# -------------------------------
def build_transform(img_size=896):
    return v2.Compose([
        v2.Resize((img_size, img_size)),
        v2.ToImage(),
        v2.ToDtype(torch.float32, scale=True),
        v2.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])

# -------------------------------
# Logging helper
# -------------------------------
def get_logger() -> logging.Logger:
    logger = logging.getLogger("InferenceHelper")
    if not logger.handlers:
        handler = logging.StreamHandler()
        fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
        handler.setFormatter(fmt)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger

logger = get_logger()

# -------------------------------
# Autocast helper
# -------------------------------
def get_autocast_ctx(device: torch.device):
    return torch.amp.autocast("cuda", enabled=True) if device.type == "cuda" else nullcontext()

# -------------------------------
# Image validation
# -------------------------------
def _is_valid_image_path(p: Path) -> bool:
    return p.exists() and p.suffix.lower() in VALID_EXT

# -------------------------------
# Normalize input item
# image_paths supports:
#   "abc.jpg"
#   {"image_path": "abc.jpg"}
#   {"image_path": "abc.jpg", "coordinates": [[0,0,896,896], ...]}
# -------------------------------
def normalize_image_request(item: Union[str, Dict[str, Any]]) -> Dict[str, Any]:
    if isinstance(item, str):
        return {
            "image_path": item,
            "coordinates": None
        }

    if isinstance(item, dict):
        image_path = item.get("image_path") or item.get("path")
        coordinates = item.get("coordinates")
        return {
            "image_path": image_path,
            "coordinates": coordinates
        }

    raise ValueError(
        "Each image item must be either a string path or a dict like "
        "{'image_path': 'path/to/img.jpg', 'coordinates': [[x1,y1,x2,y2], ...]}"
    )

# -------------------------------
# Full image tiling
# -------------------------------
def tile_image(
    img: Image.Image,
    tile_size: int,
    stride_x: int = 0,
    stride_y: int = 0
) -> Tuple[List[Image.Image], List[Tuple[int, int, int, int]]]:
    w, h = img.size
    sx = stride_x or tile_size
    sy = stride_y or tile_size

    left_positions = [0] if w <= tile_size else list(range(0, w - tile_size + 1, sx))
    if left_positions[-1] != max(0, w - tile_size):
        left_positions.append(max(0, w - tile_size))

    top_positions = [0] if h <= tile_size else list(range(0, h - tile_size + 1, sy))
    if top_positions[-1] != max(0, h - tile_size):
        top_positions.append(max(0, h - tile_size))

    tiles = []
    boxes = []

    for top in top_positions:
        for left in left_positions:
            right = left + tile_size
            bottom = top + tile_size
            tiles.append(img.crop((left, top, right, bottom)))
            boxes.append((left, top, right, bottom))

    return tiles, boxes

# -------------------------------
# Coordinate helpers
# -------------------------------
def validate_basic_coordinate_box(
    box: List[int],
    image_width: int,
    image_height: int,
    idx: int
) -> Tuple[int, int, int, int]:
    if not isinstance(box, (list, tuple)) or len(box) != 4:
        raise ValueError(
            f"Coordinate at index {idx} must be [left, top, right, bottom]"
        )

    try:
        left, top, right, bottom = map(int, box)
    except Exception:
        raise ValueError(
            f"Coordinate at index {idx} must contain integer values only"
        )

    if left < 0 or top < 0 or right > image_width or bottom > image_height:
        raise ValueError(
            f"Coordinate {box} is out of image bounds. Image size: ({image_width}, {image_height})"
        )

    if right <= left or bottom <= top:
        raise ValueError(
            f"Invalid coordinate {box}. right/bottom must be greater than left/top"
        )

    return left, top, right, bottom

def split_box_into_tile_size(
    box: Tuple[int, int, int, int],
    tile_size: int
) -> List[Tuple[int, int, int, int]]:
    left, top, right, bottom = box
    width = right - left
    height = bottom - top

    if width % tile_size != 0 or height % tile_size != 0:
        raise ValueError(
            f"Coordinate {[left, top, right, bottom]} cannot be evenly split into tile_size {tile_size}"
        )

    tiles = []
    for y in range(top, bottom, tile_size):
        for x in range(left, right, tile_size):
            tiles.append((x, y, x + tile_size, y + tile_size))

    return tiles

def normalize_and_expand_coordinates(
    coords: List[List[int]],
    image_width: int,
    image_height: int,
    tile_size: int
) -> List[Tuple[int, int, int, int]]:
    """
    Rules:
    - if coord already equals tile_size x tile_size -> keep it
    - if coord is bigger than tile_size -> split into exact tile_size boxes
    - if coord cannot be split exactly -> raise error
    """
    normalized = []

    for idx, box in enumerate(coords):
        left, top, right, bottom = validate_basic_coordinate_box(
            box=box,
            image_width=image_width,
            image_height=image_height,
            idx=idx
        )

        width = right - left
        height = bottom - top

        if width == tile_size and height == tile_size:
            normalized.append((left, top, right, bottom))
            continue

        if width < tile_size or height < tile_size:
            raise ValueError(
                f"Coordinate {box} is smaller than tile_size ({tile_size}, {tile_size})"
            )

        split_tiles = split_box_into_tile_size(
            box=(left, top, right, bottom),
            tile_size=tile_size
        )
        normalized.extend(split_tiles)

    return normalized

def crop_tiles_from_coordinates(
    img: Image.Image,
    coordinates: List[Tuple[int, int, int, int]]
) -> Tuple[List[Image.Image], List[Tuple[int, int, int, int]]]:
    tiles = [img.crop(box) for box in coordinates]
    return tiles, coordinates

# -------------------------------
# Prepare image requests
# -------------------------------
def prepare_image_requests(
    image_paths: List[Union[str, Dict[str, Any]]],
    tile_size: int
) -> Tuple[List[Dict[str, Any]], List[Any]]:
    prepared_requests = []
    invalid_images = []

    for item in image_paths:
        try:
            req = normalize_image_request(item)
            image_path = req["image_path"]
            coordinates = req["coordinates"]

            if not image_path:
                invalid_images.append({
                    "item": item,
                    "error": "Missing image_path"
                })
                continue

            path_obj = Path(image_path)
            if not _is_valid_image_path(path_obj):
                invalid_images.append({
                    "item": item,
                    "error": "Invalid image path or unsupported extension"
                })
                logger.warning(f"Skipping invalid image: {image_path}")
                continue

            if coordinates:
                try:
                    with Image.open(path_obj) as img:
                        img = img.convert("RGB")
                        W, H = img.size

                    normalized_coordinates = normalize_and_expand_coordinates(
                        coords=coordinates,
                        image_width=W,
                        image_height=H,
                        tile_size=tile_size
                    )

                    prepared_requests.append({
                        "image_path": image_path,
                        "coordinates": [list(box) for box in normalized_coordinates]
                    })

                except Exception as e:
                    invalid_images.append({
                        "item": item,
                        "error": str(e)
                    })
                    logger.warning(f"Skipping invalid coordinate item: {image_path} | {e}")
                    continue
            else:
                prepared_requests.append({
                    "image_path": image_path,
                    "coordinates": None
                })

        except Exception as e:
            invalid_images.append({
                "item": item,
                "error": str(e)
            })
            logger.warning(f"Skipping invalid item: {item} | {e}")

    return prepared_requests, invalid_images

# -------------------------------
# Load model
# -------------------------------
def load_model(
    checkpoint_path: str,
    img_size= 896,
   
    gpu_id: int = 0
) -> nn.Module:
    checkpoint_path = Path(checkpoint_path)
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")

    if torch.cuda.is_available():
        try:
            device = torch.device(f"cuda:{int(gpu_id)}")
            torch.cuda.set_device(int(gpu_id))
        except Exception:
            device = torch.device("cuda:0")
    else:
        device = torch.device("cpu")

    model = BinaryOnly().to(device)

    try:
        checkpoint = torch.load(checkpoint_path, map_location=device)
    except pickle.UnpicklingError:
        checkpoint = torch.load(
            checkpoint_path,
            map_location=device,
            weights_only=False
        )

    if isinstance(checkpoint, dict):
        if "model_state" in checkpoint:
            state_dict = checkpoint["model_state"]
        elif "model" in checkpoint:
            state_dict = checkpoint["model"]
        else:
            state_dict = checkpoint
    else:
        raise ValueError("Unsupported checkpoint format")

    model.load_state_dict(state_dict, strict=True)
    model.eval()

    model._inference_config = {
        "device": device,
        "img_size": img_size,
    }

    logger.info(f"✅ Model loaded on {device}")
    return model

# -------------------------------
# Tile-based inference
# -------------------------------
@torch.inference_mode()
def process_images_in_batches(
    model: nn.Module,
    image_requests: List[Dict[str, Any]],
    tile_size: int,
    batch_size: int,
    stride_x: int = 0,
    stride_y: int = 0,
    threshold: float = DEFAULT_THRESHOLD,
) -> Dict[str, Any]:
    try:
        cfg = model._inference_config
        device = cfg["device"]
        transform = build_transform(cfg["img_size"])
        autocast_ctx = get_autocast_ctx(device)

        results = {}
        total_tiles = 0
        open_failures = 0
        model_dtype = next(model.parameters()).dtype

        for req in image_requests:
            ip = req["image_path"]
            coords = req.get("coordinates")

            p = Path(ip)

            if not _is_valid_image_path(p):
                results[str(ip)] = {
                    "error": "Invalid image path or unsupported extension"
                }
                continue

            try:
                img = Image.open(p).convert("RGB")
            except (UnidentifiedImageError, Exception) as e:
                open_failures += 1
                results[str(ip)] = {
                    "error": f"Failed to open image: {str(e)}"
                }
                continue

            W, H = img.size

            try:
                if coords:
                    boxes = [tuple(map(int, box)) for box in coords]
                    tiles, boxes = crop_tiles_from_coordinates(img, boxes)
                    mode = "selected_tiles"
                else:
                    tiles, boxes = tile_image(img, tile_size, stride_x, stride_y)
                    mode = "full_tiling"
            except Exception as e:
                results[str(ip)] = {
                    "image_size": [W, H],
                    "mode": "selected_tiles" if coords else "full_tiling",
                    "error": str(e)
                }
                continue

            total_tiles += len(tiles)

            if not tiles:
                results[str(ip)] = {
                    "image_size": [W, H],
                    "mode": mode,
                    "num_tiles": 0,
                    "tiles": []
                }
                continue

            tensors = [transform(t) for t in tiles]

            preds_all = []
            for i in range(0, len(tensors), batch_size):
                batch = torch.stack(tensors[i:i + batch_size]).to(device, dtype=model_dtype)
                with autocast_ctx:
                    logits = model(batch)
                    probs = torch.softmax(logits, dim=1)

                preds_all.extend(probs.detach().cpu().tolist())

            tile_results = []
            for box, tile_probs in zip(boxes, preds_all):
                faulty_prob = float(tile_probs[1])
                predicted_class = 1 if faulty_prob > threshold else 0

                tile_results.append({
                    "box": [int(x) for x in box],
                    "probs": [round(float(prob), 6) for prob in tile_probs],
                    "faulty_prob": round(faulty_prob, 6),
                    "predicted_class": predicted_class,
                    "is_faulty": bool(predicted_class == 1),
                })

            results[str(ip)] = {
                "image_size": [W, H],
                "mode": mode,
                "num_tiles": len(tiles),
                "tiles": tile_results,
            }

        return {
            "results": results,
            "stats": {
                "images_requested": len(image_requests),
                "images_open_failures": open_failures,
                "total_tiles": total_tiles,
                "device": str(device),
                "tile_size": tile_size,
                "threshold": threshold,
            }
        }

    except Exception as e:
        return {
            "error": f"Exception at process_images_in_batches: {str(e)}"
        }

# -------------------------------
# Main processing wrapper
# -------------------------------
def main_process_images(
    image_paths: List[Union[str, Dict[str, Any]]],
    model: nn.Module,
    tile_size: int = DEFAULT_TILE_SIZE,
    batch_size: int = DEFAULT_BATCH_SIZE,
    stride_x: int = 0,
    stride_y: int = 0,
    threshold: float = DEFAULT_THRESHOLD,
) -> Dict[str, Any]:
    try:
        run_id = datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:8]

        prepared_requests, invalid_images = prepare_image_requests(
            image_paths=image_paths,
            tile_size=tile_size
        )

        if not prepared_requests:
            return {
                "error": "No valid images to process.",
                "run_id": run_id,
                "input": {
                    "images_requested": image_paths,
                    "prepared_requests": prepared_requests,
                    "invalid_images": invalid_images,
                }
            }

        start_time = time.perf_counter()
        batch_results = process_images_in_batches(
            model=model,
            image_requests=prepared_requests,
            tile_size=tile_size,
            batch_size=batch_size,
            stride_x=stride_x,
            stride_y=stride_y,
            threshold=threshold,
        )
        total_time = time.perf_counter() - start_time

        output = {
            "run_id": run_id,
            "input": {
                "images_requested": image_paths,
                "prepared_requests": prepared_requests,
                "invalid_images": invalid_images,
            },
            "timing": {
                "inference_time_s": round(total_time, 4)
            },
            "stats": batch_results.get("stats", {}),
            "images": batch_results.get("results", {})
        }

        logger.info(
            f"✅ Processed {len(prepared_requests)} images ({len(invalid_images)} skipped/invalid)."
        )
        return output

    except Exception as e:
        return {
            "error": f"Exception at main_process_images: {str(e)}"
        }


# image_paths = [
#     r"C:\\Users\\PC\\Downloads\\2026-02-02_09-49-37-495_95048.jpg"
# ]

# # Example with coordinate input:
# # image_paths = [
# #     {
# #         "image_path": "C:\\Users\\PC\\Downloads\\2026-02-02_09-49-37-495_95048.jpg",
# #         "coordinates": [
# #             [0, 0, 896, 896]
# #         ]
# #     }
# # ]

# model = load_model(
#     checkpoint_path=r"D:\fabric-final\test-models\896-multiclass-plus-binary\best-binary-896-ap20.pth"
# )

# result = main_process_images(
#     image_paths=image_paths,
#     model=model,
#     tile_size=896,
#     batch_size=16,
#     threshold=0.5
# )

# print(result)