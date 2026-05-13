# # import sys

# # from batcher_annotation_images import get_batcher_annotation_images
# # from image_tile_analyzer import analyze_batched_images_dataframe
# # from inference_helper import load_model, main_process_images
# # from tile_prediction_csv import build_final_tile_prediction_csv
# # from detection_report_builder import build_final_detection_report
# # from pdf_detection_report import create_single_page_detection_pdf


# # if __name__ == "__main__":
# #     roll_input = input("Enter roll_header_id(s) comma-separated: ").strip()
# #     if not roll_input:
# #         sys.exit("roll_header_id required")

# #     roll_header_ids = [r.strip() for r in roll_input.split(",") if r.strip()]

# #     output_folder = input("Enter output folder: ").strip()
# #     if not output_folder:
# #         output_folder = "output"

# #     model_path = input("Enter model path: ").strip()
# #     if not model_path:
# #         sys.exit("model path required")

# #     tile_size_input = input("Enter tile size 448 or 896: ").strip()
# #     tile_size = int(tile_size_input) if tile_size_input else 896

# #     batch_size_input = input("Enter batch size: ").strip()
# #     batch_size = int(batch_size_input) if batch_size_input else 16

# #     threshold_input = input("Enter threshold: ").strip()
# #     threshold = float(threshold_input) if threshold_input else 0.5

# #     df = get_batcher_annotation_images(
# #         roll_header_ids=roll_header_ids,
# #         output_folder=output_folder
# #     )

# #     df = analyze_batched_images_dataframe(
# #         df=df,
# #         tile_size=tile_size,
# #         annotated_output_folder=f"{output_folder}/annotated_images"
# #     )

# #     image_info_csv_path = f"{output_folder}/batcher_annotation_images_with_info.csv"
# #     df.to_csv(image_info_csv_path, index=False)

# #     model = load_model(
# #         checkpoint_path=model_path,
# #         img_size=tile_size
# #     )

# #     image_paths = df["image_path"].dropna().astype(str).tolist()

# #     model_result = main_process_images(
# #         image_paths=image_paths,
# #         model=model,
# #         tile_size=tile_size,
# #         batch_size=batch_size,
# #         threshold=threshold
# #     )

# #     final_tile_csv_path = f"{output_folder}/final_tile_predictions.csv"

# #     final_tiles_df = build_final_tile_prediction_csv(
# #         df=df,
# #         model_result=model_result,
# #         tile_size=tile_size,
# #         output_csv_path=final_tile_csv_path
# #     )

# #     report = build_final_detection_report(
# #         tile_level_csv_path=final_tile_csv_path,
# #         output_folder=f"{output_folder}/detection_report",
# #         full_detected_threshold=0.70
# #     )

# #     avg_fps_per_image = None

# #     try:
# #         inference_time_s = model_result.get("timing", {}).get("inference_time_s", 0)
# #         total_images = len(image_paths)

# #         if inference_time_s > 0 and total_images > 0:
# #             avg_fps_per_image = total_images / inference_time_s
# #     except Exception:
# #         avg_fps_per_image = None

# #     batcher_id_for_pdf = "_".join(roll_header_ids)

# #     pdf_path = create_single_page_detection_pdf(
# #     batcher_summary_df=report["batcher_summary"],
# #     normal_summary_df=report["normal_summary"],
# #     faultwise_summary_df=report["faultwise_summary"],
# #     output_folder=f"{output_folder}/detection_report",
# #     batcher_id=batcher_id_for_pdf,
# #     total_images=len(image_paths),
# # )

# #     print("\nImage DataFrame First 10 Rows:\n")
# #     print(df.head(10))

# #     print("\nFinal Tile Prediction First 10 Rows:\n")
# #     print(final_tiles_df.head(10))

# #     print("\nBatcher Summary:\n")
# #     print(report["batcher_summary"])

# #     print("\nFaultwise Summary:\n")
# #     print(report["faultwise_summary"])

# #     print("\nSaved Files:")
# #     print(f"Image info CSV: {image_info_csv_path}")
# #     print(f"Final tile CSV: {final_tile_csv_path}")
# #     print(f"PDF report: {pdf_path}")

