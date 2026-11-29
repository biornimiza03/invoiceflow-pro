
"""InvoiceFlow Pro — Smart Invoice Directory and Archived Invoice Workspace."""

import hashlib
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

import streamlit as st
from invoiceflow.ui.page_hero import render_page_hero

from invoiceflow.cloud_contacts import list_contacts
from invoiceflow.hover_effects import apply_hover_effects
from invoiceflow.cloud_invoice_details import render_invoice_details
from invoiceflow.cloud_saved_compat import (
    create_saved_invoice,
    initialize_invoice_store,
    list_archived_invoices,
    list_saved_invoices,
    restore_saved_invoice,
)


def reset_invoice_filters():
    """Return search, filters and sorting to their default values."""
    st.session_state["directory_search"] = ""
    st.session_state["directory_type"] = "All"
    st.session_state["directory_status"] = "All"
    st.session_state["directory_currency"] = "All"
    st.session_state["directory_sort"] = "Newest issue date"


def as_decimal(value):
    """Convert a stored display amount to a number for sorting."""
    try:
        return Decimal(str(value).replace(",", ""))
    except (InvalidOperation, ValueError, TypeError):
        return Decimal("0")


# =====================================================
# SHARED PAGE STYLES
# =====================================================

PAGE_CSS = """
<style>

.if-stat-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 16px;
    margin: 20px 0 30px;
}

.if-stat-card {
    background: #fff;
    border: 1px solid #dee7e9;
    border-radius: 16px;
    padding: 22px;
    min-height: 155px;
    box-shadow: 0 4px 18px rgba(20, 40, 50, .035);
    transition: transform .2s ease, box-shadow .2s ease;
}

.if-stat-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 28px rgba(20, 40, 50, .09);
}

.if-stat-primary {
    background: linear-gradient(125deg, #173f3b, #11745d);
    border-color: transparent;
}

.if-stat-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    margin-bottom: 17px;
}

.if-stat-label {
    font-size: 13px;
    font-weight: 600;
    color: #5e7180;
}

.if-stat-icon {
    display: grid;
    place-items: center;
    width: 34px;
    height: 34px;
    border-radius: 10px;
    background: #f0f4f6;
    font-size: 18px;
}

.if-stat-value {
    font-size: 34px;
    font-weight: 750;
    letter-spacing: -1px;
    color: #172c3a;
    margin-bottom: 9px;
}

.if-stat-description {
    font-size: 11px;
    color: #83919d;
}

.if-stat-primary .if-stat-label,
.if-stat-primary .if-stat-description {
    color: #d7f6ec;
}

.if-stat-primary .if-stat-value {
    color: #fff;
}

/* ============================================
   PREMIUM ARCHIVE SUMMARY
============================================ */

.if-archive-summary {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    padding: 20px 23px;
    margin: 18px 0 22px;
    border-radius: 16px;
    background: linear-gradient(120deg, #fff, #f5fbf8);
    border: 1px solid #dbe9e4;
    box-shadow: 0 5px 18px rgba(17, 40, 52, .04);
}

.if-archive-summary-title {
    font-size: 16px;
    font-weight: 750;
    color: #193746;
    margin-bottom: 5px;
}

.if-archive-summary-text {
    font-size: 12px;
    color: #718894;
    line-height: 1.6;
}

.if-archive-counter {
    flex-shrink: 0;
    min-width: 64px;
    text-align: center;
    background: #e8f7f0;
    border-radius: 12px;
    padding: 10px 16px;
    font-size: 27px;
    font-weight: 800;
    color: #087d64;
}

/* ============================================
   EMPTY ARCHIVE
============================================ */

.if-archive-empty {
    display: flex;
    align-items: center;
    gap: 17px;
    padding: 25px;
    border: 1px solid #dbe9e4;
    border-radius: 17px;
    background: linear-gradient(120deg, #fff, #f8fcfa);
    margin: 16px 0;
}

.if-archive-empty-icon {
    display: grid;
    place-items: center;
    width: 50px;
    height: 50px;
    flex-shrink: 0;
    border-radius: 14px;
    background: #e8f7f0;
    color: #0b8968;
    font-size: 24px;
}

.if-archive-empty-title {
    color: #193746;
    font-size: 18px;
    font-weight: 750;
    margin-bottom: 6px;
}

.if-archive-empty-text {
    color: #758b97;
    font-size: 13px;
    line-height: 1.6;
}

/* ============================================
   RESTORE PANEL
============================================ */

.st-key-archive_restore_panel {
    border: 1px solid #dbe9e4 !important;
    background: #fff !important;
    border-radius: 17px !important;
    padding: 21px 23px !important;
    margin-top: 22px;
    box-shadow: 0 5px 18px rgba(17, 40, 52, .04);
}

.if-restore-title {
    color: #193746;
    font-size: 18px;
    font-weight: 750;
    margin: 0 0 5px;
}

.if-restore-description {
    color: #748995;
    font-size: 12px;
    line-height: 1.6;
    margin-bottom: 8px;
}

/* ============================================
   RESPONSIVE
============================================ */

@media (max-width: 1000px) {
    .if-stat-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

@media (max-width: 600px) {
    .if-stat-grid {
        grid-template-columns: 1fr;
    }

    .if-archive-summary {
        padding: 17px;
    }

    .if-archive-empty {
        padding: 18px;
    }

    .st-key-archive_restore_panel {
        padding: 16px !important;
    }
}

@media (prefers-reduced-motion: reduce) {
    .if-stat-card {
        transition: none;
    }

    .if-stat-card:hover {
        transform: none;
    }
}

</style>
"""


