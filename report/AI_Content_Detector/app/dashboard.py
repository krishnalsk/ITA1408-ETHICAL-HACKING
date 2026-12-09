"""Streamlit Dashboard for the AI Content Detection System."""

import html
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.parsers import extract_text_from_bytes
from app.report_export import export_scan_docx, export_scan_pdf
from app.storage import delete_scan, get_scan_by_id, list_scans, save_scan
from models.detector import AIContentDetector

st.set_page_config(page_title="AI Content Detection System", page_icon="🔍", layout="wide")


@st.cache_resource
def load_detector():
    return AIContentDetector()


def render_sentence_highlights(sentences):
    blocks = []
    for s in sentences:
        p = s["ai_probability"]
        lbl = s["label"]
        if lbl == "AI-Generated":
            bg, border = "#fee2e2", "#ef4444"
        elif lbl == "Human-Written":
            bg, border = "#dcfce7", "#22c55e"
        else:
            bg, border = "#fef3c7", "#f59e0b"
        safe_txt = html.escape(s["sentence"])
        blocks.append(
            f"<span title='AI Prob: {p*100:.1f}% ({lbl})' "
            f"style='background:{bg}; border-bottom:2px solid {border}; padding:2px 4px; "
            f"margin:2px; border-radius:4px; display:inline-block; line-height:1.6;'>"
            f"{safe_txt} <small style='color:#475569;'>({p*100:.0f}%)</small></span>"
        )
    st.markdown(" ".join(blocks), unsafe_allow_html=True)


