"""InvoiceFlow Pro — Executive Finance Dashboard | Final Financial Workspace v1.4.

Read-only Supabase reports; CSV/Excel analysis remains session-only.
This file updates only presentation and does not write cloud financial records.
"""

from datetime import date
from decimal import Decimal
from html import escape
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from invoiceflow.analytics import build_currency_analytics
from invoiceflow.cloud_financial_insights import get_financial_insights
from invoiceflow.cloud_payments_compat import list_invoice_balances
from invoiceflow.financial_visuals import render_financial_intelligence
from invoiceflow.validator import validate_invoices

GREEN = "#0D9977"
GOLD = "#D8A25A"
INK = "#193445"

CSS = """
<style>
.if-ex-hero{position:relative;overflow:hidden;padding:28px 33px;border-radius:22px;
 background:linear-gradient(113deg,#142B3D 0%,#115147 60%,#0D9776 100%);
 box-shadow:0 14px 37px rgba(19,65,62,.13);margin:0 0 25px}
.if-ex-hero:before,.if-ex-hero:after{content:"";position:absolute;border:1px solid rgba(255,255,255,.14);
 border-radius:50%;pointer-events:none}
.if-ex-hero:before{width:320px;height:320px;right:-95px;top:-245px}
.if-ex-hero:after{width:250px;height:250px;right:68px;bottom:-215px}
.if-ex-overline{font-size:10px;letter-spacing:2px;font-weight:850;color:#A5EDCF;margin-bottom:10px}
.if-ex-hero h1{color:#FFF!important;font-size:clamp(25px,2.6vw,34px)!important;
 font-weight:820!important;letter-spacing:-.8px!important;margin:0!important;line-height:1.15!important}
.if-ex-hero p{color:#D7F0E8;font-size:13px;line-height:1.7;margin:12px 0 0;max-width:630px}
.if-ex-topline{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;
 margin:19px 0 10px}
.if-ex-topline small{font-size:10px;font-weight:850;letter-spacing:1.6px;color:#0B896E}
.if-ex-chip{display:inline-flex;align-items:center;gap:7px;border-radius:30px;
 padding:7px 12px;background:#E9F7EF;color:#08745E;border:1px solid #CBEBDD;
 font-size:11px;font-weight:750}
.if-ex-dot{width:7px;height:7px;background:#11A77C;border-radius:50%;display:inline-block}
.if-ex-heading{margin:18px 0 15px}
.if-ex-heading h2{color:#193747!important;letter-spacing:-.5px;font-size:23px!important;
 font-weight:810!important;margin:0 0 5px!important}
.if-ex-heading p{color:#768B98;font-size:12px;line-height:1.6;margin:0}
.if-ex-kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:15px;margin:15px 0 22px}
.if-ex-kpi{padding:22px 21px;border:1px solid #DFE9E9;background:#FFF;border-radius:18px;
 box-shadow:0 6px 22px rgba(20,53,64,.045);min-width:0}
.if-ex-kpi.primary{background:linear-gradient(130deg,#124F45,#078769);border-color:transparent;
 box-shadow:0 10px 26px rgba(10,111,82,.15)}
.if-ex-kpi-top{display:flex;justify-content:space-between;align-items:center;gap:8px}
.if-ex-kpi-name{color:#667F8B;font-size:12px;font-weight:720}
.if-ex-kpi-icon{font-size:18px;line-height:1;border:1px solid #E2EEEB;background:#F1F8F6;
 width:31px;height:31px;border-radius:10px;display:grid;place-items:center;color:#08745E}
.if-ex-kpi-num{margin:20px 0 10px;color:#183646;font-size:clamp(20px,1.8vw,28px);
 font-weight:830;letter-spacing:-.6px;overflow-wrap:anywhere;line-height:1.1}
.if-ex-kpi-note{color:#879BA4;font-size:11px;line-height:1.55}
.if-ex-kpi.primary .if-ex-kpi-name,.if-ex-kpi.primary .if-ex-kpi-note{color:#D2F1E6}
.if-ex-kpi.primary .if-ex-kpi-num{color:white}
.if-ex-kpi.primary .if-ex-kpi-icon{color:#DAFFF0;background:#ffffff20;border-color:#ffffff35}
.if-ex-mini-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:0 0 22px}
.if-ex-mini{border:1px solid #E0E9EB;background:white;border-radius:14px;padding:17px 18px}
.if-ex-mini-label{font-size:11px;font-weight:680;color:#7A8D98}
.if-ex-mini-value{font-size:20px;font-weight:830;color:#1D3B4B;margin-top:8px;overflow-wrap:anywhere}
.if-ex-section{margin:25px 0 13px}
.if-ex-section strong{color:#1B3746;font-size:18px;letter-spacing:-.3px}
.if-ex-section p{font-size:12px;color:#7B8E99;margin:5px 0 0}
.if-ex-empty{background:linear-gradient(125deg,#FFF,#F2FAF6);border:1px solid #D2E9DE;
 border-radius:20px;padding:38px 30px;margin:20px 0 25px;text-align:center}
.if-ex-empty-symbol{width:60px;height:60px;border-radius:19px;margin:0 auto 18px;
 background:#DDF5E9;display:grid;place-items:center;color:#087D64;font-size:28px}
.if-ex-empty h2{font-size:24px!important;color:#193A46!important;letter-spacing:-.5px;margin:0 0 8px!important}
.if-ex-empty p{font-size:13px;color:#738A94;max-width:600px;margin:0 auto;line-height:1.75}
.if-ex-note{color:#708692;font-size:11px;line-height:1.6;margin:14px 0 6px}
.if-ex-breakdown{background:#FFF;border:1px solid #E0EAE9;border-radius:17px;padding:20px;margin:12px 0}
.if-ex-breakdown-track{height:11px;background:#EDF2F2;border-radius:30px;display:flex;overflow:hidden;margin:18px 0}
.if-ex-breakdown-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.if-ex-breakdown-item{border:1px solid #E8EEEE;border-radius:12px;padding:15px}
.if-ex-breakdown-item small{font-size:11px;color:#798E98;display:block}
.if-ex-breakdown-item strong{font-size:21px;color:#173847;display:block;margin:6px 0}
.st-key-if_ex_period,[class*="st-key-if_ex_"]{min-width:0}
@media(max-width:1200px){.if-ex-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}
 .if-ex-mini-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:700px){.if-ex-hero{padding:23px 22px}.if-ex-kpis,.if-ex-mini-grid,
 .if-ex-breakdown-grid{grid-template-columns:1fr}.if-ex-empty{padding:28px 20px}}
/* Visual polish: chart cards, layout and accessible imported-invoice table. */
/* Explicit inner spacing prevents the banner's upper corners being clipped. */
.if-ex-hero-slot {
    display: flow-root;
    padding: 16px 2px 8px;
    overflow: visible;
}
.if-ex-hero-slot .if-ex-hero {
    margin: 0;
    border-radius: 22px !important;
    overflow: hidden;
    isolation: isolate;
}
/* KPI grids need breathing room so the primary green card is not cut off. */
.if-ex-kpis {
    box-sizing: border-box;
    padding: 11px 2px 13px;
    margin: 5px -2px 10px;
    overflow: visible;
}
.if-ex-kpi {
    position: relative;
    box-sizing: border-box;
    min-height: 146px;
    overflow: visible;
}
.if-ex-kpi.primary {
    border-radius: 18px;
    background: linear-gradient(125deg, #135748, #078A6E);
}
/* No negative hover motion that might clip the top edge of a card. */
.if-ex-kpi:hover,
.if-ex-mini:hover {
    transform: none !important;
    box-shadow: 0 13px 28px rgba(17, 77, 66, .11);
}
/* Full native interactive table — a dedicated premium section, no expander. */
.if-ex-interactive-title {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 14px;
    flex-wrap: wrap;
    margin: 20px 0 9px;
}
.if-ex-interactive-title h3 {
    margin: 0 !important;
    font-size: 17px !important;
    font-weight: 800 !important;
    color: #193747 !important;
}
.if-ex-interactive-title p {
    margin: 5px 0 0;
    font-size: 12px;
    color: #718792;
    line-height: 1.6;
}
.if-ex-interactive-chip-row {display:flex;gap:7px;flex-wrap:wrap}
.if-ex-interactive-chip {
    display: inline-flex;
    align-items: center;
    padding: 6px 11px;
    font-size: 11px;
    font-weight: 750;
    color: #315365;
    background: #F4FAF8;
    border: 1px solid #DDECE6;
    border-radius: 999px;
}
.if-ex-interactive-chip.valid {
    color: #087B60;
    background: #EAF8F0;
    border-color: #CDEBDD;
}
.if-ex-interactive-chip.review {
    color: #99621F;
    background: #FFF7EB;
    border-color: #F0DBB9;
}
.st-key-if_ex_interactive_table {
    border: 1px solid #DDE9E7 !important;
    border-radius: 18px !important;
    padding: 14px 15px 8px !important;
    background: #FFFFFF !important;
    box-shadow: 0 7px 22px rgba(20,53,64,.04);
}
.st-key-if_ex_interactive_table [data-testid="stDataFrame"] {
    border-radius: 12px !important;
    overflow: hidden !important;
}
.if-ex-interactive-foot {
    font-size: 11px;
    color: #778C97;
    line-height: 1.6;
    margin: 6px 0 12px;
}
.if-ex-hero{margin-bottom:20px}
.if-ex-empty{padding:31px 26px;margin:15px 0 19px}
.if-ex-empty-symbol{width:54px;height:54px;margin-bottom:13px}
.if-ex-empty h2{font-size:22px!important}
.if-ex-kpi,.if-ex-mini{transition:transform .18s ease,box-shadow .18s ease}
.if-ex-kpi:hover,.if-ex-mini:hover{transform:none!important;box-shadow:0 13px 28px rgba(17,77,66,.11)}
.if-ex-steps-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:13px;margin:14px 0 22px}
.if-ex-step{background:#fff;border:1px solid #DDE9E7;border-radius:16px;padding:19px 20px;min-width:0}
.if-ex-step-count{display:block;font-weight:800;letter-spacing:1px;color:#0A9476;font-size:10px;margin-bottom:12px}
.if-ex-step-title{color:#183645;font-weight:790;font-size:15px;line-height:1.4}
.if-ex-step-desc{color:#788C96;font-size:12px;line-height:1.7;margin:8px 0 0}
.st-key-if_ex_supplier_chart,.st-key-if_ex_monthly_chart,
.st-key-if_ex_cash_flow,.st-key-if_ex_invoice_status{
 background:#fff!important;border:1px solid #DFEAE7!important;
 border-radius:18px!important;padding:11px 17px 13px!important;
 box-shadow:0 5px 19px rgba(18,55,60,.038);
}
.if-ex-data-toolbar{display:flex;align-items:center;justify-content:space-between;gap:12px;
 margin:12px 0 9px;flex-wrap:wrap}
.if-ex-data-count{font-size:11px;color:#627985;font-weight:700;background:#F1F7F5;
 border:1px solid #DEEAE6;border-radius:9px;padding:8px 12px}
.if-ex-data-hint{font-size:11px;color:#84949C}
.if-ex-table-scroll{width:100%;overflow-x:auto;border:1px solid #DDE9E7;border-radius:16px;
 background:#fff;box-shadow:0 5px 18px rgba(17,52,63,.035)}
.if-ex-table{width:100%;border-spacing:0;border-collapse:separate;min-width:780px;
 font-variant-numeric:tabular-nums;text-align:left}
.if-ex-table thead th{background:#F3F8F7;color:#617883;letter-spacing:.35px;
 text-transform:uppercase;font-size:10px;font-weight:800;padding:15px 15px;
 border-bottom:1px solid #DBE8E4;white-space:nowrap}
.if-ex-table tbody td{color:#294759;font-size:12px;padding:15px;
 border-bottom:1px solid #EDF2F2;vertical-align:middle}
.if-ex-table tbody tr:last-child td{border-bottom:0}
.if-ex-table tbody tr:nth-child(even){background:#FBFDFC}
.if-ex-table tbody tr:hover{background:#F2FAF7}
.if-ex-table .if-ex-ref{color:#126E5B;font-weight:800}
.if-ex-table .if-ex-amount{text-align:right;font-weight:800;color:#1C3E4A;white-space:nowrap}
.if-ex-table thead th.if-ex-amount{text-align:right}
.if-ex-tag{display:inline-flex;align-items:center;border-radius:999px;padding:5px 10px;
 border:1px solid #DDE7E5;background:#F1F5F4;color:#536D78;
 font-size:10px;font-weight:780;white-space:nowrap;line-height:1.3}
.if-ex-tag.valid,.if-ex-tag.paid{color:#087B60;background:#E9F7EF;border-color:#C9EBDD}
.if-ex-tag.review,.if-ex-tag.unpaid{color:#A26922;background:#FFF6E8;border-color:#F3DFBB}
.if-ex-tag.partial{color:#476C95;background:#ECF4FC;border-color:#D9E7F5}
.if-ex-table-help{color:#768C95;font-size:11px;line-height:1.7;margin:10px 1px 14px}
@media(max-width:1020px){.if-ex-steps-grid{grid-template-columns:1fr}}
@media(max-width:700px){.if-ex-table thead th,.if-ex-table tbody td{padding:12px 11px}
 .if-ex-steps-grid{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){.if-ex-kpi,.if-ex-mini{transition:none!important}
 .if-ex-kpi:hover,.if-ex-mini:hover{transform:none!important}}

/* Premium onboarding cards: dedicated, scoped to the empty spreadsheet state. */
.if-ex-onboard-intro{display:flex;align-items:flex-end;justify-content:space-between;
 gap:20px;flex-wrap:wrap;margin:18px 0 20px}
.if-ex-onboard-kicker{font-size:10px;letter-spacing:1.65px;font-weight:850;
 color:#0A8A6E;margin-bottom:9px}
.if-ex-onboard-intro h2{font-size:clamp(21px,2vw,27px)!important;
 color:#183747!important;letter-spacing:-.65px;margin:0 0 7px!important;
 line-height:1.2!important}
.if-ex-onboard-intro p{font-size:12px;color:#748995;line-height:1.7;
 margin:0;max-width:680px}
.if-ex-onboard-privacy{display:inline-flex;align-items:center;gap:7px;
 color:#13745E;background:#EAF7F0;border:1px solid #CFE9DA;
 padding:8px 12px;border-radius:999px;font-size:11px;font-weight:760}
.st-key-if_ex_spreadsheet_upload_card,
.st-key-if_ex_spreadsheet_demo_card{
 border-radius:22px!important;box-sizing:border-box!important;
 padding:21px 24px 19px!important;min-height:342px;
 box-shadow:0 12px 30px rgba(18,53,61,.07)!important;
 border:1px solid #DCE8E6!important
}
.st-key-if_ex_spreadsheet_upload_card{
 background:linear-gradient(128deg,#123C3C 0%,#0A6E5A 63%,#078B6B 100%)!important;
 border-color:rgba(255,255,255,.05)!important;
 box-shadow:0 15px 32px rgba(7,92,72,.16)!important
}
.st-key-if_ex_spreadsheet_demo_card{
 background:linear-gradient(128deg,#FFFFFF 0%,#FBFEFD 67%,#F1FAF6 100%)!important
}
.if-ex-onboard-card-head{display:flex;align-items:center;justify-content:space-between;
 gap:15px;margin-bottom:23px}
.if-ex-onboard-icon{display:grid;place-items:center;width:49px;height:49px;border-radius:15px;
 background:rgba(255,255,255,.15);border:1px solid rgba(255,255,255,.23);
 color:white;font-size:22px;font-weight:800}
.if-ex-onboard-icon.light{background:#E4F6ED;border-color:#D4EADF;color:#087D64}
.if-ex-onboard-tag{font-size:10px;font-weight:850;letter-spacing:.7px;
 color:#D7FFF0;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.2);
 border-radius:999px;padding:7px 11px;white-space:nowrap}
.if-ex-onboard-tag.light{color:#0C785E;background:#EAF7EF;border-color:#D5E9DC}
.if-ex-onboard-card-eyebrow{font-size:10px;letter-spacing:1.25px;font-weight:800;
 color:#B5EAD8;margin-bottom:7px}
.if-ex-onboard-card-eyebrow.light{color:#14836B}
.if-ex-onboard-card-title{font-size:clamp(20px,1.9vw,25px);font-weight:820;
 letter-spacing:-.6px;color:#FFF;line-height:1.3;margin-bottom:9px}
.if-ex-onboard-card-title.light{color:#1A3948}
.if-ex-onboard-card-desc{color:#D5F1E5;font-size:12px;line-height:1.7;max-width:470px;
 margin:0 0 18px}
.if-ex-onboard-card-desc.light{color:#6D8590}
.if-ex-onboard-pipeline{display:flex;align-items:center;gap:8px;flex-wrap:wrap;
 margin:0 0 18px}
.if-ex-onboard-pipeline span{display:inline-flex;align-items:center;gap:5px;
 color:#E4FFF5;font-size:11px;font-weight:720;background:rgba(255,255,255,.09);
 border:1px solid rgba(255,255,255,.12);padding:7px 9px;border-radius:9px}
.if-ex-onboard-pipeline i{font-style:normal;color:#ABE7CE;font-size:12px}
.if-ex-onboard-demo-list{display:flex;gap:9px;flex-wrap:wrap;margin:0 0 18px}
.if-ex-onboard-demo-list span{font-size:11px;color:#35635D;background:#F0F8F5;
 border:1px solid #D9E9E1;border-radius:9px;padding:7px 10px;font-weight:690}
.if-ex-onboard-foot{font-size:11px;color:#D1EFE4;line-height:1.55;
 margin:11px 0 0}
.if-ex-onboard-foot.light{color:#75909A}
.st-key-if_ex_spreadsheet_upload_card button[kind="primary"]{
 background:#FFFFFF!important;border-color:#FFFFFF!important;
 color:#096F58!important;box-shadow:0 6px 17px rgba(0,0,0,.1)!important;
 min-height:43px;border-radius:11px!important
}
.st-key-if_ex_spreadsheet_upload_card button[kind="primary"] p{
 color:#096F58!important;font-weight:800!important
}
.st-key-if_ex_spreadsheet_upload_card button[kind="primary"]:hover{
 background:#ECFFF5!important;border-color:#ECFFF5!important
}
.st-key-if_ex_spreadsheet_demo_card button[kind="secondary"]{
 background:#0C8B6D!important;border-color:#0C8B6D!important;
 color:white!important;min-height:43px;border-radius:11px!important
}
.st-key-if_ex_spreadsheet_demo_card button[kind="secondary"] p{
 color:#FFFFFF!important;font-weight:800!important
}
.st-key-if_ex_spreadsheet_demo_card button[kind="secondary"]:hover{
 background:#076C55!important;border-color:#076C55!important
}
.if-ex-onboard-steps{margin:24px 0 6px;padding:16px 19px;
 border:1px solid #DDE9E5;border-radius:15px;background:#FFF;
 display:flex;align-items:center;gap:13px;flex-wrap:wrap}
.if-ex-onboard-steps strong{font-size:12px;font-weight:810;color:#284656;margin-right:6px}
.if-ex-onboard-steps span{font-size:11px;color:#63808A;font-weight:680}
.if-ex-onboard-steps b{color:#15987A;font-size:14px}
@media(max-width:900px){.st-key-if_ex_spreadsheet_upload_card,
 .st-key-if_ex_spreadsheet_demo_card{padding:16px!important;min-height:0}}
@media(prefers-reduced-motion:reduce){.st-key-if_ex_spreadsheet_upload_card *,
 .st-key-if_ex_spreadsheet_demo_card *{transition:none!important}}

/* FINAL UI POLISH v1.4 — FINANCIAL INSIGHTS & ACTIVITY */
.if-ex-report-meta{display:flex;align-items:center;gap:7px;flex-wrap:wrap;margin:8px 0 13px}
.if-ex-pill{display:inline-flex;align-items:center;gap:6px;border-radius:999px;
    padding:6px 10px;border:1px solid #DFEAE6;background:#F5FAF8;
    color:#3D6470;font-size:11px;font-weight:750}
.if-ex-pill--green{background:#E7F8F0;border-color:#CFEADC;color:#0A8265}
.if-ex-pill--gold{background:#FFF5E9;border-color:#F0DEBF;color:#A26A29}
.if-ex-pill--red{background:#FFF0EC;border-color:#F2D8CE;color:#A95740}
.if-ex-pill--muted{background:#F4F7F8;color:#607583}
.if-ex-live-dot{width:7px;height:7px;border-radius:50%;display:inline-block;background:#18A77C}
.if-ex-panel-head{display:flex;justify-content:space-between;align-items:center;gap:12px;
    flex-wrap:wrap;margin:4px 0 12px}
.if-ex-panel-head h3{font-size:16px!important;font-weight:820!important;letter-spacing:-.35px;
    color:#193A48!important;margin:0!important}
.if-ex-panel-head p{color:#7B8E98;font-size:11px;line-height:1.55;margin:5px 0 0}
.if-ex-cash-stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:5px 0 7px}
.if-ex-cash-stat{background:#F6FAF9;border:1px solid #E6EFEC;border-radius:13px;padding:13px 14px;min-width:0}
.if-ex-cash-label{color:#70858E;font-size:10px;font-weight:740;display:flex;align-items:center;gap:6px}
.if-ex-cash-label i{width:7px;height:7px;border-radius:50%;display:inline-block}
.if-ex-cash-value{color:#183A49;font-weight:835;font-size:clamp(14px,1.3vw,20px);
    margin-top:7px;overflow-wrap:anywhere}
.if-ex-cash-note{color:#788D96;font-size:10px;line-height:1.5;margin:8px 0 2px}
.if-ex-cash-empty{padding:35px 16px;text-align:center;color:#758E99;background:#F7FBFA;
    border:1px dashed #D6E7E0;border-radius:14px;font-size:12px}
.if-ex-status-counters{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;
    margin:7px 0 4px}
.if-ex-status-count{display:flex;align-items:center;justify-content:space-between;gap:6px;
    background:#F7FAFA;border:1px solid #E7EEEF;padding:9px 11px;border-radius:11px}
.if-ex-status-count span{font-size:11px;color:#657E89;display:flex;align-items:center;gap:7px}
.if-ex-status-count b{font-size:15px;color:#203E4D}
.if-ex-status-dot{width:8px;height:8px;border-radius:50%;display:inline-block}
.if-ex-status-total{font-size:11px;color:#617B87;line-height:1.5;margin:6px 0 0;text-align:center}
.if-ex-data-block{border:1px solid #DFEAE7;border-radius:17px;background:white;
    overflow:hidden;box-shadow:0 5px 22px rgba(20,53,64,.038);margin:11px 0 16px}
.if-ex-table-top{display:flex;align-items:center;justify-content:space-between;gap:10px;
    padding:16px 19px;border-bottom:1px solid #E9F0EE;flex-wrap:wrap}
.if-ex-table-top strong{color:#183948;font-size:13px;font-weight:810}
.if-ex-table-top small{color:#758B95;font-size:11px}
.if-ex-table-wrap{overflow-x:auto;max-width:100%;}
.if-ex-fin-table{width:100%;border-collapse:separate;border-spacing:0;min-width:630px;font-size:12px;
    font-variant-numeric:tabular-nums}
.if-ex-fin-table thead th{background:#F5F9F8;padding:12px 15px;text-align:left;
    color:#718590;font-weight:800;font-size:10px;text-transform:uppercase;letter-spacing:.35px}
.if-ex-fin-table td{padding:13px 15px;border-top:1px solid #EDF2F2;
    color:#2D4C59;vertical-align:middle}
.if-ex-fin-table tbody tr:nth-child(even){background:#FCFDFD}
.if-ex-fin-table tbody tr:hover{background:#F3FBF7}
.if-ex-fin-table strong{color:#143D49}
.if-ex-fin-table td:last-child{font-weight:800}
.if-ex-inline-badge{display:inline-flex;padding:5px 9px;border-radius:999px;font-size:10px;
    font-weight:750;background:#EFF5F6;color:#55717D;border:1px solid #E1EBEB;white-space:nowrap}
.if-ex-inline-badge--sale{background:#EAF8F0;color:#0B7F64;border-color:#CCEBDD}
.if-ex-inline-badge--purchase{background:#FFF6EA;color:#9A6B30;border-color:#F0DDC2}
.if-ex-inline-badge--payment{background:#EDF6FE;color:#456C91;border-color:#DCE9F5}
.if-ex-compact-success{display:flex;align-items:center;gap:12px;padding:16px 18px;
    border:1px solid #D4EBDD;border-radius:14px;background:linear-gradient(110deg,#F4FCF8,#FFFFFF)}
.if-ex-compact-icon{width:35px;height:35px;flex:0 0 35px;display:grid;place-items:center;
    background:#DFF5E8;border-radius:11px;font-size:18px;color:#0A8064}
.if-ex-compact-success strong{color:#185144;font-size:13px;font-weight:790}
.if-ex-compact-success p{color:#698B7D;font-size:11px;margin:4px 0 0}
.if-ex-breakdown{background:#fff;border:1px solid #DFEAE7;border-radius:18px;
    padding:22px 23px;box-shadow:0 6px 23px rgba(20,53,64,.042);margin:13px 0 15px}
.if-ex-breakdown-top{display:flex;justify-content:space-between;align-items:start;gap:20px;flex-wrap:wrap}
.if-ex-breakdown-label{font-size:10px;color:#68828D;letter-spacing:1px;font-weight:800}
.if-ex-breakdown-number{font-size:clamp(22px,2vw,30px);font-weight:860;
    color:#153A48;line-height:1.1;margin:9px 0}
.if-ex-breakdown-sub{font-size:11px;color:#84969D;line-height:1.6}
.if-ex-breakdown-track{height:9px;display:flex;overflow:hidden;border-radius:999px;
    background:#E9F1EF;margin:23px 0 15px}
.if-ex-breakdown-segment{height:100%;min-width:0}
.if-ex-breakdown-single{margin:20px 0 15px;color:#618275;font-size:11px;
  padding:10px 13px;border:1px solid #E3F0EA;background:#F6FBF8;border-radius:11px}
.if-ex-breakdown-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.if-ex-breakdown-item{border:1px solid #E3EBE9;background:#FAFCFB;border-radius:13px;padding:16px}
.if-ex-breakdown-item small{color:#708791;font-size:11px;display:flex;align-items:center;gap:8px}
.if-ex-breakdown-item strong{font-size:19px;display:block;margin:9px 0 5px;
    color:#1B3C4B;overflow-wrap:anywhere}
.if-ex-breakdown-item em{color:#86979F;font-size:10px;font-style:normal}
.st-key-if_ex_cash_flow,.st-key-if_ex_invoice_status{min-height:360px}
.st-key-if_ex_cash_flow,.st-key-if_ex_invoice_status,.st-key-if_ex_advanced_section,
.st-key-if_ex_attention_section,.st-key-if_ex_recent_payments_section{
    border:1px solid #E0EBE8!important;border-radius:18px!important;
    background:#FFFFFF!important;padding:17px 20px!important;
    box-shadow:0 5px 21px rgba(20,53,64,.038)}
.st-key-if_ex_recent_payments_section,.st-key-if_ex_attention_section,
.st-key-if_ex_advanced_section{margin:12px 0 18px!important}
.st-key-if_ex_advanced_section [data-testid="stExpander"],
.st-key-if_ex_recent_payments_section [data-testid="stExpander"]{
    border-color:#DFEAE7!important;border-radius:12px!important}
.st-key-if_ex_quick_actions{border:1px solid #DFEAE7!important;border-radius:18px!important;
    background:#FFF!important;padding:18px 21px!important;margin:14px 0!important}
.if-ex-action-head{display:flex;align-items:center;justify-content:space-between;gap:14px;margin-bottom:6px}
.if-ex-action-icon{width:37px;height:37px;display:grid;place-items:center;border-radius:12px;
    color:#0B8367;background:#ECF8F2;font-size:18px}
.if-ex-action-title{font-size:13px;font-weight:800;color:#254452}
.if-ex-action-desc{font-size:11px;color:#7B8F99;line-height:1.5;margin:0 0 10px}
.st-key-if_ex_quick_actions button{min-height:42px!important;border-radius:11px!important}
@media(max-width:750px){
 .if-ex-cash-stats{grid-template-columns:1fr}
 .if-ex-breakdown-grid,.if-ex-status-counters{grid-template-columns:1fr}
 .if-ex-table-top{padding:13px}
 .st-key-if_ex_cash_flow,.st-key-if_ex_invoice_status{min-height:0}
}

</style>
"""


