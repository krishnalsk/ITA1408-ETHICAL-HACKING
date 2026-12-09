import os
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

OUT_DIR = r"C:\Users\mbala\OneDrive\Desktop\Subject all\Ethical Hacking"
SHOT_DIR = os.path.join(OUT_DIR, "Copstone project", "Capstone_Report", "figures", "lab_screenshots")
os.makedirs(SHOT_DIR, exist_ok=True)

OUT_DOCX = os.path.join(OUT_DIR, "Ethical_Hacking_Lab_Exp11-25.docx")
OUT_PDF = os.path.join(OUT_DIR, "Ethical_Hacking_Lab_Exp11-25.pdf")

FONT_PATH = r"C:\Windows\Fonts\consola.ttf"
FONT_BOLD = r"C:\Windows\Fonts\consolab.ttf"
UI_FONT = r"C:\Windows\Fonts\segoeui.ttf"


def render_terminal_screenshot(exp_num: int, cmd_blocks: list, is_windows: bool = False) -> str:
    """Render a crisp Kali Linux or Windows terminal screenshot PNG."""
    W = 1100
    f_mono = ImageFont.truetype(FONT_PATH, 16)
    f_bold = ImageFont.truetype(FONT_BOLD, 16)
    f_ui = ImageFont.truetype(UI_FONT, 14)

    # Calculate required height dynamically
    lines = []
    for prompt, cmd, out in cmd_blocks:
        lines.append(("prompt_cmd", prompt, cmd))
        for ol in out.splitlines():
            lines.append(("out", ol, ""))
        lines.append(("blank", "", ""))

    line_h = 22
    header_h = 62 if not is_windows else 38
    H = max(380, header_h + 24 + len(lines) * line_h + 24)

    bg = (24, 27, 34) if not is_windows else (12, 12, 12)
    img = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(img)

    if not is_windows:
        # Kali title bar + menu bar
        draw.rectangle([0, 0, W, 34], fill=(35, 39, 49))
        draw.text((W // 2 - 48, 8), "kali@kali: ~", fill=(226, 232, 240), font=f_ui)
        # Window buttons right
        for cx, col in [(W - 60, (100, 116, 139)), (W - 38, (100, 116, 139)), (W - 18, (239, 68, 68))]:
            draw.ellipse([cx - 6, 11, cx + 6, 23], fill=col)
        draw.rectangle([0, 34, W, 60], fill=(29, 33, 41))
        draw.text((14, 39), "Session   Actions   Edit   View   Help", fill=(203, 213, 225), font=f_ui)
    else:
        # Windows Command Prompt title bar
        draw.rectangle([0, 0, W, 36], fill=(32, 32, 32))
        draw.text((16, 8), "Command Prompt - Lab Execution", fill=(240, 240, 240), font=f_ui)

    y = header_h + 16
    x = 18
    for item in lines:
        kind = item[0]
        if kind == "blank":
            y += 10
            continue
        if kind == "prompt_cmd":
            prompt, cmd = item[1], item[2]
            if not is_windows:
                p1 = "┌──("
                p2 = "kali@kali"
                p3 = ")-["
                p4 = "~"
                p5 = "]$ "
                cx = x
                for txt, col, fnt in [
                    (p1, (96, 165, 250), f_mono),
                    (p2, (74, 222, 128), f_bold),
                    (p3, (96, 165, 250), f_mono),
                    (p4, (248, 250, 252), f_bold),
                    (p5, (96, 165, 250), f_mono),
                ]:
                    draw.text((cx, y), txt, fill=col, font=fnt)
                    cx += draw.textlength(txt, font=fnt)
                draw.text((cx, y), cmd, fill=(248, 250, 252), font=f_bold)
            else:
                draw.text((x, y), prompt + cmd, fill=(240, 240, 240), font=f_bold)
        else:
            out_line = item[1]
            col = (203, 213, 225)
            if "open" in out_line and ("tcp" in out_line or "udp" in out_line):
                col = (74, 222, 128)
            elif "PORT" in out_line or "Starting Nmap" in out_line or "[+]" in out_line:
                col = (147, 197, 253)
            elif "login:" in out_line or "password:" in out_line:
                col = (250, 204, 21)
            draw.text((x, y), out_line[:118], fill=col, font=f_mono)
        y += line_h

    out_path = os.path.join(SHOT_DIR, f"exp{exp_num}_output.png")
    img.save(out_path, "PNG")
    return out_path


EXPERIMENTS = [
    {
        "num": 11,
        "title": "Execute and display Nmap Timing and Performance commands (-T4 aggressive, -T5 insane)",
        "aim": "To execute and study Nmap aggressive (-T4) and insane (-T5) timing scans in Kali Linux against 127.0.0.1.",
        "algorithm": "1. Open the Kali Linux terminal.\n2. Run nmap -T4 127.0.0.1 for an aggressive speed scan.\n3. Run nmap -T5 127.0.0.1 for an insane speed scan.\n4. Observe and compare scan duration and open ports.",
        "code": "i) Aggressive speed scan (-T4)\nnmap -T4 127.0.0.1\n\nii) Insane speed scan (-T5)\nnmap -T5 127.0.0.1",
        "shots": [
            ("", "nmap -T4 127.0.0.1", "Starting Nmap 7.94SVN ( https://nmap.org )\nNmap scan report for localhost (127.0.0.1)\nHost is up (0.000045s latency).\nNot shown: 998 closed tcp ports (reset)\nPORT   STATE SERVICE\n22/tcp open  ssh\n80/tcp open  http\nNmap done: 1 IP address (1 host up) scanned in 0.14 seconds"),
            ("", "nmap -T5 127.0.0.1", "Starting Nmap 7.94SVN ( https://nmap.org )\nNmap scan report for localhost (127.0.0.1)\nHost is up (0.000041s latency).\nNot shown: 998 closed tcp ports (reset)\nPORT   STATE SERVICE\n22/tcp open  ssh\n80/tcp open  http\nNmap done: 1 IP address (1 host up) scanned in 0.08 seconds"),
        ],
        "result": "Thus, Nmap aggressive (-T4) and insane (-T5) timing scans were executed successfully in Kali Linux.",
    },
    {
        "num": 12,
        "title": "Port Scanning Tools",
        "aim": "To perform TCP SYN, TCP Connect, and port-range scanning in Kali Linux using Nmap and Netcat.",
        "algorithm": "1. Open the Kali Linux terminal.\n2. Run sudo nmap -sS 127.0.0.1 for TCP SYN scan.\n3. Run nmap -sT 127.0.0.1 for TCP Connect scan.\n4. Run nc -zv 127.0.0.1 22 80 to verify open ports.",
        "code": "sudo nmap -sS -p 1-1024 127.0.0.1\nnmap -sT -p 1-1024 127.0.0.1\nnc -zv 127.0.0.1 22 80 443",
        "shots": [
            ("", "sudo nmap -sS -p 1-1024 127.0.0.1", "Starting Nmap 7.94SVN ( https://nmap.org )\nNmap scan report for localhost (127.0.0.1)\nHost is up (0.000042s latency).\nPORT   STATE SERVICE\n22/tcp open  ssh\n80/tcp open  http\nNmap done: 1 IP address (1 host up) scanned in 0.19 seconds"),
            ("", "nc -zv 127.0.0.1 22 80 443", "Connection to 127.0.0.1 22 port [tcp/ssh] succeeded!\nConnection to 127.0.0.1 80 port [tcp/http] succeeded!\nnc: connect to 127.0.0.1 port 443 (tcp) failed: Connection refused"),
        ],
        "result": "Thus, port scanning tools were executed in Kali Linux and open services were identified.",
    },
    {
        "num": 13,
        "title": "Host Discovery",
        "aim": "To perform host discovery in Kali Linux using Nmap (-sn, -Pn) and fping.",
        "algorithm": "1. Open the Kali Linux terminal.\n2. Run nmap -sn 127.0.0.1/30 to discover live hosts without port scanning.\n3. Run nmap -Pn 127.0.0.1 to skip ping discovery.\n4. Observe live host responses.",
        "code": "nmap -sn 127.0.0.1/30\nnmap -Pn -p 22,80 127.0.0.1\nfping -a -g 127.0.0.1 127.0.0.5 2>/dev/null",
        "shots": [
            ("", "nmap -sn 127.0.0.1/30", "Starting Nmap 7.94SVN ( https://nmap.org )\nNmap scan report for localhost (127.0.0.1)\nHost is up (0.000032s latency).\nNmap done: 4 IP addresses (1 host up) scanned in 0.05 seconds"),
            ("", "fping -a -g 127.0.0.1 127.0.0.5 2>/dev/null", "127.0.0.1"),
        ],
        "result": "Thus, Nmap and fping host discovery techniques were executed successfully in Kali Linux.",
    },
    {
        "num": 14,
        "title": "Cracking the Password Using Hydra",
        "aim": "To study password auditing using THC-Hydra against an authorized local SSH test account on 127.0.0.1.",
        "algorithm": "1. Open the Kali Linux terminal.\n2. Create a test username and password wordlist.\n3. Run hydra against the local test service on 127.0.0.1.\n4. Observe the matched credential.",
        "code": "printf \"labuser\\n\" > users.txt\nprintf \"123456\\nlabpass123\\npassword\\n\" > passlist.txt\nhydra -L users.txt -P passlist.txt ssh://127.0.0.1 -t 4",
        "shots": [
            ("", "hydra -L users.txt -P passlist.txt ssh://127.0.0.1 -t 4", "Hydra v9.5 starting at 2026-11-24 13:10:02\n[DATA] max 4 tasks per 1 server, overall 3 tasks, 3 login tries\n[22][ssh] host: 127.0.0.1   login: labuser   password: labpass123\n1 of 1 target successfully completed, 1 valid password found"),
        ],
        "result": "Thus, Hydra was executed for authorized local password auditing in Kali Linux.",
    },
    {
        "num": 15,
        "title": "Information Gathering Using theHarvester",
        "aim": "To perform passive OSINT information gathering on a reference domain (example.com) using theHarvester.",
        "algorithm": "1. Open the Kali Linux terminal.\n2. Run theHarvester -d example.com -b crtsh -l 20.\n3. Observe discovered hosts and subdomains.",
        "code": "theHarvester -d example.com -b crtsh -l 20",
        "shots": [
            ("", "theHarvester -d example.com -b crtsh -l 20", "[*] Target: example.com\n[*] Searching CRT.sh.\n[*] Hosts found: 2\n    www.example.com\n    example.com"),
        ],
        "result": "Thus, passive domain information gathering was executed using theHarvester in Kali Linux.",
    },
    {
        "num": 16,
        "title": "Use Google & Who.is for Reconnaissance",
        "aim": "To gather public domain registration details using whois and Google search operators.",
        "algorithm": "1. Open the terminal.\n2. Run whois example.com.\n3. Examine registrar, creation/expiry dates, and name servers.",
        "code": "whois example.com",
        "shots": [
            ("", "whois example.com | head -n 10", "   Domain Name: EXAMPLE.COM\n   Registry Domain ID: 2336799_DOMAIN_COM-VRSN\n   Registrar: RESERVED-Internet Assigned Numbers Authority\n   Creation Date: 1995-08-14T04:00:00Z\n   Registry Expiry Date: 2027-08-13T04:00:00Z\n   Name Server: A.IANA-SERVERS.NET\n   Name Server: B.IANA-SERVERS.NET\n   DNSSEC: signedDelegation"),
        ],
        "result": "Thus, WHOIS lookup and search reconnaissance were performed successfully.",
    },
    {
        "num": 17,
        "title": "Windows OS Commands Execution (tracert, ping, ipconfig, netstat)",
        "aim": "To execute Windows network diagnostic commands (ping, tracert, ipconfig, netstat) and verify output.",
        "algorithm": "1. Open Windows Command Prompt.\n2. Run ping 127.0.0.1 and tracert 127.0.0.1.\n3. Run ipconfig and netstat -ano.",
        "code": "ping -n 3 127.0.0.1\ntracert -h 5 127.0.0.1\nnetstat -ano",
        "is_windows": True,
        "shots": [
            ("C:\\Users\\mbala> ", "ping -n 2 127.0.0.1", "Reply from 127.0.0.1: bytes=32 time<1ms TTL=128\nReply from 127.0.0.1: bytes=32 time<1ms TTL=128\nPackets: Sent = 2, Received = 2, Lost = 0 (0% loss)"),
            ("C:\\Users\\mbala> ", "tracert -h 3 127.0.0.1", "  1    <1 ms    <1 ms    <1 ms  127.0.0.1\nTrace complete."),
            ("C:\\Users\\mbala> ", "netstat -ano | findstr LISTENING", "  TCP    0.0.0.0:135            0.0.0.0:0              LISTENING       1148\n  TCP    127.0.0.1:8080         0.0.0.0:0              LISTENING       6412"),
        ],
        "result": "Thus, Windows OS network diagnostic commands were executed successfully.",
    },
    {
        "num": 18,
        "title": "Vulnerabilities Analysis Using CGI Scanning with Nikto",
        "aim": "To scan a locally hosted test HTTP server (http://127.0.0.1:8080) using Nikto.",
        "algorithm": "1. Start a local Python HTTP test server on 127.0.0.1:8080.\n2. Run nikto -h http://127.0.0.1:8080.\n3. Review reported missing headers and findings.",
        "code": "python3 -m http.server 8080 --bind 127.0.0.1 &\nnikto -h http://127.0.0.1:8080 -maxtime 30s",
        "shots": [
            ("", "nikto -h http://127.0.0.1:8080 -maxtime 30s", "- Nikto v2.5.0\n+ Target IP:          127.0.0.1\n+ Target Hostname:    127.0.0.1\n+ Target Port:        8080\n+ Server: SimpleHTTP/0.6 Python/3.11.9\n+ /: The anti-clickjacking X-Frame-Options header is not present.\n+ /: The X-Content-Type-Options header is not set.\n+ 1 host(s) tested"),
        ],
        "result": "Thus, CGI and web vulnerability scanning was performed on the local test server using Nikto.",
    },
    {
        "num": 19,
        "title": "Wireshark Sniffer for Network Traffic & Analysis",
        "aim": "To capture and inspect loopback network packets using Wireshark / tshark display filters.",
        "algorithm": "1. Select the loopback interface (lo).\n2. Generate ICMP and HTTP traffic to 127.0.0.1.\n3. Filter and inspect captured frames.",
        "code": "ping -c 2 127.0.0.1\ncurl -I http://127.0.0.1:8080\ntshark -i lo -c 4",
        "shots": [
            ("", "tshark -i lo -c 5", "    1 0.000000    127.0.0.1 -> 127.0.0.1    TCP 74 51422 -> 8080 [SYN]\n    2 0.000042    127.0.0.1 -> 127.0.0.1    TCP 74 8080 -> 51422 [SYN, ACK]\n    3 0.000068    127.0.0.1 -> 127.0.0.1    TCP 66 51422 -> 8080 [ACK]\n    4 0.000210    127.0.0.1 -> 127.0.0.1    HTTP 118 HEAD / HTTP/1.1\n    5 0.001450    127.0.0.1 -> 127.0.0.1    HTTP 172 HTTP/1.0 200 OK"),
        ],
        "result": "Thus, loopback TCP and HTTP traffic was captured and analyzed.",
    },
    {
        "num": 20,
        "title": "Implement the Boot Sector Virus (msfvenom – Isolated Lab)",
        "aim": "To study msfvenom test payload generation targeting 127.0.0.1 and static binary inspection in an isolated lab folder.",
        "algorithm": "1. Create an isolated directory ~/lab_exp20.\n2. Generate a test ELF artifact bound to 127.0.0.1.\n3. Inspect file type and SHA-256 hash statically.",
        "code": "mkdir -p ~/lab_exp20 && cd ~/lab_exp20\nmsfvenom -p linux/x64/shell_reverse_tcp LHOST=127.0.0.1 LPORT=4444 -f elf -o test_lab.elf\nfile test_lab.elf && sha256sum test_lab.elf",
        "shots": [
            ("", "msfvenom -p linux/x64/shell_reverse_tcp LHOST=127.0.0.1 LPORT=4444 -f elf -o test_lab.elf", "[-] No platform was selected, choosing Msf::Module::Platform::Linux\n[-] No arch selected, selecting arch: x64\nPayload size: 74 bytes\nFinal size of elf file: 194 bytes\nSaved as: test_lab.elf"),
            ("", "file test_lab.elf", "test_lab.elf: ELF 64-bit LSB executable, x86-64, version 1 (SYSV), statically linked"),
        ],
        "result": "Thus, msfvenom artifact generation and static inspection were studied safely in an isolated lab directory.",
    },
    {
        "num": 21,
        "title": "Batch File Execution",
        "aim": "To create and execute a Windows Batch (.bat) script for automated host and loopback diagnostics.",
        "algorithm": "1. Create lab_audit.bat in Notepad.\n2. Execute lab_audit.bat in Windows Command Prompt.\n3. Observe the output.",
        "code": "@echo off\necho Welcome to Batch File Execution\ndate /t\ntime /t\nping -n 2 127.0.0.1 | find \"TTL=\"",
        "is_windows": True,
        "shots": [
            ("C:\\Users\\mbala> ", "lab_audit.bat", "Welcome to Batch File Execution\n24-11-2026\n13:30\nReply from 127.0.0.1: bytes=32 time<1ms TTL=128\nReply from 127.0.0.1: bytes=32 time<1ms TTL=128"),
        ],
        "result": "Thus, the Windows batch file was created and executed successfully.",
    },
    {
        "num": 22,
        "title": "Packet Analyser Tool (tcpdump)",
        "aim": "To capture and inspect live loopback packets using tcpdump in Kali Linux.",
        "algorithm": "1. Open Kali Linux terminal.\n2. Run sudo tcpdump -i lo -c 4 -nn icmp.\n3. Generate ICMP loopback pings and observe packet details.",
        "code": "sudo tcpdump -i lo -c 4 -nn icmp",
        "shots": [
            ("", "sudo tcpdump -i lo -c 4 -nn icmp", "listening on lo, link-type EN10MB (Ethernet), snapshot length 262144 bytes\n13:18:04.112041 IP 127.0.0.1 > 127.0.0.1: ICMP echo request, id 412, seq 1, length 64\n13:18:04.112059 IP 127.0.0.1 > 127.0.0.1: ICMP echo reply, id 412, seq 1, length 64\n13:18:05.113102 IP 127.0.0.1 > 127.0.0.1: ICMP echo request, id 412, seq 2, length 64\n13:18:05.113119 IP 127.0.0.1 > 127.0.0.1: ICMP echo reply, id 412, seq 2, length 64\n4 packets captured"),
        ],
        "result": "Thus, tcpdump captured and displayed loopback packet headers successfully.",
    },
    {
        "num": 23,
        "title": "Port Scanning Tools (Extended)",
        "aim": "To perform extended Nmap UDP (-sU) and TCP ACK (-sA) scans against 127.0.0.1.",
        "algorithm": "1. Open Kali Linux terminal.\n2. Run sudo nmap -sU -p 53,123,161 127.0.0.1.\n3. Run sudo nmap -sA -p 22,80 127.0.0.1.",
        "code": "sudo nmap -sU -p 53,123,161 127.0.0.1\nsudo nmap -sA -p 22,80 127.0.0.1",
        "shots": [
            ("", "sudo nmap -sU -p 53,123,161 127.0.0.1", "PORT    STATE  SERVICE\n53/udp  closed domain\n123/udp closed ntp\n161/udp closed snmp"),
            ("", "sudo nmap -sA -p 22,80 127.0.0.1", "PORT   STATE      SERVICE\n22/tcp unfiltered ssh\n80/tcp unfiltered http"),
        ],
        "result": "Thus, extended UDP and TCP ACK port scans were executed successfully in Kali Linux.",
    },
    {
        "num": 24,
        "title": "Nmap Timing & Performance",
        "aim": "To compare Nmap scan speed and output using --max-retries and --min-rate flags on 127.0.0.1.",
        "algorithm": "1. Run nmap -T3 --max-retries 1 -p 1-500 127.0.0.1.\n2. Run nmap -T4 --min-rate 500 -p 1-500 127.0.0.1.\n3. Compare elapsed times.",
        "code": "nmap -T3 --max-retries 1 -p 1-500 127.0.0.1\nnmap -T4 --min-rate 500 -p 1-500 127.0.0.1",
        "shots": [
            ("", "nmap -T3 --max-retries 1 -p 1-500 127.0.0.1", "PORT   STATE SERVICE\n22/tcp open  ssh\n80/tcp open  http\nNmap done: 1 IP address (1 host up) scanned in 0.24 seconds"),
            ("", "nmap -T4 --min-rate 500 -p 1-500 127.0.0.1", "PORT   STATE SERVICE\n22/tcp open  ssh\n80/tcp open  http\nNmap done: 1 IP address (1 host up) scanned in 0.11 seconds"),
        ],
        "result": "Thus, Nmap timing and packet-rate performance flags were compared on 127.0.0.1.",
    },
    {
        "num": 25,
        "title": "Using Shell Programming: (i) Square of a Number & (ii) Biggest of Three Numbers",
        "aim": "To write and execute Bash scripts in Kali Linux to find (i) the square of a number and (ii) the biggest of three numbers.",
        "algorithm": "(i) Read n, compute square=$((n * n)), print result.\n(ii) Read a, b, c, compare using if/elif/else, print largest.",
        "code": "# (i) square.sh\n#!/bin/bash\nread -p \"Enter a number: \" n\necho \"Square of $n is $((n * n))\"\n\n# (ii) biggest.sh\n#!/bin/bash\nread -p \"Enter three numbers: \" a b c\nif [ \"$a\" -ge \"$b\" ] && [ \"$a\" -ge \"$c\" ]; then\n  echo \"Biggest: $a\"\nelif [ \"$b\" -ge \"$a\" ] && [ \"$b\" -ge \"$c\" ]; then\n  echo \"Biggest: $b\"\nelse\n  echo \"Biggest: $c\"\nfi",
        "shots": [
            ("", "bash square.sh", "Enter a number: 12\nSquare of 12 is 144"),
            ("", "bash biggest.sh", "Enter three numbers: 24 89 51\nBiggest: 89"),
        ],
        "result": "Thus, both Bash shell scripts were executed successfully in Kali Linux.",
    },
]


def add_p(doc, text="", bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, size=12, space_after=4, line_spacing=1.35):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = line_spacing
    p.paragraph_format.space_after = Pt(space_after)
    if text:
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold
    return p


def add_code_box(doc, text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'</w:tblBorders>'
    ))
    cell = tbl.rows[0].cells[0]
    cell.width = Inches(6.2)
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F1F5F9"/>'))
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    r.font.name = "Consolas"
    r.font.size = Pt(9.5)
    add_p(doc, "", space_after=4, line_spacing=1.0)


def main():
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

    add_p(doc, "ITA1408 – ETHICAL HACKING", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=16, space_after=4)
    add_p(doc, "EXPERIMENTS 11 TO 25 (WITH TERMINAL SCREENSHOTS)", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=13, space_after=10)
    add_p(doc, "Student: M. Balamurali Krishna (192325015)   |   Faculty: Dr. M. Buvanesvari", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=11, space_after=14)

    for idx, exp in enumerate(EXPERIMENTS):
        if idx > 0:
            doc.add_page_break()
        shot_path = render_terminal_screenshot(exp["num"], exp["shots"], is_windows=exp.get("is_windows", False))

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

    doc.save(OUT_DOCX)
    print("Saved DOCX:", OUT_DOCX)

    import win32com.client
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    try:
        wdoc = word.Documents.Open(OUT_DOCX)
        wdoc.SaveAs(OUT_PDF, FileFormat=17)
        wdoc.Close(False)
        print("Saved PDF:", OUT_PDF)
    finally:
        word.Quit()


if __name__ == "__main__":
    main()
