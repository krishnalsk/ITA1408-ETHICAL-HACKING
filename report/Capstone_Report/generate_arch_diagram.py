import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch

OUT_PATHS = [
    r"C:\Users\mbala\OneDrive\Desktop\Subject all\Ethical Hacking\Zero_Day_Malware_System_Architecture.png",
    r"C:\Users\mbala\OneDrive\Desktop\Subject all\Ethical Hacking\Copstone project\Capstone_Report\figures\Zero_Day_Malware_System_Architecture.png",
]


def draw_box(ax, x, y, w, h, title, bullets, edge="#1d4ed8", fill="#ffffff", title_color=None, lw=1.6, title_size=9.5, body_size=7.6):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.012,rounding_size=0.015",
        linewidth=lw, edgecolor=edge, facecolor=fill, zorder=3
    )
    ax.add_patch(box)
    tc = title_color or edge
    ax.text(x + w / 2, y + h - 0.025, title, ha="center", va="top", fontsize=title_size, fontweight="bold", color=tc, zorder=4)
    if bullets:
        text = "\n".join(f"• {b}" for b in bullets)
        ax.text(x + 0.016, y + h - 0.056, text, ha="left", va="top", fontsize=body_size, color="#1e293b", linespacing=1.35, zorder=4)


def draw_dashed_container(ax, x, y, w, h, title, edge="#2563eb"):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.01,rounding_size=0.015",
        linewidth=1.4, linestyle=(0, (5, 3)), edgecolor=edge, facecolor="#f8fafc", zorder=1
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h - 0.008, title, ha="center", va="top", fontsize=9.2, fontweight="bold", color="#0f172a",
            bbox=dict(facecolor="#ffffff", edgecolor="none", pad=2), zorder=2)


def draw_cylinder(ax, x, y, w, h, title, bullets, edge="#475569"):
    # Body
    rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008,rounding_size=0.018",
                          linewidth=1.4, edgecolor=edge, facecolor="#ffffff", zorder=3)
    ax.add_patch(rect)
    # Top ellipse cap look
    ell = patches.Ellipse((x + w / 2, y + h), w + 0.014, 0.022, linewidth=1.3, edgecolor=edge, facecolor="#f1f5f9", zorder=4)
    ax.add_patch(ell)
    ax.text(x + w / 2, y + h - 0.022, title, ha="center", va="top", fontsize=8.5, fontweight="bold", color=edge, zorder=5)
    text = "\n".join(f"• {b}" for b in bullets)
    ax.text(x + 0.015, y + h - 0.048, text, ha="left", va="top", fontsize=7.4, color="#1e293b", linespacing=1.32, zorder=5)


def arrow(ax, x1, y1, x2, y2, color="#334155", ls="-"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.32,head_length=0.5", color=color, lw=1.4, linestyle=ls),
        zorder=5
    )


