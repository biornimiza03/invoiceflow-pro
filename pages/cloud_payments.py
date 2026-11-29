
"""InvoiceFlow Pro — Premium Payments Workspace.

Cloud adapter uses authenticated Supabase RPC for safe payment storage.
Monetary values are never summed across currencies.
"""

from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal
from html import escape

import pandas as pd
import streamlit as st

from invoiceflow.cloud_financial_insights import get_financial_insights
from invoiceflow.financial_visuals import render_financial_intelligence
from invoiceflow.hover_effects import apply_hover_effects
from invoiceflow.payment_status import summarize_invoice_balances
from invoiceflow.cloud_payments_compat import (
    PAYMENT_METHODS,
    initialize_payment_store,
    list_invoice_balances,
    list_payment_history,
    register_payment,
)


# ============================================================
# ONE CONSOLIDATED CSS BLOCK — NO EXTRA CSS TO ADD
# ============================================================

PAYMENTS_CSS = """
<style>
/* InvoiceFlow Pro / Payments — Premium cloud workspace
   Visual styles only. All financial records remain in Supabase. */

/* A unique header selector prevents old global hero CSS from overriding corners. */
.if-pm-hero-slot {
    display: flow-root;
    width: 100%;
    box-sizing: border-box;
    padding: 16px 2px 12px;
    overflow: visible;
}
.if-pm-hero {
    position: relative;
    isolation: isolate;
    box-sizing: border-box;
    display: flex;
    align-items: center;
    width: 100%;
    min-height: 173px;
    margin: 0;
    padding: 32px 38px;
    border: 1px solid rgba(255,255,255,.13);
    border-radius: 22px !important;
    overflow: hidden;
    background: linear-gradient(114deg, #142D3D 0%, #155247 56%, #08886D 100%);
    box-shadow: 0 14px 35px rgba(12,58,61,.125);
}
.if-pm-hero:before, .if-pm-hero:after {
    content: "";
    position: absolute;
    z-index: 0;
    pointer-events: none;
    border: 1px solid rgba(226,255,246,.16);
    border-radius: 50%;
}
.if-pm-hero:before { width: 370px; height: 370px; right:-93px; top:-280px; }
.if-pm-hero:after { width: 260px; height: 260px; right:87px; bottom:-229px; }
.if-pm-hero-content { position:relative; z-index:1; max-width:760px; }
.if-pm-eyebrow {
    color:#A8F0D8; font-size:10px; letter-spacing:1.8px;
    font-weight:820; margin-bottom:11px;
}
.if-pm-hero h1 {
    color:#FFFFFF!important;
    font-size:clamp(26px,2.6vw,35px)!important;
    line-height:1.15!important;
    letter-spacing:-.75px!important;
    font-weight:830!important;
    margin:0!important;
}
.if-pm-hero p {
    max-width:680px;
    margin:12px 0 0;
    color:#DAF1E9!important;
    line-height:1.68;
    font-size:13px;
}
.if-pm-hero-tag {
    display:inline-flex; gap:8px; align-items:center;
    margin-top:18px; padding:6px 11px; border-radius:999px;
    border:1px solid rgba(219,251,236,.24);
    background:rgba(255,255,255,.10);
    color:#E2FFF0; font-size:10px; font-weight:750;
}
.if-pm-hero-tag:before { content:""; width:7px; height:7px; border-radius:50%; background:#8BF3BB; }

/* Section hierarchy */
.if-pay-section { margin: 24px 0 17px; }
.if-pay-section-kicker {
    color:#07866B; font-size:10px; letter-spacing:1.5px;
    font-weight:820; margin-bottom:8px;
}
.if-pay-section h3 {
    color:#1A3848!important; font-size:20px!important;
    letter-spacing:-.35px; font-weight:790!important;
    line-height:1.25; margin:0 0 6px!important;
}
.if-pay-section p { color:#718694; font-size:12px; line-height:1.7; margin:0; }

/* Data-driven, currency-safe KPI tiles */
.if-pay-kpis {
    display:grid;
    grid-template-columns:repeat(var(--if-kpi-columns,4),minmax(0,1fr));
    gap:14px; padding:10px 2px 13px; margin:4px -2px 12px;
    overflow:visible; box-sizing:border-box;
}
.if-pay-kpi {
    box-sizing:border-box; min-width:0; min-height:150px;
    display:flex; flex-direction:column; justify-content:space-between;
    background:#fff; border:1px solid #DBE7E6;
    padding:20px 21px 18px; border-radius:18px;
    box-shadow:0 6px 22px rgba(17,55,62,.043);
    transition:border-color .17s ease,box-shadow .17s ease;
}
.if-pay-kpi:hover { border-color:#B8D8CC; box-shadow:0 10px 26px rgba(17,69,62,.08); }
.if-pay-kpi.primary {
    background:linear-gradient(130deg,#135446 0%,#07876B 100%);
    border-color:transparent;
    box-shadow:0 10px 29px rgba(12,114,82,.13);
}
.if-pay-kpi.highlight-soft { background:#F2FAF6; border-color:#BFE2D1; }
.if-pay-kpi-top { display:flex;justify-content:space-between;align-items:flex-start;gap:12px; }
.if-pay-label { color:#708894; font-size:12px; font-weight:700; line-height:1.4; }
.if-pay-kpi-icon {
    width:34px; height:34px; flex:0 0 34px;
    background:#ECF7F3; color:#0B8166;
    border:1px solid #D9ECE4; border-radius:11px;
    display:grid; place-items:center; font-size:17px; line-height:1;
}
.if-pay-number {
    margin:19px 0 10px; font-size:clamp(23px,2vw,29px);
    line-height:1.13; font-weight:820; letter-spacing:-.6px;
    color:#193848; overflow-wrap:anywhere;
}
.if-pay-detail { color:#82959F; font-size:11px; line-height:1.55; }
.if-pay-kpi.primary .if-pay-label, .if-pay-kpi.primary .if-pay-detail {color:#CFF2E5;}
.if-pay-kpi.primary .if-pay-number {color:#fff;}
.if-pay-kpi.primary .if-pay-kpi-icon {background:#FFFFFF20;color:#E1FFEF;border-color:#FFFFFF35;}

/* Tab navigation: clearer active state, keyboard focus preserved */
[data-testid="stMain"] [data-testid="stTabs"] [role="tablist"],
[data-testid="stMain"] .stTabs [role="tablist"] {
    display:flex!important;flex-wrap:wrap!important;align-items:center!important;
    gap:9px!important;background:transparent!important;
    border:0!important;padding:8px 0 16px!important;
}
[data-testid="stMain"] [data-testid="stTabs"] [role="tab"],
[data-testid="stMain"] .stTabs [role="tab"] {
    min-height:44px!important;box-sizing:border-box!important;
    display:inline-flex!important;justify-content:center!important;align-items:center!important;
    padding:10px 17px!important;
    border-radius:12px!important;border:1px solid #D9E6E3!important;
    background:#fff!important; color:#486673!important;
    font-size:12px!important; font-weight:700!important;
    box-shadow:0 3px 10px rgba(20,60,60,.026)!important;
    transition:color .16s ease,background .16s ease,border-color .16s ease!important;
}
[data-testid="stMain"] [data-testid="stTabs"] [role="tab"] p,
[data-testid="stMain"] .stTabs [role="tab"] p {font:inherit!important;color:inherit!important;}
[data-testid="stMain"] [data-testid="stTabs"] [role="tab"]:hover,
[data-testid="stMain"] .stTabs [role="tab"]:hover {
    background:#ECF8F1!important;color:#09785D!important;border-color:#B1DAC9!important;
}
[data-testid="stMain"] [data-testid="stTabs"] [role="tab"][aria-selected="true"],
[data-testid="stMain"] .stTabs [role="tab"][aria-selected="true"] {
    background:#E3F5EC!important;color:#08745E!important;
    border:1px solid #96CDB5!important;font-weight:780!important;
    box-shadow:inset 0 -2px 0 #099F79!important;
}
[data-testid="stMain"] [data-testid="stTabs"] [data-baseweb="tab-highlight"],
[data-testid="stMain"] [data-testid="stTabs"] [data-baseweb="tab-border"] {display:none!important;}
[data-testid="stMain"] [data-testid="stTabs"] [role="tab"]:focus-visible {
    outline:2px solid #0C9673!important;outline-offset:2px!important;
}

/* High-quality zero-data state: no fictitious values */
.if-pay-empty {
    position:relative; overflow:hidden; display:grid;
    grid-template-columns:minmax(0,1fr) minmax(200px,.62fr);
    gap:25px;align-items:center;
    background:linear-gradient(116deg,#fff,#F4FBF8);
    border:1px solid #CEE5DA;border-radius:19px;
    padding:31px 33px;margin:20px 0 15px;
    box-shadow:0 6px 21px rgba(18,65,56,.035);
}
.if-pay-empty-main {display:flex;align-items:flex-start;gap:18px;min-width:0;}
.if-pay-empty-icon {
    width:56px;height:56px;flex:0 0 56px;
    display:grid;place-items:center;
    background:#E0F5E9;border:1px solid #CDEBDD;
    border-radius:16px;color:#087C62;font-size:25px;
}
.if-pay-empty-kicker {
    color:#0B8C6E;font-size:10px;letter-spacing:1.45px;
    font-weight:850;margin-bottom:9px;
}
.if-pay-empty strong {display:block;color:#1B3B46;font-size:18px;letter-spacing:-.3px;margin:0 0 8px;line-height:1.3;}
.if-pay-empty-description {display:block;max-width:490px;color:#718994;font-size:12px;line-height:1.72;}
.if-pay-empty-guide {
    padding:17px 19px;background:rgba(255,255,255,.82);
    border:1px solid #E1EEE7;border-radius:14px;
}
.if-pay-guide-heading {
    font-size:10px;color:#637F88;letter-spacing:1.2px;font-weight:800;margin-bottom:13px;
}
.if-pay-guide-item {
    display:flex;gap:9px;align-items:flex-start;
    color:#486774;font-size:11px;line-height:1.55;margin:9px 0;
}
.if-pay-guide-item i {
    font-style:normal;flex:0 0 18px;width:18px;height:18px;
    background:#E6F7EE;border-radius:6px;color:#088565;
    display:grid;place-items:center;font-size:10px;font-weight:900;
}
.if-pay-action-caption {color:#81959F;font-size:11px;margin:7px 0 12px;}

/* Currency-wise summaries: do not aggregate different currencies */
.if-pay-currency-grid {display:grid;grid-template-columns:repeat(auto-fit,minmax(185px,1fr));gap:12px;margin:14px 0 19px;}
.if-pay-currency {padding:18px 20px;border:1px solid #DBE9E2;border-radius:15px;background:#FFF;box-shadow:0 4px 14px rgba(10,60,50,.03);}
.if-pay-currency strong {display:block;color:#1A3D45;font-size:22px;margin-top:10px;overflow-wrap:anywhere;}
.if-pay-tip {padding:15px 18px;border:1px solid #D2EBDD;border-left:3px solid #0C9872;background:#F1FAF5;border-radius:12px;color:#426E61;font-size:12px;line-height:1.75;margin:17px 0;}

/* Clear payment-entry grouping and professional data tables */
[data-testid="stMain"] [data-testid="stForm"] {
    background:#fff!important;border:1px solid #D9E7E3!important;
    border-radius:18px!important;padding:24px!important;
    box-shadow:0 7px 24px rgba(18,55,60,.04);
}
[data-testid="stMain"] [data-testid="stDataFrame"] {
    background:#FFF!important;border:1px solid #DCE8E7!important;
    border-radius:15px!important;overflow:hidden!important;
}
[data-testid="stMain"] [data-testid="stTextInput"] input,
[data-testid="stMain"] [data-testid="stSelectbox"] > div,
[data-testid="stMain"] textarea {
    border-radius:10px!important;
}
[data-testid="stMain"] [data-testid="stDownloadButton"] button,
[data-testid="stMain"] .st-key-payments_manage_invoices button {
    background:#fff!important;color:#146A56!important;
    border:1px solid #BCDCCF!important;border-radius:11px!important;
    font-size:12px!important;font-weight:700!important;
    transition:background .15s ease,border-color .15s ease!important;
}
[data-testid="stMain"] [data-testid="stDownloadButton"] button:hover,
[data-testid="stMain"] .st-key-payments_manage_invoices button:hover {
    background:#E9F8F0!important;color:#087A60!important;border-color:#92CDB6!important;
}
.if-pay-table-caption {color:#788E99;font-size:11px;line-height:1.6;margin:10px 0 4px;}
.if-pay-flow {
    display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:14px 0 21px;
}
.if-pay-flow-step {padding:14px 17px;border:1px solid #DFEAE8;background:#fff;border-radius:13px;}
.if-pay-flow-step small {display:block;color:#0C8A6D;font-size:10px;font-weight:820;letter-spacing:1.05px;margin-bottom:7px;}
.if-pay-flow-step strong {font-size:12px;color:#294A55;line-height:1.4;}

@media(max-width:1120px) {
    .if-pay-kpis {grid-template-columns:repeat(2,minmax(0,1fr));}
    .if-pay-empty {grid-template-columns:1fr;}
}
@media(max-width:700px) {
    .if-pm-hero-slot {padding:12px 1px 9px;}
    .if-pm-hero {min-height:145px;padding:24px 22px;border-radius:18px!important;}
    .if-pay-kpis {grid-template-columns:1fr;}
    .if-pay-empty {padding:22px 19px;}
    .if-pay-empty-main {flex-direction:column;gap:11px;}
    .if-pay-flow {grid-template-columns:1fr;}
}
@media(prefers-reduced-motion:reduce) {
    .if-pay-kpi,[data-testid="stMain"] [data-testid="stTabs"] [role="tab"] {transition:none!important;}
}
</style>
"""


