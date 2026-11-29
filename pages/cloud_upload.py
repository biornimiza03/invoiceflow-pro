
"""InvoiceFlow Pro — Upload & Validation.

CSV/Excel imports live in the Streamlit session, independently of the saved Supabase invoice tables.
Business logic remains in the existing invoiceflow modules.
"""

from html import escape
from zipfile import BadZipFile

import altair as alt
import pandas as pd
import streamlit as st

from invoiceflow.analytics import build_currency_analytics
from invoiceflow.filters import filter_invoices
from invoiceflow.reader import read_invoice_file
from invoiceflow.reporter import build_csv_report, build_excel_report
from invoiceflow.validator import validate_invoices








# ==========================================================
# ONE CONSOLIDATED CSS BLOCK
# ==========================================================

UPLOAD_CSS = """
<style>
/* InvoiceFlow | Upload & Validation — premium workspace */
.if-upload-banner-slot {
    display: flow-root;
    padding: 14px 2px 10px;
    width: 100%;
    box-sizing: border-box;
    overflow: visible;
}
.if-upload-banner {
    isolation: isolate;
    position: relative;
    display: flex;
    flex-direction: column;
    justify-content: center;
    overflow: hidden;
    width: 100%;
    min-height: 150px;
    padding: 30px 34px;
    margin: 0;
    box-sizing: border-box;
    border: 1px solid rgba(255,255,255,.12);
    border-radius: 22px !important;
    background: linear-gradient(112deg,#142D3D 0%,#115447 62%,#078B6D 100%);
    box-shadow: 0 14px 35px rgba(16,57,59,.13);
}
.if-upload-banner::before,
.if-upload-banner::after {
    content: '';
    position: absolute;
    border: 1px solid rgba(232,255,250,.15);
    border-radius: 50%;
    pointer-events: none;
    z-index: 0;
}
.if-upload-banner::before {width: 310px;height:310px;right:-94px;top:-244px}
.if-upload-banner::after {width: 255px;height:255px;right:71px;bottom:-206px}
.if-upload-banner > * {position:relative;z-index:1}
.if-upload-banner .if-up-eyebrow {
    color: #A7F0D9;
    letter-spacing: 1.7px;
    font-size: 10px;
    font-weight: 850;
    margin-bottom: 10px;
}
.if-upload-banner h1 {
    color: #fff !important;
    font-size: clamp(26px,2.6vw,34px) !important;
    line-height:1.15 !important;
    font-weight:830 !important;
    letter-spacing:-.7px;
    margin:0 !important;
}
.if-upload-banner p {
    color: #D8F0E8;
    max-width:700px;
    font-size:13px;
    line-height:1.7;
    margin:11px 0 0;
}
.if-up-journey {
    display:grid;
    grid-template-columns:repeat(5,minmax(0,1fr));
    gap:10px;
    margin:13px 0 8px;
}
.if-up-journey-item {
    display:flex;
    gap:11px;
    align-items:center;
    min-width:0;
    padding:12px 14px;
    border:1px solid #DFEAE8;
    border-radius:13px;
    background:#fff;
    box-shadow:0 3px 15px rgba(26,61,64,.025);
}
.if-up-journey-item.active {
    border-color:#B9DED0;
    background:#F1FAF6;
}
.if-up-journey-index {
    width:27px;height:27px;flex-shrink:0;
    display:grid;place-items:center;
    border-radius:9px;
    border:1px solid #DCEBE5;
    background:#F5FAF8;
    color:#087A5E;
    font-size:11px;
    font-weight:850;
}
.if-up-journey-item.active .if-up-journey-index {
    color:white;
    background:#0B8F70;
    border-color:#0B8F70;
}
.if-up-journey-label {color:#385665;font-size:11px;font-weight:760}
.if-up-heading {margin:25px 0 14px}
.if-up-heading small {
    display:block;
    color:#09836A;
    font-weight:850;
    font-size:10px;
    letter-spacing:1.4px;
    margin-bottom:7px;
}
.if-up-heading h3 {
    color:#193746;
    font-size:20px;
    letter-spacing:-.3px;
    font-weight:800;
    margin:0 0 7px;
}
.if-up-heading p {
    font-size:12px;
    color:#738894;
    line-height:1.6;
    margin:0;
}
/* Upload panel follows the same design system as the finance dashboard. */
.st-key-if_upload_zone {
    background: linear-gradient(132deg,#fff,#F5FBF8) !important;
    border:1px solid #D2E9DE !important;
    border-radius:20px !important;
    padding:22px 24px !important;
    box-shadow:0 8px 24px rgba(17,64,59,.045);
}
.st-key-if_upload_zone [data-testid="stFileUploader"] section {
    background:#fff !important;
    border:1.5px dashed #9ACDB7 !important;
    border-radius:16px !important;
    min-height:145px;
    transition:background-color .18s ease,border-color .18s ease;
}
.st-key-if_upload_zone [data-testid="stFileUploader"] section:hover {
    background:#EFF9F3 !important;
    border-color:#0A9674 !important;
}
.st-key-if_upload_zone [data-testid="stFileUploader"] button {
    background: #E8F8F1 !important;
    border: 1px solid #B6DDCD !important;
    color: #096F57 !important;
    border-radius:10px !important;
    font-weight:750 !important;
}
.st-key-if_upload_zone [data-testid="stFileUploader"] button:hover {
    background: #D6F3E4 !important;
    border-color:#82C5A9 !important;
}
.if-up-upload-kicker {
    display:flex;
    align-items:center;
    gap:11px;
    margin:0 0 18px;
}
.if-up-upload-icon {
    width:42px;height:42px;
    display:grid;place-items:center;
    flex-shrink:0;
    border-radius:13px;
    color:#087B60;
    background:#E2F7EB;
    border:1px solid #CDEBDD;
    font-size:20px;
}
.if-up-upload-title {font-size:16px;font-weight:820;color:#193746}
.if-up-upload-sub {font-size:11px;color:#78909B;margin-top:4px;line-height:1.55}
.if-up-upload-trust {display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 0}
.if-up-upload-trust span {
    background:#fff;
    border:1px solid #DCECE6;
    border-radius:8px;
    padding:6px 9px;
    color:#52756A;
    font-size:10px;
    font-weight:720;
}
.if-up-side {
    background:#183746;
    color:white;
    border-radius:19px;
    padding:24px;
    min-height:100%;
    box-sizing:border-box;
    box-shadow:0 10px 22px rgba(13,43,50,.095);
}
.if-up-side small {display:block;color:#99EBD2;font-size:10px;font-weight:800;letter-spacing:1.5px}
.if-up-side h3 {margin:11px 0 13px;font-size:19px;line-height:1.2;color:white}
.if-up-side p {font-size:12px;line-height:1.75;color:#D5E8E7;margin:0 0 14px}
.if-up-side-row {
    display:flex;gap:10px;align-items:flex-start;
    border-top:1px solid rgba(255,255,255,.15);
    padding:12px 0;
    font-size:12px;
    color:#E0F4EF;
    line-height:1.55;
}
.if-up-side-check {color:#8DEAC9;font-weight:900}
.if-up-side-footer {
    color:#ADD4CC;
    font-size:11px;
    line-height:1.65;
    margin-top:6px;
}
.if-up-tip {
    padding:11px 15px;
    margin:14px 0 1px;
    border-radius:11px;
    background:#EAF7F1;
    border:1px solid #D5EBDD;
    color:#557A6D;
    font-size:11px;
    line-height:1.65;
}
.if-up-file {
    display:flex;
    gap:12px;
    align-items:center;
    justify-content:space-between;
    background:#fff;
    border:1px solid #E0EBE7;
    border-radius:11px;
    padding:11px 14px;
    margin:9px 0;
    color:#254652;
    font-size:12px;
}
.if-up-file-name {font-weight:750;overflow-wrap:anywhere}
.if-up-file-meta {color:#80929B;white-space:nowrap;font-size:11px}
.if-up-empty {
    margin:23px 0 12px;
    padding:26px 25px;
    border:1px solid #D8E9E3;
    border-radius:19px;
    background:#fff;
    box-shadow:0 7px 22px rgba(18,63,58,.035);
}
.if-up-empty-top {display:flex;align-items:center;gap:15px}
.if-up-empty-symbol {display:grid;place-items:center;width:50px;height:50px;
    border-radius:15px;color:#08795D;background:#E7F7ED;font-size:24px;flex-shrink:0}
.if-up-empty h3 {color:#173948;font-size:18px;margin:0 0 7px;font-weight:800}
.if-up-empty p {font-size:12px;line-height:1.7;color:#758A95;margin:0}
.if-up-empty-features {display:flex;flex-wrap:wrap;gap:9px;margin-top:19px}
.if-up-empty-features span {border:1px solid #E3ECE9;background:#F8FBFA;
    border-radius:9px;padding:9px 12px;color:#5E7C88;font-size:11px;font-weight:650}
/* Validation & financial summary cards. */
.if-up-stats {
    display:grid;
    grid-template-columns:repeat(4,minmax(0,1fr));
    gap:14px;
    box-sizing:border-box;
    padding:9px 1px 12px;
    margin:5px -1px 13px;
}
.if-up-stat {
    min-width:0;
    min-height:145px;
    box-sizing:border-box;
    border-radius:17px;
    padding:21px;
    background:#fff;
    border:1px solid #DDE9E8;
    box-shadow:0 7px 21px rgba(18,55,60,.035);
}
.if-up-stat.primary {
    background:linear-gradient(127deg,#125848,#088A70);
    border-color:transparent;
    box-shadow:0 10px 23px rgba(8,122,97,.14);
}
.if-up-stat small {display:block;color:#68808D;font-size:11px;font-weight:750}
.if-up-stat strong {display:block;color:#193746;font-size:clamp(22px,2.1vw,29px);
    font-weight:830;letter-spacing:-.4px;overflow-wrap:anywhere;margin:19px 0 8px}
.if-up-stat span {font-size:11px;color:#859BA5;line-height:1.5}
.if-up-stat.primary small,.if-up-stat.primary span {color:#D5F1E5}
.if-up-stat.primary strong {color:#fff}
.if-up-message {
    display:flex;align-items:flex-start;gap:11px;
    border-radius:13px;border:1px solid #CFE9DC;
    background:#EDF9F2;color:#3C735B;
    font-size:12px;line-height:1.7;
    padding:15px 17px;margin:16px 0;
}
.if-up-message.warn {background:#FFF9EE;border-color:#ECD6AC;color:#8B5915}
.if-up-message i {font-size:17px;font-style:normal;flex-shrink:0}
.st-key-if_up_filters {
    background:#fff !important;
    padding:19px 20px 14px !important;
    border:1px solid #DCE9E5 !important;
    border-radius:18px !important;
    box-shadow:0 5px 17px rgba(19,55,62,.03);
}
.st-key-if_up_results {
    background:#fff !important;
    padding:17px 15px 12px !important;
    border:1px solid #DDE9E6 !important;
    border-radius:17px !important;
}
.st-key-if_up_chart_supplier,
.st-key-if_up_chart_month {
    background:#fff !important;
    border:1px solid #DCE8E5 !important;
    border-radius:18px !important;
    box-shadow:0 5px 18px rgba(20,55,60,.033);
    padding:18px 19px 14px !important;
}
.st-key-if_up_chart_supplier [data-testid="stMarkdownContainer"] p,
.st-key-if_up_chart_month [data-testid="stMarkdownContainer"] p {color:#183746;font-weight:750}
.st-key-if_up_results [data-testid="stDataFrame"] {
    border-radius:12px;
    overflow:hidden;
}
.st-key-if_up_exports {
    background:#fff !important;
    border:1px solid #DDE9E5 !important;
    border-radius:18px !important;
    padding:19px 18px 14px !important;
    box-shadow:0 5px 17px rgba(18,55,61,.035);
}
.st-key-if_up_exports [data-testid="stDownloadButton"] button {
    border-radius:11px !important;
    border:1px solid #B8DCCB !important;
    color:#087A5F !important;
    background:#F9FCFA !important;
    min-height:45px !important;
    font-weight:750 !important;
}
.st-key-if_up_exports [data-testid="stDownloadButton"] button:hover {
    background:#E9F7F0 !important;
}
.st-key-if_up_next [data-testid="stButton"] button {
    border-radius:11px !important;
    min-height:45px !important;
    font-weight:730 !important;
}
@media(max-width:1100px) {
    .if-up-journey {grid-template-columns:repeat(3,minmax(0,1fr))}
    .if-up-stats {grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media(max-width:700px) {
    .if-upload-banner {padding:24px 22px;min-height:133px;border-radius:18px!important}
    .if-upload-banner-slot {padding:12px 1px 8px}
    .if-up-journey {grid-template-columns:repeat(2,minmax(0,1fr))}
    .if-up-stats {grid-template-columns:1fr}
    .st-key-if_upload_zone {padding:16px!important}
    .if-up-file {align-items:flex-start;flex-direction:column;gap:3px}
    .if-up-empty-top {align-items:flex-start}
}
@media(prefers-reduced-motion:reduce) {
    .st-key-if_upload_zone [data-testid="stFileUploader"] section {transition:none!important}
}
</style>
"""


