"""Central navigation for the authenticated InvoiceFlow workspace."""
import streamlit as st

from invoiceflow.auth_gateway import logout
from invoiceflow.sidebar_styles import apply_sidebar_styles


def render_workspace_sidebar(page_links):
    """Keep navigation ordering and sidebar branding in one maintainable place.

    page_links: tuples of (st.Page, label, material icon).
    """
    apply_sidebar_styles()
    with st.sidebar:
        st.html('''<div class="if-brand"><div class="if-logo">F</div>
          <div><div class="if-brand-name">InvoiceFlow</div>
          <div class="if-brand-description">PRO WORKSPACE</div></div></div>''')
        st.divider()
        st.caption('WORKSPACE')
        for page, label, icon in page_links:
            st.page_link(page, label=label, icon=icon, width='stretch')
        st.divider()
        st.caption('CLOUD SYNC · PRIVATE WORKSPACE')
        if st.button('Sign out', icon=':material/logout:',
                     use_container_width=True, key='if_logout_sidebar'):
            try:
                logout()
            except Exception:
                st.warning('Local session ended; remote sign-out could not be verified.')
            st.rerun()