# ============================================================
# SHARED HELPERS
# ============================================================

def money(cents, currency):
    """Format integer cents without floating-point math."""
    amount = Decimal(int(cents or 0)) / Decimal("100")
    return f"{amount:,.2f} {currency}"


def section(title, description):
    """Render a consistent section heading without touching data services."""
    kickers = {
        "Invoice Balances": "01 / BALANCE MONITOR",
        "Register Payment": "02 / RECORD TRANSACTION",
        "Payment History": "03 / TRANSACTION LEDGER",
        "Financial Insights": "04 / FINANCIAL INTELLIGENCE",
        "Invoices requiring attention": "PAYMENT PRIORITIES",
        "Recent transactions": "ACTIVITY FEED",
    }
    eyebrow = kickers.get(title, "INVOICEFLOW PRO / PAYMENTS")
    st.html(
        '<div class="if-pay-section">'
        f'<div class="if-pay-section-kicker">{escape(eyebrow)}</div>'
        f'<h3>{escape(title)}</h3>'
        f'<p>{escape(description)}</p>'
        '</div>'
    )


def stat_cards(items, highlight_index=0):
    """Display existing amounts; never synthesize or combine currencies."""
    if not items:
        return

    symbols = {
        "Active invoices": "▤", "Fully paid": "✓", "Outstanding": "◷",
        "Overdue": "!", "Invoice total": "▤", "Already paid": "✓",
        "Remaining balance": "◎", "Filtered payments": "↗",
        "Transactions": "≡", "Sales invoiced": "↗",
        "Purchases invoiced": "↙", "Cash received": "↓",
        "Cash paid": "↑", "Receivables": "◎",
        "Payables": "◷", "Overdue receivables": "!",
        "Overdue payables": "!", "Due within 7 days": "◷",
    }
    blocks = []
    for index, (label, value, note) in enumerate(items):
        modifier = " primary" if index == highlight_index else ""
        symbol = symbols.get(str(label), "↗")
        blocks.append(
            f'<article class="if-pay-kpi{modifier}">'
            '<div class="if-pay-kpi-top">'
            f'<span class="if-pay-label">{escape(str(label))}</span>'
            f'<span class="if-pay-kpi-icon" aria-hidden="true">{escape(symbol)}</span>'
            '</div>'
            f'<div class="if-pay-number">{escape(str(value))}</div>'
            f'<div class="if-pay-detail">{escape(str(note))}</div>'
            '</article>'
        )
    st.html(
        f'<div class="if-pay-kpis" style="--if-kpi-columns:{min(len(items),4)}">'
        + "".join(blocks)
        + '</div>'
    )


