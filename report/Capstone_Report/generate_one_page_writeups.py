import os
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = r"C:\Users\mbala\OneDrive\Desktop\Subject all\Ethical Hacking\Copstone project\Capstone_Report"
FIG_DIR = os.path.join(BASE_DIR, "figures")
PPTX_MEDIA = os.path.join(FIG_DIR, "pptx_media")
OUT_DIR = os.path.join(BASE_DIR, "One_Page_Writeups")
os.makedirs(OUT_DIR, exist_ok=True)


def set_table_borders(table, color="000000", sz="6"):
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


def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=55, bottom=55, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_labeled_para(cell, label, text, space_after=5):
    p = cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(space_after)
    r1 = p.add_run(label)
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(10.2)
    r1.bold = True
    r2 = p.add_run(text)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(10.2)
    return p


STUDENTS = [
    {
        "name": "V. Revanth",
        "reg": "192311327",
        "slug": "V_Revanth_192311327",
        "module_photo": os.path.join(PPTX_MEDIA, "image3.png"),
        "contrib_photo": os.path.join(PPTX_MEDIA, "image5.png"),
        "pres_photo": os.path.join(FIG_DIR, "presentation_abstract_03_11_2026.png"),
        "sections": [
            (
                "Problem & Objective: ",
                "Traditional signature-based antivirus engines rely on static file hashes and known byte patterns, leaving endpoints vulnerable to zero-day malware. "
                "Our team developed an AI-based endpoint security analytics prototype structured as a three-stage pipeline (Watch, Decide, Act) to detect and contain unknown threats from runtime behavior."
            ),
            (
                "Individual Contribution (Module 1 – Behavioral Monitoring & Endpoint Telemetry): ",
                "I designed and built Module 1, the real-time telemetry intake layer of the system in script.js (render1, addEvent, updateCounters, finishMonitoring). "
                "I implemented endpoint profile selection (PC, Laptop, Server) and a live activity stream covering process executions, file modifications, Windows registry persistence writes (HKCU\\...\\Run), "
                "and outbound network connections across Normal, Unusual, and Zero-Day Malware scenarios. I also created the six-metric baseline comparison view plotting current activity against normal operating markers "
                "(processes: 3, fileMods: 5, registry: 1, network: 2, unknownHosts: 0, CPU: 20%) and packaged the telemetry vector (state.data) for Module 2."
            ),
            (
                "Model & Pipeline Description: ",
                "Module 2 normalizes the six telemetry features from Module 1 between normal baselines and abnormal saturation caps using d_i = clamp((x_i - b_i)/(c_i - b_i), 0, 1) "
                "and computes a weighted 0–100 threat score (File Modifications: 25, Registry: 20, Unknown Hosts: 20, Processes: 15, Network: 10, CPU: 10). "
                "Activity is classified as Normal (< 35), Suspicious (35–69), or Malicious (>= 70), guiding Module 3's automated Watch or Isolate response."
            ),
            (
                "Verification & Outcome: ",
                "End-to-end testing confirmed exact telemetry counts and clear score separation: Normal office activity scored 3.6/100 (Normal), Unusual helper activity (updater_helper.exe) scored 37.5/100 (Suspicious), "
                "and Zero-Day malware (invoice_viewer.exe) scored 83.2/100 (Malicious). The prototype was presented to the faculty review panel on 03/11/2026."
            ),
        ],
    },
    {
        "name": "Y. Venkata Sai",
        "reg": "192372170",
        "slug": "Y_Venkata_Sai_192372170",
        "module_photo": os.path.join(PPTX_MEDIA, "image3.png"),
        "contrib_photo": os.path.join(PPTX_MEDIA, "image6.png"),
        "pres_photo": os.path.join(FIG_DIR, "presentation_objectives_03_11_2026.png"),
        "sections": [
            (
                "Problem & Objective: ",
                "Signature-based antivirus tools cannot identify newly authored zero-day payloads, while overly aggressive anomaly blockers risk disrupting legitimate software. "
                "Our team built a three-module endpoint security analytics prototype (Behavioral Monitoring, Malware Detection, Incident Response) to score runtime behavior transparently and automate proportionate containment."
            ),
            (
                "Individual Contribution (Module 2 – AI-Based Malware Detection & Threat Scoring Engine): ",
                "I designed and implemented Module 2, the analytical decision engine of the pipeline in script.js (FEATURES, THRESH, scoreOf, classify, render2, updateScoreUI). "
                "I formulated the six-feature linear normalization model d_i = clamp((x_i - b_i)/(c_i - b_i), 0, 1) and calibrated feature weights totalling 100 points: "
                "File Modifications (25), Registry Changes (20), Unknown Hosts Contacted (20), Processes Spawned (15), Network Connections (10), and CPU Usage (10). "
                "I also built the five-step visual processing pipeline and six interactive sliders so reviewers can adjust any metric and observe live threat score and tier changes."
            ),
            (
                "Model & Pipeline Description: ",
                "Module 2 receives the 6-feature telemetry vector from Module 1, cleans and normalizes each metric against normal baselines, computes the composite threat score S (0–100), "
                "and applies dual cutoffs: Normal (0–34), Suspicious (35–69), and Malicious (70–100). Structured alert packages (ALT-001) are forwarded to Module 3 for policy-gated response."
            ),
            (
                "Verification & Outcome: ",
                "Boundary and scenario verification confirmed that Normal office activity scores 3.6/100 (Normal), Unusual helper activity (updater_helper.exe) scores 37.5/100 (Suspicious), "
                "and Zero-Day malware (invoice_viewer.exe) scores 83.2/100 (Malicious). The dual-threshold calibration prevents false-positive isolation on borderline anomalies and was presented on 03/11/2026."
            ),
        ],
    },
    {
        "name": "M. Balamurali Krishna",
        "reg": "192325015",
        "slug": "M_Balamurali_Krishna_192325015",
        "module_photo": os.path.join(PPTX_MEDIA, "image3.png"),
        "contrib_photo": os.path.join(PPTX_MEDIA, "image7.png"),
        "pres_photo": os.path.join(FIG_DIR, "presentation_abstract_03_11_2026.png"),
        "sections": [
            (
                "Problem & Objective: ",
                "Conventional signature-based antivirus fails against zero-day malware that exploits unknown vulnerabilities before vendor updates exist. "
                "Our team built an AI-based endpoint security analytics prototype (Watch, Decide, Act) that monitors runtime behavior, scores anomalies, and automates tiered incident response."
            ),
            (
                "Individual Contribution (Module 3 – Automated Incident Response & System Integration): ",
                "I designed and implemented Module 3 and integrated cross-module state management across the three modules in script.js (ACTIONS, render3, runResponse, buildReport, restoreResponse). "
                "I built the policy-gated containment runner that receives alert packages (ALT-001) from Module 2 and executes five automated actions: Isolate Endpoint, Terminate Malicious Processes, "
                "Quarantine Infected Files, Alert Administrator, and Log Incident. I also implemented live endpoint status chips (Online, Online – under watch, ISOLATED), a timestamped console log, and a downloadable .txt incident report exporter."
            ),
            (
                "Model & Pipeline Description: ",
                "The pipeline normalizes six behavioral metrics (processes, files, registry, network, unknown hosts, CPU) into a 0–100 score. Module 3 enforces tiered response rules aligned with NIST SP 800-83: "
                "Malicious alerts (>= 70) trigger full 5/5 containment and network isolation, whereas Suspicious alerts (35–69) skip containment and run alerting and logging only."
            ),
            (
                "Verification & Outcome: ",
                "End-to-end tests confirmed that Unusual activity (score 37.5, Suspicious) executes 2/5 actions and places the PC under watch without disrupting availability, "
                "while Zero-Day malware (score 83.2, Malicious) executes all 5/5 actions and isolates the host. The complete system was presented on 03/11/2026."
            ),
        ],
    },
]


