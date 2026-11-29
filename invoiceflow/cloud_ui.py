"""Shared visual vocabulary for authenticated cloud pilot pages."""
from html import escape
import streamlit as st

BASE_CSS = """
<style>
.if-cloud-hero {margin:6px 0 24px;padding:28px 32px;color:white;border-radius:17px;
  background:linear-gradient(108deg,#173e42 0%,#115f50 60%,#098d6c 100%);
  box-shadow:0 10px 24px rgba(14,74,68,.06)}
.if-cloud-hero h1 {font-size:29px;font-weight:780;letter-spacing:-.5px;margin:0 0 7px;color:white}
.if-cloud-hero p {font-size:13px;opacity:.9;margin:0;color:white}
.if-cloud-stats {display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:12px;margin:10px 0 26px}
.if-cloud-stat {background:white;border:1px solid #dae9e5;padding:18px 21px;border-radius:14px;box-shadow:0 4px 12px rgba(17,71,59,.035)}
.if-cloud-stat label {display:block;font-size:12px;font-weight:700;color:#607e84;margin-bottom:10px}
.if-cloud-stat strong {font-size:25px;color:#183d3f;letter-spacing:-.4px}
.if-cloud-stat small {display:block;font-size:11px;color:#7a9699;margin-top:8px}
.if-cloud-stat:first-child {background:linear-gradient(130deg,#15574b,#08856a)}
.if-cloud-stat:first-child label,.if-cloud-stat:first-child strong,.if-cloud-stat:first-child small{color:white}
.if-cloud-hint {padding:14px 17px;margin:12px 0 24px;border-radius:10px;
  border:1px solid #d8e9e2;background:#f5fbf8;font-size:13px;color:#275549}
@media(max-width:690px){.if-cloud-hero{padding:22px}.if-cloud-hero h1{font-size:24px}}
</style>
"""


def setup():
    st.html(BASE_CSS)


def hero(title, desc):
    st.html('<div class="if-cloud-hero"><h1>'+escape(title)+'</h1><p>'+escape(desc)+'</p></div>')


def stats(cards):
    pieces=[]
    for label,value,note in cards:
        pieces.append('<div class="if-cloud-stat"><label>'+escape(str(label))+'</label><strong>'+escape(str(value))+'</strong><small>'+escape(str(note))+'</small></div>')
    st.html('<div class="if-cloud-stats">'+''.join(pieces)+'</div>')


def note(txt):
    st.html('<div class="if-cloud-hint">'+escape(txt)+'</div>')
