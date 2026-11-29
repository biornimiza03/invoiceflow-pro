"""Original InvoiceFlow Pro visual style preserved for the authenticated cloud pages.

Visual-only: this module never reads a database. CSS was extracted from the
original approved local page sources, avoiding SQLite imports.
"""
from html import escape
import streamlit as st

from pathlib import Path
_ASSET_ROOT = Path(__file__).resolve().parent / 'ui' / 'assets'
RESTORED_CSS = {
    key: (_ASSET_ROOT / f'page_{key}.css').read_text(encoding='utf-8')
    for key in ('contacts', 'saved', 'payments', 'dashboard_base',
                'dashboard_extra', 'upload')
}
SHARED_CSS = '<style>\n/* Restored from the pre-cloud InvoiceFlow design system. */\n:root{--if-ink:#173747;--if-green:#087d66;--if-muted:#738994;}\n[data-testid="stMain"]{background:#f5f7fa;}\n[data-testid="stMainBlockContainer"]{padding-top:3rem;}\n.if-hero{position:relative;overflow:hidden;isolation:isolate; background:linear-gradient(115deg,#142d3d 0%,#145248 55%,#08886c 100%);border:1px solid rgba(255,255,255,.14);border-radius:22px;padding:32px 38px;min-height:138px;margin:0 0 22px;box-shadow:0 16px 35px rgba(13,56,57,.11)}\n.if-hero::before,.if-hero::after{content:"";position:absolute;z-index:-1;pointer-events:none;border-radius:50%;border:1px solid rgba(255,255,255,.11)}\n.if-hero::before{width:390px;height:390px;right:-110px;top:-260px}\n.if-hero::after{width:235px;height:235px;right:85px;bottom:-210px}\n.if-hero-title{color:#fff!important;font-size:clamp(24px,2.5vw,34px);font-weight:820;letter-spacing:-.8px;line-height:1.2}\n.if-hero-description{color:#d3ece5!important;font-size:13px;line-height:1.65;margin-top:10px;max-width:700px}\n.if-mini-heading{margin:25px 0 12px}\n.if-mini-heading strong{display:block;font-size:19px;color:#193746;font-weight:760}\n.if-mini-heading small{display:block;color:#758b97;font-size:12px;margin-top:5px;line-height:1.6}\n.if-cloud-panel{background:#fff;border:1px solid #dce8e5;border-radius:17px;padding:23px 25px;box-shadow:0 6px 20px rgba(20,55,60,.04);margin:12px 0 20px;}\n.if-cloud-label{font-size:10px;letter-spacing:1.3px;font-weight:800;color:#0a846b;margin:25px 0 9px}\n.if-cloud-mini-note{padding:11px 15px;border-radius:10px;background:#f1f8f5;border:1px solid #dbeae3;color:#4e766a;font-size:12px;line-height:1.65;margin:10px 0 16px}\n[data-testid="stTabs"] [role="tablist"]{gap:9px;padding:7px 0 13px;border-bottom:0;flex-wrap:wrap}\n[data-testid="stTabs"] [role="tab"]{background:#fff;border:1px solid #dce8e4;border-radius:10px;padding:10px 17px;font-weight:650;font-size:13px;box-shadow:0 2px 8px rgba(20,60,60,.025)}\n[data-testid="stTabs"] [role="tab"][aria-selected="true"]{background:#e5f5ec;border-color:#97cdb5;color:#087b61}\n@media(max-width:700px){.if-hero{padding:23px 21px;min-height:115px}.if-cloud-panel{padding:17px}.if-hero-title{font-size:25px}}\n</style>'


CLOUD_OVERRIDES_CSS = """<style>
.ci-summary{background:linear-gradient(125deg,#173c39,#126e59);border-radius:16px;padding:23px 26px;color:#fff;margin:17px 0}
.ci-summary-label{color:#c7e9dd;font-size:11px;font-weight:700;letter-spacing:.6px}
.ci-summary-amount{font-size:31px;font-weight:800;margin:10px 0 16px;color:white}
.ci-summary-row{display:flex;justify-content:space-between;gap:12px;font-size:12px;color:#ddf3ea;padding:6px 0}
</style>"""


def apply_theme(page):
    st.html(SHARED_CSS)
    st.html(CLOUD_OVERRIDES_CSS)
    if page == 'dashboard':
        st.html(RESTORED_CSS['dashboard_base'])
        st.html(RESTORED_CSS['dashboard_extra'])
    elif page in RESTORED_CSS:
        st.html(RESTORED_CSS[page])


def hero(title, description):
    st.html('<div class="if-hero"><div class="if-hero-title">' + escape(title) +
            '</div><div class="if-hero-description">' + escape(description) + '</div></div>')


def section(title, text, kicker=None):
    if kicker:
        st.html('<div class="if-cloud-label">' + escape(kicker.upper()) + '</div>')
    st.html('<div class="if-mini-heading"><strong>' + escape(title) +
            '</strong><small>' + escape(text) + '</small></div>')


def hint(text):
    st.html('<div class="if-cloud-mini-note">' + escape(text) + '</div>')


def cards(items, style='dashboard'):
    """Render KPI cards using original page's exact CSS class names."""
    if style == 'payments':
        nodes = []
        for i,(label,val,note) in enumerate(items):
            mod=' primary' if i == 0 else ''
            nodes.append(f'<div class="if-pay-kpi{mod}"><div class="if-pay-label">{escape(str(label))}</div><div class="if-pay-number">{escape(str(val))}</div><div class="if-pay-detail">{escape(str(note))}</div></div>')
        st.html('<div class="if-pay-kpis" style="--if-kpi-columns:'+str(min(4,max(1,len(items))))+'">'+''.join(nodes)+'</div>')
    elif style == 'upload':
        nodes = []
        for i, (label, val, note) in enumerate(items):
            mod = ' primary' if i == 0 else ''
            nodes.append(f'<div class="if-up-stat{mod}"><small>{escape(str(label))}</small><strong>{escape(str(val))}</strong><span>{escape(str(note))}</span></div>')
        st.html('<div class="if-up-stats">' + ''.join(nodes) + '</div>')
    elif style == 'saved':
        nodes=[]
        for i,(label,val,note) in enumerate(items):
            mod=' if-stat-primary' if i==0 else ''
            nodes.append(f'<div class="if-stat-card{mod}"><div class="if-stat-header"><span class="if-stat-label">{escape(str(label))}</span><span class="if-stat-icon">{["▤","✓","◷","! "][i%4]}</span></div><div class="if-stat-value">{escape(str(val))}</div><div class="if-stat-description">{escape(str(note))}</div></div>')
        st.html('<div class="if-stat-grid">'+''.join(nodes)+'</div>')
    else:
        nodes=[]
        for i,(label,val,note) in enumerate(items):
            mod=' primary' if i==0 else ''
            nodes.append(f'<div class="if-dash-card{mod}"><div class="if-dash-card-label">{escape(str(label))}</div><div class="if-dash-card-value">{escape(str(val))}</div><div class="if-dash-card-note">{escape(str(note))}</div></div>')
        st.html('<div class="if-dash-grid">'+''.join(nodes)+'</div>')