# =====================================================
# INVOICE DIRECTORY — STATISTICS
# =====================================================

def render_invoice_stats(invoices):

    paid_count = sum(
        str(row.get("Payment", "")).lower() == "paid"
        for row in invoices
    )

    partial_count = sum(
        str(row.get("Payment", "")).lower() == "partial"
        for row in invoices
    )

    unpaid_count = sum(
        str(row.get("Payment", "")).lower() == "unpaid"
        for row in invoices
    )

    items = [
        (
            "Active Invoices",
            len(invoices),
            "📄",
            "Total active invoice records",
        ),
        (
            "Fully Paid",
            paid_count,
            "✅",
            "Invoices with no remaining balance",
        ),
        (
            "Partially Paid",
            partial_count,
            "🕒",
            "Payments recorded, balance remaining",
        ),
        (
            "Unpaid",
            unpaid_count,
            "⚠️",
            "Invoices awaiting payment",
        ),
    ]

    blocks = []

    for index, (label, value, icon, description) in enumerate(items):

        primary = " if-stat-primary" if index == 0 else ""

        blocks.append(
            f'<div class="if-stat-card{primary}">'
            f'<div class="if-stat-header">'
            f'<span class="if-stat-label">{label}</span>'
            f'<span class="if-stat-icon" aria-hidden="true">{icon}</span>'
            '</div>'
            f'<div class="if-stat-value">{value}</div>'
            f'<div class="if-stat-description">{description}</div>'
            '</div>'
        )

    st.html(
        '<div class="if-stat-grid">'
        + "".join(blocks)
        + '</div>'
    )


# =====================================================
# TAB 1 — INVOICE DIRECTORY
# =====================================================

