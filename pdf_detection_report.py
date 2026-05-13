# # # import os
# # # from datetime import datetime

# # # from reportlab.lib import colors
# # # from reportlab.lib.pagesizes import A4, landscape
# # # from reportlab.lib.styles import getSampleStyleSheet
# # # from reportlab.platypus import (
# # #     SimpleDocTemplate,
# # #     Paragraph,
# # #     Spacer,
# # #     Table,
# # #     TableStyle,
# # # )


# # # def create_single_page_detection_pdf(
# # #     batcher_summary_df,
# # #     normal_summary_df,
# # #     faultwise_summary_df,
# # #     output_folder,
# # #     batcher_id,
# # #     avg_fps_per_image=None,
# # # ):
# # #     os.makedirs(output_folder, exist_ok=True)

# # #     timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
# # #     pdf_path = os.path.join(
# # #         output_folder,
# # #         f"detection_report_{batcher_id}_{timestamp}.pdf"
# # #     )

# # #     doc = SimpleDocTemplate(
# # #         pdf_path,
# # #         pagesize=landscape(A4),
# # #         rightMargin=24,
# # #         leftMargin=24,
# # #         topMargin=24,
# # #         bottomMargin=24,
# # #     )

# # #     styles = getSampleStyleSheet()
# # #     story = []

# # #     story.append(Paragraph(f"Detection Summary Report - Batcher {batcher_id}", styles["Title"]))
# # #     story.append(Paragraph(f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles["Normal"]))

# # #     if avg_fps_per_image is not None:
# # #         story.append(Paragraph(f"Average FPS per image: {round(avg_fps_per_image, 2)}", styles["Normal"]))

# # #     story.append(Spacer(1, 10))

# # #     # Normal Summary
# # #     normal = normal_summary_df.iloc[0].to_dict()

# # #     normal_table_data = [
# # #         ["Total Normal Tiles", "Predicted Normal", "Misclassified as Faulty", "Normal Accuracy %"],
# # #         [
# # #             normal.get("total_normal_tiles", 0),
# # #             normal.get("normal_predicted_as_normal", 0),
# # #             normal.get("normal_misclassified_as_faulty", 0),
# # #             normal.get("normal_tile_accuracy", 0),
# # #         ],
# # #     ]

# # #     story.append(Paragraph("Normal Tile Summary", styles["Heading2"]))
# # #     normal_table = Table(normal_table_data, repeatRows=1)
# # #     normal_table.setStyle(_table_style())
# # #     story.append(normal_table)

# # #     normal_remarks = (
# # #         f"Remarks: Out of {normal.get('total_normal_tiles', 0)} actual normal tiles, "
# # #         f"{normal.get('normal_predicted_as_normal', 0)} were correctly predicted as normal and "
# # #         f"{normal.get('normal_misclassified_as_faulty', 0)} were misclassified as faulty."
# # #     )

# # #     story.append(Paragraph(normal_remarks, styles["Normal"]))
# # #     story.append(Spacer(1, 10))

# # #     # Faultwise Summary
# # #     story.append(Paragraph("Faultwise Detection Summary", styles["Heading2"]))

# # #     fault_table_data = [[
# # #         "Fault Name",
# # #         "Instances",
# # #         "Fully Detected",
# # #         "Partially Detected",
# # #         "Missed",
# # #         "Fault Tiles",
# # #         "Detected Tiles",
# # #         "Missed Tiles",
# # #         "Tile Accuracy %",
# # #     ]]

# # #     for _, row in faultwise_summary_df.iterrows():
# # #         fault_table_data.append([
# # #             row.get("fault_name", ""),
# # #             row.get("total_fault_instances", 0),
# # #             row.get("fully_detected_faults", 0),
# # #             row.get("partially_detected_faults", 0),
# # #             row.get("missed_faults", 0),
# # #             row.get("total_fault_tiles", 0),
# # #             row.get("detected_fault_tiles", 0),
# # #             row.get("missed_fault_tiles", 0),
# # #             row.get("tile_detection_accuracy", 0),
# # #         ])

# # #     fault_table = Table(fault_table_data, repeatRows=1)
# # #     fault_table.setStyle(_table_style())
# # #     story.append(fault_table)

# # #     if not faultwise_summary_df.empty:
# # #         best_fault = faultwise_summary_df.iloc[0]
# # #         worst_fault = faultwise_summary_df.iloc[-1]

