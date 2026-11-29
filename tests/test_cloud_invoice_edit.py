"""Safe invoice edits and the full premium invoice detail view."""
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from invoiceflow import cloud_finance as finance
from invoiceflow import cloud_saved_compat as saved

ROOT = Path(__file__).resolve().parents[1]


def test_invoice_edit_requires_authenticated_rpc(monkeypatch):
    client = MagicMock()
    client.rpc.return_value.execute.return_value = SimpleNamespace(data=27)
    monkeypatch.setattr(finance, '_context', lambda: (client, 'owner-A'))
    result = finance.update_invoice(
        27, 'INV-55', date(2026, 11, 2), date(2026, 11, 20),
        'EUR', '125.00', '20.00',
    )
    assert result == 27
    args = client.rpc.call_args.args
    assert args[0] == 'update_invoice_safely'
    assert args[1]['p_invoice_id'] == 27
    assert args[1]['p_total_cents'] == 15000
    assert args[1]['p_vat_rate_bps'] == 2000
    assert not client.table.called  # never do an unprotected multi-step update


def test_cloud_invoice_edit_denies_invalid_inputs(monkeypatch):
    client = MagicMock()
    monkeypatch.setattr(finance, '_context', lambda: (client, 'owner-A'))
    valid = (5, 'INV-1', '2026-11-01', '2026-11-18', 'EUR', '100.00', '20')
    with pytest.raises(ValueError, match='Due date'):
        finance.update_invoice(*valid[:3], '2026-10-10', *valid[4:])
    with pytest.raises(ValueError, match='number'):
        finance.update_invoice(5, '', *valid[2:])
    with pytest.raises(ValueError, match='currency'):
        finance.update_invoice(*valid[:4], 'GBP', *valid[5:])
    assert not client.rpc.called


def test_rpc_error_fails_closed(monkeypatch):
    client = MagicMock()
    client.rpc.side_effect = RuntimeError('missing RPC')
    monkeypatch.setattr(finance, '_context', lambda: (client, 'owner-A'))
    with pytest.raises(ValueError, match='not saved'):
        saved.update_saved_invoice(5, 'INV-1', '2026-11-01',
                                   '2026-11-20', 'EUR', '100', '0')
    assert not client.table.called


def test_full_detail_page_preserves_original_actions_without_sqlite():
    original = (ROOT / 'invoiceflow' / 'invoice_details.py').read_text()
    cloud = (ROOT / 'invoiceflow' / 'cloud' / 'invoice_details.py').read_text()
    for action in ('render_payment_history', 'render_edit_invoice',
                   'render_register_payment', 'render_archive_invoice',
                   'render_statement'):
        assert f'def {action}(' in original
        assert f'def {action}(' in cloud
    assert 'sqlite3.connect' not in cloud
    assert 'from invoiceflow.cloud_saved_compat import archive_saved_invoice' in cloud
    assert 'from invoiceflow.cloud_payments_compat import PAYMENT_METHODS' in cloud


def test_invoice_rpc_enforces_owner_and_transaction():
    text = (ROOT / 'sql' / '02_invoice_edit_rpc.sql').read_text()
    for part in ('auth.uid()', 'FOR UPDATE', 'SECURITY INVOKER',
                 'v_paid > 0', 'user_id=v_owner',
                 'REVOKE ALL', 'GRANT EXECUTE'):
        assert part in text