# ==========================================================
# PRESENTATION / FILTER HELPERS
# ==========================================================

def section(step, name, description):
    st.html(
        '<div class="if-up-heading">'
        f'<small>{escape(step)}</small>'
        f'<h3>{escape(name)}</h3>'
        f'<p>{escape(description)}</p>'
        '</div>'
    )


def cards(items):
    blocks = []

    for index, (label, value, note) in enumerate(items):
        variant = " primary" if index == 0 else ""

        blocks.append(
            f'<div class="if-up-stat{variant}">'
            f'<small>{escape(str(label))}</small>'
            f'<strong>{escape(str(value))}</strong>'
            f'<span>{escape(str(note))}</span>'
            '</div>'
        )

    st.html(
        '<div class="if-up-stats">'
        + "".join(blocks)
        + '</div>'
    )


def reset_filters():
    for key, value in {
        "if_up_supplier": "All suppliers",
        "if_up_currency": "All currencies",
        "if_up_payment": "All payments",
        "if_up_validation": "All statuses",
    }.items():
        st.session_state[key] = value


def filter_options(frame, column, placeholder):
    values = sorted(
        {
            str(value).strip()
            for value in frame[column].dropna()
            if str(value).strip()
        },
        key=str.casefold,
    )
    return [placeholder] + values