# # #         fault_remarks = (
# # #             f"Remarks: Best performing fault is {best_fault.get('fault_name')} "
# # #             f"with {best_fault.get('tile_detection_accuracy')}% tile detection accuracy. "
# # #             f"Lowest performing fault is {worst_fault.get('fault_name')} "
# # #             f"with {worst_fault.get('tile_detection_accuracy')}% tile detection accuracy. "
# # #             f"A fault is fully detected when at least 70% of its actual faulty tiles are predicted as faulty; "
# # #             f"partially detected when at least one tile is detected but below 70%; missed when no faulty tile is detected."
# # #         )
# # #     else:
# # #         fault_remarks = "Remarks: No faulty tiles were found in this batcher."

# # #     story.append(Paragraph(fault_remarks, styles["Normal"]))

# # #     doc.build(story)

# # #     return pdf_path


# # # def _table_style():
# # #     return TableStyle([
# # #         ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
# # #         ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
# # #         ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
# # #         ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
# # #         ("FONTSIZE", (0, 0), (-1, -1), 8),
# # #         ("ALIGN", (0, 0), (-1, -1), "CENTER"),
# # #         ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
# # #         ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
# # #         ("TOPPADDING", (0, 0), (-1, -1), 5),
# # #     ])
# # import os
# # from datetime import datetime

# # from reportlab.lib import colors
# # from reportlab.lib.pagesizes import A4, landscape
# # from reportlab.lib.styles import getSampleStyleSheet
# # from reportlab.platypus import (
# #     SimpleDocTemplate,
# #     Paragraph,
# #     Spacer,
# #     Table,
# #     TableStyle,
# # )


# # def _split_fault_names(fault_name):
# #     return [
# #         f.strip()
# #         for f in str(fault_name).split("|")
# #         if f.strip()
# #     ]


# # def _build_separate_faultwise_rows(faultwise_summary_df):
# #     expanded = []

# #     for _, row in faultwise_summary_df.iterrows():
# #         fault_names = _split_fault_names(row.get("fault_name", ""))

# #         if not fault_names:
# #             fault_names = ["Unknown"]

# #         for fault_name in fault_names:
# #             expanded.append({
# #                 "fault_name": fault_name,
# #                 "total_fault_instances": row.get("total_fault_instances", 0),
# #                 "fully_detected_faults": row.get("fully_detected_faults", 0),
# #                 "partially_detected_faults": row.get("partially_detected_faults", 0),
# #                 "missed_faults": row.get("missed_faults", 0),
# #                 "total_fault_tiles": row.get("total_fault_tiles", 0),
# #                 "detected_fault_tiles": row.get("detected_fault_tiles", 0),
# #                 "missed_fault_tiles": row.get("missed_fault_tiles", 0),
# #             })

# #     grouped = {}

# #     for row in expanded:
# #         fault_name = row["fault_name"]

# #         if fault_name not in grouped:
# #             grouped[fault_name] = row.copy()
# #         else:
# #             for key in [
# #                 "total_fault_instances",
# #                 "fully_detected_faults",
# #                 "partially_detected_faults",
# #                 "missed_faults",
# #                 "total_fault_tiles",
# #                 "detected_fault_tiles",
# #                 "missed_fault_tiles",
# #             ]:
# #                 grouped[fault_name][key] += row[key]

# #     final_rows = []

# #     for row in grouped.values():
# #         total_fault_tiles = row["total_fault_tiles"]
# #         detected_fault_tiles = row["detected_fault_tiles"]

# #         accuracy = (
# #             detected_fault_tiles / total_fault_tiles * 100
# #             if total_fault_tiles > 0 else 0
# #         )

# #         row["tile_detection_accuracy"] = round(accuracy, 2)
# #         final_rows.append(row)

# #     final_rows = sorted(
# #         final_rows,
# #         key=lambda x: x["tile_detection_accuracy"],
# #         reverse=True
# #     )

# #     return final_rows


# # def create_single_page_detection_pdf(
# #     batcher_summary_df,
# #     normal_summary_df,
# #     faultwise_summary_df,
# #     output_folder,
# #     batcher_id,
# #     total_images,
# # ):
# #     os.makedirs(output_folder, exist_ok=True)

# #     timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
# #     pdf_path = os.path.join(
# #         output_folder,
# #         f"detection_report_{batcher_id}_{timestamp}.pdf"
# #     )

