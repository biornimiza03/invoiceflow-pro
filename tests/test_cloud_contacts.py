"""Isolated tests; they never contact Supabase or use SQLite."""
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from invoiceflow import cloud_contacts


def builder_with_data(data):
    query = MagicMock()
    for name in ("select", "insert", "update", "eq", "order", "range"):
        getattr(query, name).return_value = query
    query.execute.return_value = SimpleNamespace(data=data)
    client = MagicMock()
    client.table.return_value = query
    return client, query


def test_create_contact_sets_verified_owner(monkeypatch):
    client, query = builder_with_data([{"id": 17}])
    monkeypatch.setattr(cloud_contacts, "_context", lambda: (client, "user-123"))
    cid = cloud_contacts.create_contact("Supplier", "Demo Company", "a@b.com")
    assert cid == 17
    data = query.insert.call_args.args[0]
    assert data["user_id"] == "user-123"
    assert data["contact_type"] == "Supplier"
    assert data["name"] == "Demo Company"


def test_list_contacts_has_owner_filter(monkeypatch):
    client, query = builder_with_data([{"id": 3, "name": "Alpha"}])
    monkeypatch.setattr(cloud_contacts, "_context", lambda: (client, "user-123"))
    assert cloud_contacts.list_contacts() == [{"id": 3, "name": "Alpha"}]
    assert ("user_id", "user-123") in [x.args for x in query.eq.call_args_list]
    assert ("is_active", True) in [x.args for x in query.eq.call_args_list]


def test_update_only_own_active_contact(monkeypatch):
    client, query = builder_with_data([{"id": 9}])
    monkeypatch.setattr(cloud_contacts, "_context", lambda: (client, "user-123"))
    cloud_contacts.update_contact(9, "Customer", "Alpha")
    assert ("user_id", "user-123") in [x.args for x in query.eq.call_args_list]
    assert ("is_active", True) in [x.args for x in query.eq.call_args_list]


def test_archive_sets_inactive_and_filters_owner(monkeypatch):
    client, query = builder_with_data([{"id": 9}])
    monkeypatch.setattr(cloud_contacts, "_context", lambda: (client, "user-123"))
    cloud_contacts.archive_contact(9)
    assert query.update.call_args.args[0] == {"is_active": False}
    assert ("user_id", "user-123") in [x.args for x in query.eq.call_args_list]


def test_missing_auth_denied(monkeypatch):
    monkeypatch.setattr(cloud_contacts.st, "session_state", {}, raising=False)
    with pytest.raises(ValueError, match="Please sign in"):
        cloud_contacts.initialize_database()


def test_empty_update_raises(monkeypatch):
    client, _ = builder_with_data([])
    monkeypatch.setattr(cloud_contacts, "_context", lambda: (client, "user-123"))
    with pytest.raises(ValueError, match="Contact not found"):
        cloud_contacts.update_contact(999, "Customer", "Unknown")