def render_invoice_directory():

    invoices = list_saved_invoices()

    st.subheader("Invoice Directory")

    st.caption(
        "Search and filter active invoices, "
        "then open one for details and actions."
    )

    render_invoice_stats(invoices)

    if not invoices:

        st.info(
            "No active invoices yet. "
            "Use the Create Invoice tab to add one."
        )

        return

    # -----------------------------------------
    # SEARCH AND FILTERS
    # -----------------------------------------

    st.markdown("#### Find Invoices")

    search_col, type_col, status_col, currency_col = st.columns(
        [2.4, 1, 1, 1]
    )

    with search_col:

        search_term = st.text_input(
            "Search number or contact",
            placeholder="e.g. INV-1001 or Alpha Services",
            key="directory_search",
        ).strip().casefold()

    types = sorted({
        str(row["Type"])
        for row in invoices
    })

    statuses = sorted({
        str(row["Payment"])
        for row in invoices
    })

    currencies = sorted({
        str(row["Currency"])
        for row in invoices
    })

    with type_col:

        type_filter = st.selectbox(
            "Invoice type",
            ["All"] + types,
            key="directory_type",
        )

    with status_col:

        status_filter = st.selectbox(
            "Payment status",
            ["All"] + statuses,
            key="directory_status",
        )

    with currency_col:

        currency_filter = st.selectbox(
            "Currency",
            ["All"] + currencies,
            key="directory_currency",
        )

    # -----------------------------------------
    # SORTING
    # -----------------------------------------

    sort_col, reset_col = st.columns([3, 1])

    with sort_col:

        sort_option = st.selectbox(
            "Sort invoices by",
            [
                "Newest issue date",
                "Oldest issue date",
                "Due date (earliest)",
                "Highest total",
                "Lowest total",
                "Invoice number (A–Z)",
            ],
            key="directory_sort",
        )

    with reset_col:

        st.button(
            "Reset filters",
            on_click=reset_invoice_filters,
            key="directory_reset",
            use_container_width=True,
        )

    # -----------------------------------------
    # FILTER INVOICES
    # -----------------------------------------

    filtered = []

    for row in invoices:

        query_text = (
            f"{row['Invoice']} {row['Contact']}"
        ).casefold()

        if search_term and search_term not in query_text:
            continue

        if type_filter != "All" and row["Type"] != type_filter:
            continue

        if status_filter != "All" and row["Payment"] != status_filter:
            continue

        if currency_filter != "All" and row["Currency"] != currency_filter:
            continue

        filtered.append(row)

    # -----------------------------------------
    # SORT INVOICES
    # -----------------------------------------

    if sort_option == "Newest issue date":

        filtered.sort(
            key=lambda row: str(row["Issued"]),
            reverse=True,
        )

    elif sort_option == "Oldest issue date":

        filtered.sort(
            key=lambda row: str(row["Issued"]),
        )

    elif sort_option == "Due date (earliest)":

        filtered.sort(
            key=lambda row: str(row["Due"]),
        )

    elif sort_option == "Highest total":

        filtered.sort(
            key=lambda row: as_decimal(row["Total"]),
            reverse=True,
        )

    elif sort_option == "Lowest total":

        filtered.sort(
            key=lambda row: as_decimal(row["Total"]),
        )

    else:

        filtered.sort(
            key=lambda row: str(row["Invoice"]).casefold(),
        )

    # -----------------------------------------
    # RESULTS
    # -----------------------------------------

    st.caption(
        f"Showing {len(filtered)} of "
        f"{len(invoices)} active invoices"
    )

    if not filtered:

        st.info(
            "No invoices match your filters. "
            "Change or reset the filters above."
        )

        return

    st.markdown("#### Invoice Records")

    st.caption(
        "Click an invoice row to open its "
        "details, payments and actions."
    )

    status_labels = {
        "paid": "🟢 Fully Paid",
        "partial": "🟠 Partially Paid",
        "unpaid": "🔴 Unpaid",
    }

    display_rows = []

    for row in filtered:

        payment_status = str(
            row.get("Payment") or ""
        ).strip().lower()

        display_rows.append({
            "Invoice": row["Invoice"],
            "Contact": row["Contact"],
            "Type": row["Type"],
            "Issued": row["Issued"],
            "Due": row["Due"],
            "Currency": row["Currency"],
            "Total": float(as_decimal(row["Total"])),
            "Payment Status": status_labels.get(
                payment_status,
                str(row.get("Payment", "")),
            ),
        })

    # Preserve correct selection when sorting or filtering.

    signature = "|".join(
        str(row["ID"])
        for row in filtered
    )

    signature_hash = hashlib.sha256(
        signature.encode("utf-8")
    ).hexdigest()[:16]

    table_event = st.dataframe(
        display_rows,
        hide_index=True,
        width="stretch",
        row_height=38,
        on_select="rerun",
        selection_mode="single-row",
        key=f"invoice_table_{signature_hash}",
        column_config={
            "Invoice": st.column_config.TextColumn(
                "Invoice Number",
                width="medium",
            ),
            "Contact": st.column_config.TextColumn(
                "Customer / Supplier",
                width="large",
            ),
            "Total": st.column_config.NumberColumn(
                "Total",
                format="%.2f",
            ),
            "Payment Status": st.column_config.TextColumn(
                "Payment Status",
                width="medium",
            ),
        },
    )

    selected_rows = table_event.selection.rows

    if selected_rows:

        selected_index = selected_rows[0]

        if 0 <= selected_index < len(filtered):

            render_invoice_details(
                selected_invoice_id=filtered[selected_index]["ID"]
            )

    else:

        st.info(
            "Select an invoice in the table "
            "above to view its details."
        )


# =====================================================
# TAB 2 — CREATE INVOICE
# =====================================================