def empty_state(title, description, icon="✓"):
    """Rich zero-data state; business rules and amounts remain unchanged."""
    guidance = {
        "No active invoices": (
            "CREATE YOUR FIRST PAYMENT WORKFLOW",
            ("Create a Customer or Supplier", "Save an invoice", "Track its payment status"),
        ),
        "No outstanding invoices": (
            "PAYMENT WORKFLOW",
            ("Create or open a saved invoice", "Record a payment when a balance is due", "Follow the status in Payment History"),
        ),
        "No payments recorded": (
            "BUILD YOUR TRANSACTION HISTORY",
            ("Save an invoice", "Register a payment", "Review and export your history"),
        ),
        "No financial activity": (
            "UNLOCK LIVE FINANCIAL INSIGHTS",
            ("Save a purchase or sales invoice", "Record actual payments", "Explore charts by currency"),
        ),
        "All caught up": (
            "YOU'RE UP TO DATE",
            ("No overdue invoice needs attention", "Monitor your balances", "Review upcoming due dates"),
        ),
        "No recent transactions": (
            "YOUR TRANSACTION FEED",
            ("Payments will appear when recorded", "View amounts by invoice", "Keep currencies separate"),
        ),
    }
    guide_title, steps = guidance.get(
        title,
        ("CONTINUE WORKING", ("Review your filters", "Refresh the available records")),
    )
    guide_html = "".join(
        '<div class="if-pay-guide-item">'
        f'<i>{index}</i><span>{escape(step)}</span></div>'
        for index, step in enumerate(steps, start=1)
    )
    st.html(
        '<section class="if-pay-empty">'
        '<div class="if-pay-empty-main">'
        f'<div class="if-pay-empty-icon" aria-hidden="true">{escape(icon)}</div>'
        '<div>'
        '<div class="if-pay-empty-kicker">WORKSPACE STATUS</div>'
        f'<strong>{escape(title)}</strong>'
        f'<span class="if-pay-empty-description">{escape(description)}</span>'
        '</div></div>'
        '<div class="if-pay-empty-guide">'
        f'<div class="if-pay-guide-heading">{escape(guide_title)}</div>'
        + guide_html + '</div></section>'
    )