def amount(cents, currency):
    return f"{Decimal(int(cents or 0)) / Decimal('100'):,.2f} {currency}"


def heading(title, description=""):
    st.html(
        '<div class="if-ex-section">'
        f'<strong>{escape(title)}</strong>'
        f'<p>{escape(description)}</p>'
        '</div>'
    )


def metric_cards(cards):
    out = []
    for index, (label, value, note, symbol) in enumerate(cards):
        style = " primary" if index == 0 else ""
        out.append(
            f'<article class="if-ex-kpi{style}">'
            '<div class="if-ex-kpi-top">'
            f'<span class="if-ex-kpi-name">{escape(str(label))}</span>'
            f'<span class="if-ex-kpi-icon">{escape(str(symbol))}</span>'
            '</div>'
            f'<div class="if-ex-kpi-num">{escape(str(value))}</div>'
            f'<div class="if-ex-kpi-note">{escape(str(note))}</div>'
            '</article>'
        )
    st.html('<div class="if-ex-kpis">' + "".join(out) + '</div>')


def small_metrics(items):
    blocks = []
    for label, value in items:
        blocks.append(
            '<div class="if-ex-mini">'
            f'<div class="if-ex-mini-label">{escape(str(label))}</div>'
            f'<div class="if-ex-mini-value">{escape(str(value))}</div>'
            '</div>'
        )
    st.html('<div class="if-ex-mini-grid">' + "".join(blocks) + '</div>')


