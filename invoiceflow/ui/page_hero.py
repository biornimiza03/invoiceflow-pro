"""Shared premium header for the InvoiceFlow cloud workspace.

Presentation only. No data access, authentication, or navigation changes.
"""
from html import escape

import streamlit as st


_PAGE_HERO_CSS = """
<style>
/* Unique classes: avoid old .if-hero rules defined by the legacy theme. */
.if-cloud-hero-slot {
    display: flow-root;
    width: 100%;
    box-sizing: border-box;
    padding: 16px 2px 12px;
    overflow: visible !important;
}
.if-cloud-hero-card {
    position: relative;
    isolation: isolate;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-sizing: border-box;
    min-height: 138px;
    width: 100%;
    margin: 0;
    padding: 29px 34px 30px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, .12);
    border-radius: 22px !important;
    background: linear-gradient(
        112deg, #142D3D 0%, #155248 56%, #08886D 100%
    );
    box-shadow: 0 14px 34px rgba(16, 55, 58, .12);
}
.if-cloud-hero-card::before,
.if-cloud-hero-card::after {
    content: "";
    position: absolute;
    z-index: 0;
    border-radius: 50%;
    border: 1px solid rgba(224, 255, 246, .14);
    pointer-events: none;
}
.if-cloud-hero-card::before {
    width: 335px;
    height: 335px;
    right: -115px;
    top: -257px;
}
.if-cloud-hero-card::after {
    width: 260px;
    height: 260px;
    right: 75px;
    bottom: -220px;
}
.if-cloud-hero-eyebrow,
.if-cloud-hero-title,
.if-cloud-hero-description {
    position: relative;
    z-index: 1;
}
.if-cloud-hero-eyebrow {
    color: #A9F2D9;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.6px;
    text-transform: uppercase;
    margin-bottom: 10px;
}
.if-cloud-hero-title {
    margin: 0 !important;
    color: #FFFFFF !important;
    font-size: clamp(25px, 2.45vw, 34px) !important;
    font-weight: 820 !important;
    letter-spacing: -.65px;
    line-height: 1.18 !important;
}
.if-cloud-hero-description {
    margin: 10px 0 0;
    color: #D7F0E8 !important;
    max-width: 700px;
    font-size: 13px;
    line-height: 1.65;
}
@media (max-width: 720px) {
    .if-cloud-hero-slot { padding: 12px 1px 9px; }
    .if-cloud-hero-card {
        min-height: 120px;
        padding: 23px 22px 24px;
        border-radius: 18px !important;
    }
}
</style>
"""


def render_page_hero(title: str, description: str, eyebrow: str = "INVOICEFLOW PRO / WORKSPACE") -> None:
    """Render a complete, rounded, safely escaped hero on cloud pages."""
    st.html(_PAGE_HERO_CSS)
    st.html(
        '<div class="if-cloud-hero-slot">'
        '<header class="if-cloud-hero-card">'
        f'<div class="if-cloud-hero-eyebrow">{escape(eyebrow)}</div>'
        f'<h1 class="if-cloud-hero-title">{escape(title)}</h1>'
        f'<p class="if-cloud-hero-description">{escape(description)}</p>'
        '</header>'
        '</div>'
    )
