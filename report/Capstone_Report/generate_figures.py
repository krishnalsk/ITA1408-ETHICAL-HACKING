import os
import matplotlib.pyplot as plt
import numpy as np

FIG_DIR = r"C:\Users\mbala\OneDrive\Desktop\Subject all\Ethical Hacking\Copstone project\Capstone_Report\figures"
os.makedirs(FIG_DIR, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Serif"
plt.rcParams["axes.edgecolor"] = "#334155"
plt.rcParams["axes.linewidth"] = 0.8


def make_results_chart():
    # Exact values from script.js: scoreOf(SCENARIOS[k].metrics)
    scenarios = [
        "Normal Activity\n(office workload)",
        "Unusual Activity\n(updater_helper.exe)",
        "Zero-Day Malware\n(invoice_viewer.exe)",
    ]
    features = [
        ("Processes Spawned (15)", [1.67, 6.67, 13.33], "#1d4ed8"),
        ("File Modifications (25)", [0.79, 9.21, 21.05], "#0284c7"),
        ("Registry Changes (20)", [0.00, 5.26, 15.79], "#0d9488"),
        ("Network Connections (10)", [0.56, 3.33, 7.78], "#d97706"),
        ("Unknown Hosts (20)", [0.00, 8.00, 16.00], "#dc2626"),
        ("CPU Usage (10)", [0.57, 5.00, 9.29], "#7c3aed"),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6), gridspec_kw={"width_ratios": [1.55, 1]})
    y = np.arange(len(scenarios))
    left = np.zeros(len(scenarios))

    for label, vals, color in features:
        arr = np.array(vals)
        ax1.barh(y, arr, left=left, height=0.52, label=label, color=color, edgecolor="white", linewidth=0.5)
        left += arr

    for idx, total in enumerate([3.6, 37.5, 83.2]):
        tag = "Normal" if total < 35 else ("Suspicious" if total < 70 else "Malicious")
        ax1.text(total + 1.5, idx, f"{total:.1f} ({tag})", va="center", fontsize=9, fontweight="bold", color="#0f172a")

    ax1.axvline(35, color="#d97706", linestyle="--", linewidth=1.3, label="Suspicious Threshold (35)")
    ax1.axvline(70, color="#dc2626", linestyle="--", linewidth=1.3, label="Malicious Threshold (70)")
    ax1.set_yticks(y)
    ax1.set_yticklabels(scenarios, fontsize=9)
    ax1.set_xlim(0, 108)
    ax1.set_xlabel("Composite Threat Score (0–100)", fontsize=9.5, fontweight="bold")
    ax1.set_title("Scenario Threat Score Breakdown by Feature", fontsize=10.5, fontweight="bold", pad=10)
    ax1.grid(axis="x", linestyle=":", alpha=0.5)
    ax1.legend(loc="lower right", fontsize=7.5, ncol=2, frameon=True)

    # Right panel: Feature weights
    w_labels = [
        "File Modifications",
        "Registry Changes",
        "Unknown Hosts",
        "Processes Spawned",
        "Network Connections",
        "CPU Usage (%)",
    ]
    weights = [25, 20, 20, 15, 10, 10]
    w_colors = ["#0284c7", "#0d9488", "#dc2626", "#1d4ed8", "#d97706", "#7c3aed"]
    y2 = np.arange(len(w_labels))
    bars = ax2.barh(y2, weights, height=0.55, color=w_colors, edgecolor="white")
    ax2.invert_yaxis()
    ax2.set_yticks(y2)
    ax2.set_yticklabels(w_labels, fontsize=9)
    ax2.set_xlim(0, 32)
    ax2.set_xlabel("Model Weight (%)", fontsize=9.5, fontweight="bold")
    ax2.set_title("Behavioral Feature Weight Allocation", fontsize=10.5, fontweight="bold", pad=10)
    ax2.grid(axis="x", linestyle=":", alpha=0.5)
    for bar, w in zip(bars, weights):
        ax2.text(w + 0.7, bar.get_y() + bar.get_height() / 2, f"{w}%", va="center", fontsize=9, fontweight="bold")

    plt.tight_layout()
    out_path = os.path.join(FIG_DIR, "fig_4_4_results_metrics.png")
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out_path)


def make_gantt_chart():
    tasks = [
        ("1. Problem Definition & Literature Review", 1, 2, "#1e40af"),
        ("2. System Architecture & Feature Modeling", 3, 2, "#0369a1"),
        ("3. Module 1: Behavioral Monitoring UI & Feed", 5, 2, "#0f766e"),
        ("4. Module 2: Threat Scoring & Slider Engine", 7, 2, "#b45309"),
        ("5. Module 3: Automated Incident Response", 9, 2, "#b91c1c"),
        ("6. Integration Testing, Verification & Report", 11, 2, "#4338ca"),
    ]

    fig, ax = plt.subplots(figsize=(10.5, 4.0))
    for idx, (name, start, dur, color) in enumerate(tasks):
        ax.barh(idx, dur, left=start - 0.5, height=0.52, color=color, alpha=0.9, edgecolor="#0f172a", linewidth=0.6)
        ax.text(start - 0.5 + dur / 2, idx, f"W{start}–W{start + dur - 1}", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")

    ax.invert_yaxis()
    ax.set_yticks(range(len(tasks)))
    ax.set_yticklabels([t[0] for t in tasks], fontsize=9)
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels([f"W{w}" for w in range(1, 13)], fontsize=8.5)
    ax.set_xlim(0.4, 12.6)
    ax.set_xlabel("Project Timeline (Weeks 1–12)", fontsize=9.5, fontweight="bold")
    ax.set_title("Capstone Project Execution Schedule (Gantt Chart)", fontsize=10.5, fontweight="bold", pad=10)
    ax.grid(axis="x", linestyle="--", alpha=0.45)

    plt.tight_layout()
    out_path = os.path.join(FIG_DIR, "fig_4_5_gantt_chart.png")
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out_path)


if __name__ == "__main__":
    make_results_chart()
    make_gantt_chart()