def main():
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, ax = plt.subplots(figsize=(15, 9.6))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("#ffffff")

    # Title & Subtitle
    ax.text(0.5, 0.968, "ZERO-DAY MALWARE DETECTION – SYSTEM ARCHITECTURE", ha="center", va="top", fontsize=17, fontweight="bold", color="#0f172a")
    ax.text(0.5, 0.933, "AI-BASED ENDPOINT SECURITY ANALYTICS PLATFORM (WATCH  •  DECIDE  •  ACT)", ha="center", va="top", fontsize=10.5, fontweight="bold", color="#1d4ed8")

    # Analyst / User node at top
    ax.add_patch(patches.Circle((0.5, 0.885), 0.014, facecolor="#eff6ff", edgecolor="#1d4ed8", lw=1.6, zorder=4))
    ax.text(0.5, 0.858, "ANALYST / USER", ha="center", va="top", fontsize=8.5, fontweight="bold", color="#0f172a")

    # Top 3 Modules
    draw_box(
        ax, 0.06, 0.665, 0.25, 0.145,
        "1. BEHAVIORAL MONITORING",
        ["Endpoint Profile (PC / Laptop / Server)", "Live Activity Feed Stream", "Process, File, Registry & Network", "Baseline Comparison Bars"],
        edge="#1d4ed8", fill="#eff6ff"
    )
    draw_box(
        ax, 0.375, 0.665, 0.25, 0.145,
        "2. MALWARE DETECTION",
        ["6-Feature Extraction & Cleaning", "Weighted Threat Scoring (0–100)", "Interactive Sensitivity Sliders", "Normal / Suspicious / Malicious"],
        edge="#15803d", fill="#f0fdf4"
    )
    draw_box(
        ax, 0.69, 0.665, 0.25, 0.145,
        "3. INCIDENT RESPONSE",
        ["Policy-Gated Action Runner", "Isolate / Terminate / Quarantine", "Admin Alert & Threat Log Console", "Downloadable Report (.txt)"],
        edge="#c2410c", fill="#fff7ed"
    )

    # Arrows from User to 3 modules
    for tx in [0.185, 0.50, 0.815]:
        arrow(ax, 0.50, 0.842, tx, 0.822, color="#1e293b")

    # Middle dashed container: CORE ANALYTICS & SCORING ENGINE
    draw_dashed_container(ax, 0.05, 0.345, 0.69, 0.245, "CORE ANALYTICS & SCORING ENGINE", edge="#1d4ed8")

    draw_box(
        ax, 0.068, 0.37, 0.145, 0.175,
        "1. TELEMETRY INTAKE",
        ["Processes Spawned", "File Modifications", "Registry Writes", "Network & CPU %"],
        edge="#1d4ed8", fill="#ffffff", title_size=8.2, body_size=7.3
    )
    draw_box(
        ax, 0.238, 0.37, 0.145, 0.175,
        "2. NORMALIZATION",
        ["Compare vs. Baselines", "Clamp Ratio (0 to 1)", "d_i = (x_i - b_i)/(c_i - b_i)", "6 Structured Features"],
        edge="#15803d", fill="#ffffff", title_size=8.2, body_size=7.3
    )
    draw_box(
        ax, 0.408, 0.37, 0.145, 0.175,
        "3. WEIGHTED SCORER",
        ["File(25), Registry(20)", "Unknown Hosts(20)", "Proc(15), Net(10), CPU(10)", "Score S (0–100)"],
        edge="#7c3aed", fill="#ffffff", title_size=8.2, body_size=7.3
    )
    draw_box(
        ax, 0.578, 0.37, 0.145, 0.175,
        "4. DECISION GATE",
        ["Normal: 0–34", "Suspicious: 35–69", "Malicious: 70–100", "Forward Alert ALT-001"],
        edge="#d97706", fill="#ffffff", title_size=8.2, body_size=7.3
    )

    arrow(ax, 0.225, 0.455, 0.236, 0.455, color="#0f766e")
    arrow(ax, 0.395, 0.455, 0.406, 0.455, color="#0f766e")
    arrow(ax, 0.565, 0.455, 0.576, 0.455, color="#0f766e")

    # Right output box: INCIDENT REPORT
    draw_box(
        ax, 0.78, 0.365, 0.17, 0.215,
        "INCIDENT REPORT",
        ["Alert ID: ALT-001", "Incident ID: INC-001", "Score & Classification", "Endpoint Status Chip", "Timestamped Action Log", "Exportable (.txt)"],
        edge="#dc2626", fill="#fef2f2", title_size=9.0, body_size=7.6
    )

    # Arrows from top modules to Core Engine & Report
    arrow(ax, 0.185, 0.653, 0.14, 0.598, color="#1d4ed8")
    arrow(ax, 0.50, 0.653, 0.48, 0.598, color="#15803d")
    arrow(ax, 0.815, 0.653, 0.865, 0.592, color="#c2410c")
    arrow(ax, 0.742, 0.455, 0.778, 0.455, color="#dc2626")

    # Bottom dashed container: DATA, STATE & POLICY LAYER
    draw_dashed_container(ax, 0.23, 0.055, 0.72, 0.22, "DATA, STATE & RESPONSE POLICY LAYER", edge="#475569")

    draw_cylinder(
        ax, 0.255, 0.075, 0.20, 0.155,
        "SCENARIO DATA",
        ["Normal Activity (3.6)", "Unusual Activity (37.5)", "Zero-Day Malware (83.2)"],
        edge="#1d4ed8"
    )
    draw_cylinder(
        ax, 0.49, 0.075, 0.20, 0.155,
        "SHARED APP STATE",
        ["state.data (Module 1)", "state.result (Module 2)", "state.response (Module 3)"],
        edge="#7c3aed"
    )
    draw_cylinder(
        ax, 0.725, 0.075, 0.20, 0.155,
        "RESPONSE POLICY",
        ["Normal (<35): Monitor", "Watch (35–69): Alert + Log", "Isolate (>=70): 5/5 Actions"],
        edge="#dc2626"
    )

    arrow(ax, 0.355, 0.34, 0.355, 0.278, color="#7c3aed")
    arrow(ax, 0.59, 0.278, 0.59, 0.34, color="#7c3aed")
    arrow(ax, 0.865, 0.36, 0.825, 0.278, color="#dc2626", ls="--")

    # Legend box at bottom-left
    draw_box(
        ax, 0.04, 0.055, 0.16, 0.175,
        "LEGEND",
        [], edge="#334155", fill="#ffffff", title_size=8.8
    )
    legend_items = [
        (0.18, "#1e293b", "-", "User Navigation"),
        (0.15, "#1d4ed8", "-", "Telemetry Flow"),
        (0.12, "#0f766e", "-", "Scoring Pipeline"),
        (0.09, "#7c3aed", "-", "Shared State"),
        (0.06, "#dc2626", "--", "Policy / Output"),
    ]
    for ly, lc, lls, ltxt in legend_items:
        ax.plot([0.055, 0.088], [ly, ly], color=lc, lw=1.8, linestyle=lls, zorder=5)
        ax.text(0.095, ly, ltxt, va="center", ha="left", fontsize=7.5, color="#1e293b", zorder=5)

    plt.tight_layout(pad=0.3)
    for out_p in OUT_PATHS:
        os.makedirs(os.path.dirname(out_p), exist_ok=True)
        plt.savefig(out_p, dpi=300, bbox_inches="tight", facecolor="#ffffff")
        print("Saved:", out_p)
    plt.close(fig)


if __name__ == "__main__":
    main()
