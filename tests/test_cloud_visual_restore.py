"""Static and presentation regression tests for the restored cloud UI."""
from pathlib import Path
import importlib.util
import sys
import types

ROOT = Path(__file__).resolve().parents[1]


def _design_module():
    if 'streamlit' not in sys.modules:
        stub = types.ModuleType('streamlit')
        stub.html = lambda value: None
        sys.modules['streamlit'] = stub
    path = ROOT / 'invoiceflow' / 'cloud_design.py'
    spec = importlib.util.spec_from_file_location('_test_invoiceflow_cloud_design', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_original_css_is_bundled():
    module = _design_module()
    assert set(['contacts', 'saved', 'payments', 'dashboard_base', 'dashboard_extra', 'upload']) <= set(module.RESTORED_CSS)
    assert '.if-stat-grid' in module.RESTORED_CSS['saved']
    assert '.if-pay-kpis' in module.RESTORED_CSS['payments']
    assert '.if-contact-stats' in module.RESTORED_CSS['contacts']
    assert '.if-up-hero' in module.RESTORED_CSS['upload']


def test_cloud_pages_do_not_import_sqlite_backend():
    for page in (ROOT / 'pages').glob('cloud_*.py'):
        source = page.read_text(encoding='utf-8')
        assert 'import sqlite3' not in source, page.name
        assert 'from invoiceflow.database import' not in source, page.name
        assert 'from invoiceflow.invoice_store import' not in source, page.name
        assert 'from invoiceflow.payments import' not in source, page.name


def test_workspaces_use_approved_styles():
    """V4 pages use original page-local CSS and the shared cloud theme globally.

    V3's per-page apply_theme() hooks were removed by V4's faithful source
    restoration. Testing for those V3 calls was a stale assertion.
    """
    app = (ROOT / 'app_cloud.py').read_text(encoding='utf-8')
    assert 'apply_workspace_theme()' in app
    assert 'apply_original_global_styles()' in app
    for page in (ROOT / 'pages').glob('cloud_*.py'):
        source = page.read_text(encoding='utf-8')
        assert 'st.html(' in source, page.name
        assert '<style>' in source or 'CSS' in source, page.name


def test_dashboard_has_six_authenticated_pages():
    source = (ROOT / 'app_cloud.py').read_text(encoding='utf-8')
    for name in ('cloud_contacts.py', 'cloud_dashboard.py', 'cloud_saved_invoices.py', 'cloud_payments.py', 'cloud_invoices.py', 'cloud_upload.py'):
        assert name in source
    assert 'prepare_auth()' in source