# #     for name, path in report["paths"].items():
# #         print(f"{name}: {path}")

# #     print("\nProcessing completed.")
# import os
# import sys
# import shutil
# import tempfile

# from batcher_annotation_images import get_batcher_annotation_images
# from image_tile_analyzer import analyze_batched_images_dataframe
# from inference_helper import load_model, main_process_images
# from tile_prediction_csv import build_final_tile_prediction_csv
# from detection_report_builder import build_final_detection_report
# from pdf_detection_report import create_single_page_detection_pdf


# # -----------------------------
# # Default Config
# # -----------------------------
# PDF_OUTPUT_FOLDER = r"C:\ML Backend\Report\Detection-Report\pdf_reports"
# MODEL_PATH = r"896GENERALTINYBESTV1.pth"

# TILE_SIZE = 896
# BATCH_SIZE = 16
# THRESHOLD = 0.5
# FULL_DETECTED_THRESHOLD = 0.70


# def _safe_delete_folder(folder_path):
#     try:
#         if folder_path and os.path.exists(folder_path):
#             shutil.rmtree(folder_path)
#     except Exception:
#         pass


# def generate_detection_pdf_report(
#     roll_header_ids,
#     annotated_output_folder=None,
# ):
#     os.makedirs(PDF_OUTPUT_FOLDER, exist_ok=True)

#     temp_work_folder = tempfile.mkdtemp(prefix="batcher_report_")

#     try:
#         if annotated_output_folder:
#             os.makedirs(annotated_output_folder, exist_ok=True)
#             working_annotated_folder = annotated_output_folder
#         else:
#             working_annotated_folder = os.path.join(
#                 temp_work_folder,
#                 "_temp_annotated_images"
#             )

#         # Images are copied only into temp folder
#         df = get_batcher_annotation_images(
#             roll_header_ids=roll_header_ids,
#             output_folder=temp_work_folder
#         )

#         df = analyze_batched_images_dataframe(
#             df=df,
#             tile_size=TILE_SIZE,
#             annotated_output_folder=working_annotated_folder
#         )

#         model = load_model(
#             checkpoint_path=MODEL_PATH,
#             img_size=TILE_SIZE
#         )

#         image_paths = df["image_path"].dropna().astype(str).tolist()

#         model_result = main_process_images(
#             image_paths=image_paths,
#             model=model,
#             tile_size=TILE_SIZE,
#             batch_size=BATCH_SIZE,
#             threshold=THRESHOLD
#         )

#         final_tile_csv_path = os.path.join(
#             temp_work_folder,
#             "final_tile_predictions.csv"
#         )

#         build_final_tile_prediction_csv(
#             df=df,
#             model_result=model_result,
#             tile_size=TILE_SIZE,
#             output_csv_path=final_tile_csv_path
#         )

#         report = build_final_detection_report(
#             tile_level_csv_path=final_tile_csv_path,
#             output_folder=os.path.join(temp_work_folder, "detection_report"),
#             full_detected_threshold=FULL_DETECTED_THRESHOLD
#         )

#         batcher_id_for_pdf = "_".join(roll_header_ids)

#         pdf_path = create_single_page_detection_pdf(
#             batcher_summary_df=report["batcher_summary"],
#             normal_summary_df=report["normal_summary"],
#             faultwise_summary_df=report["faultwise_summary"],
#             output_folder=PDF_OUTPUT_FOLDER,
#             batcher_id=batcher_id_for_pdf,
#             total_images=len(image_paths),
#         )

#         return pdf_path

#     finally:
#         # Delete copied original images, temp annotated images, and temp CSV files.
#         # If user provided annotated_output_folder, that folder is NOT deleted.
#         _safe_delete_folder(temp_work_folder)


# if __name__ == "__main__":
#     roll_input = input("Enter roll_header_id(s) comma-separated: ").strip()

#     if not roll_input:
#         sys.exit("roll_header_id required")

#     roll_header_ids = [r.strip() for r in roll_input.split(",") if r.strip()]

#     annotated_folder_input = input(
#         "Enter annotated images output folder, or press Enter to save PDF only: "
#     ).strip()

#     annotated_output_folder = annotated_folder_input if annotated_folder_input else None

