import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = r"C:\Users\mbala\OneDrive\Desktop\Subject all\Ethical Hacking\Copstone project\Capstone_Report"
FIG_DIR = os.path.join(BASE_DIR, "figures")
PPTX_MEDIA = os.path.join(FIG_DIR, "pptx_media")

OUT_DOCX = os.path.join(BASE_DIR, "Capstone_Report.docx")
OUT_PDF = os.path.join(BASE_DIR, "Capstone_Report.pdf")


def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_table_borders(table, color="000000", sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_page_number_to_footer(section, fmt="decimal", start=None):
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.font.name = "Times New Roman"
    run.font.size = Pt(11)
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "separate")
    fldChar3 = OxmlElement("w:fldChar")
    fldChar3.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)

    sectPr = section._sectPr
    pgNumType = OxmlElement("w:pgNumType")
    pgNumType.set(qn("w:fmt"), fmt)
    if start is not None:
        pgNumType.set(qn("w:start"), str(start))
    sectPr.append(pgNumType)


def configure_section(section):
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.25)
    section.right_margin = Inches(1.0)


def p_body(doc, text="", bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6, space_before=0, size=12, line_spacing=1.5):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_after = Pt(space_after)
    pf.space_before = Pt(space_before)
    if text:
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
    return p


def p_bullet(doc, text, bold_prefix=""):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(4)
    if bold_prefix:
        r1 = p.add_run(bold_prefix)
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(12)
        r1.bold = True
    r2 = p.add_run(text)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(12)
    return p


def h_chapter(doc, num, title):
    p1 = p_body(doc, f"CHAPTER {num}", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, space_before=6, size=16)
    p2 = p_body(doc, title.upper(), bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, space_before=0, size=14)
    return p1, p2


def h_section(doc, text):
    return p_body(doc, text, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=6, space_before=12, size=13)


def h_subsection(doc, text):
    return p_body(doc, text, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4, space_before=8, size=12)


def add_styled_table(doc, headers, rows, col_widths=None, header_fill="D9E2F3", font_size=10.5):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)

    # Header row
    hdr_cells = table.rows[0].cells
    trPr = table.rows[0]._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    for i, h in enumerate(headers):
        cell = hdr_cells[i]
        set_cell_shading(cell, header_fill)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(h)
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        r.bold = True

    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx + 1]
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            set_cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)

    if col_widths:
        for row in table.rows:
            for idx, w in enumerate(col_widths):
                row.cells[idx].width = Inches(w)

    p_body(doc, "", space_after=6, line_spacing=1.0)
    return table


def add_figure(doc, img_path, caption, width_in=5.8):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run()
    r.add_picture(img_path, width=Inches(width_in))

    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(10)
    cp.paragraph_format.line_spacing = 1.15
    cr = cp.add_run(caption)
    cr.font.name = "Times New Roman"
    cr.font.size = Pt(10.5)
    cr.bold = True


def add_code_block(doc, code_text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="CBD5E1", sz="4")
    cell = tbl.rows[0].cells[0]
    set_cell_shading(cell, "F8FAFC")
    set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.1
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(code_text)
    r.font.name = "Consolas"
    r.font.size = Pt(9)
    p_body(doc, "", space_after=6, line_spacing=1.0)