def render_payment_flow():
    """A brief guide for entering a payment, not a new workflow."""
    st.html(
        '<div class="if-pay-flow">'
        '<div class="if-pay-flow-step"><small>STEP 01</small>'
        '<strong>Select the invoice</strong></div>'
        '<div class="if-pay-flow-step"><small>STEP 02</small>'
        '<strong>Enter amount and date</strong></div>'
        '<div class="if-pay-flow-step"><small>STEP 03</small>'
        '<strong>Save the payment securely</strong></div>'
        '</div>'
    )


def currency_summary(grouped_cents, label="Filtered payments"):
    """Show separate money cards for each currency (never mix currencies)."""
    cards = []
    for currency, cents in sorted(grouped_cents.items()):
        cards.append(
            '<div class="if-pay-currency">'
            f'<div class="if-pay-label">{escape(label)} · {escape(str(currency))}</div>'
            f'<strong>{escape(money(cents, currency))}</strong>'
            '</div>'
        )
    if cards:
        st.html('<div class="if-pay-currency-grid">' + "".join(cards) + '</div>')


# ============================================================
# TAB 1 — INVOICE BALANCES
# ============================================================

def render_balances(rows, overview):
    section("Invoice Balances", "Search active invoices and track outstanding amounts.")

    if overview["outstanding_by_currency"]:
        currency_summary(
            overview["outstanding_by_currency"],
            label="Outstanding",
        )

    if not rows:
        empty_state("No active invoices", "Create an invoice to start tracking payments.", "▤")
        if st.button(
            "＋ Create or manage invoices",
            key="if_pay_balances_open_invoices",
            type="primary",
        ):
            st.switch_page("pages/cloud_saved_invoices.py")
        return

    currencies = sorted({str(row["currency"]) for row in rows})
    search_col, status_col, currency_col = st.columns([2, 1.2, 1])

    with search_col:
        search = st.text_input(
            "Search invoice or contact",
            placeholder="Invoice number or customer / supplier",
            key="payments_balance_search",
        ).strip().casefold()

    with status_col:
        status = st.selectbox(
            "Payment status",
            ["All Statuses", "Paid", "Partially Paid", "Unpaid", "Overdue"],
            key="payments_balance_status",
        )

    with currency_col:
        currency = st.selectbox(
            "Currency", ["All"] + currencies, key="payments_balance_currency"
        )

    matches = [
        row for row in rows
        if (not search or search in f"{row['invoice_number']} {row['contact']}".casefold())
        and (status == "All Statuses" or row["status_label"] == status)
        and (currency == "All" or row["currency"] == currency)
    ]

    st.caption(f"Showing {len(matches)} of {len(rows)} active invoices")

    if not matches:
        empty_state("No matching invoices", "Try another search, status or currency.", "⌕")
        return

    status_icons = {
        "Paid": "🟢", "Partially Paid": "🟠", "Unpaid": "🔴", "Overdue": "⚠️"
    }

    table_data = []
    for row in matches:
        label = row["status_label"]
        table_data.append({
            "Invoice": row["invoice_number"],
            "Contact": row["contact"],
            "Type": row["invoice_type"],
            "Currency": row["currency"],
            "Total": int(row["total_cents"]) / 100,
            "Paid": int(row["paid_cents"]) / 100,
            "Remaining": int(row["remaining_cents"]) / 100,
            "Due Date": row["due_date"],
            "Status": f"{status_icons.get(label, '●')} {label}",
            "Days Overdue": row["overdue_days"],
        })

    st.dataframe(
        table_data,
        hide_index=True,
        width="stretch",
        row_height=39,
        column_config={
            "Contact": st.column_config.TextColumn("Customer / Supplier", width="large"),
            "Total": st.column_config.NumberColumn("Total", format="%.2f"),
            "Paid": st.column_config.NumberColumn("Paid", format="%.2f"),
            "Remaining": st.column_config.NumberColumn("Remaining", format="%.2f"),
        },
    )

    st.caption(
        "Amounts are displayed in each row's currency. "
        "Different currencies are not added together."
    )

    st.download_button(
        "Export Filtered Balances (CSV)",
        data=pd.DataFrame(table_data).to_csv(index=False).encode("utf-8-sig"),
        file_name="invoice_balances_filtered.csv",
        mime="text/csv",
        key="payments_balances_export",
    )

    if st.button(
        "Manage Invoices",
        icon=":material/receipt_long:",
        type="secondary",
        key="payments_manage_invoices",
    ):
        st.switch_page("pages/cloud_saved_invoices.py")