def render_create_invoice():
    from html import escape
    from invoiceflow.cloud_saved_compat import calculate_amounts

    # Reset selected fields after a successful save.
    if st.session_state.pop("ci_reset_after_save", False):
        for key in (
            "ci_invoice_number_v2",
            "ci_subtotal_v2",
            "ci_vat_v2",
        ):
            st.session_state.pop(key, None)

    # Presentation-only design system. Auth, RLS, validation, and persistence
    # still come from the same cloud services as before.
    st.html("""
    <style>
    /* =====================================
       SAVED INVOICES — EXECUTIVE DESIGN
       Scoped to this page; no backend changes.
       ===================================== */
    .stTabs [data-baseweb="tab-list"] {
        gap:7px!important;
        border:0!important;
        padding:5px 0 13px!important;
    }
    .stTabs [role="tab"] {
        border-radius:11px!important;
        border:1px solid #DCE8E6!important;
        background:#fff!important;
        padding:10px 17px!important;
        color:#506C78!important;
        font-size:12px!important;
        font-weight:730!important;
        min-height:41px!important;
        transition:background .16s ease,color .16s ease,border-color .16s ease;
    }
    .stTabs [role="tab"]:hover {
        background:#F0F9F5!important;
        color:#08795F!important;
    }
    .stTabs [role="tab"][aria-selected="true"] {
        background:#E8F7F0!important;
        border-color:#8ACCB3!important;
        color:#067C61!important;
        box-shadow:0 3px 10px rgba(6,124,97,.06)!important;
    }
    .stTabs [role="tab"] p {font-weight:inherit!important;color:inherit!important}
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] {display:none!important}

    .ci-header {
        display:flex;
        align-items:center;
        justify-content:space-between;
        flex-wrap:wrap;
        gap:15px;
        padding:22px 1px 18px;
    }
    .ci-eyebrow {
        color:#0A876E;font-size:10px;font-weight:850;
        letter-spacing:1.7px;margin-bottom:10px;
    }
    .ci-title {
        color:#183848;font-size:clamp(24px,2.2vw,29px);
        font-weight:830;letter-spacing:-.7px;line-height:1.2;
        margin-bottom:9px;
    }
    .ci-description {
        color:#738996;font-size:12px;line-height:1.65;max-width:670px;
    }
    .ci-secure-badge {
        display:inline-flex;align-items:center;gap:7px;
        white-space:nowrap;border-radius:30px;
        background:#E9F8F0;border:1px solid #C8EBDD;
        color:#087D64;padding:9px 12px;font-size:11px;font-weight:760;
    }
    .ci-badge-dot {width:7px;height:7px;background:#0BA77E;border-radius:50%}
    .ci-overview {
        display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;
        margin:19px 0 24px;
    }
    .ci-overview-item {
        display:flex;align-items:center;gap:12px;
        padding:15px 17px;
        background:#fff;border:1px solid #E0EAE8;border-radius:14px;
        box-shadow:0 5px 17px rgba(19,54,64,.025);
    }
    .ci-overview-num {
        flex:none;display:grid;place-items:center;
        width:35px;height:35px;border-radius:12px;
        background:#E9F7F0;color:#087D64;font-size:11px;font-weight:830;
    }
    .ci-overview-item strong {
        display:block;color:#1B3A49;font-size:12px;font-weight:780;
    }
    .ci-overview-item small {
        display:block;color:#81939D;font-size:10px;line-height:1.5;margin-top:3px;
    }
    .ci-type-hint {
        color:#66818B;font-size:12px;line-height:1.65;
        background:#F2F9F6;border:1px solid #DCEDE6;
        border-radius:11px;padding:11px 14px;margin:9px 0 4px;
    }
    .ci-type-hint strong {color:#08795F}

    /* Contact-prerequisite empty state */
    .ci-empty-hero {
        position:relative;overflow:hidden;min-height:240px;
        display:flex;flex-direction:column;justify-content:space-between;
        background:linear-gradient(122deg,#153746,#12594D 67%,#08846B);
        color:#fff;border-radius:19px;padding:27px 30px;
        box-shadow:0 11px 27px rgba(13,84,72,.13);
    }
    .ci-empty-hero:after {
        content:"";width:245px;height:245px;right:-100px;top:-155px;
        position:absolute;border:1px solid rgba(255,255,255,.18);border-radius:50%;
    }
    .ci-empty-marker {
        display:inline-flex;align-items:center;gap:9px;
        font-size:10px;font-weight:830;letter-spacing:1.4px;
        color:#A7F1D5;margin-bottom:24px;
    }
    .ci-empty-marker i {
        display:block;width:8px;height:8px;border-radius:50%;background:#5CF0B1;
    }
    .ci-empty-hero h3 {
        font-size:clamp(22px,2.1vw,29px);font-weight:840;
        letter-spacing:-.6px;line-height:1.2;margin:0 0 11px;color:#fff;
    }
    .ci-empty-hero p {
        font-size:12px;line-height:1.8;color:#D9F0E9;
        max-width:550px;margin:0;
    }
    .ci-empty-footer {
        margin-top:21px;font-size:11px;color:#B7E8D8;
    }
    .st-key-ci_onboard_action {
        background:#FFF!important;border:1px solid #DDE9E6!important;
        border-radius:19px!important;padding:23px!important;
        min-height:240px!important;
        box-shadow:0 5px 18px rgba(23,58,67,.035);
    }
    .ci-action-eyebrow {
        color:#0C896C;font-size:10px;letter-spacing:1.3px;
        font-weight:830;margin-bottom:11px;
    }
    .ci-action-title {
        color:#183B49;font-size:18px;font-weight:820;
        line-height:1.35;margin:0 0 9px;
    }
    .ci-action-desc {
        color:#738995;font-size:12px;line-height:1.7;margin:0 0 20px;
    }
    .ci-action-foot {
        border-top:1px solid #E8EFED;margin-top:15px;
        padding-top:12px;color:#7D9199;font-size:11px;line-height:1.6;
    }
    .st-key-ci_onboard_action [data-testid="stPageLink"] a,
    .st-key-ci_onboard_action a[data-testid="stPageLink-NavLink"] {
        background:#0B8569!important;color:white!important;
        border:1px solid #0B8569!important;border-radius:11px!important;
        font-weight:750!important;text-decoration:none!important;
        padding:12px 16px!important;
        box-shadow:0 7px 18px rgba(9,123,96,.14);
    }
    .st-key-ci_onboard_action [data-testid="stPageLink"] a:hover {
        background:#086B55!important;
    }
    .ci-after-note {
        display:flex;align-items:center;gap:10px;
        margin:16px 0 7px;color:#748B95;font-size:11px;line-height:1.6;
    }
    .ci-after-dot {
        width:8px;height:8px;border-radius:50%;background:#10A078;flex:none;
    }

    /* Active invoice form styling — same fields and backend calls */
    .st-key-ci_form_workspace {
        border:1px solid #DDE9E5!important;
        border-radius:20px!important;background:#FFF!important;
        padding:23px 28px!important;
        box-shadow:0 8px 25px rgba(17,55,60,.045);
        margin-top:16px;
    }
    .ci-step {
        display:flex;align-items:center;gap:12px;
        margin:19px 0 15px;
    }
    .ci-step-number {
        display:grid;place-items:center;flex:none;
        width:34px;height:34px;border-radius:11px;
        background:#E7F7EF;color:#087A61;
        font-weight:830;font-size:12px;
    }
    .ci-step-title {color:#193846;font-size:16px;font-weight:800}
    .ci-summary {
        background:linear-gradient(115deg,#173849,#145246 65%,#09826A);
        border-radius:17px;padding:24px 27px;color:#fff;margin:21px 0;
        box-shadow:0 10px 23px rgba(18,76,66,.12);
    }
    .ci-summary-label {
        color:#C8EBDF;font-size:10px;font-weight:820;letter-spacing:1.3px;
    }
    .ci-summary-amount {
        color:#fff;font-size:34px;font-weight:850;
        letter-spacing:-1px;margin:12px 0 16px;
    }
    .ci-summary-row {
        display:flex;align-items:center;justify-content:space-between;
        gap:12px;padding:7px 0;font-size:12px;color:#D6F1E6;
    }
    .ci-summary-total {
        border-top:1px solid rgba(255,255,255,.22);
        margin-top:8px;padding-top:14px;color:#fff;font-weight:830;
    }
    .ci-footer-note {
        color:#718995;font-size:11px;line-height:1.7;padding:9px 0 12px;
    }
    .st-key-ci_save_button button {
        min-height:49px!important;border-radius:11px!important;
        font-size:13px!important;font-weight:780!important;
    }
    @media(max-width:980px) {
        .ci-overview {grid-template-columns:1fr}
    }
    @media(max-width:680px) {
        .ci-empty-hero {padding:23px 21px;min-height:220px}
        .st-key-ci_onboard_action {padding:20px!important;min-height:auto!important}
        .st-key-ci_form_workspace {padding:17px!important}
        .ci-summary {padding:19px}
        .stTabs [role="tab"] {padding:9px 11px!important;font-size:11px!important}
    }
    @media(prefers-reduced-motion:reduce) {
        .stTabs [role="tab"] {transition:none!important}
    }
    </style>
    """)

    st.html("""
    <section class="ci-header">
        <div>
            <div class="ci-eyebrow">INVOICE MANAGEMENT / CREATE</div>
            <div class="ci-title">Create a new invoice</div>
            <div class="ci-description">
                Build a purchase or sales invoice in three clear steps.
                Every saved record belongs to your private cloud workspace.
            </div>
        </div>
        <div class="ci-secure-badge">
            <span class="ci-badge-dot"></span> Secure cloud storage
        </div>
    </section>
    """)

    invoice_type = st.segmented_control(
        "Invoice Type",
        options=["Purchase", "Sale"],
        default="Purchase",
        selection_mode="single",
        key="ci_invoice_type_v2",
    ) or "Purchase"

    required_contact_type = (
        "Supplier"
        if invoice_type == "Purchase"
        else "Customer"
    )

    st.html("""
    <div class="ci-type-hint">
        <strong>Purchase</strong> = invoice received from a supplier.
        &nbsp; <strong>Sale</strong> = invoice issued to a customer.
    </div>
    <div class="ci-overview">
        <div class="ci-overview-item">
            <span class="ci-overview-num">01</span>
            <span><strong>Select invoice type</strong>
            <small>Purchase or sale</small></span>
        </div>
        <div class="ci-overview-item">
            <span class="ci-overview-num">02</span>
            <span><strong>Choose business contact</strong>
            <small>Linked customer or supplier</small></span>
        </div>
        <div class="ci-overview-item">
            <span class="ci-overview-num">03</span>
            <span><strong>Complete invoice details</strong>
            <small>Dates, values and tax</small></span>
        </div>
    </div>
    """)

    contacts = list_contacts()

    available_contacts = [
        contact
        for contact in contacts
        if contact["contact_type"] == required_contact_type
    ]

    if not available_contacts:
        # Empty state is presentation-only: this is still the same prerequisite.
        contact_name = escape(required_contact_type.lower())
        left, right = st.columns([1.65, 1], gap="large")

        with left:
            st.html(f"""
            <section class="ci-empty-hero">
                <div>
                    <div class="ci-empty-marker"><i></i> SETUP REQUIRED</div>
                    <h3>Your first {contact_name} comes first.</h3>
                    <p>
                        There are no {contact_name} contacts in your private
                        workspace yet. Add one in Customers &amp; Suppliers,
                        then return here to create your invoice.
                    </p>
                </div>
                <div class="ci-empty-footer">
                    Your invoice draft starts after a contact is selected.
                </div>
            </section>
            """)

        with right:
            with st.container(border=True, key="ci_onboard_action"):
                st.html(f"""
                <div class="ci-action-eyebrow">NEXT STEP / CONTACTS</div>
                <div class="ci-action-title">
                    Add a {contact_name} to continue
                </div>
                <p class="ci-action-desc">
                    Create a contact once. You can reuse it across future
                    invoices and keep records connected.
                </p>
                """)
                st.page_link(
                    "pages/cloud_contacts.py",
                    label=f"Create Your First {required_contact_type}",
                    icon=":material/person_add:",
                    width="stretch",
                )
                st.html("""
                <div class="ci-action-foot">
                    Prefer a different invoice type? Switch between
                    Purchase and Sale above.
                </div>
                """)

        st.html("""
        <div class="ci-after-note">
            <span class="ci-after-dot"></span>
            Contact records are saved in Supabase and protected by your
            authenticated workspace's access rules.
        </div>
        """)
        return

    contact_labels = {
        contact["id"]: contact["name"]
        for contact in available_contacts
    }

    with st.container(
        border=True,
        key="ci_form_workspace",
    ):
        st.html("""
        <div class="ci-step">
            <span class="ci-step-number">01</span>
            <span class="ci-step-title">
                Business Information
            </span>
        </div>
        """)

        contact_id = st.selectbox(
            required_contact_type,
            options=list(contact_labels),
            format_func=lambda value: contact_labels[value],
            key=f"ci_contact_{required_contact_type.lower()}",
        )

        invoice_number = st.text_input(
            "Invoice Number",
            placeholder="INV-2026-001",
            key="ci_invoice_number_v2",
        )

        st.html("""
        <div class="ci-step">
            <span class="ci-step-number">02</span>
            <span class="ci-step-title">
                Invoice Dates
            </span>
        </div>
        """)

        date_col, due_col = st.columns(2)

        with date_col:
            invoice_date = st.date_input(
                "Invoice Date",
                value=date.today(),
                key="ci_date_v2",
            )

        with due_col:
            due_date = st.date_input(
                "Due Date",
                value=date.today() + timedelta(days=14),
                key="ci_due_date_v2",
            )

        st.html("""
        <div class="ci-step">
            <span class="ci-step-number">03</span>
            <span class="ci-step-title">
                Amounts & Tax
            </span>
        </div>
        """)

        currency = st.selectbox(
            "Currency",
            options=["EUR", "USD", "ALL"],
            key="ci_currency_v2",
        )

        amount_col, vat_col = st.columns(2)

        with amount_col:
            subtotal = st.text_input(
                "Subtotal",
                value="100.00",
                key="ci_subtotal_v2",
                help="Enter a positive amount with up to two decimals.",
            )

        with vat_col:
            vat_rate = st.text_input(
                "VAT Rate (%)",
                value="20",
                key="ci_vat_v2",
                help="VAT must be between 0% and 100%.",
            )

        # Reuse the existing financial calculation logic.
        # This keeps the preview consistent with saved invoices.
        calculation_error = None

        try:
            subtotal_cents, _, total_cents = calculate_amounts(
                subtotal,
                vat_rate,
            )
        except ValueError as error:
            calculation_error = str(error)

        if calculation_error:
            st.info(
                "Enter valid amounts to see the invoice total. "
                + calculation_error
            )
        else:
            vat_cents = total_cents - subtotal_cents

            st.html(f"""
            <div class="ci-summary">
                <div class="ci-summary-label">
                    INVOICE SUMMARY
                </div>

                <div class="ci-summary-amount">
                    {total_cents / 100:,.2f} {currency}
                </div>

                <div class="ci-summary-row">
                    <span>Subtotal</span>
                    <strong>
                        {subtotal_cents / 100:,.2f} {currency}
                    </strong>
                </div>

                <div class="ci-summary-row">
                    <span>VAT ({escape(str(vat_rate))}%)</span>
                    <strong>
                        {vat_cents / 100:,.2f} {currency}
                    </strong>
                </div>

                <div class="ci-summary-row ci-summary-total">
                    <span>Total Invoice Amount</span>
                    <strong>
                        {total_cents / 100:,.2f} {currency}
                    </strong>
                </div>
            </div>
            """)

        st.html("""
        <div class="ci-footer-note">
            Invoice values are validated before saving.
            Payments are registered separately in Payments.
        </div>
        """)

        with st.container(key="ci_save_button"):
            submitted = st.button(
                "Save Invoice",
                icon=":material/save:",
                type="primary",
                use_container_width=True,
                disabled=calculation_error is not None,
                key="ci_submit_v2",
            )

    if submitted:
        try:
            new_id = create_saved_invoice(
                invoice_type=invoice_type,
                contact_id=contact_id,
                invoice_number=invoice_number,
                invoice_date=invoice_date.isoformat(),
                due_date=due_date.isoformat(),
                currency=currency,
                subtotal=subtotal,
                vat_rate=vat_rate,
            )
        except ValueError as error:
            st.error(str(error))
        else:
            st.session_state["saved_invoice_notice"] = (
                f"Invoice #{new_id} saved successfully."
            )
            st.session_state["ci_reset_after_save"] = True
            st.rerun()