# #     doc = SimpleDocTemplate(
# #         pdf_path,
# #         pagesize=landscape(A4),
# #         rightMargin=20,
# #         leftMargin=20,
# #         topMargin=20,
# #         bottomMargin=20,
# #     )

# #     styles = getSampleStyleSheet()
# #     story = []

# #     story.append(Paragraph(f"Detection Summary Report - Batcher {batcher_id}", styles["Title"]))
# #     story.append(Paragraph(f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles["Normal"]))

# #     normal = normal_summary_df.iloc[0].to_dict()

# #     false_positive_tiles = normal.get("normal_misclassified_as_faulty", 0)
# #     avg_fp_per_image = (
# #         false_positive_tiles / total_images
# #         if total_images > 0 else 0
# #     )

# #     story.append(
# #         Paragraph(
# #             f"Average FP per image: {round(avg_fp_per_image, 2)} "
# #             f"({false_positive_tiles} false-positive normal tiles across {total_images} images)",
# #             styles["Normal"]
# #         )
# #     )

# #     story.append(Spacer(1, 8))

# #     # -------------------------
# #     # Normal summary table
# #     # -------------------------
# #     story.append(Paragraph("Normal Tile Summary", styles["Heading2"]))

# #     normal_table_data = [
# #         [
# #             "Total Normal Tiles",
# #             "Predicted Normal",
# #             "Misclassified as Faulty",
# #             "Normal Accuracy %",
# #         ],
# #         [
# #             int(normal.get("total_normal_tiles", 0)),
# #             int(normal.get("normal_predicted_as_normal", 0)),
# #             int(normal.get("normal_misclassified_as_faulty", 0)),
# #             normal.get("normal_tile_accuracy", 0),
# #         ],
# #     ]

# #     normal_table = Table(normal_table_data, repeatRows=1)
# #     normal_table.setStyle(_table_style())
# #     story.append(normal_table)

# #     normal_remarks = (
# #         f"Remarks: Out of {int(normal.get('total_normal_tiles', 0))} actual normal tiles, "
# #         f"{int(normal.get('normal_predicted_as_normal', 0))} were correctly predicted as normal and "
# #         f"{int(normal.get('normal_misclassified_as_faulty', 0))} were misclassified as faulty."
# #     )

# #     story.append(Paragraph(normal_remarks, styles["Normal"]))
# #     story.append(Spacer(1, 8))

# #     # -------------------------
# #     # Faultwise summary table
# #     # -------------------------
# #     story.append(Paragraph("Faultwise Detection Summary", styles["Heading2"]))

# #     separate_fault_rows = _build_separate_faultwise_rows(faultwise_summary_df)

# #     fault_table_data = [[
# #         "Fault Name",
# #         "Instances",
# #         "Fully Detected",
# #         "Partially Detected",
# #         "Missed",
# #         "Fault Tiles",
# #         "Detected Tiles",
# #         "Missed Tiles",
# #         "Accuracy %",
# #     ]]

# #     total_instances = 0
# #     total_fully = 0
# #     total_partial = 0
# #     total_missed = 0
# #     total_fault_tiles = 0
# #     total_detected_tiles = 0
# #     total_missed_tiles = 0

# #     for row in separate_fault_rows:
# #         total_instances += row["total_fault_instances"]
# #         total_fully += row["fully_detected_faults"]
# #         total_partial += row["partially_detected_faults"]
# #         total_missed += row["missed_faults"]
# #         total_fault_tiles += row["total_fault_tiles"]
# #         total_detected_tiles += row["detected_fault_tiles"]
# #         total_missed_tiles += row["missed_fault_tiles"]

# #         fault_table_data.append([
# #             row["fault_name"],
# #             int(row["total_fault_instances"]),
# #             int(row["fully_detected_faults"]),
# #             int(row["partially_detected_faults"]),
# #             int(row["missed_faults"]),
# #             int(row["total_fault_tiles"]),
# #             int(row["detected_fault_tiles"]),
# #             int(row["missed_fault_tiles"]),
# #             row["tile_detection_accuracy"],
# #         ])

# #     overall_fault_accuracy = (
# #         total_detected_tiles / total_fault_tiles * 100
# #         if total_fault_tiles > 0 else 0
# #     )