# ============================================================
# TAB 2 — REGISTER PAYMENT
# ============================================================

def render_register_payment(rows):
    section(
        "Register Payment",
        "Record a payment against an active invoice with money still due.",
    )

    payable = [row for row in rows if int(row["remaining_cents"]) > 0]
    if not payable:
        empty_state(
            "No outstanding invoices",
            "All active invoices are settled, or no invoices exist.",
        )
        if st.button(
            "Open Saved Invoices",
            key="if_pay_history_open_invoices",
            type="primary",
        ):
            st.switch_page("pages/cloud_saved_invoices.py")
        return

    render_payment_flow()

    labels = {
        row["id"]: (
            f"{row['invoice_number']} — {row['contact']} "
            f"({money(row['remaining_cents'], row['currency'])} due)"
        )
        for row in payable
    }

    selected_id = st.selectbox(
        "Select invoice",
        options=list(labels),
        format_func=lambda invoice_id: labels[invoice_id],
        key="payments_selected_invoice",
    )
    selected = next(row for row in payable if row["id"] == selected_id)

    # Remaining balance is the actionable amount, so it is emphasized.
    stat_cards([
        (
            "Invoice total",
            money(selected["total_cents"], selected["currency"]),
            "Original total",
        ),
        (
            "Already paid",
            money(selected["paid_cents"], selected["currency"]),
            "Recorded payments",
        ),
        (
            "Remaining balance",
            money(selected["remaining_cents"], selected["currency"]),
            "Maximum you can pay",
        ),
    ], highlight_index=2)

    st.html(
        '<div class="if-pay-tip">'
        'Payments are validated before saving. Amounts cannot exceed the remaining '
        'invoice balance, and the date cannot be earlier than the invoice date.'
        '</div>'
    )

    with st.form(f"payment_form_{selected_id}", clear_on_submit=True):
        amount = st.text_input(
            f"Payment amount ({selected['currency']})",
            placeholder="e.g. 30.00",
            help="Use a dot for decimals. Up to two decimal places.",
        )

        left, right = st.columns(2)
        with left:
            payment_date = st.date_input("Payment date", value=date.today())
        with right:
            method = st.selectbox("Payment method", PAYMENT_METHODS)

        note = st.text_area(
            "Payment note (optional)",
            placeholder="Transaction reference or description",
            max_chars=300,
            height=85,
        )

        submitted = st.form_submit_button(
            "Register Payment", type="primary", use_container_width=True
        )

    if submitted:
        try:
            register_payment(
                invoice_id=selected_id,
                amount=amount.strip(),
                payment_date=payment_date.isoformat(),
                method=method,
                note=note.strip(),
            )
        except ValueError as error:
            st.error(str(error))
        else:
            st.session_state["payment_notice"] = "Payment registered successfully."
            st.rerun()