# =====================================================
# TAB 3 — ARCHIVED INVOICES
# =====================================================

def render_archived_invoices():

    st.subheader("Archived Invoices")

    st.caption(
        "Archived records can be restored "
        "without losing their history."
    )

    archived = list_archived_invoices()

    # -----------------------------------------
    # EMPTY ARCHIVE
    # -----------------------------------------

    if not archived:

        st.html("""
        <div class="if-archive-empty">

            <div class="if-archive-empty-icon"
                 aria-hidden="true">
                ▤
            </div>

            <div>
                <div class="if-archive-empty-title">
                    Your archive is empty
                </div>

                <div class="if-archive-empty-text">
                    No invoices have been archived yet.
                    Archived invoices will appear here,
                    ready to be restored when needed.
                </div>
            </div>

        </div>
        """)

        return

    # -----------------------------------------
    # ARCHIVE SUMMARY CARD
    # -----------------------------------------

    count = len(archived)

    st.html(f"""
    <section class="if-archive-summary"
             aria-label="Archive summary">

        <div>
            <div class="if-archive-summary-title">
                Archived Invoice Records
            </div>

            <div class="if-archive-summary-text">
                Invoices stored in the archive
                and available for restoration.
            </div>
        </div>

        <div class="if-archive-counter"
             aria-label="{count} archived invoices">
            {count}
        </div>

    </section>
    """)

    # -----------------------------------------
    # ARCHIVED INVOICE TABLE
    # -----------------------------------------

    st.dataframe(
        archived,
        hide_index=True,
        width="stretch",
        row_height=39,
    )

    st.caption(
        "Archived invoices keep their "
        "recorded payment history."
    )

    archived_labels = {
        row["ID"]: f"{row['Invoice']} — {row['Contact']}"
        for row in archived
    }

    # -----------------------------------------
    # PREMIUM RESTORE PANEL
    # -----------------------------------------

    with st.container(
        border=True,
        key="archive_restore_panel",
    ):

        st.html("""
        <div class="if-restore-title">
            Restore an Invoice
        </div>

        <div class="if-restore-description">
            Choose an archived invoice to move it back
            to the active directory. Its information
            and payment history are preserved.
        </div>
        """)

        restore_id = st.selectbox(
            "Select Invoice to Restore",
            list(archived_labels),
            format_func=lambda value: archived_labels[value],
            key="restore_invoice_id",
        )

        if st.button(
            "Restore Invoice",
            type="primary",
            key="restore_invoice_btn",
        ):

            try:

                restore_saved_invoice(restore_id)

            except ValueError as error:

                st.error(str(error))

            else:

                st.session_state["saved_invoice_notice"] = (
                    "Invoice restored successfully."
                )

                st.rerun()