def main():
    st.title("AI Content Detection System")
    st.caption(
        "Transformer + Stylometric Authorship Analytics | Supports TXT, DOCX, PDF | "
        "Note: Predictions estimate statistical likelihood, not verified proof of authorship."
    )

    try:
        detector = load_detector()
    except FileNotFoundError as exc:
        st.error(str(exc))
        st.stop()

    tab_scan, tab_history, tab_eval = st.tabs(["Analyze Document", "Scan History", "Model Evaluation"])

    with tab_scan:
        col_in, col_opt = st.columns([2, 1])
        with col_in:
            input_mode = st.radio("Input Source", ["Paste Text", "Upload File (TXT / DOCX / PDF)"], horizontal=True)
            text_to_scan = ""
            source_name = "Direct Text Input"
            if input_mode == "Paste Text":
                text_to_scan = st.text_area("Enter text to analyze", height=210, placeholder="Paste essay, article, or paragraph...")
            else:
                up = st.file_uploader("Upload document", type=["txt", "docx", "pdf"])
                if up is not None:
                    source_name = up.name
                    try:
                        text_to_scan = extract_text_from_bytes(up.read(), up.name)
                        st.success(f"Extracted {len(text_to_scan.split())} words from {up.name}")
                    except Exception as e:
                        st.error(f"Failed to parse file: {e}")

        with col_opt:
            st.markdown("#### Reliability Guidelines")
            st.info(
                "- Minimum **40 words** recommended for reliable scoring.\n"
                "- **Mixed** is flagged when both Human and AI sentences exceed 25% each.\n"
                "- No automated detector achieves **100% accuracy**."
            )
            run_btn = st.button("Run AI Detection", type="primary", use_container_width=True)

        if run_btn:
            if not text_to_scan.strip():
                st.warning("Please enter text or upload a non-empty file.")
            else:
                result = detector.analyze(text_to_scan)
                scan_id = save_scan(result, text_to_scan, filename=source_name)
                st.session_state["last_result"] = result
                st.session_state["last_source"] = source_name
                st.session_state["last_id"] = scan_id

        if "last_result" in st.session_state:
            res = st.session_state["last_result"]
            src = st.session_state["last_source"]
            st.divider()
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Prediction", res["label"])
            m2.metric("AI Probability", f"{res['ai_probability']*100:.1f}%")
            m3.metric("Confidence", f"{res['confidence']*100:.1f}%")
            m4.metric("Word / Sentence Count", f"{res['stylometry']['word_count']} / {res['stylometry']['sentence_count']}")

            st.write(f"**Explanation:** {res['explanation']}")
            st.warning(res["authorship_notice"])

            c_left, c_right = st.columns([1.4, 1])
            with c_left:
                st.subheader("Sentence-Level Analysis")
                render_sentence_highlights(res["sentences"])
                sent_df = pd.DataFrame(res["sentences"])
                sent_df["ai_probability"] = (sent_df["ai_probability"] * 100).round(1)
                st.dataframe(sent_df, use_container_width=True, height=220)

            with c_right:
                st.subheader("Sentence Probability Profile")
                fig, ax = plt.subplots(figsize=(5, 3))
                probs = [s["ai_probability"] * 100 for s in res["sentences"]]
                ax.bar(range(1, len(probs) + 1), probs, color=["#ef4444" if p >= 65 else ("#22c55e" if p <= 35 else "#f59e0b") for p in probs])
                ax.axhline(65, color="#ef4444", linestyle="--", linewidth=1)
                ax.axhline(35, color="#22c55e", linestyle="--", linewidth=1)
                ax.set_ylim(0, 100)
                ax.set_xlabel("Sentence #")
                ax.set_ylabel("AI Probability (%)")
                st.pyplot(fig)
                plt.close(fig)

                st.subheader("Stylometry Metrics")
                st.json(res["stylometry"])

            dl1, dl2 = st.columns(2)
            dl1.download_button(
                "Download Report (.docx)",
                data=export_scan_docx(res, src),
                file_name="ai_detection_report.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )
            dl2.download_button(
                "Download Report (.pdf)",
                data=export_scan_pdf(res, src),
                file_name="ai_detection_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

    with tab_history:
        st.subheader("Stored Scan History (SQLite)")
        scans = list_scans(50)
        if not scans:
            st.info("No scans saved yet.")
        else:
            df_h = pd.DataFrame(scans)
            st.dataframe(df_h[["id", "created_at", "filename", "word_count", "label", "ai_probability", "confidence", "doc_sha256"]], use_container_width=True)
            sel_id = st.number_input("Select Scan ID to inspect or delete", min_value=1, step=1, value=int(scans[0]["id"]))
            b1, b2 = st.columns(2)
            if b1.button("Load Scan"):
                rec = get_scan_by_id(sel_id)
                if rec:
                    st.json(json.loads(rec["result_json"]))
                else:
                    st.warning("Scan ID not found.")
            if b2.button("Delete Scan"):
                delete_scan(sel_id)
                st.rerun()

    with tab_eval:
        st.subheader("Held-Out Test Set Evaluation")
        metrics_path = ROOT / "models" / "evaluation_metrics.json"
        cm_path = ROOT / "models" / "confusion_matrix.png"
        if not metrics_path.exists():
            st.info("Run `python -m models.evaluate` to generate evaluation metrics.")
        else:
            m = json.loads(metrics_path.read_text(encoding="utf-8"))
            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Accuracy", f"{m['accuracy']*100:.2f}%")
            c2.metric("Precision", f"{m['precision']*100:.2f}%")
            c3.metric("Recall", f"{m['recall']*100:.2f}%")
            c4.metric("F1-Score", f"{m['f1_score']*100:.2f}%")
            c5.metric("ROC-AUC", f"{m['roc_auc']:.4f}")

            col_cm, col_pr = st.columns([1, 1.3])
            if cm_path.exists():
                col_cm.image(str(cm_path), caption=f"Confusion Matrix (n={m['test_samples']})")
            if m.get("probe_results"):
                col_pr.markdown("#### ChatGPT / Gemini / Human / Mixed Probe Results")
                col_pr.dataframe(pd.DataFrame(m["probe_results"]), use_container_width=True)


if __name__ == "__main__":
    main()
