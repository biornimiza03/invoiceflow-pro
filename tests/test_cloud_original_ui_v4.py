"""Static/isolated tests for faithful UI source cloning (no network/credentials)."""
import ast
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from restore_original_ui import rewrite, strip_page_config, secured_logout, extracted_app_css


def test_original_module_is_switched_to_cloud_without_changing_ui():
    sample='''from invoiceflow.database import list_contacts
from invoiceflow.invoice_store import create_saved_invoice
import streamlit as st
st.html('<div class="if-hero">Original visual card</div>')
'''
    actual=rewrite(sample,path=Path('pages/cloud_saved_invoices.py'))
    assert 'from invoiceflow.cloud_contacts import list_contacts' in actual
    assert 'from invoiceflow.cloud_saved_compat import create_saved_invoice' in actual
    assert '<div class="if-hero">Original visual card</div>' in actual


def test_pages_replace_navigation_targets():
    sample='''import streamlit as st
st.switch_page("pages/saved_invoices.py")
st.page_link("legacy_app.py")
'''
    patched=rewrite(sample,path=Path('pages/cloud_invoices.py'))
    assert '"pages/cloud_saved_invoices.py"' in patched
    assert '"pages/cloud_upload.py"' in patched


def test_no_sqlite_session_pages_allowed():
    sample='''import streamlit as st
from invoiceflow.database import create_contact
'''
    try:
        rewrite(sample,path=Path('pages/cloud_upload.py'))
    except RuntimeError as err:
        assert 'unexpected persistence imports' in str(err)
    else:
        raise AssertionError('Local SQLite must never be used on a user-scoped cloud page')


def test_page_config_removed_without_changing_layout_markup():
    sample='''import streamlit as st
st.set_page_config(layout="wide", page_title="Old")
st.html('<div class="if-hero">Original</div>')
'''
    patched=strip_page_config(sample)
    assert 'set_page_config' not in patched
    assert '<div class="if-hero">Original</div>' in patched
    ast.parse(patched)


def test_logout_discards_all_previous_browser_state():
    sample='''import streamlit as st

def clear_login():
    st.session_state.pop("if_auth_user",None)

def logout():
    clear_login()
'''
    patched=secured_logout(sample)
    assert 'for key in list(st.session_state.keys()):' in patched
    assert 'st.session_state.pop(key, None)' in patched
    ast.parse(patched)


def test_global_css_is_extracted_from_original_app():
    sample='''import streamlit as st
st.set_page_config(layout="wide")
st.html("<style>.if-hero{background:green}</style>")
'''
    assert '.if-hero{background:green}' in extracted_app_css(sample)
