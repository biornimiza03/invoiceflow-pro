"""Shared CSS for the authenticated cloud workspace (presentation only)."""
from pathlib import Path
import streamlit as st

_CSS = Path(__file__).resolve().parent / "assets" / "cloud_workspace.css"


def apply_workspace_theme() -> None:
    """Load one shared set of presentation rules on authenticated pages."""
    st.html(_CSS.read_text(encoding="utf-8"))
