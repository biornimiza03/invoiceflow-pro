"""Authenticated Supabase contact storage for the InvoiceFlow cloud pilot.

Same public function names and return shapes as invoiceflow.database, which
remains the unchanged SQLite implementation for the existing application.

Important: Supabase MUST be initialized with a publishable/anon key and the
SIGNED-IN USER session, never the service_role key. The database's RLS rules
are the final authorization boundary.
"""
from __future__ import annotations

import logging

import streamlit as st

from invoiceflow.database import validate_contact
from invoiceflow.auth_gateway import get_client

LOG = logging.getLogger(__name__)
PAGE_SIZE = 500


def _context():
    user = st.session_state.get("if_auth_user")
    if user is None or not getattr(user, "id", None):
        raise ValueError("Please sign in to manage your cloud contacts.")
    # app_cloud.py validates the user's Supabase session before page execution.
    # All requests execute with the per-session user JWT, not a global client.
    return get_client(), str(user.id)


def _run(builder, *, duplicate_message="This contact already exists for this type."):
    try:
        return builder.execute()
    except Exception as error:
        LOG.warning("Supabase contacts request failed: %s", type(error).__name__)
        code = str(getattr(error, "code", ""))
        if code == "23505":
            raise ValueError(duplicate_message) from error
        raise ValueError(
            "Cloud request failed. Refresh the page to check the current "
            "data before trying again."
        ) from error


def initialize_database(db_path=None):
    """Compatibility hook for the existing contacts page; no local DB writes."""
    _context()


def _read_contacts(is_active):
    client, owner = _context()
    output = []
    offset = 0
    while True:
        query = (
            client.table("contacts")
            .select("id,contact_type,name,email,phone")
            .eq("user_id", owner)
            .eq("is_active", is_active)
            .order("contact_type")
            .order("name")
            .range(offset, offset + PAGE_SIZE - 1)
        )
        batch = _run(query).data or []
        output.extend(batch)
        if len(batch) < PAGE_SIZE:
            return output
        offset += PAGE_SIZE


def list_contacts(db_path=None):
    return _read_contacts(is_active=True)


def list_archived_contacts(db_path=None):
    return _read_contacts(is_active=False)


def create_contact(contact_type, name, email="", phone="", db_path=None):
    contact_type, name, email, phone = validate_contact(
        contact_type, name, email, phone
    )
    client, owner = _context()
    result = _run(
        client.table("contacts").insert({
            "user_id": owner,
            "contact_type": contact_type,
            "name": name,
            "email": email,
            "phone": phone,
        }).select("id")
    )
    if not result.data:
        raise ValueError("Cloud storage did not return a created contact.")
    return int(result.data[0]["id"])


def update_contact(
    contact_id, contact_type, name, email="", phone="", db_path=None
):
    contact_type, name, email, phone = validate_contact(
        contact_type, name, email, phone
    )
    client, owner = _context()
    result = _run(
        client.table("contacts")
        .update({
            "contact_type": contact_type,
            "name": name,
            "email": email,
            "phone": phone,
        })
        .eq("id", int(contact_id))
        .eq("user_id", owner)
        .eq("is_active", True)
        .select("id")
    )
    if not result.data:
        raise ValueError("Contact not found in your account.")


def archive_contact(contact_id, db_path=None):
    _set_active(contact_id, current=True, desired=False)


def restore_contact(contact_id, db_path=None):
    _set_active(contact_id, current=False, desired=True)


def _set_active(contact_id, *, current, desired):
    client, owner = _context()
    result = _run(
        client.table("contacts")
        .update({"is_active": desired})
        .eq("id", int(contact_id))
        .eq("user_id", owner)
        .eq("is_active", current)
        .select("id")
    )
    if not result.data:
        raise ValueError("Contact not found in the expected state.")
