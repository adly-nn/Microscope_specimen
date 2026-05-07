"""
CSC 442 — Project 1: Microscope Specimen Size Calculator
Phase D: Web-Based GUI  (Streamlit — extends Phases A, B & C)

Run locally:   streamlit run phase_d_web.py
Deploy:        Push to GitHub → connect to Streamlit Community Cloud
               (set main file to phase_d_web.py in the deployment settings)
"""

import streamlit as st
import sqlite3
import datetime
import io

from PIL import Image

# ─── Page bootstrap (must be first Streamlit call) ────────────────────────────
st.set_page_config(
    page_title="Microscope Specimen Calculator | CSC 442",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Shared data tables ───────────────────────────────────────────────────────
OPTICAL_APPARATUS_CATALOGUE = {
    "Compound Light Microscope — 4×  obj., 10×  eye. (40×)":    40,
    "Compound Light Microscope — 10× obj., 10×  eye. (100×)":   100,
    "Compound Light Microscope — 40× obj., 10×  eye. (400×)":   400,
    "Compound Light Microscope — 100×obj., 10×  eye. (1000×)":  1000,
    "Stereo / Dissecting Microscope                   (45×)":    45,
    "Scanning Electron Microscope  — SEM           (100 000×)":  100_000,
    "Transmission Electron Microscope — TEM        (500 000×)":  500_000,
    "Fluorescence Microscope                         (1000×)":   1000,
    "Phase Contrast Microscope                        (400×)":   400,
    "Confocal Laser Scanning Microscope              (1000×)":   1000,
}

DIMENSIONAL_RATIOS = {
    "nm":  1_000_000,
    "µm":  1_000,
    "mm":  1,
    "cm":  0.1,
    "m":   0.001,
}

LEDGER_FILEPATH = "calculation_ledger.db"


# ─── Database helpers ─────────────────────────────────────────────────────────

def bootstrap_ledger():
    aperture_conn = sqlite3.connect(LEDGER_FILEPATH)
    aperture_conn.execute("""
        CREATE TABLE IF NOT EXISTS computation_records (
            record_id           INTEGER PRIMARY KEY AUTOINCREMENT,
            prism_identifier    TEXT    NOT NULL,
            apparatus_label     TEXT    NOT NULL,
            amp_quotient        REAL    NOT NULL,
            retinal_proj_mm     REAL    NOT NULL,
            corpuscular_mag     REAL    NOT NULL,
            dimensional_unit    TEXT    NOT NULL,
            utc_timestamp       TEXT    NOT NULL
        )
    """)
    aperture_conn.commit()
    aperture_conn.close()


def inscribe_computation(prism_identifier, apparatus_label, amp_quotient,
                          retinal_proj_mm, corpuscular_mag, dimensional_unit):
    aperture_conn = sqlite3.connect(LEDGER_FILEPATH)
    aperture_conn.execute("""
        INSERT INTO computation_records
            (prism_identifier, apparatus_label, amp_quotient,
             retinal_proj_mm, corpuscular_mag, dimensional_unit, utc_timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (prism_identifier, apparatus_label, amp_quotient, retinal_proj_mm,
          corpuscular_mag, dimensional_unit,
          datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")))
    aperture_conn.commit()
    aperture_conn.close()


def retrieve_ledger_entries():
    aperture_conn = sqlite3.connect(LEDGER_FILEPATH)
    cursor = aperture_conn.cursor()
    cursor.execute("SELECT * FROM computation_records ORDER BY record_id DESC")
    row_set = cursor.fetchall()
    aperture_conn.close()
    return row_set


def excise_entry_by_id(target_id):
    aperture_conn = sqlite3.connect(LEDGER_FILEPATH)
    aperture_conn.execute("DELETE FROM computation_records WHERE record_id = ?", (target_id,))
    aperture_conn.commit()
    aperture_conn.close()


def expunge_entire_ledger():
    aperture_conn = sqlite3.connect(LEDGER_FILEPATH)
    aperture_conn.execute("DELETE FROM computation_records")
    aperture_conn.commit()
    aperture_conn.close()


# ─── Dark-Scientific CSS injection ───────────────────────────────────────────

def inject_dark_scientific_stylesheet():
    st.markdown("""
    <style>
    /* ── Global canvas ───────────────────────────────────────────────── */
    .stApp {
        background-color: #0a0e1a;
        color: #e8f4f8;
        font-family: 'Consolas', 'Courier New', monospace;
    }
    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }

    /* ── Typography ──────────────────────────────────────────────────── */
    h1, h2, h3 {
        color: #00e5ff !important;
        font-family: 'Consolas', monospace !important;
        letter-spacing: 1px;
    }
    h4, h5, h6, p, span, div {
        font-family: 'Consolas', monospace;
    }
    label, .stMarkdown p {
        color: #e8f4f8 !important;
        font-family: 'Consolas', monospace !important;
    }

    /* ── Text inputs ─────────────────────────────────────────────────── */
    .stTextInput > div > div > input {
        background-color: #111827 !important;
        color: #e8f4f8 !important;
        border: 1px solid #1e3a4a !important;
        border-radius: 4px !important;
        font-family: 'Consolas', monospace !important;
        caret-color: #00e5ff;
    }
    .stTextInput > div > div > input:focus {
        border-color: #00e5ff !important;
        box-shadow: 0 0 8px rgba(0,229,255,0.35) !important;
        outline: none !important;
    }

    /* ── Number inputs ───────────────────────────────────────────────── */
    .stNumberInput > div > div > input {
        background-color: #111827 !important;
        color: #e8f4f8 !important;
        border: 1px solid #1e3a4a !important;
        border-radius: 4px !important;
        font-family: 'Consolas', monospace !important;
    }
    .stNumberInput > div > div > input:focus {
        border-color: #00e5ff !important;
        box-shadow: 0 0 8px rgba(0,229,255,0.35) !important;
    }
    .stNumberInput button {
        background-color: #1e3a4a !important;
        color: #00e5ff !important;
        border: none !important;
    }

    /* ── Selectboxes ─────────────────────────────────────────────────── */
    .stSelectbox > div > div {
        background-color: #111827 !important;
        color: #e8f4f8 !important;
        border: 1px solid #1e3a4a !important;
        border-radius: 4px !important;
        font-family: 'Consolas', monospace !important;
    }
    .stSelectbox > div > div:focus-within {
        border-color: #00e5ff !important;
        box-shadow: 0 0 8px rgba(0,229,255,0.35) !important;
    }
    [data-baseweb="select"] {
        background-color: #111827 !important;
    }
    [data-baseweb="popover"] {
        background-color: #111827 !important;
        border: 1px solid #1e3a4a !important;
    }
    [role="option"] {
        background-color: #111827 !important;
        color: #e8f4f8 !important;
        font-family: 'Consolas', monospace !important;
    }
    [role="option"]:hover {
        background-color: #1e3a4a !important;
        color: #00e5ff !important;
    }

    /* ── Buttons ─────────────────────────────────────────────────────── */
    .stButton > button {
        background-color: #00e5ff !important;
        color: #0a0e1a !important;
        border: none !important;
        border-radius: 4px !important;
        font-family: 'Consolas', monospace !important;
        font-weight: bold !important;
        padding: 0.45rem 1.4rem !important;
        transition: box-shadow 0.2s ease, background-color 0.2s ease !important;
    }
    .stButton > button:hover {
        background-color: #00ffee !important;
        box-shadow: 0 0 14px rgba(0,229,255,0.65) !important;
    }
    .stButton > button:active {
        background-color: #39ff14 !important;
    }

    /* ── File uploader ───────────────────────────────────────────────── */
    [data-testid="stFileUploader"] {
        background-color: #111827 !important;
        border: 1px dashed #1e3a4a !important;
        border-radius: 6px !important;
        padding: 0.6rem !important;
    }
    [data-testid="stFileUploader"]:hover {
        border-color: #00e5ff !important;
        box-shadow: 0 0 8px rgba(0,229,255,0.2) !important;
    }
    [data-testid="stFileUploader"] label {
        color: #8bafc4 !important;
    }
    [data-testid="stFileUploaderDropzone"] {
        background-color: #0d1117 !important;
        border: 1px dashed #1e3a4a !important;
    }

    /* ── Alerts ──────────────────────────────────────────────────────── */
    [data-testid="stAlert"] {
        background-color: #111827 !important;
        border-left: 4px solid #00e5ff !important;
        color: #e8f4f8 !important;
        font-family: 'Consolas', monospace !important;
    }
    .stSuccess { border-left-color: #39ff14 !important; }
    .stError   { border-left-color: #ff4c60 !important; }
    .stWarning { border-left-color: #ffb700 !important; }

    /* ── Dataframes / tables ─────────────────────────────────────────── */
    .stDataFrame {
        background-color: #111827 !important;
    }
    [data-testid="stDataFrame"] thead th {
        background-color: #1e3a4a !important;
        color: #00e5ff !important;
        font-family: 'Consolas', monospace !important;
    }
    [data-testid="stDataFrame"] tbody td {
        background-color: #111827 !important;
        color: #e8f4f8 !important;
        font-family: 'Consolas', monospace !important;
        font-size: 0.85rem;
    }

    /* ── Tabs ────────────────────────────────────────────────────────── */
    [data-baseweb="tab-list"] {
        background-color: #111827 !important;
        border-bottom: 1px solid #1e3a4a !important;
        gap: 4px;
    }
    [data-baseweb="tab"] {
        color: #8bafc4 !important;
        font-family: 'Consolas', monospace !important;
        font-size: 0.9rem !important;
        padding: 0.5rem 1.2rem !important;
    }
    [aria-selected="true"] {
        color: #00e5ff !important;
        border-bottom: 2px solid #00e5ff !important;
        background-color: transparent !important;
    }
    [data-baseweb="tab-panel"] {
        background-color: #0a0e1a !important;
        padding-top: 1.2rem !important;
    }

    /* ── Metric widgets ──────────────────────────────────────────────── */
    [data-testid="stMetricValue"] {
        color: #39ff14 !important;
        font-family: 'Consolas', monospace !important;
        font-size: 2rem !important;
        text-shadow: 0 0 10px rgba(57,255,20,0.45);
    }
    [data-testid="stMetricLabel"] {
        color: #8bafc4 !important;
        font-family: 'Consolas', monospace !important;
    }

    /* ── Dividers ────────────────────────────────────────────────────── */
    hr { border-color: #1e3a4a !important; }

    /* ── Scrollbar ───────────────────────────────────────────────────── */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: #0a0e1a; }
    ::-webkit-scrollbar-thumb { background: #1e3a4a; border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: #00e5ff; }

    /* ── Custom component classes ────────────────────────────────────── */
    .glow-heading {
        color: #00e5ff;
        font-family: 'Consolas', monospace;
        font-weight: bold;
        font-size: 0.95rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        text-shadow: 0 0 8px rgba(0,229,255,0.5);
        margin-bottom: 0.4rem;
    }
    .result-card {
        background: linear-gradient(135deg, #111827 0%, #0d1a2d 100%);
        border: 1px solid #00e5ff;
        border-radius: 10px;
        padding: 1.4rem 1.6rem;
        margin-top: 0.6rem;
        box-shadow: 0 0 20px rgba(0,229,255,0.18), inset 0 0 40px rgba(0,229,255,0.04);
    }
    .result-headline {
        color: #8bafc4;
        font-family: 'Consolas', monospace;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 0.3rem;
    }
    .result-value {
        color: #39ff14;
        font-family: 'Consolas', monospace;
        font-size: 2.4rem;
        font-weight: bold;
        text-align: center;
        text-shadow: 0 0 14px rgba(57,255,20,0.55);
        margin: 0.4rem 0;
    }
    .breakdown-card {
        background-color: #0d1117;
        border: 1px solid #1e3a4a;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        font-family: 'Consolas', monospace;
        font-size: 0.83rem;
        color: #8bafc4;
        margin-top: 0.8rem;
        line-height: 1.7;
    }
    .breakdown-key { color: #00e5ff; }
    .breakdown-val { color: #e8f4f8; }
    .empty-ledger {
        background-color: #111827;
        border: 1px solid #1e3a4a;
        border-radius: 8px;
        padding: 2rem;
        text-align: center;
        color: #8bafc4;
        font-family: 'Consolas', monospace;
        font-size: 0.9rem;
    }
    .image-placeholder {
        background-color: #0d1117;
        border: 1px dashed #1e3a4a;
        border-radius: 8px;
        height: 180px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #8bafc4;
        font-family: 'Consolas', monospace;
        font-size: 0.85rem;
    }
    </style>
    """, unsafe_allow_html=True)


# ─── Page header ──────────────────────────────────────────────────────────────

def render_page_header():
    st.markdown("""
    <div style="text-align:center; padding: 0.8rem 0 0.2rem 0;">
        <div style="font-family:'Consolas',monospace; font-size:1.8rem; font-weight:bold;
                    color:#00e5ff; text-shadow:0 0 16px rgba(0,229,255,0.5);
                    letter-spacing:2px;">
            🔬 &nbsp; MICROSCOPE SPECIMEN SIZE CALCULATOR
        </div>
        <div style="font-family:'Consolas',monospace; font-size:0.85rem; color:#8bafc4;
                    margin-top:0.3rem;">
            CSC 442 — Computational Biology &amp; Interdisciplinary Studies &nbsp;|&nbsp; Phase D Web GUI
        </div>
    </div>
    <hr/>
    """, unsafe_allow_html=True)


# ─── Calculator tab ───────────────────────────────────────────────────────────

def render_calculator_tab():
    col_left, col_right = st.columns([1, 1], gap="large")

    with col_left:
        st.markdown('<div class="glow-heading">Input Parameters</div>', unsafe_allow_html=True)

        analyst_name = st.text_input(
            "Analyst Username",
            placeholder="Enter your username…",
            key="analyst_name_field",
        )

        uploaded_specimen = st.file_uploader(
            "Upload Specimen Image",
            type=["png", "jpg", "jpeg", "bmp", "tif", "tiff"],
            help="Browse and select the microscope image of your specimen.",
        )

        retinal_proj_val = st.number_input(
            "Observed Size in Image (mm)",
            min_value=0.0000001,
            value=1.0,
            format="%.7f",
            step=0.1,
            help="Size of the specimen as measured directly from the microscope image, in mm.",
        )

        apparatus_label = st.selectbox(
            "Microscope Type",
            options=list(OPTICAL_APPARATUS_CATALOGUE.keys()),
            help="Select the instrument used. Magnification is applied automatically.",
        )
        amp_quotient = OPTICAL_APPARATUS_CATALOGUE[apparatus_label]
        st.caption(f"Amplification factor for selected instrument: **{amp_quotient:,}×**")

        dimensional_unit = st.selectbox(
            "Output Unit",
            options=list(DIMENSIONAL_RATIOS.keys()),
            index=1,
            help="Choose the unit in which the real specimen size will be displayed.",
        )

        st.markdown("<br/>", unsafe_allow_html=True)
        calc_btn_pressed = st.button(
            "▶  CALCULATE REAL SIZE",
            use_container_width=True,
            key="calc_trigger",
        )

    with col_right:
        st.markdown('<div class="glow-heading">Result & Specimen Preview</div>', unsafe_allow_html=True)

        if uploaded_specimen is not None:
            preview_img = Image.open(uploaded_specimen)
            st.image(preview_img, caption="Uploaded Specimen Image", use_container_width=True)
        else:
            st.markdown(
                '<div class="image-placeholder">No specimen image uploaded yet</div>',
                unsafe_allow_html=True,
            )

        if calc_btn_pressed:
            # ── Input validation ───────────────────────────────────────────
            validation_ok = True
            if not analyst_name.strip():
                st.error("Username cannot be empty. Please enter your username.")
                validation_ok = False
            if uploaded_specimen is None:
                st.error("A specimen image must be uploaded before calculating.")
                validation_ok = False

            if validation_ok:
                scalar_multiplier  = DIMENSIONAL_RATIOS[dimensional_unit]
                raw_mm_result      = retinal_proj_val / amp_quotient
                corpuscular_mag    = raw_mm_result * scalar_multiplier
                utc_now            = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

                # Persist to database
                inscribe_computation(
                    analyst_name.strip(), apparatus_label, amp_quotient,
                    retinal_proj_val, corpuscular_mag, dimensional_unit,
                )

                # ── Result card ────────────────────────────────────────────
                st.markdown(f"""
                <div class="result-card">
                    <div class="result-headline">Actual Specimen Size</div>
                    <div class="result-value">{corpuscular_mag:.6g}&nbsp;{dimensional_unit}</div>
                </div>
                """, unsafe_allow_html=True)

                st.markdown("<br/>", unsafe_allow_html=True)

                # ── Breakdown card ─────────────────────────────────────────
                st.markdown(f"""
                <div class="breakdown-card">
                    <span class="breakdown-key" style="font-size:0.88rem; letter-spacing:1px;">
                        CALCULATION BREAKDOWN
                    </span><br/><br/>
                    <span class="breakdown-key">Analyst&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</span>
                    <span class="breakdown-val">: {analyst_name.strip()}</span><br/>
                    <span class="breakdown-key">Microscope&nbsp;&nbsp;&nbsp;</span>
                    <span class="breakdown-val">: {apparatus_label}</span><br/>
                    <span class="breakdown-key">Magnification</span>
                    <span class="breakdown-val">: {amp_quotient:,}×</span><br/>
                    <span class="breakdown-key">Observed Size</span>
                    <span class="breakdown-val">: {retinal_proj_val} mm</span><br/>
                    <span class="breakdown-key">Formula&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</span>
                    <span class="breakdown-val">: {retinal_proj_val} ÷ {amp_quotient}</span><br/>
                    <span class="breakdown-key">Real (mm)&nbsp;&nbsp;&nbsp;&nbsp;</span>
                    <span class="breakdown-val">: {raw_mm_result:.12f} mm</span><br/>
                    <span class="breakdown-key">Converted&nbsp;&nbsp;&nbsp;&nbsp;</span>
                    <span class="breakdown-val">: {corpuscular_mag:.8f} {dimensional_unit}</span><br/>
                    <span class="breakdown-key">Timestamp&nbsp;&nbsp;&nbsp;&nbsp;</span>
                    <span class="breakdown-val">: {utc_now} UTC</span>
                </div>
                """, unsafe_allow_html=True)

                st.success("Calculation saved to the computation ledger.")


# ─── Ledger (history) tab ─────────────────────────────────────────────────────

def render_ledger_tab():
    st.markdown('<div class="glow-heading">Computation Ledger — All Records</div>', unsafe_allow_html=True)

    action_col1, action_col2, action_col3 = st.columns([1, 1, 5])
    with action_col1:
        if st.button("↺  Refresh", key="ledger_refresh"):
            st.rerun()
    with action_col2:
        if st.button("✕  Clear All", key="ledger_clear_all"):
            expunge_entire_ledger()
            st.warning("All computation records have been deleted.")
            st.rerun()

    st.markdown("<br/>", unsafe_allow_html=True)

    ledger_rows = retrieve_ledger_entries()

    if not ledger_rows:
        st.markdown(
            '<div class="empty-ledger">No computation records found in the ledger.</div>',
            unsafe_allow_html=True,
        )
        return

    import pandas as pd

    column_headings = [
        "ID", "Analyst", "Microscope",
        "Observed (mm)", "Real Size", "Unit", "Timestamp (UTC)"
    ]
    ledger_dataframe = pd.DataFrame(ledger_rows, columns=column_headings)
    st.dataframe(ledger_dataframe, use_container_width=True, hide_index=True)

    st.markdown("<br/>", unsafe_allow_html=True)
    st.markdown(
        '<div class="glow-heading">Delete a Specific Record</div>',
        unsafe_allow_html=True,
    )

    del_col_a, del_col_b, del_col_c = st.columns([1, 1, 5])
    with del_col_a:
        target_record_id = st.number_input(
            "Record ID", min_value=1, step=1, value=1, key="del_record_id",
            label_visibility="collapsed"
        )
    with del_col_b:
        if st.button("Delete Record", key="del_single_record"):
            excise_entry_by_id(int(target_record_id))
            st.success(f"Record ID {int(target_record_id)} has been removed.")
            st.rerun()
    with del_col_c:
        st.caption(f"Enter the ID from the table above, then click Delete Record.")


# ─── Application entry point ──────────────────────────────────────────────────

def main():
    bootstrap_ledger()
    inject_dark_scientific_stylesheet()
    render_page_header()

    calculator_tab, ledger_tab = st.tabs([
        "  🔬  CALCULATOR  ",
        "  🗃  COMPUTATION LEDGER  ",
    ])

    with calculator_tab:
        render_calculator_tab()

    with ledger_tab:
        render_ledger_tab()


if __name__ == "__main__":
    main()