# #     fault_table_data.append([
# #         "TOTAL FAULTS",
# #         int(total_instances),
# #         int(total_fully),
# #         int(total_partial),
# #         int(total_missed),
# #         int(total_fault_tiles),
# #         int(total_detected_tiles),
# #         int(total_missed_tiles),
# #         round(overall_fault_accuracy, 2),
# #     ])

# #     fault_table = Table(fault_table_data, repeatRows=1)
# #     fault_table.setStyle(_table_style(total_row_index=len(fault_table_data) - 1))
# #     story.append(fault_table)

# #     if separate_fault_rows:
# #         best_fault = separate_fault_rows[0]
# #         worst_fault = separate_fault_rows[-1]

# #         fault_remarks = (
# #             f"Remarks: Best performing fault is {best_fault['fault_name']} "
# #             f"with {best_fault['tile_detection_accuracy']}% tile accuracy. "
# #             f"Lowest performing fault is {worst_fault['fault_name']} "
# #             f"with {worst_fault['tile_detection_accuracy']}% tile accuracy. "
# #             f"Fully detected means 70% or more actual faulty tiles were detected; "
# #             f"partially detected means at least one faulty tile was detected but below 70%; "
# #             f"missed means no actual faulty tile was detected."
# #         )
# #     else:
# #         fault_remarks = "Remarks: No faulty tiles were found in this batcher."

# #     story.append(Paragraph(fault_remarks, styles["Normal"]))

# #     doc.build(story)

# #     return pdf_path


# # def _table_style(total_row_index=None):
# #     style = TableStyle([
# #         ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
# #         ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
# #         ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
# #         ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
# #         ("FONTSIZE", (0, 0), (-1, -1), 8),
# #         ("ALIGN", (0, 0), (-1, -1), "CENTER"),
# #         ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
# #         ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
# #         ("TOPPADDING", (0, 0), (-1, -1), 4),
# #     ])

# #     if total_row_index is not None:
# #         style.add("BACKGROUND", (0, total_row_index), (-1, total_row_index), colors.whitesmoke)
# #         style.add("FONTNAME", (0, total_row_index), (-1, total_row_index), "Helvetica-Bold")

# #     return style
# import os
# from datetime import datetime

# from reportlab.lib import colors
# from reportlab.lib.pagesizes import A4, landscape
# from reportlab.lib.styles import getSampleStyleSheet
# from reportlab.platypus import (
#     SimpleDocTemplate,
#     Paragraph,
#     Spacer,
#     Table,
#     TableStyle,
# )


# TRICKY_FAULT_LIST = {
#     "Loom Stop",
#     "Hard Size",
#     "Width Variation",
#     "Stain",
#     "Mech Stop",
#     "Starting Mark",
#     "Shade Reject",
#     "Compact Mark",
#     "Finger Mark",
# }


# def _split_fault_names(fault_name):
#     return [
#         f.strip()
#         for f in str(fault_name).split("|")
#         if f.strip()
#     ]


# def _build_separate_faultwise_rows(faultwise_summary_df):
#     expanded = []

#     for _, row in faultwise_summary_df.iterrows():
#         fault_names = _split_fault_names(row.get("fault_name", ""))

#         if not fault_names:
#             fault_names = ["Unknown"]

#         for fault_name in fault_names:
#             expanded.append({
#                 "fault_name": fault_name,
#                 "total_fault_instances": row.get("total_fault_instances", 0),
#                 "fully_detected_faults": row.get("fully_detected_faults", 0),
#                 "partially_detected_faults": row.get("partially_detected_faults", 0),
#                 "missed_faults": row.get("missed_faults", 0),
#                 "total_fault_tiles": row.get("total_fault_tiles", 0),
#                 "detected_fault_tiles": row.get("detected_fault_tiles", 0),
#                 "missed_fault_tiles": row.get("missed_fault_tiles", 0),
#             })

#     grouped = {}

#     for row in expanded:
#         fault_name = row["fault_name"]

#         if fault_name not in grouped:
#             grouped[fault_name] = row.copy()
#         else:
#             for key in [
#                 "total_fault_instances",
#                 "fully_detected_faults",
#                 "partially_detected_faults",
#                 "missed_faults",
#                 "total_fault_tiles",
#                 "detected_fault_tiles",
#                 "missed_fault_tiles",
#             ]:
#                 grouped[fault_name][key] += row[key]

