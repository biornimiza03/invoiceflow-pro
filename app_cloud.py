"""InvoiceFlow Pro | authenticated cloud workspace.

Start with: python -m streamlit run app_cloud.py --server.port 8503
SQLite-only legacy app.py stays available for local feature reference.
"""
import streamlit as st

st.set_page_config(
    page_title="InvoiceFlow Pro | Private Workspace",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

from invoiceflow.auth_gateway import prepare_auth, render_auth  # noqa: E402
from invoiceflow.ui.sidebar import render_workspace_sidebar  # noqa: E402
from invoiceflow.ui.theme import apply_workspace_theme  # noqa: E402
from invoiceflow.cloud_original_global_css import apply_original_global_styles  # noqa: E402

if not hasattr(st.components, "v2"):
    st.error("Private authentication requires Streamlit 1.51 or newer.")
    st.stop()

if not prepare_auth() or st.session_state.get("if_reset_mode"):
    login = st.Page(render_auth, title="Sign In", default=True)
    st.navigation([login], position="hidden").run()
    st.stop()

# All six cloud pages remain behind the verified Supabase authentication gate.
dashboard_page = st.Page("pages/cloud_dashboard.py", title="Dashboard", icon=":material/dashboard:", default=True)
invoices_page = st.Page("pages/cloud_invoices.py", title="Invoices", icon=":material/receipt_long:")
saved_page = st.Page("pages/cloud_saved_invoices.py", title="Saved Invoices", icon=":material/description:")
payments_page = st.Page("pages/cloud_payments.py", title="Payments", icon=":material/payments:")
contacts_page = st.Page("pages/cloud_contacts.py", title="Customers & Suppliers", icon=":material/groups:")
upload_page = st.Page("pages/cloud_upload.py", title="Upload & Validation", icon=":material/upload_file:")

pages = [dashboard_page, invoices_page, saved_page, payments_page, contacts_page, upload_page]
navigation = st.navigation(pages, position="hidden")

apply_original_global_styles()
apply_workspace_theme()
render_workspace_sidebar([
    (dashboard_page, "Dashboard", ":material/dashboard:"),
    (invoices_page, "Invoices", ":material/receipt_long:"),
    (saved_page, "Saved Invoices", ":material/description:"),
    (payments_page, "Payments", ":material/payments:"),
    (contacts_page, "Customers & Suppliers", ":material/groups:"),
    (upload_page, "Upload & Validation", ":material/upload_file:"),
])
navigation.run()