def go_to(path, label, key, primary=False):
    if st.button(label, key=key, type="primary" if primary else "secondary",
                 use_container_width=True):
        st.switch_page(path)


def render_empty_business():
    st.html('''
      <section class="if-ex-empty">
        <div class="if-ex-empty-symbol">▥</div>
        <h2>Your financial workspace starts here.</h2>
        <p>Create your first invoice to unlock financial reporting, payment tracking,
           real cash-flow charts and actionable business insights.</p>
      </section>
    ''')
    left, right, third = st.columns([1, 1, 1])
    with left:
        go_to("pages/cloud_saved_invoices.py", "＋ Create first invoice", "if_ex_first_invoice", True)
    with right:
        go_to("pages/cloud_upload.py", "Upload CSV / Excel", "if_ex_empty_upload")
    with third:
        if st.button("Explore sample data", key="if_ex_empty_demo", use_container_width=True):
            if load_demo_dataset():
                st.session_state["if_ex_switch_to_spreadsheet"] = True
                st.rerun()
    st.caption("Uploaded and sample files are analyzed in-session, not saved as cloud invoices.")
    heading("Get started in three simple steps", "Everything you need for your business reporting")
    st.html('''
      <div class="if-ex-steps-grid">
        <div class="if-ex-step"><span class="if-ex-step-count">STEP 01</span>
          <div class="if-ex-step-title">Create invoices</div>
          <p class="if-ex-step-desc">Save sales and purchases securely in your cloud workspace.</p></div>
        <div class="if-ex-step"><span class="if-ex-step-count">STEP 02</span>
          <div class="if-ex-step-title">Track payments</div>
          <p class="if-ex-step-desc">Register cash movements and review outstanding balances.</p></div>
        <div class="if-ex-step"><span class="if-ex-step-count">STEP 03</span>
          <div class="if-ex-step-title">Explore insights</div>
          <p class="if-ex-step-desc">See cash flow, status breakdown and upcoming obligations.</p></div>
      </div>
    ''')