# =====================================================
# INITIALIZE PAGE
# =====================================================

initialize_invoice_store()
apply_hover_effects()
st.html(PAGE_CSS)

# =====================================================
# PREMIUM INVOICE DETAILS — FINAL UI POLISH
# =====================================================

st.html("""
<style>

/* Main invoice summary container */

div[class*="st-key-if_invoice_summary"] {
    background: linear-gradient(
        125deg,
        #ffffff 0%,
        #f7fcfa 100%
    ) !important;

    border: 1px solid #dbe8e2 !important;
    border-radius: 19px !important;

    padding: 25px 27px !important;
    margin: 20px 0 24px !important;

    box-shadow:
        0 7px 25px rgba(20, 60, 65, 0.045) !important;
}

/* Invoice number */

div[class*="st-key-if_invoice_summary"] h3 {
    color: #193746 !important;
    font-size: 25px !important;
    font-weight: 780 !important;
    letter-spacing: -0.4px !important;
}

/* Invoice subtitle */

div[class*="st-key-if_invoice_summary"]
[data-testid="stCaptionContainer"] {
    color: #738995 !important;
}

/* Premium individual financial cards */

div[class*="st-key-if_invoice_summary"]
[data-testid="stMetric"] {

    background: #ffffff !important;

    border: 1px solid #dce9e5 !important;
    border-radius: 14px !important;

    padding: 19px 21px !important;

    box-shadow:
        0 4px 15px rgba(20, 55, 60, 0.035) !important;
}

/* Metric labels */

div[class*="st-key-if_invoice_summary"]
[data-testid="stMetricLabel"] p {

    color: #6c8290 !important;
    font-size: 12px !important;
    font-weight: 650 !important;
}

/* Metric values */

div[class*="st-key-if_invoice_summary"]
[data-testid="stMetricValue"] {

    color: #193746 !important;
    font-weight: 750 !important;
}

/* Status box */

div[class*="st-key-if_invoice_summary"]
[data-testid="stAlert"] {

    border-radius: 11px !important;
    box-shadow: none !important;
}

/* The divider between header and financial cards */

div[class*="st-key-if_invoice_summary"] hr {

    border-color: #e0eae6 !important;
    margin: 21px 0 !important;
}

/* =========================================
   INVOICE INFORMATION
========================================= */

div[class*="st-key-if_motion_overview_"] {

    background: #ffffff !important;
    border: 1px solid #dce8e5 !important;

    border-radius: 17px !important;
    padding: 20px 23px !important;

    box-shadow:
        0 5px 18px rgba(18, 55, 60, 0.035) !important;
}

/* Invoice Information title */

div[class*="st-key-if_motion_overview_"] h4 {

    color: #193746 !important;
    font-size: 19px !important;
    font-weight: 750 !important;
}

/* Invoice information table */

div[class*="st-key-if_motion_overview_"]
[data-testid="stDataFrame"] {

    border: 1px solid #e0eae7 !important;
    border-radius: 12px !important;

    overflow: hidden !important;
}

/* Small screens */

@media (max-width: 700px) {

    div[class*="st-key-if_invoice_summary"] {
        padding: 17px !important;
    }

    div[class*="st-key-if_motion_overview_"] {
        padding: 15px !important;
    }
}

</style>
""")


render_page_hero(
    title="Saved Invoices",
    description="Find, review and manage your business invoices in one place.",
    eyebrow="INVOICEFLOW PRO / SAVED INVOICES",
)

# Show success messages after changes.

for notice_key in (
    "saved_invoice_notice",
    "invoice_details_notice",
):

    notice = st.session_state.pop(notice_key, None)

    if notice:
        st.success(notice)


# =====================================================
# PAGE NAVIGATION
# =====================================================

directory_tab, create_tab, archive_tab = st.tabs(
    [
        "Invoice Directory",
        "Create Invoice",
        "Archived Invoices",
    ]
)

with directory_tab:
    render_invoice_directory()

with create_tab:
    render_create_invoice()

with archive_tab:
    render_archived_invoices()
