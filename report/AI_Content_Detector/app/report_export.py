"""Export scan analysis results to downloadable DOCX and PDF reports."""

import io
from datetime import datetime, timezone
from typing import Any, Dict

import docx
from docx.shared import Pt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


DISCLAIMER = (
    "Note: Automated AI detection outputs reflect statistical and transformer-based "
    "likelihood estimates, not verified proof of authorship. Short, edited, or "
    "formulaic texts may produce uncertain or borderline predictions."
)


def export_scan_docx(result: Dict[str, Any], filename: str = "Direct Text Input") -> bytes:
    doc = docx.Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11)

    doc.add_heading("AI Content Detection Analysis Report", level=1)
    doc.add_paragraph(f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")
    doc.add_paragraph(f"Source Input: {filename}")
    doc.add_paragraph(
        f"Prediction: {result['label']} | AI Probability: {result['ai_probability']*100:.1f}% | "
        f"Confidence: {result['confidence']*100:.1f}%"
    )
    doc.add_paragraph(f"Explanation: {result['explanation']}")

    sty = result["stylometry"]
    doc.add_heading("Document Stylometry Summary", level=2)
    doc.add_paragraph(
        f"Words: {sty['word_count']} | Sentences: {sty['sentence_count']} | "
        f"Avg Sentence Length: {sty['avg_sentence_length']} | "
        f"Burstiness (Std Dev): {sty['sentence_length_std']} | "
        f"Type-Token Ratio: {sty['type_token_ratio']}"
    )

    doc.add_heading("Sentence-Level Analysis", level=2)
    tbl = doc.add_table(rows=1, cols=4)
    tbl.style = "Table Grid"
    hdr = tbl.rows[0].cells
    hdr[0].text = "#"
    hdr[1].text = "Sentence"
    hdr[2].text = "AI Prob"
    hdr[3].text = "Label"
    for idx, s in enumerate(result.get("sentences", []), 1):
        row = tbl.add_row().cells
        row[0].text = str(idx)
        row[1].text = s["sentence"]
        row[2].text = f"{s['ai_probability']*100:.1f}%"
        row[3].text = s["label"]

    doc.add_paragraph("")
    doc.add_paragraph(DISCLAIMER)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def export_scan_pdf(result: Dict[str, Any], filename: str = "Direct Text Input") -> bytes:
    buf = io.BytesIO()
    pdf = SimpleDocTemplate(buf, pagesize=A4, leftMargin=40, rightMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("<b>AI Content Detection Analysis Report</b>", styles["Title"]),
        Spacer(1, 8),
        Paragraph(f"<b>Source Input:</b> {filename}", styles["Normal"]),
        Paragraph(
            f"<b>Prediction:</b> {result['label']} &nbsp;|&nbsp; "
            f"<b>AI Probability:</b> {result['ai_probability']*100:.1f}% &nbsp;|&nbsp; "
            f"<b>Confidence:</b> {result['confidence']*100:.1f}%",
            styles["Normal"],
        ),
        Spacer(1, 6),
        Paragraph(f"<b>Explanation:</b> {result['explanation']}", styles["Normal"]),
        Spacer(1, 10),
        Paragraph("<b>Sentence-Level Breakdown</b>", styles["Heading2"]),
    ]

    rows = [["#", "Sentence", "AI Prob", "Label"]]
    for idx, s in enumerate(result.get("sentences", []), 1):
        rows.append([str(idx), Paragraph(s["sentence"], styles["Normal"]), f"{s['ai_probability']*100:.1f}%", s["label"]])

    t = Table(rows, colWidths=[25, 330, 60, 80], repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
            ]
        )
    )
    story.append(t)
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"<i>{DISCLAIMER}</i>", styles["Normal"]))
    pdf.build(story)
    return buf.getvalue()