def invoice_state(invoice, today):
    total = int(invoice["total_cents"])
    paid = int(invoice["paid_cents"])
    if paid >= total:
        return "Paid"
    if date.fromisoformat(str(invoice["due_date"])) < today:
        return "Overdue"
    if paid > 0:
        return "Partial"
    return "Unpaid"


def render_cash_flow(insights, currency):
    """Financial cash movements recorded in Supabase; all values in cents."""
    monthly = insights.get("monthly_payments", [])
    cash_in = sum(int(row.get("Cash In", 0) or 0) for row in monthly)
    cash_out = sum(int(row.get("Cash Out", 0) or 0) for row in monthly)
    net = cash_in - cash_out

    cards = [
        ("Cash In", amount(cash_in, currency), GREEN),
        ("Cash Out", amount(cash_out, currency), GOLD),
        ("Net Cash Flow", amount(net, currency), "#547A8C"),
    ]
    html = []
    for label, value, color in cards:
        html.append(
            '<div class="if-ex-cash-stat">'
            '<div class="if-ex-cash-label">'
            f'<i style="background:{color}"></i>{escape(label)}'            '</div>'
            f'<div class="if-ex-cash-value">{escape(value)}</div>'
            '</div>'
        )
    st.html('<div class="if-ex-cash-stats">' + "".join(html) + '</div>')

    if not monthly:
        st.html(
            '<div class="if-ex-cash-empty">'
            'Your monthly cash-flow chart will appear after the first recorded payment.'
            '</div>'
        )
        return

    frame = pd.DataFrame(monthly)[["Month", "Cash In", "Cash Out"]].copy()
    frame["Cash In"] = pd.to_numeric(frame["Cash In"], errors="coerce").fillna(0) / 100
    frame["Cash Out"] = pd.to_numeric(frame["Cash Out"], errors="coerce").fillna(0) / 100
    frame = frame.sort_values("Month")
    records = frame.melt("Month", var_name="Direction", value_name="Amount")

    chart = (
        alt.Chart(records)
        .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=28)
        .encode(
            x=alt.X("Month:N", title=None, sort=frame["Month"].tolist(),
                    axis=alt.Axis(labelAngle=0, labelColor="#66828B", domain=False, tickSize=0)),
            xOffset=alt.XOffset("Direction:N", sort=["Cash In", "Cash Out"]),
            y=alt.Y("Amount:Q", title=None, scale=alt.Scale(zero=True),
                    axis=alt.Axis(grid=True, gridColor="#ECF2EF", domain=False,
                                  tickSize=0, labelColor="#72909A", tickCount=4)),
            color=alt.Color("Direction:N", scale=alt.Scale(
                domain=["Cash In", "Cash Out"], range=[GREEN, GOLD]),
                legend=alt.Legend(orient="bottom", title=None, symbolType="circle")),
            tooltip=[alt.Tooltip("Month:N", title="Month"),
                     alt.Tooltip("Direction:N", title="Transaction type"),
                     alt.Tooltip("Amount:Q", title=f"Amount ({currency})", format=",.2f")],
        ).properties(height=190).configure_view(stroke=None)
    )
    st.altair_chart(chart, use_container_width=True)
    st.html('<p class="if-ex-cash-note">Cash flow tracks recorded transactions, not accounting profit.</p>')