#     pdf_path = generate_detection_pdf_report(
#         roll_header_ids=roll_header_ids,
#         annotated_output_folder=annotated_output_folder
#     )

#     print(pdf_path)
import os
import sys
import shutil
import tempfile
from pathlib import Path

from batcher_annotation_images import get_batcher_annotation_images
from image_tile_analyzer import analyze_batched_images_dataframe
from inference_helper import load_model, main_process_images
from tile_prediction_csv import build_final_tile_prediction_csv
from detection_report_builder import build_final_detection_report
from pdf_detection_report import create_single_page_detection_pdf


PDF_OUTPUT_FOLDER = r"C:\ML Backend\Report\Detection-Report\pdf_reports"
MODEL_PATH = r"896GENERALTINYBESTV1.pth"
SITE_NAME = "Diamond Fabrics Limited"

TILE_SIZE = 896
BATCH_SIZE = 16
THRESHOLD = 0.5
FULL_DETECTED_THRESHOLD = 0.70


def _safe_delete_folder(folder_path):
    try:
        if folder_path and os.path.exists(folder_path):
            shutil.rmtree(folder_path)
    except Exception:
        pass


def generate_detection_pdf_report(
    roll_header_ids,
    annotated_output_folder=None,
):
    os.makedirs(PDF_OUTPUT_FOLDER, exist_ok=True)

    temp_work_folder = tempfile.mkdtemp(prefix="batcher_report_")

    try:
        if annotated_output_folder:
            os.makedirs(annotated_output_folder, exist_ok=True)
            working_annotated_folder = annotated_output_folder
        else:
            working_annotated_folder = os.path.join(
                temp_work_folder,
                "_temp_annotated_images"
            )

        df = get_batcher_annotation_images(
            roll_header_ids=roll_header_ids,
            output_folder=temp_work_folder
        )

        df = analyze_batched_images_dataframe(
            df=df,
            tile_size=TILE_SIZE,
            annotated_output_folder=working_annotated_folder
        )

        model = load_model(
            checkpoint_path=MODEL_PATH,
            img_size=TILE_SIZE
        )

        image_paths = df["image_path"].dropna().astype(str).tolist()

        model_result = main_process_images(
            image_paths=image_paths,
            model=model,
            tile_size=TILE_SIZE,
            batch_size=BATCH_SIZE,
            threshold=THRESHOLD
        )

        final_tile_csv_path = os.path.join(
            temp_work_folder,
            "final_tile_predictions.csv"
        )

        build_final_tile_prediction_csv(
            df=df,
            model_result=model_result,
            tile_size=TILE_SIZE,
            output_csv_path=final_tile_csv_path
        )

        report = build_final_detection_report(
            tile_level_csv_path=final_tile_csv_path,
            output_folder=os.path.join(temp_work_folder, "detection_report"),
            full_detected_threshold=FULL_DETECTED_THRESHOLD
        )

        batcher_id_for_pdf = "_".join(roll_header_ids)
        model_name = Path(MODEL_PATH).stem

        pdf_path = create_single_page_detection_pdf(
            batcher_summary_df=report["batcher_summary"],
            normal_summary_df=report["normal_summary"],
            faultwise_summary_df=report["faultwise_summary"],
            output_folder=PDF_OUTPUT_FOLDER,
            batcher_id=batcher_id_for_pdf,
            total_images=len(image_paths),
            site_name=SITE_NAME,
            model_name=model_name,
        )

        return pdf_path

    finally:
        _safe_delete_folder(temp_work_folder)


if __name__ == "__main__":
    roll_input = input("Enter roll_header_id(s) comma-separated: ").strip()

    if not roll_input:
        sys.exit("roll_header_id required")

    roll_header_ids = [r.strip() for r in roll_input.split(",") if r.strip()]

    annotated_folder_input = input(
        "Enter annotated images output folder, or press Enter to save PDF only: "
    ).strip()

    annotated_output_folder = annotated_folder_input if annotated_folder_input else None

    pdf_path = generate_detection_pdf_report(
        roll_header_ids=roll_header_ids,
        annotated_output_folder=annotated_output_folder
    )

    print(pdf_path)