def ensure_choice(key, choices):
    if (
        key in st.session_state
        and st.session_state[key] not in choices
    ):
        st.session_state[key] = choices[0]


def uploaded_card(uploaded_file):
    st.html(
        '<div class="if-up-file">'
        f'<span class="if-up-file-name">'
        f'📄 {escape(uploaded_file.name)}'
        '</span>'
        f'<span class="if-up-file-meta">'
        f'{uploaded_file.size / 1024:,.1f} KB'
        '</span>'
        '</div>'
    )


# ==========================================================
# PAGE HEADER AND FILE UPLOAD
# ==========================================================

st.html(UPLOAD_CSS)

st.html("""
<div class="if-upload-banner-slot">
  <header class="if-upload-banner">
    <div class="if-up-eyebrow">INVOICEFLOW PRO / DATA IMPORT</div>
    <h1>Upload &amp; Validation</h1>
    <p>Import CSV or Excel invoices, verify each record and turn your
       spreadsheets into clear, actionable financial reports.</p>
  </header>
</div>
<div class="if-up-journey" aria-label="Invoice import workflow">
  <div class="if-up-journey-item active">
    <span class="if-up-journey-index">01</span>
    <span class="if-up-journey-label">Import</span>
  </div>
  <div class="if-up-journey-item">
    <span class="if-up-journey-index">02</span>
    <span class="if-up-journey-label">Validate</span>
  </div>
  <div class="if-up-journey-item">
    <span class="if-up-journey-index">03</span>
    <span class="if-up-journey-label">Review</span>
  </div>
  <div class="if-up-journey-item">
    <span class="if-up-journey-index">04</span>
    <span class="if-up-journey-label">Analyze</span>
  </div>
  <div class="if-up-journey-item">
    <span class="if-up-journey-index">05</span>
    <span class="if-up-journey-label">Export</span>
  </div>
</div>
""")