def render_invoice_status(balances):
    """Show accurate counts and a compact doughnut chart."""
    today = date.today()
    counts = {name: 0 for name in ("Paid", "Partial", "Unpaid", "Overdue")}
    for invoice in balances:
        counts[invoice_state(invoice, today)] += 1

    palette = {
        "Paid": "#0D9977", "Partial": "#78B9A4",
        "Unpaid": "#B3C2CB", "Overdue": "#D99556",
    }
    blocks = []
    for status, count in counts.items():
        blocks.append(
            '<div class="if-ex-status-count">'
            f'<span><i class="if-ex-status-dot" style="background:{palette[status]}"></i>'
            f'{escape(status)}</span><b>{count}</b></div>'
        )
    st.html('<div class="if-ex-status-counters">' + "".join(blocks) + '</div>')

    if not balances:
        st.html('<div class="if-ex-cash-empty">No active invoices in this currency.</div>')
        return

    chart_data = pd.DataFrame([
        {"Status": name, "Invoices": count}
        for name, count in counts.items() if count > 0
    ])
    chart = (
        alt.Chart(chart_data).mark_arc(innerRadius=64, outerRadius=92, cornerRadius=4)
        .encode(
            theta=alt.Theta("Invoices:Q"),
            color=alt.Color("Status:N", scale=alt.Scale(
                domain=list(palette), range=list(palette.values())), legend=None),
            tooltip=[alt.Tooltip("Status:N"), alt.Tooltip("Invoices:Q", title="Invoices")],
        ).properties(height=182).configure_view(stroke=None)
    )
    st.altair_chart(chart, use_container_width=True)
    st.html(
        '<div class="if-ex-status-total">'
        f'<strong>{len(balances)} active invoice(s)</strong> · payment status as of today'
        '</div>'
    )



def render_supplier_chart(suppliers, currency):
    """Compact horizontal bars keep long supplier names readable."""
    frame = suppliers[["supplier", "total"]].copy()
    frame["supplier"] = frame["supplier"].astype(str)
    frame["total"] = pd.to_numeric(frame["total"], errors="coerce").fillna(0)
    frame = frame.sort_values("total", ascending=False)
    height = max(205, 36 * len(frame) + 52)
    chart = (
        alt.Chart(frame)
        .mark_bar(color=GREEN, size=24, cornerRadiusEnd=6)
        .encode(
            x=alt.X("total:Q", title=f"Total ({currency})",
                    scale=alt.Scale(zero=True),
                    axis=alt.Axis(grid=True, gridColor="#EBF1EF", domain=False,
                                  tickSize=0, labelColor="#70858D", titleColor="#70858D")),
            y=alt.Y("supplier:N", title=None, sort="-x",
                    axis=alt.Axis(domain=False, tickSize=0,
                                  labelColor=INK, labelFontSize=11, labelLimit=170)),
            tooltip=[alt.Tooltip("supplier:N", title="Supplier"),
                     alt.Tooltip("total:Q", title=f"Amount ({currency})", format=",.2f")],
        )
        .properties(height=height)
        .configure_view(stroke=None)
    )
    st.altair_chart(chart, use_container_width=True)


def render_monthly_chart(months, currency):
    """Use narrower monthly bars and readable horizontal period labels."""
    frame = months[["month", "total"]].copy()
    frame["month"] = frame["month"].astype(str)
    frame["total"] = pd.to_numeric(frame["total"], errors="coerce").fillna(0)
    frame = frame.sort_values("month")
    month_order = frame["month"].tolist()
    x_axis = alt.X("month:N", title=None, sort=month_order,
                   axis=alt.Axis(labelAngle=0, labelColor="#657E88",
                                 domain=False, tickSize=0))
    y_axis = alt.Y("total:Q", title=f"Total ({currency})",
                   scale=alt.Scale(zero=True),
                   axis=alt.Axis(grid=True, gridColor="#EBF1EF", domain=False,
                                 tickSize=0, labelColor="#70858D", titleColor="#70858D"))
    tooltip = [alt.Tooltip("month:N", title="Month"),
               alt.Tooltip("total:Q", title=f"Amount ({currency})", format=",.2f")]
    bars = alt.Chart(frame).mark_bar(
        color=GOLD, size=36, cornerRadiusTopLeft=7, cornerRadiusTopRight=7,
    ).encode(x=x_axis, y=y_axis, tooltip=tooltip)
    chart = bars.properties(height=260).configure_view(stroke=None)
    st.altair_chart(chart, use_container_width=True)


def imported_status(value, kind):
    """Return an allowlisted color class; never inject data into HTML attributes."""
    text = str(value).strip()
    normalized = text.casefold()
    if kind == "validation":
        css = "valid" if normalized == "valid" else "review" if normalized == "needs review" else ""
    else:
        css = ("paid" if normalized == "paid" else "unpaid" if normalized == "unpaid"
               else "partial" if "partial" in normalized else "")
    return f'<span class="if-ex-tag {css}">{escape(text or "—")}</span>'


def _status_cell_style(value, kind):
    """Only predefined colors are returned; user strings are not inserted in CSS."""
    status = str(value).strip().casefold()
    if kind == "validation":
        if status == "valid":
            return "background-color: #EAF8F0; color: #087B60; font-weight: 700"
        if status == "needs review":
            return "background-color: #FFF6E8; color: #9C6625; font-weight: 700"
    elif kind == "payment":
        if status == "paid":
            return "background-color: #EAF8F0; color: #087B60; font-weight: 700"
        if status == "unpaid":
            return "background-color: #FFF6E8; color: #9C6625; font-weight: 700"
        if "partial" in status:
            return "background-color: #ECF4FC; color: #476C95; font-weight: 700"
    return "color: #3D5867"