# ============================================================
# TAB 3 — PAYMENT HISTORY
# ============================================================

def render_history(history):
    section(
        "Payment History",
        "Search registered transactions, including payments on archived invoices.",
    )

    if not history:
        empty_state("No payments recorded", "Your first payment will appear here when saved.", "▤")
        if st.button(
            "Open Saved Invoices",
            key="if_pay_register_open_invoices",
            type="primary",
        ):
            st.switch_page("pages/cloud_saved_invoices.py")
        return

    currencies = sorted({str(item["currency"]) for item in history})

    # Four filters share one row on desktop.
    search_col, currency_col, method_col, period_col = st.columns([2.2, 1, 1, 1.15])

    with search_col:
        search = st.text_input(
            "Search transaction",
            placeholder="Invoice number, contact or note",
            key="payments_history_search",
        ).strip().casefold()

    with currency_col:
        currency = st.selectbox(
            "Currency", ["All"] + currencies, key="payments_history_currency"
        )

    with method_col:
        method = st.selectbox(
            "Method", ["All"] + list(PAYMENT_METHODS), key="payments_history_method"
        )

    with period_col:
        period = st.selectbox(
            "Date range",
            ["All dates", "Last 7 days", "Last 30 days", "Last 90 days"],
            key="payments_history_period",
        )

    days = {
        "Last 7 days": 7,
        "Last 30 days": 30,
        "Last 90 days": 90,
    }.get(period)
    cutoff = date.today() - timedelta(days=days - 1) if days else None

    filtered = []
    for payment in history:
        terms = (
            f"{payment['invoice_number']} {payment['contact']} "
            f"{payment.get('note') or ''}"
        ).casefold()
        if search and search not in terms:
            continue
        if currency != "All" and payment["currency"] != currency:
            continue
        if method != "All" and payment["method"] != method:
            continue
        if cutoff and date.fromisoformat(str(payment["payment_date"])) < cutoff:
            continue
        filtered.append(payment)

    st.caption(f"Showing {len(filtered)} of {len(history)} recorded payments")

    if not filtered:
        empty_state("No matching transactions", "Try changing the search or filters.", "⌕")
        return

    # Derived from the visible transactions only, grouped by currency.
    totals_by_currency = defaultdict(int)
    for payment in filtered:
        totals_by_currency[str(payment["currency"])] += int(payment["amount_cents"])

    if len(totals_by_currency) == 1:
        only_currency, total_cents = next(iter(totals_by_currency.items()))
        stat_cards([
            ("Filtered payments", money(total_cents, only_currency), "Total of visible transactions"),
            ("Transactions", str(len(filtered)), "Matching payment records"),
        ], highlight_index=0)
    else:
        currency_summary(totals_by_currency, label="Filtered payments")
        st.caption("Totals are separated by currency; different currencies are never combined.")

    table_data = []
    for item in filtered:
        table_data.append({
            "Payment ID": item["id"],
            "Invoice": item["invoice_number"],
            "Contact": item["contact"],
            "Date": item["payment_date"],
            "Method": item["method"],
            "Currency": item["currency"],
            "Amount": int(item["amount_cents"]) / 100,
            "Note": item.get("note") or "",
        })

    st.dataframe(
        table_data,
        hide_index=True,
        width="stretch",
        row_height=39,
        column_config={
            "Contact": st.column_config.TextColumn("Customer / Supplier", width="large"),
            "Amount": st.column_config.NumberColumn("Amount", format="%.2f"),
            "Note": st.column_config.TextColumn("Reference / Note", width="large"),
        },
    )

    st.download_button(
        "Export Filtered History (CSV)",
        data=pd.DataFrame(table_data).to_csv(index=False).encode("utf-8-sig"),
        file_name="payment_history_filtered.csv",
        mime="text/csv",
        key="payments_history_export",
    )