section(
    "STEP 01 · IMPORT",
    "Upload invoice files",
    "Upload one or more CSV or XLSX files for automatic validation.",
)

upload_main, upload_side = st.columns([1.8, 1], gap="large")

with upload_main:
    with st.container(border=True, key="if_upload_zone"):
        st.html("""
        <div class="if-up-upload-kicker">
          <div class="if-up-upload-icon">⇧</div>
          <div>
            <div class="if-up-upload-title">Choose your invoice files</div>
            <div class="if-up-upload-sub">
              Browse or drag and drop multiple CSV / Excel spreadsheets.
            </div>
          </div>
        </div>
        """)

        files = st.file_uploader(
            "Choose your CSV or Excel files",
            type=["csv", "xlsx"],
            accept_multiple_files=True,
            key="if_upload_files",
        )

        st.html("""
        <div class="if-up-upload-trust">
          <span>CSV &amp; XLSX</span>
          <span>5 MB / file</span>
          <span>Up to 10,000 rows / file</span>
          <span>Multiple files supported</span>
        </div>
        <div class="if-up-tip">
          Imports remain in your current application session.
          They are <strong>not automatically saved</strong> as Supabase invoices.
        </div>
        """)

with upload_side:
    st.html("""
    <aside class="if-up-side">
      <small>SMART IMPORT / CHECKLIST</small>
      <h3>From raw files to reliable insights.</h3>
      <p>One workflow to review spreadsheet records before using them.</p>
      <div class="if-up-side-row"><span class="if-up-side-check">✓</span>
        <span>Check invoice numbers, dates and currencies</span></div>
      <div class="if-up-side-row"><span class="if-up-side-check">✓</span>
        <span>Identify duplicates and incorrect totals</span></div>
      <div class="if-up-side-row"><span class="if-up-side-check">✓</span>
        <span>Export validated rows as Excel or CSV</span></div>
      <div class="if-up-side-footer">
        Your existing saved cloud invoices are unchanged by this import.
      </div>
    </aside>
    """)