def render_imported_invoice_table(data, columns):
    """Premium latest-records preview plus full sortable interactive dataset."""
    recent = data[columns].tail(8)
    display_names = {
        "invoice_number": "Invoice", "supplier": "Supplier", "invoice_date": "Issued",
        "currency": "Currency", "total": "Amount", "payment_status": "Payment",
        "validation_status": "Validation",
    }
    parts = [
        '<div class="if-ex-data-toolbar">',
        f'<span class="if-ex-data-count">Showing {len(recent)} of {len(data)} imported rows</span>',
        '<span class="if-ex-data-hint">Latest imported records</span></div>',
        '<div class="if-ex-table-scroll" role="region" aria-label="Imported invoice preview" tabindex="0">',
        '<table class="if-ex-table"><thead><tr>',
    ]
    for name in columns:
        cls = ' class="if-ex-amount"' if name == "total" else ""
        parts.append(f'<th scope="col"{cls}>{escape(display_names.get(name, name))}</th>')
    parts.append('</tr></thead><tbody>')
    for _, row in recent.iterrows():
        parts.append('<tr>')
        for name in columns:
            value = row[name]
            if pd.isna(value):
                value = "—"
            if name == "validation_status":
                content = imported_status(value, "validation")
            elif name == "payment_status":
                content = imported_status(value, "payment")
            elif name == "invoice_number":
                content = f'<span class="if-ex-ref">{escape(str(value))}</span>'
            else:
                content = escape(str(value))
            cls = ' class="if-ex-amount"' if name == "total" else ""
            parts.append(f'<td{cls}>{content}</td>')
        parts.append('</tr>')
    parts.extend(['</tbody></table></div>'])
    st.html(''.join(parts))

    # Show the whole dataset, not just the eight-row preview.
    full = data[columns].copy()
    full = full.rename(columns=display_names)

    validation = data.get("validation_status", pd.Series(dtype=str)).astype(str).str.strip().str.casefold()
    n_valid = int(validation.eq("valid").sum())
    n_review = int(validation.eq("needs review").sum())
    st.html(
        '<div class="if-ex-interactive-title">'
        '<div><h3>Interactive Invoice Table</h3>'
        '<p>Full dataset · Sort columns, scroll and copy values.</p></div>'
        '<div class="if-ex-interactive-chip-row">'
        f'<span class="if-ex-interactive-chip">{len(full)} records</span>'
        f'<span class="if-ex-interactive-chip valid">{n_valid} valid</span>'
        f'<span class="if-ex-interactive-chip review">{n_review} need review</span>'
        '</div></div>'
    )

    # Style statuses without changing their underlying values.
    styled = full.style
    if "Validation" in full.columns:
        styled = styled.map(
            lambda x: _status_cell_style(x, "validation"),
            subset=["Validation"],
        )
    if "Payment" in full.columns:
        styled = styled.map(
            lambda x: _status_cell_style(x, "payment"),
            subset=["Payment"],
        )

    with st.container(border=True, key="if_ex_interactive_table"):
        st.dataframe(
            styled,
            hide_index=True,
            use_container_width=True,
            height=min(515, max(170, 55 + len(full) * 35)),
        )
        st.html(
            '<p class="if-ex-interactive-foot">'
            'Tip: Click column headers to sort. The dataset and CSV export remain unchanged.'
            '</p>'
        )


def recent_activity(balances, payments, currency):
    records = []
    for inv in balances:
        records.append({
            "Date": str(inv["invoice_date"])[:10],
            "Activity": "Invoice issued",
            "Reference": str(inv["invoice_number"]),
            "Contact": str(inv.get("contact", "—")),
            "Amount": amount(inv["total_cents"], currency),
        })
    for payment in payments:
        records.append({
            "Date": str(payment["payment_date"])[:10],
            "Activity": "Payment received" if payment["invoice_type"] == "Sale" else "Payment made",
            "Reference": str(payment["invoice_number"]),
            "Contact": str(payment.get("contact", "—")),
            "Amount": amount(payment["amount_cents"], currency),
        })
    return sorted(records, key=lambda x: x["Date"], reverse=True)[:8]


def render_attention(insights, currency):
    """Display only currency-specific overdue / due-soon invoices."""
    attention = insights.get("attention", [])
    if not attention:
        st.html(
            '<div class="if-ex-compact-success">'
            '<div class="if-ex-compact-icon">✓</div>'
            '<div><strong>All caught up</strong>'
            '<p>No overdue or soon-due invoices for this currency.</p>'
            '</div></div>'
        )
        return
    rows = [{
        "Invoice": item["Invoice"],
        "Contact": item["Contact"],
        "Type": item["Type"],
        "Due date": item["Due Date"],
        "Balance due": amount(item["Remaining Cents"], currency),
        "Status": item["Status"],
        "Days overdue": item["Days Overdue"],
    } for item in attention]
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    st.download_button(
        "Export attention list (CSV)",
        pd.DataFrame(rows).to_csv(index=False).encode("utf-8-sig"),
        file_name=f"invoice_attention_{currency}.csv",
        mime="text/csv", key="if_ex_attention_export",
    )



def render_volume(insights, currency):
    """An at-a-glance sales vs purchases mix, without mixing currencies."""
    sales = int(insights["sales_invoiced_cents"])
    purchases = int(insights["purchases_invoiced_cents"])
    total = sales + purchases
    sales_pct = sales / total * 100 if total > 0 else 0
    purchase_pct = purchases / total * 100 if total > 0 else 0
    if sales and purchases:
        mix_indicator = (
            '<div class="if-ex-breakdown-track" role="img" '
            f'aria-label="Sales {sales_pct:.1f} percent; purchases {purchase_pct:.1f} percent">'
            f'<div class="if-ex-breakdown-segment" style="width:{sales_pct:.2f}%;background:{GREEN}"></div>'
            f'<div class="if-ex-breakdown-segment" style="width:{purchase_pct:.2f}%;background:{GOLD}"></div>'
            '</div>'
        )
    else:
        direction = "Purchase only" if purchases else "Sale only" if sales else "No invoice volume"
        mix_indicator = (
            '<div class="if-ex-breakdown-single">'
            f'{escape(direction)} · no split to compare yet'
            '</div>'
        )

    st.html(
        '<div class="if-ex-breakdown">'
        '<div class="if-ex-breakdown-top">'
        '<div><div class="if-ex-breakdown-label">TOTAL INVOICED VOLUME</div>'
        f'<div class="if-ex-breakdown-number">{escape(amount(total, currency))}</div>'
        '<div class="if-ex-breakdown-sub">Sales and purchases in the selected currency</div>'
        '</div><span class="if-ex-pill">Invoice mix</span></div>'
        f'{mix_indicator}'
        '<div class="if-ex-breakdown-grid">'
        '<div class="if-ex-breakdown-item">'
        f'<small><i class="if-ex-status-dot" style="background:{GREEN}"></i> Sales invoiced</small>'
        f'<strong>{escape(amount(sales, currency))}</strong><em>{sales_pct:.1f}% of total volume</em>'
        '</div>'
        '<div class="if-ex-breakdown-item">'
        f'<small><i class="if-ex-status-dot" style="background:{GOLD}"></i> Purchases invoiced</small>'
        f'<strong>{escape(amount(purchases, currency))}</strong><em>{purchase_pct:.1f}% of total volume</em>'
        '</div></div></div>'
    )
    st.caption("Invoiced volume is not bank cash flow, recognized revenue or accounting profit.")



def render_activity_table(records):
    """Recent-activity visual; all dynamic text escaped before rendering."""
    if not records:
        st.html(
            '<div class="if-ex-compact-success"><div class="if-ex-compact-icon">◷</div>'
            '<div><strong>No recent activity</strong>'
            '<p>New invoices and payments will appear here.</p></div></div>'
        )
        return
    parts = [
        '<div class="if-ex-data-block">',
        '<div class="if-ex-table-top"><strong>Latest transactions</strong>'
        f'<small>{len(records)} recent records</small></div>',
        '<div class="if-ex-table-wrap"><table class="if-ex-fin-table">',
        '<thead><tr><th>Date</th><th>Activity</th><th>Reference</th>'
        '<th>Contact</th><th>Amount</th></tr></thead><tbody>',
    ]
    for record in records:
        activity = str(record.get("Activity", ""))
        badge = "if-ex-inline-badge--payment" if activity.startswith("Payment") else "if-ex-inline-badge--sale"
        parts.append(
            '<tr>'
            f'<td>{escape(str(record.get("Date", "")))}</td>'
            f'<td><span class="if-ex-inline-badge {badge}">{escape(activity)}</span></td>'
            f'<td><strong>{escape(str(record.get("Reference", "")))}</strong></td>'
            f'<td>{escape(str(record.get("Contact", "")))}</td>'
            f'<td>{escape(str(record.get("Amount", "")))}</td>'
            '</tr>'
        )
    st.html("".join(parts) + '</tbody></table></div></div>')