#     final_rows = []

#     for row in grouped.values():
#         total_fault_tiles = row["total_fault_tiles"]
#         detected_fault_tiles = row["detected_fault_tiles"]
#         total_instances = row["total_fault_instances"]
#         detected_instances = row["fully_detected_faults"] + row["partially_detected_faults"]

#         tile_accuracy = (
#             detected_fault_tiles / total_fault_tiles * 100
#             if total_fault_tiles > 0 else 0
#         )

#         instance_accuracy = (
#             detected_instances / total_instances * 100
#             if total_instances > 0 else 0
#         )

#         row["tile_detection_accuracy"] = round(tile_accuracy, 2)
#         row["instance_detection_accuracy"] = round(instance_accuracy, 2)

#         final_rows.append(row)

#     final_rows = sorted(
#         final_rows,
#         key=lambda x: (x["tile_detection_accuracy"], x["instance_detection_accuracy"]),
#         reverse=True
#     )

#     return final_rows


# def _add_fault_table(story, styles, title, fault_rows):
#     story.append(Paragraph(title, styles["Heading2"]))

#     table_data = [[
#         "Fault Name",
#         "Instances",
#         "Fully",
#         "Partial",
#         "Missed",
#         "Fault Tiles",
#         "Detected Tiles",
#         "Missed Tiles",
#         "Tile Acc %",
#         "Instance Acc %",
#     ]]

#     total_instances = 0
#     total_fully = 0
#     total_partial = 0
#     total_missed = 0
#     total_fault_tiles = 0
#     total_detected_tiles = 0
#     total_missed_tiles = 0

#     for row in fault_rows:
#         table_data.append([
#             row["fault_name"],
#             int(row["total_fault_instances"]),
#             int(row["fully_detected_faults"]),
#             int(row["partially_detected_faults"]),
#             int(row["missed_faults"]),
#             int(row["total_fault_tiles"]),
#             int(row["detected_fault_tiles"]),
#             int(row["missed_fault_tiles"]),
#             row["tile_detection_accuracy"],
#             row["instance_detection_accuracy"],
#         ])

#         total_instances += row["total_fault_instances"]
#         total_fully += row["fully_detected_faults"]
#         total_partial += row["partially_detected_faults"]
#         total_missed += row["missed_faults"]
#         total_fault_tiles += row["total_fault_tiles"]
#         total_detected_tiles += row["detected_fault_tiles"]
#         total_missed_tiles += row["missed_fault_tiles"]

#     total_tile_accuracy = (
#         total_detected_tiles / total_fault_tiles * 100
#         if total_fault_tiles > 0 else 0
#     )

#     total_instance_accuracy = (
#         (total_fully + total_partial) / total_instances * 100
#         if total_instances > 0 else 0
#     )

#     table_data.append([
#         "TOTAL",
#         int(total_instances),
#         int(total_fully),
#         int(total_partial),
#         int(total_missed),
#         int(total_fault_tiles),
#         int(total_detected_tiles),
#         int(total_missed_tiles),
#         round(total_tile_accuracy, 2),
#         round(total_instance_accuracy, 2),
#     ])

#     table = Table(table_data, repeatRows=1)
#     table.setStyle(_table_style(total_row_index=len(table_data) - 1))
#     story.append(table)

#     remarks = (
#         f"Remarks: Tile accuracy is {round(total_tile_accuracy, 2)}%. "
#         f"Instance accuracy is {round(total_instance_accuracy, 2)}%, where fully detected "
#         f"and partially detected faults are counted as detected."
#     )

#     story.append(Paragraph(remarks, styles["Normal"]))
#     story.append(Spacer(1, 8))


# def create_single_page_detection_pdf(
#     batcher_summary_df,
#     normal_summary_df,
#     faultwise_summary_df,
#     output_folder,
#     batcher_id,
#     total_images,
# ):
#     os.makedirs(output_folder, exist_ok=True)

#     timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

#     pdf_path = os.path.join(
#         output_folder,
#         f"detection_report_{batcher_id}_{timestamp}.pdf"
#     )

#     doc = SimpleDocTemplate(
#         pdf_path,
#         pagesize=landscape(A4),
#         rightMargin=18,
#         leftMargin=18,
#         topMargin=18,
#         bottomMargin=18,
#     )

#     styles = getSampleStyleSheet()
#     story = []