if not files:

    st.html("""
    <section class="if-up-empty">
      <div class="if-up-empty-top">
        <div class="if-up-empty-symbol">▤</div>
        <div>
          <h3>Your import workspace is ready</h3>
          <p>Select one or more spreadsheets above to unlock validation results,
             financial summaries, invoice review and downloadable reports.</p>
        </div>
      </div>
      <div class="if-up-empty-features">
        <span>01 · Detect issues</span>
        <span>02 · Review invoices</span>
        <span>03 · Visualize totals</span>
        <span>04 · Export reports</span>
      </div>
    </section>
    """)

    if st.session_state.get("validated_invoices") is not None:
        st.caption(
            "Previously imported session data may still "
            "be visible on Dashboard and Invoices. "
            "New uploads will replace that session dataset."
        )

    st.stop()


# ==========================================================
# READ AND VALIDATE
# ==========================================================

frames = []
failures = []

for uploaded_file in files:

    try:
        invoices = read_invoice_file(uploaded_file)

        invoices["source_file"] = uploaded_file.name

        frames.append(invoices)

        uploaded_card(uploaded_file)

    except (
        ValueError,
        UnicodeError,
        pd.errors.ParserError,
        BadZipFile,
        OSError,
    ) as error:

        failures.append(
            (uploaded_file.name, str(error))
        )


for name, error in failures:
    st.error(f"Unable to import {name}: {error}")


if not frames:

    st.error(
        "No files could be imported. "
        "Check the CSV/Excel format and try again."
    )

    st.stop()


try:

    combined = pd.concat(
        frames,
        ignore_index=True,
    )

    validated = validate_invoices(combined)

except (
    ValueError,
    KeyError,
    TypeError,
) as error:

    st.error(
        f"Unable to validate the uploaded data: {error}"
    )

    st.stop()


st.session_state["validated_invoices"] = validated.copy()

valid_count = int(
    validated["validation_status"].eq("Valid").sum()
)

review_count = len(validated) - valid_count

pass_rate = (
    100 * valid_count / len(validated)
    if len(validated)
    else 0
)

if failures:
    st.warning(
        f"Imported {len(frames)} file(s); "
        f"{len(failures)} failed."
    )
else:
    st.success(
        f"Successfully imported {len(frames)} file(s)."
    )


# ==========================================================
# STEP 02 — VALIDATION
# ==========================================================

section(
    "STEP 02 · VALIDATE",
    "Validation overview",
    "Quality check for imported invoice rows.",
)

cards([
    (
        "Imported rows",
        len(validated),
        "All processed invoice records",
    ),
    (
        "Valid invoices",
        valid_count,
        "Passed validation checks",
    ),
    (
        "Needs review",
        review_count,
        "Rows requiring attention",
    ),
    (
        "Pass rate",
        f"{pass_rate:.0f}%",
        "Valid rows / imported rows",
    ),
])

if review_count:

    st.html(
        '<div class="if-up-message warn">'
        '<i>⚠️</i>'
        '<span>'
        f'<strong>{review_count} invoice(s) need review.</strong> '
        'Check their validation status and issues '
        'before using them.'
        '</span>'
        '</div>'
    )