def render_payment_preview(recent, currency):
    """Styled recent payments, retaining the original CSV export / native table."""
    rows = [{
        "Invoice": item["invoice_number"],
        "Contact": item.get("contact", "—"),
        "Type": item["invoice_type"],
        "Amount": amount(item["amount_cents"], currency),
        "Date": item["payment_date"],
        "Method": item["method"],
    } for item in recent]
    if not rows:
        st.html(
            '<div class="if-ex-compact-success"><div class="if-ex-compact-icon">◎</div>'
            '<div><strong>No payments recorded</strong>'
            '<p>Payment history will appear here after a payment is saved.</p></div></div>'
        )
        return
    parts = [
        '<div class="if-ex-data-block"><div class="if-ex-table-wrap">'
        '<table class="if-ex-fin-table"><thead><tr>'
        '<th>Invoice</th><th>Contact</th><th>Type</th><th>Amount</th>'
        '<th>Date</th><th>Method</th></tr></thead><tbody>'
    ]
    for row in rows:
        typ = "if-ex-inline-badge--sale" if row["Type"] == "Sale" else "if-ex-inline-badge--purchase"
        parts.append(
            '<tr>'
            f'<td><strong>{escape(str(row["Invoice"]))}</strong></td>'
            f'<td>{escape(str(row["Contact"]))}</td>'
            f'<td><span class="if-ex-inline-badge {typ}">{escape(str(row["Type"]))}</span></td>'
            f'<td>{escape(str(row["Amount"]))}</td>'
            f'<td>{escape(str(row["Date"]))}</td>'
            f'<td>{escape(str(row["Method"]))}</td>'
            '</tr>'
        )
    st.html(''.join(parts) + '</tbody></table></div></div>')
    st.download_button(
        "Export recent payments (CSV)",
        pd.DataFrame(rows).to_csv(index=False).encode("utf-8-sig"),
        file_name=f"recent_payments_{currency}.csv", mime="text/csv",
        key="if_ex_recent_payments_export",
    )
    with st.expander("Interactive payment records · Sort and copy", expanded=False):
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)


def render_business():
    """Private, currency-specific financial overview from Supabase read paths."""
    try:
        all_balances = list_invoice_balances()
    except Exception:
        st.error("Financial data could not be loaded from Supabase. Please refresh or sign in again.")
        st.stop()

    currencies = sorted({str(invoice["currency"]) for invoice in all_balances})
    st.html(
        '<div class="if-ex-topline"><small>LIVE FINANCIAL DATA</small>'
        '<span class="if-ex-chip"><span class="if-ex-dot"></span> Private cloud workspace</span>'
        '</div>'
    )
    if not currencies:
        render_empty_business()
        return

    left, right = st.columns([3, 1], vertical_alignment="bottom")
    with left:
        st.html(
            '<div class="if-ex-heading"><h2>Your business at a glance</h2>'
            '<p>Active invoices, recorded cash activity and balances.</p></div>'
        )
    with right:
        currency = st.selectbox(
            "Reporting currency", currencies,
            key="dashboard_financial_reporting_currency",
            help="Currencies are reported separately, never combined.",
        )
    try:
        insights = get_financial_insights(currency)
    except Exception:
        st.error("Financial insights are temporarily unavailable. Please retry.")
        st.stop()
    balances = [invoice for invoice in all_balances if invoice["currency"] == currency]

    metric_cards([
        ("Total Sales", amount(insights["sales_invoiced_cents"], currency), "Sales invoices · not cash received", "↗"),
        ("Payments Received", amount(insights["cash_received_cents"], currency), "Recorded customer payments", "↓"),
        ("Outstanding", amount(insights["receivables_cents"], currency), "Unpaid customer balances", "◎"),
        ("Overdue", amount(insights["overdue_receivables_cents"], currency), "Overdue customer balances", "!"),
    ])
    small_metrics([
        ("Active invoices", insights["active_count"]),
        ("Due within 7 days", insights["due_soon_count"]),
        ("Cash paid", amount(insights["cash_paid_cents"], currency)),
        ("Supplier payables", amount(insights["payables_cents"], currency)),
    ])

    chart_left, chart_right = st.columns([1.6, 1], gap="large")
    with chart_left:
        with st.container(border=True, key="if_ex_cash_flow"):
            heading("Cash Flow Overview", "Recorded incoming and outgoing payments")
            render_cash_flow(insights, currency)
    with chart_right:
        with st.container(border=True, key="if_ex_invoice_status"):
            heading("Invoice Status", "A clear view of payment status")
            render_invoice_status(balances)

    heading("Recent Activity", "Latest invoices and recorded payments")
    activity = recent_activity(balances, insights.get("recent_payments", []), currency)
    render_activity_table(activity)
    if activity:
        with st.expander("Interactive activity · Sort and copy", expanded=False):
            st.dataframe(pd.DataFrame(activity), use_container_width=True, hide_index=True)

    with st.container(border=True, key="if_ex_recent_payments_section"):
        st.html(
            '<div class="if-ex-panel-head"><div><h3>Recent Payments</h3>'
            '<p>Recorded cash movements, with CSV export</p></div>'
            '<span class="if-ex-pill">Transaction history</span></div>'
        )
        render_payment_preview(insights.get("recent_payments", []), currency)

    with st.container(border=True, key="if_ex_attention_section"):
        status_text = "Needs attention" if insights.get("attention") else "Up to date"
        status_class = "if-ex-pill--gold" if insights.get("attention") else "if-ex-pill--green"
        st.html(
            '<div class="if-ex-panel-head"><div><h3>Invoices Requiring Attention</h3>'
            '<p>Overdue or coming due within the next seven days</p></div>'
            f'<span class="if-ex-pill {status_class}">{escape(status_text)}</span></div>'
        )
        render_attention(insights, currency)

    heading("Invoice Value Breakdown", "Sales and purchase volume without mixing currencies")
    render_volume(insights, currency)

    with st.container(border=True, key="if_ex_advanced_section"):
        st.html(
            '<div class="if-ex-panel-head"><div><h3>Advanced Financial Intelligence</h3>'
            '<p>Detailed financial analysis and trends for your selected currency</p></div>'
            '<span class="if-ex-pill if-ex-pill--muted">Deep dive</span></div>'
        )
        with st.expander("Explore detailed financial reports", expanded=False):
            render_financial_intelligence(insights, currency)

    heading("Quick Actions", "Manage invoices, payments, or spreadsheet data")
    with st.container(border=True, key="if_ex_quick_actions"):
        a, b, c = st.columns(3, gap="medium")
        with a:
            st.html(
                '<div class="if-ex-action-head"><span class="if-ex-action-title">Saved Invoices</span>'
                '<span class="if-ex-action-icon">▤</span></div>'
                '<p class="if-ex-action-desc">Create and manage saved invoices</p>'
            )
            go_to("pages/cloud_saved_invoices.py", "Manage saved invoices", "if_ex_manage_invoices", True)
        with b:
            st.html(
                '<div class="if-ex-action-head"><span class="if-ex-action-title">Payments</span>'
                '<span class="if-ex-action-icon">↗</span></div>'
                '<p class="if-ex-action-desc">Track balances and register payments</p>'
            )
            go_to("pages/cloud_payments.py", "Open payments", "if_ex_go_payments")
        with c:
            st.html(
                '<div class="if-ex-action-head"><span class="if-ex-action-title">Import Studio</span>'
                '<span class="if-ex-action-icon">↑</span></div>'
                '<p class="if-ex-action-desc">Analyze new CSV or Excel invoices</p>'
            )
            go_to("pages/cloud_upload.py", "Upload spreadsheet", "if_ex_go_upload")
    st.html(
        '<p class="if-ex-note">All financial reports use active invoices in your private '
        'Supabase workspace. Archived invoices are excluded and currencies are kept separate.</p>'
    )



def demo_dataset_path():
    return Path(__file__).resolve().parents[1] / "sample_data" / "sample_invoices.csv"


