import os
import pandas as pd


def build_final_detection_report(
    tile_level_csv_path,
    output_folder,
    full_detected_threshold=0.70,
):
    os.makedirs(output_folder, exist_ok=True)

    df = pd.read_csv(tile_level_csv_path)

    df["actual_tile_status"] = df["actual_tile_status"].astype(str).str.lower()
    df["predicted_tile_status"] = df["predicted_tile_status"].astype(str).str.lower()
    df["fault_name"] = df["fault_name"].fillna("Unknown")

    # -----------------------------
    # Normal tile summary
    # -----------------------------
    normal_df = df[df["actual_tile_status"] == "normal"].copy()

    total_normal_tiles = len(normal_df)
    normal_predicted_normal = len(
        normal_df[normal_df["predicted_tile_status"] == "normal"]
    )
    normal_misclassified_faulty = len(
        normal_df[normal_df["predicted_tile_status"] == "faulty"]
    )

    normal_accuracy = (
        normal_predicted_normal / total_normal_tiles
        if total_normal_tiles > 0 else 0
    )

    normal_summary = pd.DataFrame([{
        "total_normal_tiles": total_normal_tiles,
        "normal_predicted_as_normal": normal_predicted_normal,
        "normal_misclassified_as_faulty": normal_misclassified_faulty,
        "normal_tile_accuracy": round(normal_accuracy * 100, 2),
    }])

    # -----------------------------
    # Fault instance/image level
    # one row = one fault_name inside one image
    # -----------------------------
    faulty_df = df[df["actual_tile_status"] == "faulty"].copy()

    fault_instance_rows = []

    group_cols = [
        "roll_header_id",
        "image_id",
        "image_path",
        "fault_name",
    ]

    for group_key, group in faulty_df.groupby(group_cols):
        roll_header_id, image_id, image_path, fault_name = group_key

        total_fault_tiles = len(group)
        detected_fault_tiles = len(
            group[group["predicted_tile_status"] == "faulty"]
        )
        missed_fault_tiles = total_fault_tiles - detected_fault_tiles

        detection_ratio = (
            detected_fault_tiles / total_fault_tiles
            if total_fault_tiles > 0 else 0
        )

        if detected_fault_tiles == 0:
            detection_status = "missed"
        elif detection_ratio >= full_detected_threshold:
            detection_status = "fully_detected"
        else:
            detection_status = "partially_detected"

        fault_instance_rows.append({
            "roll_header_id": roll_header_id,
            "image_id": image_id,
            "image_path": image_path,
            "fault_name": fault_name,
            "total_fault_tiles": total_fault_tiles,
            "detected_fault_tiles": detected_fault_tiles,
            "missed_fault_tiles": missed_fault_tiles,
            "detection_ratio": round(detection_ratio * 100, 2),
            "detection_status": detection_status,
        })

    fault_instance_df = pd.DataFrame(fault_instance_rows)

    # -----------------------------
    # Fault-wise summary
    # higher accuracy to lower
    # -----------------------------
    faultwise_rows = []

    if not fault_instance_df.empty:
        for fault_name, group in fault_instance_df.groupby("fault_name"):
            total_fault_instances = len(group)

            fully_detected = len(
                group[group["detection_status"] == "fully_detected"]
            )
            partially_detected = len(
                group[group["detection_status"] == "partially_detected"]
            )
            missed = len(
                group[group["detection_status"] == "missed"]
            )

            total_fault_tiles = int(group["total_fault_tiles"].sum())
            detected_fault_tiles = int(group["detected_fault_tiles"].sum())
            missed_fault_tiles = int(group["missed_fault_tiles"].sum())

            tile_detection_accuracy = (
                detected_fault_tiles / total_fault_tiles
                if total_fault_tiles > 0 else 0
            )

            full_detection_accuracy = (
                fully_detected / total_fault_instances
                if total_fault_instances > 0 else 0
            )

            faultwise_rows.append({
                "fault_name": fault_name,
                "total_fault_instances": total_fault_instances,
                "fully_detected_faults": fully_detected,
                "partially_detected_faults": partially_detected,
                "missed_faults": missed,
                "total_fault_tiles": total_fault_tiles,
                "detected_fault_tiles": detected_fault_tiles,
                "missed_fault_tiles": missed_fault_tiles,
                "tile_detection_accuracy": round(tile_detection_accuracy * 100, 2),
                "full_detection_accuracy": round(full_detection_accuracy * 100, 2),
            })

    faultwise_summary_df = pd.DataFrame(faultwise_rows)

    if not faultwise_summary_df.empty:
        faultwise_summary_df = faultwise_summary_df.sort_values(
            by=["tile_detection_accuracy", "full_detection_accuracy"],
            ascending=False
        )

    # -----------------------------
    # Overall batcher summary
    # -----------------------------
    total_tiles = len(df)
    total_faulty_tiles = len(df[df["actual_tile_status"] == "faulty"])
    predicted_faulty_tiles = len(df[df["predicted_tile_status"] == "faulty"])
    predicted_normal_tiles = len(df[df["predicted_tile_status"] == "normal"])
    correct_tiles = len(df[df["actual_tile_status"] == df["predicted_tile_status"]])

    overall_tile_accuracy = correct_tiles / total_tiles if total_tiles > 0 else 0

    total_fault_instances = len(fault_instance_df)
    fully_detected_faults = len(
        fault_instance_df[fault_instance_df["detection_status"] == "fully_detected"]
    ) if not fault_instance_df.empty else 0

    partially_detected_faults = len(
        fault_instance_df[fault_instance_df["detection_status"] == "partially_detected"]
    ) if not fault_instance_df.empty else 0

    missed_faults = len(
        fault_instance_df[fault_instance_df["detection_status"] == "missed"]
    ) if not fault_instance_df.empty else 0

    batcher_summary_df = pd.DataFrame([{
        "total_tiles": total_tiles,
        "total_normal_tiles": total_normal_tiles,
        "total_faulty_tiles": total_faulty_tiles,
        "predicted_normal_tiles": predicted_normal_tiles,
        "predicted_faulty_tiles": predicted_faulty_tiles,
        "correct_tiles": correct_tiles,
        "overall_tile_accuracy": round(overall_tile_accuracy * 100, 2),

        "normal_predicted_as_normal": normal_predicted_normal,
        "normal_misclassified_as_faulty": normal_misclassified_faulty,
        "normal_tile_accuracy": round(normal_accuracy * 100, 2),

        "total_fault_instances": total_fault_instances,
        "fully_detected_faults": fully_detected_faults,
        "partially_detected_faults": partially_detected_faults,
        "missed_faults": missed_faults,
    }])

    # -----------------------------
    # Save reports
    # -----------------------------
    batcher_summary_path = os.path.join(output_folder, "batcher_summary_report.csv")
    normal_summary_path = os.path.join(output_folder, "normal_tile_summary.csv")
    fault_instance_path = os.path.join(output_folder, "fault_instance_report.csv")
    faultwise_summary_path = os.path.join(output_folder, "faultwise_summary_report.csv")

    batcher_summary_df.to_csv(batcher_summary_path, index=False)
    normal_summary.to_csv(normal_summary_path, index=False)
    fault_instance_df.to_csv(fault_instance_path, index=False)
    faultwise_summary_df.to_csv(faultwise_summary_path, index=False)

    return {
        "batcher_summary": batcher_summary_df,
        "normal_summary": normal_summary,
        "fault_instance_report": fault_instance_df,
        "faultwise_summary": faultwise_summary_df,
        "paths": {
            "batcher_summary": batcher_summary_path,
            "normal_summary": normal_summary_path,
            "fault_instance_report": fault_instance_path,
            "faultwise_summary": faultwise_summary_path,
        }
    }