else:

    st.html(
        '<div class="if-up-message">'
        '<i>✓</i>'
        '<span>'
        '<strong>All imported invoices passed validation.</strong> '
        'Review records and export reports below.'
        '</span>'
        '</div>'
    )


# ==========================================================
# STEP 03 — FILTER AND REVIEW
# ==========================================================

section(
    "STEP 03 · REVIEW",
    "Invoice validation results",
    "Filter records and inspect issues without "
    "changing the saved session dataset.",
)

choices = {
    "if_up_supplier": filter_options(
        validated,
        "supplier",
        "All suppliers",
    ),
    "if_up_currency": filter_options(
        validated,
        "currency",
        "All currencies",
    ),
    "if_up_payment": filter_options(
        validated,
        "payment_status",
        "All payments",
    ),
    "if_up_validation": filter_options(
        validated,
        "validation_status",
        "All statuses",
    ),
}

for key, values in choices.items():
    ensure_choice(key, values)


with st.container(border=True, key="if_up_filters"):
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        supplier = st.selectbox(
            "Supplier",
            choices["if_up_supplier"],
            key="if_up_supplier",
        )

    with c2:
        currency = st.selectbox(
            "Currency",
            choices["if_up_currency"],
            key="if_up_currency",
        )

    with c3:
        payment = st.selectbox(
            "Payment status",
            choices["if_up_payment"],
            key="if_up_payment",
        )

    with c4:
        status = st.selectbox(
            "Validation status",
            choices["if_up_validation"],
            key="if_up_validation",
        )


filtered = filter_invoices(
    validated,
    supplier=supplier,
    currency=currency,
    payment_status=payment,
    validation_status=status,
)


left, right = st.columns(
    [4, 1],
    vertical_alignment="bottom",
)

with left:
    st.caption(
        f"Showing {len(filtered)} of {len(validated)} invoices. "
        "Filters affect the preview only."
    )

with right:
    st.button(
        "Reset filters",
        key="if_up_reset_filters",
        on_click=reset_filters,
        use_container_width=True,
    )


if filtered.empty:

    st.info(
        "No invoices match these filters. "
        "Try resetting the filters."
    )

else:

    # Automatic table height avoids unnecessary blank rows.
    rows_height = min(
        365,
        max(110, (len(filtered) + 1) * 36 + 5),
    )

    with st.container(border=True, key="if_up_results"):
        st.dataframe(
            filtered,
            width="stretch",
            hide_index=True,
            row_height=36,
            height=rows_height,
        )


# ==========================================================
# STEP 04 — FINANCIAL ANALYTICS
# ==========================================================

section(
    "STEP 04 · ANALYZE",
    "Financial analytics",
    "Only valid invoice rows are included; "
    "different currencies are never combined.",
)

valid_rows = validated.loc[
    validated["validation_status"] == "Valid"
]

currencies = sorted({
    str(value).strip().upper()
    for value in valid_rows["currency"].dropna()
    if str(value).strip()
})