def load_demo_dataset():
    try:
        raw = pd.read_csv(demo_dataset_path(), dtype=str, keep_default_na=False)
        st.session_state["validated_invoices"] = validate_invoices(raw)
    except (OSError, ValueError, pd.errors.ParserError) as error:
        st.error(f"Demo dataset could not be loaded: {error}")
        return False
    return True


def render_spreadsheet_empty():
    """Premium empty-state. Upload and demo remain session-only workflows."""
    st.html("""
      <div class="if-ex-onboard-intro">
        <div>
          <div class="if-ex-onboard-kicker">YOUR SPREADSHEET STUDIO</div>
          <h2>From raw invoices to clear insights.</h2>
          <p>Start with your own CSV or Excel file, or explore a safe sample.
             Both options unlock the same validation and analytics workspace.</p>
        </div>
        <span class="if-ex-onboard-privacy">◉ Private session analysis</span>
      </div>
    """)

    left, right = st.columns([1.08, 1], gap="large")

    with left:
        with st.container(border=True, key="if_ex_spreadsheet_upload_card"):
            st.html("""
              <div class="if-ex-onboard-card-head">
                <span class="if-ex-onboard-icon">⇧</span>
                <span class="if-ex-onboard-tag">RECOMMENDED</span>
              </div>
              <div class="if-ex-onboard-card-eyebrow">OPTION 01 / YOUR DATA</div>
              <div class="if-ex-onboard-card-title">Upload your invoices</div>
              <p class="if-ex-onboard-card-desc">
                Bring your CSV or Excel spreadsheet into InvoiceFlow.
                Review validation results, compare suppliers and discover
                monthly patterns — before anything is saved.
              </p>
              <div class="if-ex-onboard-pipeline">
                <span>01 Upload</span><i>→</i>
                <span>02 Validate</span><i>→</i>
                <span>03 Analyze</span>
              </div>
            """)
            go_to(
                "pages/cloud_upload.py",
                "Upload CSV / Excel  →",
                "if_ex_sheet_upload",
                True,
            )
            st.html("""
              <p class="if-ex-onboard-foot">
                ⛨ Imported data stays in this session; it is not
                automatically added to your Supabase invoices.
              </p>
            """)

    with right:
        with st.container(border=True, key="if_ex_spreadsheet_demo_card"):
            st.html("""
              <div class="if-ex-onboard-card-head">
                <span class="if-ex-onboard-icon light">▥</span>
                <span class="if-ex-onboard-tag light">NO FILE NEEDED</span>
              </div>
              <div class="if-ex-onboard-card-eyebrow light">OPTION 02 / SANDBOX</div>
              <div class="if-ex-onboard-card-title light">Explore sample data</div>
              <p class="if-ex-onboard-card-desc light">
                See InvoiceFlow in action with an included sample dataset.
                Test the validation cards, financial summaries, charts
                and invoice table without uploading anything.
              </p>
              <div class="if-ex-onboard-demo-list">
                <span>✓ Validation</span>
                <span>✓ Analytics</span>
                <span>✓ Charts</span>
              </div>
            """)
            if st.button(
                "Try Demo Dataset  →",
                key="if_ex_sheet_demo",
                use_container_width=True,
            ):
                if load_demo_dataset():
                    st.rerun()
            st.html("""
              <p class="if-ex-onboard-foot light">
                Demo records are examples and never change
                the invoices saved in Supabase.
              </p>
            """)

    st.html("""
      <div class="if-ex-onboard-steps">
        <strong>What happens next</strong>
        <span>Validate records</span><b>→</b>
        <span>Choose a currency</span><b>→</b>
        <span>Explore reports</span><b>→</b>
        <span>Export CSV</span>
      </div>
    """)


def render_spreadsheet():
    st.html('<div class="if-ex-topline"><small>SPREADSHEET WORKSPACE</small>'
            '<span class="if-ex-chip">Session-only analysis</span></div>')
    st.html('<div class="if-ex-heading"><h2>Spreadsheet Analysis</h2>'
            '<p>Validate, filter and analyze imported CSV/Excel invoices without saving them to Supabase.</p></div>')
    data = st.session_state.get("validated_invoices")
    if data is None:
        render_spreadsheet_empty()
        return
    if not isinstance(data, pd.DataFrame) or "validation_status" not in data.columns:
        st.error("The loaded spreadsheet does not contain valid invoice validation data.")
        return
    valid = data.loc[data["validation_status"] == "Valid"]
    review = data.loc[data["validation_status"] == "Needs review"]
    pct = 100 * len(valid) / len(data) if len(data) else 0
    heading("Validation Results", "Checks for every imported invoice row")
    metric_cards([
        ("Imported Rows", len(data), "All imported rows", "▤"),
        ("Valid Invoices", len(valid), "Passed validation", "✓"),
        ("Needs Review", len(review), "Requires correction", "!"),
        ("Pass Rate", f"{pct:.0f}%", "Valid rows / all rows", "%"),
    ])
    currencies = sorted({str(c).strip().upper() for c in valid.get("currency", pd.Series(dtype=str)).dropna()
                         if str(c).strip()})
    if currencies:
        currency = st.selectbox("Spreadsheet currency", currencies, key="dashboard_uploaded_currency")
        analytics = build_currency_analytics(data, currency)
        heading("Financial Summary", "Valid invoices in the selected currency only")
        metric_cards([
            ("Valid invoice value", f"{analytics['total']:,.2f} {currency}", "Validated invoice amount", "↗"),
            ("Marked paid", f"{analytics['paid']:,.2f} {currency}", "Imported paid statuses", "✓"),
            ("Marked unpaid", f"{analytics['unpaid']:,.2f} {currency}", "Imported unpaid statuses", "◎"),
            ("Currency", currency, "Never merged with others", "¤"),
        ])
        left, right = st.columns(2, gap="large")
        with left:
            with st.container(border=True, key="if_ex_supplier_chart"):
                heading("Value by Supplier", "Validated invoice totals")
                if analytics["suppliers"].empty:
                    st.info("No supplier data available.")
                else:
                    render_supplier_chart(analytics["suppliers"], currency)
        with right:
            with st.container(border=True, key="if_ex_monthly_chart"):
                heading("Monthly Invoice Value", "Validated monthly totals")
                if analytics["months"].empty:
                    st.info("No monthly data available.")
                else:
                    render_monthly_chart(analytics["months"], currency)
        st.caption("Spreadsheet paid/unpaid labels are not recorded cash transactions.")
    else:
        st.warning("No valid invoice with a recognized currency is available.")

    heading("Imported Invoices", "A preview of your latest imported rows — including validation outcomes")
    columns = ["invoice_number", "supplier", "invoice_date", "currency", "total",
               "payment_status", "validation_status"]
    present = [c for c in columns if c in data.columns]
    if present:
        render_imported_invoice_table(data, present)
    else:
        st.info("No recognizable columns to display.")
    if len(data):
        st.download_button("Export Validated Session Data (CSV)",
            data.to_csv(index=False).encode("utf-8-sig"),
            file_name="invoiceflow_validated_session.csv", mime="text/csv",
            key="if_ex_session_export")
    heading("Continue working", "Import another file or review your saved invoices")
    left, right = st.columns(2)
    with left:
        go_to("pages/cloud_upload.py", "Upload another file", "if_ex_upload_again", True)
    with right:
        go_to("pages/cloud_saved_invoices.py", "Open Saved Invoices", "if_ex_open_saved")


# Streamlit executes this page only after the authentication gate in app_cloud.py.
st.html(CSS)
st.html('''
  <div class="if-ex-hero-slot">
  <header class="if-ex-hero">
    <div class="if-ex-overline">INVOICEFLOW PRO / FINANCIAL INTELLIGENCE</div>
    <h1>Executive Finance Dashboard</h1>
    <p>Understand your invoices, monitor real payments and make confident
       financial decisions from one private workspace.</p>
  </header>
  </div>
''')
# Restore the chosen tab *before* Streamlit creates the segmented-control widget.
if st.session_state.pop("if_ex_switch_to_spreadsheet", False):
    st.session_state["dashboard_active_workspace"] = "Spreadsheet Analysis"

workspace = st.segmented_control(
    "Dashboard workspace", options=["Business Overview", "Spreadsheet Analysis"],
    default="Business Overview", selection_mode="single",
    key="dashboard_active_workspace",
) or "Business Overview"
if workspace == "Business Overview":
    render_business()
else:
    render_spreadsheet()