#     story.append(
#         Paragraph(
#             f"Detection Summary Report - Batcher {batcher_id}",
#             styles["Title"]
#         )
#     )

#     story.append(
#         Paragraph(
#             f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
#             styles["Normal"]
#         )
#     )

#     normal = normal_summary_df.iloc[0].to_dict()

#     false_positive_tiles = int(normal.get("normal_misclassified_as_faulty", 0))
#     avg_fp_per_image = (
#         false_positive_tiles / total_images
#         if total_images > 0 else 0
#     )

#     story.append(
#         Paragraph(
#             f"Average false-positive tiles per image: {round(avg_fp_per_image, 2)} "
#             f"({false_positive_tiles} false-positive normal tiles across {total_images} images)",
#             styles["Normal"]
#         )
#     )

#     story.append(Spacer(1, 8))

#     story.append(Paragraph("Normal Tile Summary", styles["Heading2"]))

#     normal_table_data = [
#         [
#             "Total Normal Tiles",
#             "Predicted Normal",
#             "Misclassified as Faulty",
#             "Normal Accuracy %",
#         ],
#         [
#             int(normal.get("total_normal_tiles", 0)),
#             int(normal.get("normal_predicted_as_normal", 0)),
#             int(normal.get("normal_misclassified_as_faulty", 0)),
#             normal.get("normal_tile_accuracy", 0),
#         ],
#     ]

#     normal_table = Table(normal_table_data, repeatRows=1)
#     normal_table.setStyle(_table_style())
#     story.append(normal_table)

#     normal_remarks = (
#         f"Remarks: Out of {int(normal.get('total_normal_tiles', 0))} actual normal tiles, "
#         f"{int(normal.get('normal_predicted_as_normal', 0))} were correctly predicted as normal and "
#         f"{int(normal.get('normal_misclassified_as_faulty', 0))} were misclassified as faulty."
#     )

#     story.append(Paragraph(normal_remarks, styles["Normal"]))
#     story.append(Spacer(1, 8))

#     separate_fault_rows = _build_separate_faultwise_rows(faultwise_summary_df)

#     visible_fault_rows = [
#         row for row in separate_fault_rows
#         if row["fault_name"] not in TRICKY_FAULT_LIST
#     ]

#     tricky_fault_rows = [
#         row for row in separate_fault_rows
#         if row["fault_name"] in TRICKY_FAULT_LIST
#     ]

#     if visible_fault_rows:
#         _add_fault_table(
#             story=story,
#             styles=styles,
#             title="Visible Faultwise Detection Summary",
#             fault_rows=visible_fault_rows,
#         )

#     if tricky_fault_rows:
#         _add_fault_table(
#             story=story,
#             styles=styles,
#             title="Tricky Faultwise Detection Summary",
#             fault_rows=tricky_fault_rows,
#         )

#     if not visible_fault_rows and not tricky_fault_rows:
#         story.append(Paragraph("Faultwise Detection Summary", styles["Heading2"]))
#         story.append(Paragraph("Remarks: No faulty tiles were found in this batcher.", styles["Normal"]))

#     doc.build(story)

#     return pdf_path


# def _table_style(total_row_index=None):
#     style = TableStyle([
#         ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
#         ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
#         ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
#         ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
#         ("FONTSIZE", (0, 0), (-1, -1), 7),
#         ("ALIGN", (0, 0), (-1, -1), "CENTER"),
#         ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
#         ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
#         ("TOPPADDING", (0, 0), (-1, -1), 3),
#     ])

#     if total_row_index is not None:
#         style.add("BACKGROUND", (0, total_row_index), (-1, total_row_index), colors.whitesmoke)
#         style.add("FONTNAME", (0, total_row_index), (-1, total_row_index), "Helvetica-Bold")

#     return style
import os
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


TRICKY_FAULT_LIST = {
    "Loom Stop",
    "Hard Size",
    "Width Variation",
    "Stain",
    "Mech Stop",
    "Starting Mark",
    "Shade Reject",
    "Compact Mark",
    "Finger Mark",
}


def _split_fault_names(fault_name):
    return [
        f.strip()
        for f in str(fault_name).split("|")
        if f.strip()
    ]