# ============================================================
# TAB 4 — FINANCIAL INSIGHTS
# ============================================================

def render_financial_insights(rows):
    section(
        "Financial Insights",
        "Currency-specific financial analytics from active invoices.",
    )

    currencies = sorted({str(row["currency"]) for row in rows})
    if not currencies:
        empty_state(
            "No financial activity", "Create a saved invoice to activate business analytics.", "▤"
        )
        if st.button(
            "Create or manage invoices",
            key="if_pay_insights_open_invoices",
            type="primary",
        ):
            st.switch_page("pages/cloud_saved_invoices.py")
        return

    currency = st.selectbox(
        "Reporting currency", currencies, key="payment_analytics_currency"
    )
    insights = get_financial_insights(currency)

    # Emphasize the meaningful metric, not a zero just because it is first.
    sales = int(insights["sales_invoiced_cents"])
    purchases = int(insights["purchases_invoiced_cents"])
    receivables = int(insights["receivables_cents"])
    payables = int(insights["payables_cents"])

    stat_cards([
        ("Sales invoiced", money(sales, currency), "Active sales invoices"),
        ("Purchases invoiced", money(purchases, currency), "Active purchase invoices"),
        (
            "Cash received",
            money(insights["cash_received_cents"], currency),
            "Recorded incoming payments",
        ),
        (
            "Cash paid",
            money(insights["cash_paid_cents"], currency),
            "Recorded outgoing payments",
        ),
    ], highlight_index=1 if purchases > sales else (0 if sales > 0 else None))

    stat_cards([
        ("Receivables", money(receivables, currency), "Customers still owe"),
        ("Payables", money(payables, currency), "Suppliers still owed"),
        (
            "Overdue receivables",
            money(insights["overdue_receivables_cents"], currency),
            "Late customer payments",
        ),
        (
            "Overdue payables",
            money(insights["overdue_payables_cents"], currency),
            "Late supplier payments",
        ),
    ], highlight_index=1 if payables > receivables else (0 if receivables > 0 else None))

    # Charts already used on Dashboard — preserve existing implementation.
    render_financial_intelligence(insights, currency)

    section(
        "Invoices requiring attention",
        "Overdue and upcoming obligations in this currency.",
    )

    overdue = int(insights["overdue_count"])
    due_soon = int(insights["due_soon_count"])

    if overdue == 0 and due_soon == 0 and not insights["attention"]:
        empty_state(
            "All caught up",
            "No overdue or soon-due invoices for this currency.",
        )
    else:
        relevant_cards = []
        if overdue > 0:
            relevant_cards.append(("Overdue", overdue, "Past due date"))
        if due_soon > 0:
            relevant_cards.append(("Due within 7 days", due_soon, "Upcoming deadline"))
        if relevant_cards:
            stat_cards(relevant_cards, highlight_index=0)

        if insights["attention"]:
            attention_rows = []
            for row in insights["attention"]:
                attention_rows.append({
                    "Invoice": row["Invoice"],
                    "Contact": row["Contact"],
                    "Type": row["Type"],
                    "Due Date": row["Due Date"],
                    "Remaining": money(row["Remaining Cents"], currency),
                    "Status": row["Status"],
                    "Days Overdue": row["Days Overdue"],
                })
            st.dataframe(attention_rows, hide_index=True, width="stretch")

    section(
        "Recent transactions",
        "The latest payments for active invoices in this currency.",
    )

    if insights["recent_payments"]:
        recent_rows = []
        for row in insights["recent_payments"]:
            recent_rows.append({
                "Invoice": row["invoice_number"],
                "Contact": row["contact"],
                "Type": row["invoice_type"],
                "Amount": money(row["amount_cents"], currency),
                "Date": row["payment_date"],
                "Method": row["method"],
            })
        st.dataframe(recent_rows, hide_index=True, width="stretch")
    else:
        empty_state(
            "No recent transactions", "Recorded payments will appear here.", "▤"
        )

    st.caption(
        "Cash movements reflect recorded transactions, not a verified "
        "bank balance or accounting profit."
    )


