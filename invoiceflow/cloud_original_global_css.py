"""Original main-application CSS; cosmetic only."""
import streamlit as st
from pathlib import Path
ORIGINAL_CSS = (Path(__file__).resolve().parent / 'ui' / 'assets' / 'original_global.css').read_text(encoding='utf-8')
def apply_original_global_styles():
    st.html(ORIGINAL_CSS)