def _build_separate_faultwise_rows(faultwise_summary_df):
    expanded = []

    for _, row in faultwise_summary_df.iterrows():
        fault_names = _split_fault_names(row.get("fault_name", ""))

        if not fault_names:
            fault_names = ["Unknown"]

        for fault_name in fault_names:
            expanded.append({
                "fault_name": fault_name,
                "total_fault_instances": row.get("total_fault_instances", 0),
                "fully_detected_faults": row.get("fully_detected_faults", 0),
                "partially_detected_faults": row.get("partially_detected_faults", 0),
                "missed_faults": row.get("missed_faults", 0),
                "total_fault_tiles": row.get("total_fault_tiles", 0),
                "detected_fault_tiles": row.get("detected_fault_tiles", 0),
                "missed_fault_tiles": row.get("missed_fault_tiles", 0),
            })

    grouped = {}

    for row in expanded:
        fault_name = row["fault_name"]

        if fault_name not in grouped:
            grouped[fault_name] = row.copy()
        else:
            for key in [
                "total_fault_instances",
                "fully_detected_faults",
                "partially_detected_faults",
                "missed_faults",
                "total_fault_tiles",
                "detected_fault_tiles",
                "missed_fault_tiles",
            ]:
                grouped[fault_name][key] += row[key]

    final_rows = []

    for row in grouped.values():
        total_fault_tiles = row["total_fault_tiles"]
        detected_fault_tiles = row["detected_fault_tiles"]

        total_instances = row["total_fault_instances"]

        detected_instances = (
            row["fully_detected_faults"] +
            row["partially_detected_faults"]
        )

        tile_accuracy = (
            detected_fault_tiles / total_fault_tiles * 100
            if total_fault_tiles > 0 else 0
        )

        instance_accuracy = (
            detected_instances / total_instances * 100
            if total_instances > 0 else 0
        )

        row["tile_detection_accuracy"] = round(tile_accuracy, 2)
        row["instance_detection_accuracy"] = round(instance_accuracy, 2)

        final_rows.append(row)

    final_rows = sorted(
        final_rows,
        key=lambda x: (
            x["tile_detection_accuracy"],
            x["instance_detection_accuracy"]
        ),
        reverse=True
    )

    return final_rows


def _add_fault_table(story, styles, title, fault_rows):
    story.append(Paragraph(title, styles["Heading2"]))

    table_data = [[
        "Fault Name",
        "Instances",
        "Fully",
        "Partial",
        "Missed",
        "Fault Tiles",
        "Detected Tiles",
        "Missed Tiles",
        "Tile Acc %",
        "Instance Acc %",
    ]]

    total_instances = 0
    total_fully = 0
    total_partial = 0
    total_missed = 0
    total_fault_tiles = 0
    total_detected_tiles = 0
    total_missed_tiles = 0

    for row in fault_rows:
        table_data.append([
            row["fault_name"],
            int(row["total_fault_instances"]),
            int(row["fully_detected_faults"]),
            int(row["partially_detected_faults"]),
            int(row["missed_faults"]),
            int(row["total_fault_tiles"]),
            int(row["detected_fault_tiles"]),
            int(row["missed_fault_tiles"]),
            row["tile_detection_accuracy"],
            row["instance_detection_accuracy"],
        ])

        total_instances += row["total_fault_instances"]
        total_fully += row["fully_detected_faults"]
        total_partial += row["partially_detected_faults"]
        total_missed += row["missed_faults"]

        total_fault_tiles += row["total_fault_tiles"]
        total_detected_tiles += row["detected_fault_tiles"]
        total_missed_tiles += row["missed_fault_tiles"]

    total_tile_accuracy = (
        total_detected_tiles / total_fault_tiles * 100
        if total_fault_tiles > 0 else 0
    )

    total_instance_accuracy = (
        (total_fully + total_partial) / total_instances * 100
        if total_instances > 0 else 0
    )

    table_data.append([
        "TOTAL",
        int(total_instances),
        int(total_fully),
        int(total_partial),
        int(total_missed),
        int(total_fault_tiles),
        int(total_detected_tiles),
        int(total_missed_tiles),
        round(total_tile_accuracy, 2),
        round(total_instance_accuracy, 2),
    ])

    table = Table(table_data, repeatRows=1)
    table.setStyle(_table_style(total_row_index=len(table_data) - 1))

    story.append(table)

    remarks = (
        f"Remarks: Tile accuracy is {round(total_tile_accuracy, 2)}%. "
        f"Instance accuracy is {round(total_instance_accuracy, 2)}%, "
        f"where fully detected and partially detected faults are counted as detected."
    )

    story.append(Paragraph(remarks, styles["Normal"]))
    story.append(Spacer(1, 8))