if currencies:

    ensure_choice(
        "if_up_reporting_currency",
        currencies,
    )

    selected_currency = st.selectbox(
        "Reporting currency",
        currencies,
        key="if_up_reporting_currency",
    )

    analytics = build_currency_analytics(
        validated,
        selected_currency,
    )

    if analytics is not None:

        cards([
            (
                "Valid invoice value",
                f"{analytics['total']:,.2f} {selected_currency}",
                "Validated total",
            ),
            (
                "Marked paid",
                f"{analytics['paid']:,.2f} {selected_currency}",
                "Imported spreadsheet status",
            ),
            (
                "Marked unpaid",
                f"{analytics['unpaid']:,.2f} {selected_currency}",
                "Imported spreadsheet status",
            ),
            (
                "Currency",
                selected_currency,
                "This currency only",
            ),
        ])

        chart_left, chart_right = st.columns(
            2,
            gap="medium",
        )

        # CHART 1 — INVOICE VALUE BY SUPPLIER

        with chart_left:

            with st.container(border=True, key="if_up_chart_supplier"):

                st.markdown(
                    "**Invoice value by supplier**"
                )

                suppliers_df = analytics["suppliers"]

                if suppliers_df.empty:

                    st.caption(
                        "No supplier values to chart."
                    )

                else:

                    suppliers_chart = (
                        alt.Chart(suppliers_df)
                        .mark_bar(
                            color="#0B9475",
                            size=23,
                            cornerRadiusEnd=6,
                        )
                        .encode(
                            x=alt.X(
                                "total:Q",
                                title=f"Value ({selected_currency})",
                                scale=alt.Scale(zero=True),
                                axis=alt.Axis(
                                    gridColor="#EAF0EE",
                                    domain=False,
                                    tickSize=0,
                                ),
                            ),
                            y=alt.Y(
                                "supplier:N",
                                title=None,
                                sort="-x",
                                axis=alt.Axis(
                                    domain=False,
                                    tickSize=0,
                                    labelLimit=170,
                                ),
                            ),
                            tooltip=[
                                alt.Tooltip("supplier:N", title="Supplier"),
                                alt.Tooltip(
                                    "total:Q",
                                    title=f"Value ({selected_currency})",
                                    format=",.2f",
                                ),
                            ],
                        )
                        .properties(
                            height=max(225, len(suppliers_df) * 35 + 55)
                        )
                        .configure_view(stroke=None)
                    )

                    st.altair_chart(
                        suppliers_chart,
                        use_container_width=True,
                    )

        # CHART 2 — MONTHLY INVOICE VALUE

        with chart_right:

            with st.container(border=True, key="if_up_chart_month"):

                st.markdown(
                    "**Monthly invoice value**"
                )

                monthly_df = analytics["months"]

                if monthly_df.empty:

                    st.caption(
                        "No monthly values to chart."
                    )

                else:

                    monthly_chart = (
                        alt.Chart(monthly_df)
                        .mark_bar(
                            color="#D8A25A",
                            size=32,
                            cornerRadiusTopLeft=7,
                            cornerRadiusTopRight=7,
                        )
                        .encode(
                            x=alt.X(
                                "month:N",
                                title=None,
                                sort=sorted(monthly_df["month"].tolist()),
                                axis=alt.Axis(
                                    labelAngle=0,
                                    domain=False,
                                    tickSize=0,
                                ),
                            ),
                            y=alt.Y(
                                "total:Q",
                                title=f"Value ({selected_currency})",
                                scale=alt.Scale(zero=True),
                                axis=alt.Axis(
                                    gridColor="#EAF0EE",
                                    domain=False,
                                    tickSize=0,
                                ),
                            ),
                            tooltip=[
                                alt.Tooltip("month:N", title="Month"),
                                alt.Tooltip(
                                    "total:Q",
                                    title=f"Value ({selected_currency})",
                                    format=",.2f",
                                ),
                            ],
                        )
                        .properties(height=265)
                        .configure_view(stroke=None)
                    )

                    st.altair_chart(
                        monthly_chart,
                        use_container_width=True,
                    )

        st.caption(
            "Paid/unpaid labels come from the imported spreadsheet, "
            "not verified cash transactions. Saved invoice payments "
            "are recorded separately in Supabase."
        )

else:

    st.info(
        "No valid invoice rows are available "
        "for financial analysis."
    )


# ==========================================================
# STEP 05 — EXPORT
# ==========================================================

section(
    "STEP 05 · EXPORT",
    "Export reports",
    "Download the complete validated import, "
    "including rows needing review.",
)

with st.container(key="if_up_exports"):

    excel_col, csv_col = st.columns(2)

    with excel_col:

        st.download_button(
            "Download Excel Report",
            data=build_excel_report(validated),
            file_name="InvoiceFlow_Report.xlsx",
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
            use_container_width=True,
            key="if_up_export_excel",
        )

    with csv_col:

        st.download_button(
            "Download CSV Report",
            data=build_csv_report(validated),
            file_name="InvoiceFlow_Report.csv",
            mime="text/csv",
            use_container_width=True,
            key="if_up_export_csv",
        )


# ==========================================================
# CONTINUE WORKING
# ==========================================================

section(
    "NEXT STEPS",
    "Continue working",
    "Review imported records or return to your business dashboard.",
)

with st.container(key="if_up_next"):

    invoice_col, dashboard_col = st.columns(2)

    with invoice_col:

        if st.button(
            "Open Invoice Management",
            icon=":material/receipt_long:",
            type="primary",
            use_container_width=True,
            key="if_up_open_invoices",
        ):

            st.switch_page("pages/cloud_invoices.py")

    with dashboard_col:

        if st.button(
            "Open Dashboard",
            icon=":material/dashboard:",
            use_container_width=True,
            key="if_up_open_dashboard",
        ):

            st.switch_page("pages/cloud_dashboard.py")