def build_report():
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)

    # ==========================================================
    # SECTION 1: TITLE PAGE + BLANK PAGE (NO PAGE NUMBERS)
    # ==========================================================
    configure_section(doc.sections[0])

    logo_banner = os.path.join(PPTX_MEDIA, "image4.png")
    if os.path.exists(logo_banner):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_after = Pt(18)
        p_logo.add_run().add_picture(logo_banner, width=Inches(5.9))

    p_body(doc, "DETECTING ZERO-DAY MALWARE THREATS USING AI-BASED ENDPOINT SECURITY ANALYTICS", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, size=16, line_spacing=1.3)
    p_body(doc, "A CAPSTONE PROJECT REPORT", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, size=13)
    p_body(doc, "A Capstone Project Report submitted in partial fulfilment of the requirements for the Course of", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10, size=12)
    p_body(doc, "ITA1408 – Ethical Hacking", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12, size=13)
    p_body(doc, "to the award of the degree of", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10, size=12)
    p_body(doc, "BACHELOR OF TECHNOLOGY\nIN\nARTIFICIAL INTELLIGENCE AND MACHINE LEARNING", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16, size=13, line_spacing=1.3)

    p_body(doc, "Submitted by", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6, size=12)
    p_body(doc, "V. Revanth (192311327)\nY. Venkata Sai (192372170)\nM. Balamurali Krishna (192325015)", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16, size=12, line_spacing=1.4)

    p_body(doc, "Under the Supervision of", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, size=12)
    p_body(doc, "Dr. M. Buvanesvari", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18, size=12)

    p_body(doc, "SIMATS ENGINEERING\nSaveetha Institute of Medical and Technical Sciences\nChennai – 602105", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16, size=12, line_spacing=1.3)
    p_body(doc, "NOVEMBER 2026", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0, size=12)

    # Page 2: Blank page (per template)
    doc.add_page_break()
    p_body(doc, "", space_after=0)

    # ==========================================================
    # SECTION 2: FRONT MATTER (ROMAN NUMERALS)
    # ==========================================================
    sec_front = doc.add_section(docx.enum.section.WD_SECTION.NEW_PAGE)
    configure_section(sec_front)
    add_page_number_to_footer(sec_front, fmt="lowerRoman", start=2)

    # Bonafide Certificate (ii)
    p_body(doc, "SIMATS ENGINEERING", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, size=15)
    p_body(doc, "Saveetha Institute of Medical and Technical Sciences\nChennai – 602105", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18, size=12, line_spacing=1.3)
    p_body(doc, "BONAFIDE CERTIFICATE", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20, size=14)

    p_body(
        doc,
        'This is to certify that the Capstone Project entitled “Detecting Zero-Day Malware Threats using AI-Based Endpoint Security Analytics” has been carried out by V. Revanth (192311327), Y. Venkata Sai (192372170), and M. Balamurali Krishna (192325015) under the supervision of Dr. M. Buvanesvari and is submitted in partial fulfilment of the requirements for the current semester of the B.Tech Artificial Intelligence and Machine Learning program at Saveetha Institute of Medical and Technical Sciences, Chennai.',
        space_after=48,
        size=12,
        line_spacing=1.6,
    )

    cert_tbl = doc.add_table(rows=1, cols=2)
    cert_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0, c1 = cert_tbl.rows[0].cells
    c0.width = Inches(3.0)
    c1.width = Inches(3.0)
    p0 = c0.paragraphs[0]
    p0.paragraph_format.line_spacing = 1.35
    r0 = p0.add_run("COURSE COORDINATOR\n\nDr. S. Parthiban\nProfessor\nSIMATS Engineering,\nSIMATS, Chennai – 602105.")
    r0.font.name = "Times New Roman"
    r0.font.size = Pt(11)

    p1 = c1.paragraphs[0]
    p1.paragraph_format.line_spacing = 1.35
    r1 = p1.add_run("COURSE FACULTY\n\nDr. M. Buvanesvari\nProfessor, Wireless Networks\nSIMATS Engineering,\nSIMATS, Chennai – 602105.")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11)

    # Declaration (iii)
    doc.add_page_break()
    p_body(doc, "SIMATS ENGINEERING", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, size=15)
    p_body(doc, "Saveetha Institute of Medical and Technical Sciences\nChennai – 602105", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18, size=12, line_spacing=1.3)
    p_body(doc, "DECLARATION", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18, size=14)

    p_body(
        doc,
        'We, V. Revanth (192311327), Y. Venkata Sai (192372170), and M. Balamurali Krishna (192325015) of the Department of Artificial Intelligence and Machine Learning, SIMATS Engineering, Saveetha Institute of Medical and Technical Sciences, Chennai, hereby declare that the Capstone Project Work entitled “Detecting Zero-Day Malware Threats using AI-Based Endpoint Security Analytics” is the result of our own bonafide efforts. To the best of our knowledge, the work presented herein is original, accurate, and has been carried out in accordance with the principles of engineering ethics and academic integrity. All sources, references, data, and other materials used in the project have been appropriately acknowledged. We further declare that the data, results, analysis, and findings presented in this report have not been fabricated, falsified, or manipulated. We confirm that all applicable ethical, academic, institutional, and professional requirements have been duly followed throughout the planning, execution, analysis, and documentation of the project.',
        space_after=40,
        size=12,
        line_spacing=1.6,
    )
    p_body(doc, "Place: Chennai\nDate: 21-11-2026", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=36, size=12, line_spacing=1.5)
    p_body(doc, "Signature of the Students with Names", bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT, space_after=12, size=12)
    p_body(doc, "1. V. Revanth (192311327)\n2. Y. Venkata Sai (192372170)\n3. M. Balamurali Krishna (192325015)", align=WD_ALIGN_PARAGRAPH.RIGHT, space_after=0, size=11, line_spacing=1.4)

    # Individual Contribution Statement (iv)
    doc.add_page_break()
    p_body(doc, "SIMATS ENGINEERING", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, size=15)
    p_body(doc, "Saveetha Institute of Medical and Technical Sciences\nChennai – 602105", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, size=12, line_spacing=1.3)
    p_body(doc, "INDIVIDUAL CONTRIBUTION STATEMENT", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, size=14)

    add_styled_table(
        doc,
        ["Student Name / Register No.", "Specific Responsibilities", "Design & Development Contribution", "Testing & Analysis Contribution", "Report Contribution", "Approx. (%)"],
        [
            [
                "V. Revanth\n(192311327)",
                "Module 1: Behavioral Monitoring & Telemetry Feed",
                "Designed endpoint selector (PC, Laptop, Server), activity feed stream, and baseline deviation bars.",
                "Verified event generation and metric counters across Normal, Unusual, and Zero-Day scenarios.",
                "Chapter 1, Section 4.2 (Module 1), Appendix B & E.",
                "33%",
            ],
            [
                "Y. Venkata Sai\n(192372170)",
                "Module 2: Feature Extraction & Threat Scoring Model",
                "Implemented 6-feature normalization, weighted threat scoring (0–100), interactive sliders, and classification thresholds.",
                "Tested boundary conditions at thresholds 35 and 70; analyzed per-feature score sensitivity.",
                "Chapter 2, Chapter 3 (3.1–3.5), Section 4.4–4.5, Appendix A.",
                "34%",
            ],
            [
                "M. Balamurali Krishna\n(192325015)",
                "Module 3: Automated Incident Response & Integration",
                "Built policy-driven response runner (Isolate, Terminate, Quarantine, Alert, Log), incident log, and downloadable report.",
                "Executed end-to-end pipeline verification, policy gating tests, and UI integration checks.",
                "Abstract, Chapter 3 (3.6–3.7), Chapter 4 (4.3, 4.6–4.8), Chapter 5, Appendices C–J.",
                "33%",
            ],
            ["Total", "", "", "", "", "100%"],
        ],
        col_widths=[1.15, 1.05, 1.25, 1.15, 0.9, 0.52],
        font_size=9.5,
    )

    # Abstract (v)
    doc.add_page_break()
    p_body(doc, "ABSTRACT", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16, size=14)
    p_body(
        doc,
        "Traditional endpoint antivirus products depend heavily on static file hashes and known malware signatures. While effective against cataloged threats, signature-based engines fail to detect zero-day malware, which are newly authored payloads that exploit unknown vulnerabilities or change their binary structure on every build. Organizations and end users face rapid system compromise, unauthorized persistence, and data exfiltration before security vendors can publish updated signature definitions.",
        space_after=10,
        size=12,
    )
    p_body(
        doc,
        "This project presents an AI-based endpoint security analytics prototype designed to detect and contain zero-day malware through runtime behavioral analysis rather than static signatures. The system is structured as a three-stage pipeline(Watch, Decide, Act)corresponding to Behavioral Monitoring (Module 1), Malware Detection (Module 2), and Automated Incident Response (Module 3). Module 1 continuously tracks six core endpoint telemetry signals across PC, Laptop, and Server profiles: processes spawned, file modifications, registry writes, network connections, unknown external hosts contacted, and CPU utilization. Module 2 normalizes these telemetry counts against normal operating baselines, computes a weighted composite threat score from 0 to 100, and classifies activity as Normal (0–34), Suspicious (35–69), or Malicious (70–100). Module 3 enforces a policy-driven response: suspicious events trigger administrator alerts and threat logging while keeping the host under watch, whereas malicious events trigger automated endpoint isolation, process termination, file quarantine, notification, and downloadable incident report generation.",
        space_after=10,
        size=12,
    )
    p_body(
        doc,
        "Experimental evaluation across three representative workload profiles demonstrates clear separation between benign and malicious behavior: a normal office workload scores 3.6/100 (Normal), an unsigned helper utility exhibiting anomalous file and network activity scores 37.5/100 (Suspicious), and a simulated zero-day payload spawning encoded PowerShell and performing rapid file encryption/exfiltration scores 83.2/100 (Malicious). Interactive feature sensitivity testing confirms predictable threshold transitions without altering source code. The prototype validates that lightweight behavioral scoring coupled with tiered automated containment provides an effective, interpretable framework for endpoint zero-day defense.",
        space_after=14,
        size=12,
    )
    p_body(doc, "Keywords: Zero-Day Malware, Endpoint Detection and Response, Behavioral Analytics, Threat Scoring, Automated Incident Response.", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=0, size=11.5)

    # Table of Contents (vi)
    doc.add_page_break()
    p_body(doc, "TABLE OF CONTENTS", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, size=14)
    add_styled_table(
        doc,
        ["Sl. No", "Title", "Page No."],
        [
            ["i", "BONAFIDE CERTIFICATE", "ii"],
            ["ii", "DECLARATION BY THE CANDIDATES", "iii"],
            ["iii", "INDIVIDUAL CONTRIBUTION STATEMENT", "iv"],
            ["iv", "ABSTRACT", "v"],
            ["v", "TABLE OF CONTENTS", "vii"],
            ["vi", "LIST OF FIGURES", "viii"],
            ["vii", "LIST OF TABLES", "ix"],
            ["viii", "LIST OF ABBREVIATIONS / SYMBOLS", "x"],
            ["1", "CHAPTER 1: Introduction and Engineering Problem", "1"],
            ["2", "CHAPTER 2: Literature Review and Existing Solutions", "4"],
            ["3", "CHAPTER 3: Engineering Design & Trade-offs, Sustainability, Ethics, Safety, Risk & Security", "6"],
            ["4", "CHAPTER 4: Implementation, Testing & Results, Project Management", "11"],
            ["5", "CHAPTER 5: Conclusion, Future Work and Reflection", "17"],
            ["", "References", "19"],
            ["", "Appendices (A – J)", "20"],
            ["", "Capstone Project Outcome Mapping Sheet", "23"],
        ],
        col_widths=[0.7, 4.4, 0.9],
        font_size=10.5,
    )

    # List of Figures (vii)
    doc.add_page_break()
    p_body(doc, "LIST OF FIGURES", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, size=14)
    add_styled_table(
        doc,
        ["Figure No.", "Figure Name", "Chapter / Section"],
        [
            ["Fig. 3.1", "AI-Based Endpoint Security Analytics System Architecture", "Chapter 3 (3.5)"],
            ["Fig. 4.1", "Module 1 – Behavioral Monitoring Interface (Unusual Activity Scenario)", "Chapter 4 (4.2)"],
            ["Fig. 4.2", "Module 2 – AI-Based Malware Detection & Feature Sensitivity Sliders", "Chapter 4 (4.2)"],
            ["Fig. 4.3", "Module 3 – Automated Incident Response & Threat Log Output", "Chapter 4 (4.2)"],
            ["Fig. 4.4", "Scenario Threat Score Breakdown & Feature Weight Allocation", "Chapter 4 (4.4)"],
            ["Fig. 4.5", "12-Week Capstone Project Execution Gantt Chart", "Chapter 4 (4.8)"],
        ],
        col_widths=[1.0, 3.8, 1.2],
        font_size=10.5,
    )

    # List of Tables (viii)
    doc.add_page_break()
    p_body(doc, "LIST OF TABLES", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, size=14)
    add_styled_table(
        doc,
        ["Table No.", "Table Name", "Chapter / Section"],
        [
            ["Table 2.1", "Comparative Analysis of Existing Zero-Day Detection Approaches", "Chapter 2 (2.3)"],
            ["Table 3.1", "Stakeholder / User Requirements", "Chapter 3 (3.1)"],
            ["Table 3.2", "Functional and Non-Functional Requirements", "Chapter 3 (3.1)"],
            ["Table 3.3", "Applicable Standards and Engineering Constraints", "Chapter 3 (3.2)"],
            ["Table 3.4", "Design Specifications and Parameter Targets", "Chapter 3 (3.3)"],
            ["Table 3.5", "Weighted Evaluation Matrix for Alternative Architectures", "Chapter 3 (3.4)"],
            ["Table 3.6", "Engineering Trade-off Analysis", "Chapter 3 (3.6)"],
            ["Table 3.7", "Sustainability, Ethics, Health & Safety, and Security Assessment", "Chapter 3 (3.7)"],
            ["Table 3.8", "Project Risk Register and Mitigation Plan", "Chapter 3 (3.7)"],
            ["Table 4.1", "Development Tools, Software, and Technologies Used", "Chapter 4 (4.2)"],
            ["Table 4.2", "System Test Plan and Acceptance Criteria", "Chapter 4 (4.3)"],
            ["Table 4.3", "Verification Results (Required vs. Achieved Values)", "Chapter 4 (4.3)"],
            ["Table 4.4", "Achievement of Project Objectives", "Chapter 4 (4.6)"],
            ["Table 4.5", "Student Roles and Actual Contributions", "Chapter 4 (4.8)"],
            ["Table 4.6", "Project Budget Summary (Estimated vs. Actual Cost)", "Chapter 4 (4.8)"],
        ],
        col_widths=[1.0, 3.8, 1.2],
        font_size=10.0,
    )

    # List of Abbreviations (ix)
    doc.add_page_break()
    p_body(doc, "LIST OF ABBREVIATIONS / SYMBOLS", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, size=14)
    add_styled_table(
        doc,
        ["Symbol / Acronym", "Description", "Unit"],
        [
            ["AI", "Artificial Intelligence", "—"],
            ["ML", "Machine Learning", "—"],
            ["EDR", "Endpoint Detection and Response", "—"],
            ["HKCU", "HKEY_CURRENT_USER (Windows Registry Hive)", "—"],
            ["CPU", "Central Processing Unit", "%"],
            ["UI", "User Interface", "—"],
            ["S", "Composite Behavioral Threat Score", "Points (0–100)"],
            ["b_i", "Normal Baseline Value for Feature i", "Count / %"],
            ["c_i", "Abnormal Saturation Cap for Feature i", "Count / %"],
            ["w_i", "Assigned Weight for Feature i", "Points"],
            ["d_i", "Normalized Deviation Ratio for Feature i", "Dimensionless (0–1)"],
        ],
        col_widths=[1.3, 3.5, 1.2],
        font_size=10.5,
    )

    # ==========================================================
    # SECTION 3: MAIN CHAPTERS (ARABIC NUMERALS STARTING AT 1)
    # ==========================================================
    sec_main = doc.add_section(docx.enum.section.WD_SECTION.NEW_PAGE)
    configure_section(sec_main)
    add_page_number_to_footer(sec_main, fmt="decimal", start=1)

    # ---------------- CHAPTER 1 ----------------
    h_chapter(doc, 1, "Introduction and Engineering Problem")

    h_section(doc, "1.1 Background")
    p_body(doc, "Modern enterprise and academic computing environments rely on distributed endpoints(desktops, laptops, and servers)connected to cloud services and internal networks. As software ecosystems grow more complex, attackers increasingly target previously undisclosed vulnerabilities using zero-day malware. Unlike known malware families that share static file hashes or recognizable byte sequences, zero-day threats have no prior entry in antivirus signature databases at the time of initial execution.")
    p_body(doc, "Endpoint Detection and Response (EDR) systems address this limitation by shifting focus from what a file looks like on disk to how a process behaves at runtime. Behavioral analytics observes process creation trees, file-system modification rates, registry persistence writes, outbound network connections, and processor utilization to flag malicious intent early in the attack lifecycle.")

    h_section(doc, "1.2 Need for the Project")
    p_bullet(doc, "Signature-based antivirus tools require vendor analysis and definition updates after an outbreak occurs, leaving endpoints exposed during the critical zero-day window.", bold_prefix="Signature Blind Spot: ")
    p_bullet(doc, "Individual users, university labs, and small-to-medium organizations often lack expensive enterprise EDR licenses and dedicated Security Operations Center (SOC) analysts.", bold_prefix="Affected Stakeholders: ")
    p_bullet(doc, "Existing heuristic tools frequently operate as black boxes or generate high false-positive alerts without showing administrators which specific behavioral metrics triggered the alarm.", bold_prefix="Existing Limitations: ")
    p_bullet(doc, "Combining transparent feature-level behavioral scoring with tiered automated containment demonstrates how ethical hacking and defensive analytics can stop unknown threats before data exfiltration or ransomware encryption completes.", bold_prefix="Engineering Significance: ")

    h_section(doc, "1.3 Problem Statement")
    p_body(doc, "Conventional signature-based endpoint protection cannot detect zero-day malware because no prior hash or byte pattern exists for newly crafted payloads. At the same time, purely aggressive anomaly blockers risk disrupting legitimate administrative or office applications when benign spikes occur. The engineering problem is to design and implement a real-time, interpretable endpoint security analytics pipeline that monitors multi-domain system telemetry, quantifies behavioral deviation into a bounded threat score under realistic false-positive constraints, and executes proportionate automated incident response actions.")

    h_section(doc, "1.4 Project Aim")
    p_body(doc, "To design and build an interactive AI-based endpoint security analytics system that monitors endpoint behavior, detects zero-day malware using weighted behavioral scoring, and automates tiered incident response.")

    h_section(doc, "1.5 Project Objectives")
    p_bullet(doc, "To design a three-module endpoint security pipeline integrating Behavioral Monitoring, Malware Detection, and Incident Response.")
    p_bullet(doc, "To monitor six core runtime telemetry indicators across PC, Laptop, and Server endpoint profiles.")
    p_bullet(doc, "To implement a normalized feature extraction and weighted threat scoring model (0–100 scale) classifying activity into Normal, Suspicious, and Malicious tiers.")
    p_bullet(doc, "To implement automated policy-driven incident response actions (endpoint isolation, process termination, file quarantine, admin alerting, and threat logging).")
    p_bullet(doc, "To test and validate the system against Normal, Unusual, and Zero-Day Malware scenarios, verifying classification accuracy and response behavior.")

    h_section(doc, "1.6 Scope")
    p_bullet(doc, "Client-side web application implementing Module 1 (Behavioral Monitoring), Module 2 (Malware Detection with interactive feature sliders), and Module 3 (Incident Response with timestamped logs and downloadable incident reports).", bold_prefix="Included: ")
    p_bullet(doc, "Kernel-level Windows driver hooking, live packet capture, execution of actual malware binaries, and external cloud database storage.", bold_prefix="Excluded: ")
    p_bullet(doc, "Telemetry streams are simulated using realistic behavioral event sequences and baseline thresholds representative of Windows endpoint activity.", bold_prefix="Assumptions: ")
    p_bullet(doc, "All tests run safely within a browser sandbox using synthetic IP ranges (RFC 5737 documentation blocks such as 198.51.100.x and 203.0.113.x) and non-destructive local state.", bold_prefix="Boundary Conditions: ")

    h_section(doc, "1.7 Expected Engineering Outcome")
    p_body(doc, "The expected outcome is a working, modular web-based prototype (ITA1408 Capstone Demo) demonstrating end-to-end Watch–Decide–Act endpoint security analytics, supported by verified scenario test metrics and downloadable incident documentation.")

    # ---------------- CHAPTER 2 ----------------
    doc.add_page_break()
    h_chapter(doc, 2, "Literature Review and Existing Solutions")

    h_section(doc, "2.1 Review Method")
    p_body(doc, "Relevant peer-reviewed literature from 2021 to 2024 was surveyed across IEEE Xplore, ACM Digital Library, and ScienceDirect using search terms including “zero-day malware detection,” “behavioral endpoint detection and response,” and “machine learning endpoint security.” Selection prioritized papers addressing runtime behavioral features, false-positive trade-offs, and practical deployment constraints.")

    h_section(doc, "2.2 Review of Existing Work")
    p_body(doc, "Alhaidari [1] proposed ZeVigilante, combining machine learning classifiers with dynamic sandboxing to identify zero-day malware before host execution. While sandboxing captures rich API-call traces, executing every unknown binary in an isolated VM introduces noticeable latency.")
    p_body(doc, "Guo [2] surveyed machine-learning-based zero-day attack detection frameworks, highlighting key operational challenges including concept drift, class imbalance, and the difficulty of interpreting deep neural network decisions during live incident triage.")
    p_body(doc, "Maniriho et al. [3] reviewed deep learning models for desktop and mobile malware detection, noting strong accuracy on large datasets alongside high memory and compute overhead that limits deployment on resource-constrained endpoints.")
    p_body(doc, "A 2024 systematic review in IEEE Access [4] examined AI-based zero-day detection across network and host layers, concluding that combining behavioral feature engineering with automated response playbooks remains an active engineering gap for lightweight endpoint tools.")

    h_section(doc, "2.3 Comparative Analysis")
    add_styled_table(
        doc,
        ["Existing Approach", "Advantages", "Limitations", "Relevance to Proposed Work"],
        [
            [
                "Deep Learning Behavioral Analysis (2024) [3], [4]",
                "High detection accuracy on complex, previously unseen malware families.",
                "Requires large labeled training datasets and high CPU/GPU resources.",
                "Motivates lightweight, normalized scoring suitable for standard endpoints.",
            ],
            [
                "AI-Based EDR Frameworks (2023) [2]",
                "Real-time endpoint monitoring paired with automated threat response.",
                "Can generate false positives on legitimate tools with unusual spikes.",
                "Guides our 3-tier classification (Normal / Suspicious / Malicious) to avoid unnecessary lockouts.",
            ],
            [
                "ML Behavior-Based Detection (2022) [1]",
                "Detects runtime behavioral anomalies independent of file signatures.",
                "Accuracy depends heavily on behavioral feature selection and baseline tuning.",
                "Informs our 6-feature telemetry vector (processes, files, registry, network, unknown hosts, CPU).",
            ],
            [
                "ML Survey Studies for Zero-Day Malware (2021–2023) [2]",
                "Identifies effective feature families and evaluation benchmarks.",
                "Conceptual surveys lack an integrated, interactive detection-to-response pipeline.",
                "Establishes the need for an end-to-end Watch–Decide–Act prototype.",
            ],
        ],
        col_widths=[1.35, 1.45, 1.55, 1.65],
        font_size=9.5,
    )

    h_section(doc, "2.4 Research / Engineering Gap")
    p_body(doc, "Existing academic prototypes frequently stop at offline classification accuracy without connecting detection scores to proportionate incident response actions. Conversely, commercial EDR platforms obscure how individual behavioral metrics contribute to an alert, making it difficult for students and junior analysts to understand or tune false-positive boundaries.")

    h_section(doc, "2.5 Proposed Contribution")
    p_body(doc, "Our project addresses this gap by implementing an end-to-end, transparent three-module pipeline: (1) real-time behavioral telemetry collection with visual baseline comparison, (2) an interpretable 6-feature weighted scoring engine with interactive sensitivity sliders, and (3) a policy-enforced incident response module that differentiates between Watch-only (Suspicious) and Full-Containment (Malicious) actions.")

    # ---------------- CHAPTER 3 ----------------
    doc.add_page_break()
    h_chapter(doc, 3, "Engineering Design & Trade-offs, Sustainability, Ethics, Safety, Risk & Security")

    h_section(doc, "3.1 Requirements")
    h_subsection(doc, "Stakeholder / User Requirements")
    add_styled_table(
        doc,
        ["Stakeholder", "Requirement"],
        [
            ["Endpoint User", "Minimal disruption during normal office workloads; no false lockouts on benign activity."],
            ["System Administrator / SOC Analyst", "Clear visibility into which behavioral metrics triggered an alert, plus timestamped incident logs."],
            ["Course Assessor / Researcher", "Safe, reproducible demonstration of zero-day detection logic without executing live malware."],
        ],
        col_widths=[1.8, 4.2],
    )

    h_subsection(doc, "Functional & Non-Functional Requirements")
    add_styled_table(
        doc,
        ["Requirement", "Type", "Measurable Target"],
        [
            ["Monitor process, file, registry, network, unknown host, and CPU telemetry", "Functional", "6 behavioral metrics captured per run"],
            ["Classify endpoint activity into Normal, Suspicious, or Malicious", "Functional", "Thresholds: <35, 35–69, ≥70 out of 100"],
            ["Execute automated containment only for Malicious classifications", "Functional", "5/5 actions for Malicious; 2/5 for Suspicious"],
            ["Generate downloadable incident report after response", "Functional", "Plain-text report (.txt) with timestamped log"],
            ["Responsive UI rendering and scoring latency", "Non-Functional", "Score recalculation < 50 ms on slider input"],
            ["Zero-risk execution environment", "Non-Functional", "100% client-side sandboxed simulation"],
        ],
        col_widths=[2.6, 1.3, 2.1],
    )

    h_section(doc, "3.2 Constraints & Applicable Standards")
    add_styled_table(
        doc,
        ["Standard / Code", "Requirement", "How Applied in This Project"],
        [
            ["NIST SP 800-83 Rev. 1 (Malware Incident Prevention & Handling)", "Structured detection, containment, eradication, and post-incident logging.", "Module 3 implements tiered containment (Isolate, Terminate, Quarantine) and persistent incident reporting."],
            ["NIST SP 800-61 Rev. 2 (Computer Security Incident Handling Guide)", "Standardized incident classification, alerting, and evidence documentation.", "Alerts receive unique IDs (ALT-001) and structured incident reports (INC-001) with timestamps."],
            ["RFC 5737 (IPv4 Address Blocks Reserved for Documentation)", "Use non-routable documentation IPs in examples and tests.", "Simulated unknown C2 hosts use 198.51.100.x and 203.0.113.x rather than live external IPs."],
            ["W3C HTML5 / ECMAScript (ES6+) Web Standards", "Portable, dependency-free browser execution.", "Built using vanilla HTML5, CSS3, and ES6+ JavaScript without external runtime dependencies."],
        ],
        col_widths=[1.7, 2.0, 2.3],
        font_size=9.5,
    )

    h_section(doc, "3.3 Design Specifications")
    add_styled_table(
        doc,
        ["Parameter", "Target / Requirement", "Unit", "Priority"],
        [
            ["Processes Spawned (base / cap / weight)", "3 / 12 / 15", "Count / Points", "High"],
            ["File Modifications (base / cap / weight)", "5 / 100 / 25", "Count / Points", "Critical"],
            ["Registry Changes (base / cap / weight)", "1 / 20 / 20", "Count / Points", "High"],
            ["Network Connections (base / cap / weight)", "2 / 20 / 10", "Count / Points", "Medium"],
            ["Unknown Hosts Contacted (base / cap / weight)", "0 / 5 / 20", "Count / Points", "Critical"],
            ["CPU Usage (base / cap / weight)", "20 / 90 / 10", "% / Points", "Medium"],
            ["Suspicious / Malicious Cutoffs", "35 / 70", "Points (0–100)", "Critical"],
        ],
        col_widths=[2.3, 1.5, 1.2, 1.0],
    )

    h_section(doc, "3.4 Alternative Solutions & Evaluation")
    p_body(doc, "Alternative 1 (Static Signature Matching): Checks file hashes (MD5/SHA-256) against a local signature list. It is fast and has near-zero false positives on known files, but completely fails on zero-day or polymorphic malware.")
    p_body(doc, "Alternative 2 (Heavy Deep Learning Backend): Sends raw system logs to a Python/TensorFlow server for sequence classification. It offers high accuracy on large datasets, but requires GPU/server infrastructure, network round-trips, and lacks transparent feature attribution.")
    p_body(doc, "Alternative 3 (Client-Side Weighted Behavioral Scoring + Policy Engine): Normalizes six runtime telemetry metrics against baselines in the browser and applies tiered incident response rules. It runs with zero server overhead, exposes exact per-feature contributions, and safely demonstrates end-to-end EDR logic.")

    add_styled_table(
        doc,
        ["Criterion", "Weight", "Alternative 1 (Signature)", "Alternative 2 (Deep Learning)", "Alternative 3 (Selected)"],
        [
            ["Performance (Zero-Day Detection)", "30%", "1 (Fails zero-day)", "5 (High)", "4 (Strong)"],
            ["Cost & Infrastructure", "20%", "5 (Low)", "2 (Server/GPU)", "5 (Zero-cost)"],
            ["Safety & Sandboxability", "20%", "4", "3", "5 (100% safe)"],
            ["Sustainability (Compute Efficiency)", "15%", "5", "2", "5 (Minimal CPU)"],
            ["Reliability & Explainability", "15%", "4", "2 (Black box)", "5 (Transparent)"],
            ["Weighted Score (out of 5.0)", "100%", "3.45", "3.10", "4.70"],
        ],
        col_widths=[1.8, 0.7, 1.15, 1.15, 1.2],
        font_size=9.5,
    )

    h_section(doc, "3.5 Selected Design & Detailed Design")
    p_body(doc, "Alternative 3 achieved the highest weighted score (4.70/5.0) due to its zero-infrastructure footprint, complete explainability, and safe sandboxed execution. Figure 3.1 illustrates the end-to-end system architecture.")

    arch_img = os.path.join(PPTX_MEDIA, "image3.png")
    if os.path.exists(arch_img):
        add_figure(doc, arch_img, "Fig. 3.1: AI-Based Endpoint Security Analytics System Architecture", width_in=5.9)

    h_subsection(doc, "Key Engineering Calculations")
    p_body(doc, "For each behavioral feature i with observed value x_i, normal baseline b_i, saturation cap c_i, and weight w_i (where sum of weights = 100), the normalized deviation d_i and composite threat score S are computed as:")
    p_body(doc, "d_i = clamp((x_i - b_i) / (c_i - b_i), 0, 1)      and      S = round(10 * sum(d_i * w_i)) / 10", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8, size=11)
    p_body(doc, "Classification is determined by: Normal if S < 35; Suspicious if 35 ≤ S < 70; Malicious if S ≥ 70. Detailed per-scenario calculations are provided in Appendix A.")

    h_subsection(doc, "Systems Approach")
    p_body(doc, "The three modules communicate through a shared client-side state object (state.data, state.result, and state.response). Module 1 packages raw event logs and the 6-feature metric vector for Module 2; Module 2 computes the threat score and forwards an alert package (ALT-001) to Module 3; Module 3 reads the classification label to gate containment actions and generate the final incident log.")

    h_section(doc, "3.6 Trade-off Analysis")
    add_styled_table(
        doc,
        ["Design Decision", "Alternative Considered", "Benefit", "Disadvantage", "Final Decision & Justification"],
        [
            [
                "Client-side JS simulation vs. Live kernel agent",
                "Python/C++ Windows ETW agent",
                "Zero risk of crashing host OS; runs on any browser.",
                "Cannot intercept real OS syscalls.",
                "Selected JS simulation for safe academic verification.",
            ],
            [
                "Weighted linear scoring vs. Neural network",
                "MLP / LSTM classifier",
                "100% interpretable; instant slider feedback.",
                "Cannot learn non-linear feature interactions.",
                "Selected weighted scoring for transparency and explainability.",
            ],
            [
                "3-tier classification vs. Binary (Safe/Malware)",
                "Binary threshold at 50",
                "Prevents isolating hosts on moderate anomalies.",
                "Requires admin review for Suspicious tier.",
                "Selected 3-tier policy to balance security and availability.",
            ],
        ],
        col_widths=[1.15, 1.1, 1.2, 1.15, 1.4],
        font_size=9.0,
    )

    h_section(doc, "3.7 Sustainability, Ethics, Safety, Risk & Security")
    add_styled_table(
        doc,
        ["Domain", "Consideration", "Evidence Evaluated", "Impact on Final Decision"],
        [
            [
                "Sustainability",
                "Computational energy footprint of continuous endpoint monitoring.",
                "Lightweight arithmetic scoring (<1 ms) vs. continuous deep-learning inference.",
                "Adopted bounded linear normalization to minimize endpoint CPU and battery drain.",
            ],
            [
                "Ethics",
                "User privacy during behavioral monitoring and ethical hacking testing.",
                "Telemetry tracks aggregate counts and process names rather than personal file contents.",
                "Excluded file-content inspection; used synthetic user paths (C:\\Users\\Student).",
            ],
            [
                "Health & Safety",
                "Preventing accidental host damage during malware testing.",
                "Running live zero-day payloads on college lab PCs risks network-wide infection.",
                "Isolated all malware scenarios into deterministic, non-destructive simulated feeds.",
            ],
            [
                "Security",
                "Resilience against false-positive denial-of-service (self-isolation).",
                "Unusual activity (updater_helper.exe) scored 37.5, below the 70 containment cutoff.",
                "Enforced policy gating so only Malicious (≥70) triggers network isolation.",
            ],
        ],
        col_widths=[1.0, 1.5, 1.75, 1.75],
        font_size=9.5,
    )

    p_body(doc, "Risk Register", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, size=11)
    add_styled_table(
        doc,
        ["Risk", "Likelihood", "Severity", "Risk Level", "Mitigation", "Residual Risk"],
        [
            ["False-positive isolation of legitimate updater", "Medium", "High", "Medium", "Set containment cutoff at 70; route 35–69 to Watch-only.", "Low"],
            ["Threshold evasion by low-and-slow malware", "Medium", "High", "Medium", "Assign high weight (20 pts) to unknown hosts & registry writes.", "Low–Medium"],
            ["Browser state loss on page refresh", "Low", "Low", "Low", "Provide 1-click sample alert loader in Module 3.", "Low"],
        ],
        col_widths=[1.4, 0.75, 0.7, 0.8, 1.65, 0.7],
        font_size=9.0,
    )

    # ---------------- CHAPTER 4 ----------------
    doc.add_page_break()
    h_chapter(doc, 4, "Implementation, Testing & Results, Project Management")

    h_section(doc, "4.1 Development Approach & Resources")
    p_body(doc, "The system was built using an iterative, module-by-module development approach where each stage of the Watch–Decide–Act pipeline was implemented and verified before integration. The application uses vanilla HTML5 (index (1).html), CSS3 (style (1).css), and ES6+ JavaScript (script.js) with zero external libraries, operating on structured scenario datasets representing Normal, Unusual, and Zero-Day Malware workloads.")

    h_section(doc, "4.2 Hardware / Software Implementation & Modern Tools Used")
    h_subsection(doc, "Software Architecture Implementation")
    p_body(doc, "Module 1 (Behavioral Monitoring) renders endpoint selection controls (PC, Laptop, Server), streams timestamped process, file, registry, and network events into a live activity feed, and plots current metrics against normal baseline markers. Module 2 (Malware Detection) executes a 5-step visual pipeline (Receive & preprocess, Extract features, AI/ML analysis, Classify activity, Generate alert) and provides six interactive range sliders so users can test how feature changes affect the threat score in real time. Module 3 (Incident Response) applies automated containment rules based on the received classification, logs every action with timestamps, updates endpoint status (Online, Online – under watch, or ISOLATED), and exports a .txt incident report.")

    add_styled_table(
        doc,
        ["Tool / Software / Equipment", "Purpose", "Stage Used"],
        [
            ["HTML5 / CSS3", "Responsive 3-module UI layout, status chips, and threat meter styling.", "UI Design & Frontend Build"],
            ["JavaScript (ES6+)", "Telemetry simulation, scoreOf() scoring engine, and runResponse() policy runner.", "Core Logic & Integration"],
            ["Visual Studio Code", "Code editing, syntax checking, and local browser testing.", "Development & Debugging"],
            ["Google Chrome DevTools", "DOM inspection, console verification, and UI screenshot capture.", "Testing & Verification"],
            ["Python (Matplotlib / python-docx)", "Results plotting, Gantt chart generation, and report compilation.", "Analysis & Documentation"],
        ],
        col_widths=[1.8, 2.7, 1.5],
        font_size=10.0,
    )

    for img_name, cap in [
        ("image5.png", "Fig. 4.1: Module 1 – Behavioral Monitoring Interface (Unusual Activity Scenario)"),
        ("image6.png", "Fig. 4.2: Module 2 – AI-Based Malware Detection & Feature Sensitivity Sliders"),
        ("image7.png", "Fig. 4.3: Module 3 – Automated Incident Response & Threat Log Output"),
    ]:
        p_img = os.path.join(PPTX_MEDIA, img_name)
        if os.path.exists(p_img):
            add_figure(doc, p_img, cap, width_in=5.7)

    h_section(doc, "4.3 Test Plan & Verification")
    p_body(doc, "Testing was structured around three scenario profiles and boundary-value slider checks prior to collecting final results.")

    add_styled_table(
        doc,
        ["Requirement", "Test Method", "Acceptance Criterion"],
        [
            ["Scenario telemetry streaming", "Run Module 1 for Normal, Unusual, and Zero-Day scenarios.", "All events stream and counters match scenario metric totals."],
            ["Threat score accuracy", "Run Module 2 and compare UI score against analytical scoreOf(m).", "Exact match to 1 decimal place and correct tier label."],
            ["Policy-gated response", "Run Module 3 under Suspicious (37.5) and Malicious (83.2) alerts.", "Suspicious skips containment (2/5 done); Malicious executes all 5/5."],
            ["Incident report export", "Click Download Incident Report in Module 3.", "Downloads valid .txt file containing Alert ID, score, and action log."],
        ],
        col_widths=[1.7, 2.2, 2.1],
        font_size=9.5,
    )

    add_styled_table(
        doc,
        ["Specification / Test Case", "Required Value", "Achieved Value", "Status"],
        [
            ["Normal Activity Score & Class", "< 35.0 (Normal)", "3.6 (Normal)", "Pass"],
            ["Unusual Activity Score & Class", "35.0 – 69.9 (Suspicious)", "37.5 (Suspicious)", "Pass"],
            ["Zero-Day Malware Score & Class", "≥ 70.0 (Malicious)", "83.2 (Malicious)", "Pass"],
            ["Suspicious Policy Containment", "Isolate/Terminate/Quarantine Skipped", "3 Skipped, 2 Done (Watch)", "Pass"],
            ["Malicious Policy Containment", "All 5 Response Actions Executed", "5/5 Done (ISOLATED)", "Pass"],
        ],
        col_widths=[2.1, 1.55, 1.55, 0.8],
        font_size=9.5,
    )

    h_section(doc, "4.4 Results")
    res_img = os.path.join(FIG_DIR, "fig_4_4_results_metrics.png")
    if os.path.exists(res_img):
        add_figure(doc, res_img, "Fig. 4.4: Scenario Threat Score Breakdown & Feature Weight Allocation", width_in=5.9)

    h_section(doc, "4.5 Data Analysis & Engineering Judgment")
    p_body(doc, "As shown in Fig. 4.4, the weighted scoring model produces wide separation between the three operational tiers: Normal activity (3.6) sits 31.4 points below the Suspicious cutoff, Unusual activity (37.5) sits just inside the Suspicious band, and Zero-Day malware (83.2) exceeds the Malicious cutoff by 13.2 points.")
    p_body(doc, "In the Unusual activity scenario (updater_helper.exe), file modifications (+9.2 pts) and unknown host connections (+8.0 pts) were the largest contributors, pushing the score to 37.5. Because the score remained below 70, Module 3 kept the PC online under watch rather than disconnecting it, which confirms that the two-threshold design avoids locking out users on borderline anomalies. In the Zero-Day scenario (invoice_viewer.exe), rapid modification of 85 files (+21.1 pts), 4 unknown hosts (+16.0 pts), and 16 registry writes (+15.8 pts) drove the score to 83.2, triggering immediate isolation.")

    h_section(doc, "4.6 Comparison with Existing Solutions & Achievement of Objectives")
    add_styled_table(
        doc,
        ["Objective", "Evidence", "Achievement"],
        [
            ["Design 3-module endpoint security pipeline", "Working Watch–Decide–Act web app across 3 tabs.", "Fully Achieved"],
            ["Monitor 6 runtime behavioral metrics", "Module 1 tracks processes, files, registry, network, unknown hosts, CPU.", "Fully Achieved"],
            ["Implement weighted threat scoring (0–100)", "scoreOf() and interactive sliders verified across 3 scenarios.", "Fully Achieved"],
            ["Automate tiered incident response", "Module 3 executes 5/5 actions for Malicious and 2/5 for Suspicious.", "Fully Achieved"],
            ["Validate against real-world OS kernel telemetry", "Evaluated on simulated sample data rather than live Windows ETW.", "Partially Achieved"],
        ],
        col_widths=[2.2, 2.5, 1.3],
        font_size=9.5,
    )

    h_section(doc, "4.7 Strengths & Limitations")
    p_body(doc, "Strengths:", bold=True, space_after=4)
    p_bullet(doc, "Transparent, explainable scoring where every point contribution is visible to the analyst.")
    p_bullet(doc, "Zero external dependencies or server costs; runs instantaneously in any modern browser.")
    p_bullet(doc, "Tiered incident response prevents unnecessary host isolation on moderate anomalies.")
    p_body(doc, "Limitations:", bold=True, space_after=4, space_before=6)
    p_bullet(doc, "Uses simulated telemetry rather than live OS kernel/ETW hooks or real network packet capture.")
    p_bullet(doc, "Linear weighted model does not capture complex temporal sequences (e.g., process-injection order) without rule extensions.")

    h_section(doc, "4.8 Project Planning, Roles & Budget")
    gantt_img = os.path.join(FIG_DIR, "fig_4_5_gantt_chart.png")
    if os.path.exists(gantt_img):
        add_figure(doc, gantt_img, "Fig. 4.5: 12-Week Capstone Project Execution Gantt Chart", width_in=5.8)

    add_styled_table(
        doc,
        ["Student", "Assigned Responsibility", "Actual Contribution"],
        [
            ["V. Revanth (192311327)", "Behavioral Monitoring Module", "Built endpoint selector, live event feed, and baseline comparison bars."],
            ["Y. Venkata Sai (192372170)", "AI/ML Scoring & Feature Engine", "Implemented 6-feature normalization, scoreOf(), and interactive sliders."],
            ["M. Balamurali Krishna (192325015)", "Incident Response & Integration", "Developed policy-gated response actions, threat log, and report export."],
        ],
        col_widths=[1.7, 1.8, 2.5],
        font_size=9.5,
    )

    add_styled_table(
        doc,
        ["Item", "Estimated Cost (INR)", "Actual Cost (INR)"],
        [
            ["Development Workstations (Existing Student Laptops)", "0", "0"],
            ["Open-Source Software & Web Stack (HTML/CSS/JS, Python)", "0", "0"],
            ["Documentation, Printing & Binding", "500", "450"],
            ["Total", "500", "450"],
        ],
        col_widths=[3.2, 1.4, 1.4],
        font_size=10.0,
    )

    # ---------------- CHAPTER 5 ----------------
    doc.add_page_break()
    h_chapter(doc, 5, "Conclusion, Future Work and Reflection")

    h_section(doc, "5.1 Conclusion")
    p_body(doc, "This capstone project addressed the inability of signature-based antivirus software to detect zero-day malware by designing an interpretable, behavior-based endpoint security analytics system. Through three integrated modules(Behavioral Monitoring, Malware Detection, and Incident Response)the system tracks six runtime telemetry indicators, computes a normalized threat score (0–100), and enforces tiered containment. Verification across Normal (3.6), Unusual (37.5), and Zero-Day (83.2) scenarios confirmed accurate threat separation and proportionate automated response.")

    h_section(doc, "5.2 Future Work")
    p_bullet(doc, "Integrate a lightweight Python/Sysmon backend agent to stream live Windows Event Tracing (ETW) telemetry instead of simulated events.")
    p_bullet(doc, "Train supervised and unsupervised ML models (e.g., Isolation Forest, Random Forest) on larger real-world endpoint datasets to reduce false positives.")
    p_bullet(doc, "Add a centralized multi-endpoint SOC dashboard with historical trend charts and mobile/cloud endpoint coverage.")

    h_section(doc, "5.3 Professional Learning & Individual Reflection")
    p_body(doc, "New Knowledge Acquired:", bold=True, space_after=4)
    p_bullet(doc, "Behavioral indicators of zero-day malware (unsigned child processes, encoded PowerShell, HKCU Run persistence, rapid file encryption).")
    p_bullet(doc, "Design of normalized multi-feature threat scoring and NIST-aligned incident response playbooks.")
    p_body(doc, "Engineering & Professional Skills Developed:", bold=True, space_after=4, space_before=6)
    p_bullet(doc, "Modular frontend state management, boundary-value verification, and collaborative technical documentation.")

    p_body(doc, "Individual Reflections:", bold=True, space_after=4, space_before=8)
    p_body(doc, "V. Revanth (192311327): The hardest problem was designing realistic behavioral event sequences that distinguish an unsigned helper app from true zero-day ransomware. I chose to include baseline marker lines alongside live bars in Module 1 after observing that raw counts alone were hard to interpret. I independently learned Windows persistence mechanisms such as HKCU\\Run keys. If repeated, I would add a live packet-rate sparkline.", space_after=6, size=11.5)
    p_body(doc, "Y. Venkata Sai (192372170): Calibrating feature weights so that no single benign spike triggers a Malicious alert was the main challenge. I assigned higher weights to file modifications (25) and unknown hosts (20) based on ransomware and C2 patterns, which kept Unusual activity at 37.5 while pushing Zero-Day to 83.2. I learned feature normalization and threshold tuning. If repeated, I would benchmark against a public Sysmon dataset.", space_after=6, size=11.5)
    p_body(doc, "M. Balamurali Krishna (192325015): Ensuring Module 3 cleanly handled both full pipeline runs and standalone testing without stale state was the trickiest integration issue. I implemented policy gating (Watch-only vs. Isolated) backed by NIST incident-handling guidelines so borderline alerts do not lock out users. I learned automated response workflows and state synchronization. If repeated, I would connect Module 3 to a real local firewall rule API.", space_after=6, size=11.5)

    # ---------------- REFERENCES ----------------
    doc.add_page_break()
    p_body(doc, "REFERENCES", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, size=14)
    refs = [
        "[1] F. Alhaidari, “ZeVigilante: Detecting Zero-Day Malware Using Machine Learning and Sandboxing Analysis Techniques,” Computational Intelligence and Neuroscience, 2022.",
        "[2] Y. Guo, “A Survey of Machine Learning-Based Zero-Day Attack Detection: Challenges and Future Directions,” Computer Communications, vol. 198, pp. 175–185, 2023.",
        "[3] P. Maniriho, A. N. Mahmood, and M. J. M. Chowdhury, “A Survey of Recent Advances in Deep Learning Models for Detecting Malware in Desktop and Mobile Platforms,” ACM Computing Surveys, 2024.",
        "[4] “A Systematic Literature Review on AI-Based Methods and Challenges in Detecting Zero-Day Attacks,” IEEE Access, vol. 12, pp. 144150–144163, 2024.",
        "[5] M. Souppaya and K. Scarfone, “Guide to Malware Incident Prevention and Handling for Desktops and Laptops,” NIST Special Publication 800-83 Rev. 1, 2013.",
        "[6] P. Cichonski, T. Millar, T. Grance, and K. Scarfone, “Computer Security Incident Handling Guide,” NIST Special Publication 800-61 Rev. 2, 2012.",
        "[7] J. Arkko, M. Cotton, and L. Vegoda, “IPv4 Address Blocks Reserved for Documentation,” IETF RFC 5737, 2010.",
        "[8] Mozilla Developer Network (MDN), “Web APIs: Blob, URL.createObjectURL, and DOM Manipulation,” 2025.",
    ]
    for r in refs:
        p_body(doc, r, space_after=6, size=11.5)

    # ---------------- APPENDICES A-J ----------------
    doc.add_page_break()
    p_body(doc, "APPENDICES", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, size=14)

    h_section(doc, "Appendix A – Detailed Calculations")
    p_body(doc, "Using d_i = clamp((x_i - b_i)/(c_i - b_i), 0, 1) and p_i = d_i * w_i:")
    p_body(doc, "• Normal Activity (x = {4, 8, 1, 3, 0, 24}): p = {1.67, 0.79, 0.00, 0.56, 0.00, 0.57} → S = 3.6 (Normal).")
    p_body(doc, "• Unusual Activity (x = {7, 40, 6, 8, 2, 55}): p = {6.67, 9.21, 5.26, 3.33, 8.00, 5.00} → S = 37.5 (Suspicious).")
    p_body(doc, "• Zero-Day Malware (x = {11, 85, 16, 16, 4, 85}): p = {13.33, 21.05, 15.79, 7.78, 16.00, 9.29} → S = 83.2 (Malicious).")

    h_section(doc, "Appendix B – Engineering Drawings / Schematics")
    p_body(doc, "Data-flow schematic: [Endpoint Telemetry (PC/Laptop/Server)] → [Module 1: Event Feed & Metric Aggregator] → [Module 2: Feature Normalizer & Weighted Scorer (0–100)] → [Decision Gate (<35 Normal | 35–69 Suspicious | ≥70 Malicious)] → [Module 3: Policy-Gated Response & Threat Log].")

    h_section(doc, "Appendix C – Source Code / Code Repository Information")
    p_body(doc, "Project files: index (1).html, style (1).css, script.js (675 lines). Core scoring and classification excerpt from script.js:")
    add_code_block(
        doc,
        """const FEATURES = [
  { key: 'processes',   label: 'Processes spawned',        base: 3,  cap: 12,  max: 15,  weight: 15 },
  { key: 'fileMods',    label: 'File modifications',       base: 5,  cap: 100, max: 120, weight: 25 },
  { key: 'registry',    label: 'Registry changes',         base: 1,  cap: 20,  max: 25,  weight: 20 },
  { key: 'network',     label: 'Network connections',      base: 2,  cap: 20,  max: 25,  weight: 10 },
  { key: 'unknownDest', label: 'Unknown hosts contacted',  base: 0,  cap: 5,   max: 8,   weight: 20 },
  { key: 'cpu',         label: 'CPU usage (%)',            base: 20, cap: 90,  max: 100, weight: 10 }
];
const THRESH = { suspicious: 35, malicious: 70 };

function scoreOf(m) {
  let total = 0;
  const parts = FEATURES.map(f => {
    const dev = Math.max(0, Math.min(1, (m[f.key] - f.base) / (f.cap - f.base)));
    const pts = dev * f.weight;
    total += pts;
    return { f, dev, pts };
  });
  return { total: Math.round(total * 10) / 10, parts };
}
const classify = s => (s ≥ THRESH.malicious ? 'Malicious' : s ≥ THRESH.suspicious ? 'Suspicious' : 'Normal');"""
    )

    h_section(doc, "Appendix D – Datasheets")
    p_body(doc, "Feature specification parameters (base, cap, max slider range, and weight) are documented in Table 3.3. Browser runtime requirements: Any ES6-compatible browser (Chrome 110+, Edge 110+, Firefox 110+).")

    h_section(doc, "Appendix E – Experimental / Raw Data")
    add_styled_table(
        doc,
        ["Scenario", "Processes", "File Mods", "Registry", "Network", "Unknown Hosts", "CPU (%)", "Total Score", "Class"],
        [
            ["Normal activity", "4", "8", "1", "3", "0", "24", "3.6", "Normal"],
            ["Unusual activity", "7", "40", "6", "8", "2", "55", "37.5", "Suspicious"],
            ["Zero-day malware", "11", "85", "16", "16", "4", "85", "83.2", "Malicious"],
        ],
        col_widths=[1.3, 0.65, 0.65, 0.6, 0.6, 0.75, 0.5, 0.65, 0.7],
        font_size=8.5,
    )

    h_section(doc, "Appendix F – Ethics / Institutional Approval")
    p_body(doc, "All experiments were conducted within a client-side browser sandbox using synthetic telemetry and RFC 5737 documentation IP addresses. No live malware binaries or external networks were targeted, satisfying institutional ethical hacking safety guidelines.")

    h_section(doc, "Appendix G – Project Meeting / Progress Records")
    add_styled_table(
        doc,
        ["Review Milestone", "Weeks", "Key Outcome"],
        [
            ["Review 0 – Topic & Problem Approval", "W1–W2", "Approved zero-day behavioral analytics scope under Dr. M. Buvanesvari."],
            ["Review 1 – Literature & Architecture", "W3–W4", "Finalized 3-module pipeline and 6-feature telemetry model."],
            ["Review 2 – Prototype Demonstration", "W5–W10", "Demonstrated live Watch–Decide–Act web app with slider tuning."],
            ["Review 3 – Final Verification & Report", "W11–W12", "Completed test verification and final capstone documentation."],
        ],
        col_widths=[1.9, 0.8, 3.3],
        font_size=9.5,
    )

    h_section(doc, "Appendix H – User / Industry Feedback")
    p_body(doc, "Faculty and peer reviewers noted that the interactive feature sliders in Module 2 clearly demonstrate how threshold tuning prevents false-positive isolation, and recommended future integration with live Sysmon logs.")

    h_section(doc, "Appendix I – Publications / Patents / Competitions / Product Outcomes")
    p_body(doc, "Product Outcome: Interactive 3-module web prototype (ITA1408 Capstone Demo) with downloadable incident reporting, presented at SIMATS Engineering Capstone Review.")

    h_section(doc, "Appendix J – Individual Contribution Evidence")
    p_body(doc, "Contribution evidence is recorded in the Individual Contribution Statement (page iv), Table 4.5, and per-student reflections in Section 5.3, reflecting equal 33% / 34% / 33% ownership across Modules 1, 2, and 3.")

    # ---------------- OUTCOME MAPPING SHEET ----------------
    doc.add_page_break()
    p_body(doc, "CAPSTONE PROJECT OUTCOME MAPPING SHEET", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6, size=14)
    p_body(doc, "To be completed by the department/faculty assessor.", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12, size=11)

    add_styled_table(
        doc,
        ["Outcome Evidence", "SO / Area", "Location in This Report"],
        [
            ["Complex engineering problem formulation", "SO1", "Ch. 1, Ch. 2"],
            ["Engineering design under constraints", "SO2", "Ch. 3"],
            ["Written/oral technical communication", "SO3", "Whole report + Viva"],
            ["Ethics and professional responsibility", "SO4", "Ch. 3 (3.7)"],
            ["Teamwork and leadership", "SO5", "Ch. 4 (4.8)"],
            ["Experimentation, analysis, engineering judgment", "SO6", "Ch. 4 (4.3–4.6)"],
            ["Independent acquisition of new knowledge", "SO7", "Ch. 5 (5.3)"],
            ["Standards", "SO2", "Ch. 3 (3.2)"],
            ["Sustainability and societal/environmental impact", "SO2/SO4", "Ch. 3 (3.7)"],
            ["Risk assessment and mitigation", "SO2/SO4", "Ch. 3 (3.7)"],
            ["Security considerations", "Relevant SO", "Ch. 3 (3.7)"],
            ["Integrated/system-level engineering", "SO1/SO2", "Ch. 3 (3.5)"],
            ["Project planning and management", "SO5", "Ch. 4 (4.8)"],
            ["Individual contribution", "SO1–SO7", "Contribution Statement + Ch. 4 (4.8)"],
        ],
        col_widths=[2.7, 1.1, 2.2],
        font_size=10.0,
    )

    doc.save(OUT_DOCX)
    print("Saved DOCX:", OUT_DOCX)

    # Convert DOCX → PDF via Microsoft Word COM
    import win32com.client
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    try:
        wdoc = word.Documents.Open(OUT_DOCX)
        wdoc.SaveAs(OUT_PDF, FileFormat=17)  # wdFormatPDF = 17
        wdoc.Close(False)
        print("Saved PDF:", OUT_PDF)
    finally:
        word.Quit()


if __name__ == "__main__":
    build_report()