# ============================================================
# PAGE INITIALIZATION & NAVIGATION
# ============================================================

initialize_payment_store()
apply_hover_effects()
st.html(PAYMENTS_CSS)

st.html("""
<div class="if-pm-hero-slot">
  <header class="if-pm-hero">
    <div class="if-pm-hero-content">
      <div class="if-pm-eyebrow">INVOICEFLOW PRO / PAYMENT OPERATIONS</div>
      <h1>Payment Management</h1>
      <p>Monitor unpaid balances, record transactions and understand your cash
         movements in one secure financial workspace.</p>
      <span class="if-pm-hero-tag">Private cloud workspace</span>
    </div>
  </header>
</div>
""")

notice = st.session_state.pop("payment_notice", None)
if notice:
    st.success(notice)

balance_summary = summarize_invoice_balances(list_invoice_balances())
active_rows = balance_summary["rows"]

stat_cards([
    ("Active invoices", balance_summary["total_count"], "Active saved invoice records"),
    ("Fully paid", balance_summary["paid_count"], "Invoices with zero balance"),
    ("Outstanding", balance_summary["outstanding_count"], "Invoices still requiring payment"),
    ("Overdue", balance_summary["overdue_count"], "Invoices past their due date"),
], highlight_index=0)

if balance_summary["overdue_count"]:
    st.warning(
        f"{balance_summary['overdue_count']} invoice(s) have passed their payment deadline."
    )

# Tabs retain the fast client-side switching that was verified in the browser.
balances_tab, register_tab, history_tab, insights_tab = st.tabs([
    "Invoice Balances", "Register Payment", "Payment History", "Financial Insights"
])

with balances_tab:
    render_balances(active_rows, balance_summary)

with register_tab:
    render_register_payment(active_rows)

with history_tab:
    render_history(list_payment_history())

with insights_tab:
    render_financial_insights(active_rows)