def create_single_page_detection_pdf(
    batcher_summary_df,
    normal_summary_df,
    faultwise_summary_df,
    output_folder,
    batcher_id,
    total_images,
    site_name=None,
    model_name=None,
):
    os.makedirs(output_folder, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    pdf_path = os.path.join(
        output_folder,
        f"detection_report_{batcher_id}_{timestamp}.pdf"
    )

    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=landscape(A4),
        rightMargin=18,
        leftMargin=18,
        topMargin=18,
        bottomMargin=18,
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(
        Paragraph(
            f"Detection Summary Report - Batcher {batcher_id}",
            styles["Title"]
        )
    )

    story.append(
        Paragraph(
            f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            styles["Normal"]
        )
    )

    if site_name:
        story.append(
            Paragraph(
                f"Site Name: {site_name}",
                styles["Normal"]
            )
        )

    if model_name:
        story.append(
            Paragraph(
                f"Model Name: {model_name}",
                styles["Normal"]
            )
        )

    normal = normal_summary_df.iloc[0].to_dict()

    false_positive_tiles = int(
        normal.get("normal_misclassified_as_faulty", 0)
    )

    avg_fp_per_image = (
        false_positive_tiles / total_images
        if total_images > 0 else 0
    )

    story.append(
        Paragraph(
            f"Average false-positive tiles per image: "
            f"{round(avg_fp_per_image, 2)} "
            f"({false_positive_tiles} false-positive normal tiles across "
            f"{total_images} images)",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 8))

    story.append(
        Paragraph(
            "Normal Tile Summary",
            styles["Heading2"]
        )
    )

    normal_table_data = [
        [
            "Total Normal Tiles",
            "Predicted Normal",
            "Misclassified as Faulty",
            "Normal Accuracy %",
        ],
        [
            int(normal.get("total_normal_tiles", 0)),
            int(normal.get("normal_predicted_as_normal", 0)),
            int(normal.get("normal_misclassified_as_faulty", 0)),
            normal.get("normal_tile_accuracy", 0),
        ],
    ]

    normal_table = Table(normal_table_data, repeatRows=1)
    normal_table.setStyle(_table_style())

    story.append(normal_table)

    normal_remarks = (
        f"Remarks: Out of "
        f"{int(normal.get('total_normal_tiles', 0))} actual normal tiles, "
        f"{int(normal.get('normal_predicted_as_normal', 0))} were correctly "
        f"predicted as normal and "
        f"{int(normal.get('normal_misclassified_as_faulty', 0))} "
        f"were misclassified as faulty."
    )

    story.append(
        Paragraph(
            normal_remarks,
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 8))

    separate_fault_rows = _build_separate_faultwise_rows(
        faultwise_summary_df
    )

    visible_fault_rows = [
        row for row in separate_fault_rows
        if row["fault_name"] not in TRICKY_FAULT_LIST
    ]

    tricky_fault_rows = [
        row for row in separate_fault_rows
        if row["fault_name"] in TRICKY_FAULT_LIST
    ]

    if visible_fault_rows:
        _add_fault_table(
            story=story,
            styles=styles,
            title="Visible Faultwise Detection Summary",
            fault_rows=visible_fault_rows,
        )

    if tricky_fault_rows:
        _add_fault_table(
            story=story,
            styles=styles,
            title="Tricky Faultwise Detection Summary",
            fault_rows=tricky_fault_rows,
        )

    if not visible_fault_rows and not tricky_fault_rows:
        story.append(
            Paragraph(
                "Faultwise Detection Summary",
                styles["Heading2"]
            )
        )

        story.append(
            Paragraph(
                "Remarks: No faulty tiles were found in this batcher.",
                styles["Normal"]
            )
        )

    doc.build(story)

    return pdf_path


def _table_style(total_row_index=None):
    style = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
    ])

    if total_row_index is not None:
        style.add(
            "BACKGROUND",
            (0, total_row_index),
            (-1, total_row_index),
            colors.whitesmoke
        )

        style.add(
            "FONTNAME",
            (0, total_row_index),
            (-1, total_row_index),
            "Helvetica-Bold"
        )

    return style