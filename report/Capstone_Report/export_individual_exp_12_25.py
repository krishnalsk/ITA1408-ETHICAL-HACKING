import os
import sys
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

sys.path.insert(0, r"C:\Users\mbala\OneDrive\Desktop\Subject all\Ethical Hacking\Copstone project\Capstone_Report")
from generate_lab_11_25 import EXPERIMENTS, render_terminal_screenshot, add_p, add_code_box

REPO_DIR = r"C:\Users\mbala\OneDrive\Desktop\Subject all\Ethical Hacking\ITA1408-ETHICAL-HACKING"

FILENAMES = {
    12: "Exp12_Port_Scanning_Tools_192325015.docx",
    13: "Exp13_Host_Discovery_192325015.docx",
    14: "Exp14_Cracking_Password_Using_Hydra_192325015.docx",
    15: "Exp15_Information_Gathering_Using_theHarvester_192325015.docx",
    16: "Exp16_Google_and_Whois_Reconnaissance_192325015.docx",
    17: "Exp17_Windows_OS_Commands_Execution_192325015.docx",
    18: "Exp18_Vulnerability_Analysis_Using_Nikto_192325015.docx",
    19: "Exp19_Wireshark_Sniffer_Network_Traffic_192325015.docx",
    20: "Exp20_Boot_Sector_Virus_msfvenom_192325015.docx",
    21: "Exp21_Batch_File_Execution_192325015.docx",
    22: "Exp22_Packet_Analyser_Tool_192325015.docx",
    23: "Exp23_Port_Scanning_Tools_Extended_192325015.docx",
    24: "Exp24_Nmap_Timing_and_Performance_192325015.docx",
    25: "Exp25_Shell_Programming_Square_and_Biggest_192325015.docx",
}


def main():
    for exp in EXPERIMENTS:
        num = exp["num"]
        if num < 12:
            continue
        shot_path = render_terminal_screenshot(num, exp["shots"], is_windows=exp.get("is_windows", False))

        doc = Document()
        sec = doc.sections[0]
        sec.page_width = Inches(8.27)
        sec.page_height = Inches(11.69)
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(1.0)
        sec.right_margin = Inches(0.9)

        style = doc.styles["Normal"]
        style.font.name = "Times New Roman"
        style.font.size = Pt(12)

        add_p(doc, "ITA1408 – Ethical Hacking", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14, space_after=4)
        add_p(doc, f"{exp['num']}. {exp['title']}", bold=True, size=13, space_after=6)
        add_p(doc, "Aim", bold=True, size=12, space_after=2)
        add_p(doc, exp["aim"], size=11.5, space_after=6)
        add_p(doc, "Algorithm", bold=True, size=12, space_after=2)
        add_p(doc, exp["algorithm"], size=11.5, space_after=6)
        add_p(doc, "Code", bold=True, size=12, space_after=2)
        add_code_box(doc, exp["code"])
        add_p(doc, "Output", bold=True, size=12, space_after=4)
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_after = Pt(6)
        p_img.add_run().add_picture(shot_path, width=Inches(6.0))
        add_p(doc, "Result", bold=True, size=12, space_after=2)
        add_p(doc, exp["result"], size=11.5, space_after=0)

        out_path = os.path.join(REPO_DIR, FILENAMES[num])
        doc.save(out_path)
        print("Saved:", FILENAMES[num])


if __name__ == "__main__":
    main()