def build_one_page(student):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = Inches(0.40)
    sec.bottom_margin = Inches(0.40)
    sec.left_margin = Inches(0.52)
    sec.right_margin = Inches(0.52)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(10)

    banner = os.path.join(PPTX_MEDIA, "image4.png")
    if os.path.exists(banner):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_after = Pt(3)
        p_logo.add_run().add_picture(banner, width=Inches(5.6))

    p_hdr = doc.add_paragraph()
    p_hdr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_hdr.paragraph_format.space_after = Pt(6)
    p_hdr.paragraph_format.line_spacing = 1.15
    r_h = p_hdr.add_run("SIMATS ENGINEERING\nSaveetha Institute of Medical and Technical Sciences, Chennai – 602105\nCAPSTONE PROJECT – ONE PAGE WRITE-UP")
    r_h.font.name = "Times New Roman"
    r_h.font.size = Pt(10.5)
    r_h.bold = True

    meta = doc.add_table(rows=3, cols=2)
    meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(meta, color="CBD5E1", sz="4")
    meta_rows = [
        (f"Student Name: {student['name']}", f"Reg. No.: {student['reg']}"),
        ("Course Code: ITA1408", "Slot: D"),
        ("Course Name: Ethical Hacking", "Course Faculty: Dr. M. Buvanesvari"),
    ]
    for idx, (left, right) in enumerate(meta_rows):
        c0, c1 = meta.rows[idx].cells
        c0.width = Inches(4.0)
        c1.width = Inches(3.2)
        set_cell_margins(c0, top=35, bottom=35, left=80, right=80)
        set_cell_margins(c1, top=35, bottom=35, left=80, right=80)
        for cell, txt in [(c0, left), (c1, right)]:
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.1
            r = p.add_run(txt)
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)
            r.bold = True

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(5)
    p_sp.paragraph_format.line_spacing = 1.0

    main_tbl = doc.add_table(rows=6, cols=1)
    main_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(main_tbl, color="000000", sz="6")
    for row in main_tbl.rows:
        row.cells[0].width = Inches(7.2)

    def fill_hdr(row_idx, title):
        cell = main_tbl.rows[row_idx].cells[0]
        set_cell_shading(cell, "D9E2F3")
        set_cell_margins(cell, top=45, bottom=45, left=90, right=90)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.1
        r = p.add_run(title)
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        r.bold = True

    fill_hdr(0, "Project Title:")
    c1 = main_tbl.rows[1].cells[0]
    set_cell_margins(c1, top=55, bottom=55, left=90, right=90)
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_after = Pt(0)
    r1 = p1.add_run("Detecting Zero-Day Malware Threats using AI-Based Endpoint Security Analytics")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11.5)
    r1.bold = True

    fill_hdr(2, "Module Photographs: (3 photographs – System Architecture, Individual Module Work, and Presentation Image)")
    c3 = main_tbl.rows[3].cells[0]
    set_cell_margins(c3, top=55, bottom=55, left=55, right=55)
    p3 = c3.paragraphs[0]
    p3.paragraph_format.space_after = Pt(0)
    ph_tbl = c3.add_table(rows=2, cols=3)
    ph_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(ph_tbl, color="CBD5E1", sz="4")
    photos = [
        (student["module_photo"], "1. System Architecture", 2.22),
        (student["contrib_photo"], "2. Individual Module Work", 2.22),
        (student["pres_photo"], "3. Presentation (03/11/2026)", 2.02),
    ]
    for idx, (img_p, cap, w_in) in enumerate(photos):
        img_cell = ph_tbl.rows[0].cells[idx]
        cap_cell = ph_tbl.rows[1].cells[idx]
        img_cell.width = Inches(2.35)
        cap_cell.width = Inches(2.35)
        set_cell_margins(img_cell, top=30, bottom=20, left=25, right=25)
        set_cell_margins(cap_cell, top=20, bottom=20, left=25, right=25)
        pi = img_cell.paragraphs[0]
        pi.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pi.paragraph_format.space_after = Pt(0)
        if os.path.exists(img_p):
            pi.add_run().add_picture(img_p, width=Inches(w_in))
        pc = cap_cell.paragraphs[0]
        pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pc.paragraph_format.space_after = Pt(0)
        rc = pc.add_run(cap)
        rc.font.name = "Times New Roman"
        rc.font.size = Pt(8.8)
        rc.bold = True

    fill_hdr(4, "Project Description: (Individual Contribution, Model Description & Verified Results)")
    c5 = main_tbl.rows[5].cells[0]
    set_cell_margins(c5, top=70, bottom=70, left=95, right=95)
    # Remove default empty first paragraph gap by writing first section into it
    p_first = c5.paragraphs[0]
    p_first.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_first.paragraph_format.line_spacing = 1.24
    p_first.paragraph_format.space_after = Pt(5)
    lbl0, txt0 = student["sections"][0]
    r0a = p_first.add_run(lbl0)
    r0a.font.name = "Times New Roman"
    r0a.font.size = Pt(10.0)
    r0a.bold = True
    r0b = p_first.add_run(txt0)
    r0b.font.name = "Times New Roman"
    r0b.font.size = Pt(10.0)

    for idx, (lbl, txt) in enumerate(student["sections"][1:], start=1):
        sa = 0 if idx == len(student["sections"]) - 1 else 5
        add_labeled_para(c5, lbl, txt, space_after=sa)

    p_sig_sp = doc.add_paragraph()
    p_sig_sp.paragraph_format.space_after = Pt(28)
    p_sig_sp.paragraph_format.line_spacing = 1.0

    sig_tbl = doc.add_table(rows=1, cols=2)
    sig_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    sc0, sc1 = sig_tbl.rows[0].cells
    sc0.width = Inches(3.6)
    sc1.width = Inches(3.6)
    ps0 = sc0.paragraphs[0]
    ps0.alignment = WD_ALIGN_PARAGRAPH.LEFT
    rs0 = ps0.add_run("Student Signature")
    rs0.font.name = "Times New Roman"
    rs0.font.size = Pt(10.5)
    rs0.bold = True

    ps1 = sc1.paragraphs[0]
    ps1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rs1 = ps1.add_run("Guide Signature")
    rs1.font.name = "Times New Roman"
    rs1.font.size = Pt(10.5)
    rs1.bold = True

    out_docx = os.path.join(OUT_DIR, f"One_Page_Writeup_{student['slug']}.docx")
    out_pdf = os.path.join(OUT_DIR, f"One_Page_Writeup_{student['slug']}.pdf")
    doc.save(out_docx)
    return out_docx, out_pdf


def main():
    import win32com.client
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    try:
        for s in STUDENTS:
            out_docx, out_pdf = build_one_page(s)
            wdoc = word.Documents.Open(out_docx)
            wdoc.Repaginate()
            pages = wdoc.ComputeStatistics(2)
            wdoc.SaveAs(out_pdf, FileFormat=17)
            wdoc.Close(False)
            print(f"{s['name']}: pages={pages} | {out_pdf}")
    finally:
        word.Quit()


if __name__ == "__main__":
    main()
