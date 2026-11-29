
"""InvoiceFlow Pro — premium Customers & Suppliers workspace.

Cloud UI adapted from the original premium page.
All persistence goes through invoiceflow.cloud_contacts and authenticated Supabase.
Local SQLite implementation remains in pages/contacts.py.
"""

import hashlib
from html import escape

import streamlit as st

from invoiceflow.cloud_contacts import (
    archive_contact,
    create_contact,
    initialize_database,
    list_archived_contacts,
    list_contacts,
    restore_contact,
    update_contact,
)
from invoiceflow.hover_effects import apply_hover_effects


# ============================================================
# PAGE STYLES — SINGLE CSS BLOCK
# ============================================================

CONTACTS_CSS = """
<style>
/* Customers & Suppliers / Premium workspace 2026 */
.if-ct-hero-wrap {display:flow-root; box-sizing:border-box; padding:15px 2px 8px; width:100%;}
.if-ct-hero {box-sizing:border-box; position:relative; isolation:isolate; overflow:hidden;
  width:100%; min-height:160px; padding:29px 34px 30px; margin:0; border-radius:22px !important;
  border:1px solid rgba(255,255,255,.14);
  background:linear-gradient(112deg,#142C3C 0%,#135246 57%,#078D71 100%);
  box-shadow:0 15px 32px rgba(15,63,56,.12);}
.if-ct-hero:before,.if-ct-hero:after {content:"";position:absolute;z-index:0;pointer-events:none;
  border-radius:50%;border:1px solid rgba(232,255,245,.16)}
.if-ct-hero:before{width:350px;height:350px;right:-130px;top:-275px}
.if-ct-hero:after{width:280px;height:280px;right:80px;bottom:-239px}
.if-ct-kicker,.if-ct-hero h1,.if-ct-hero p{position:relative;z-index:1}
.if-ct-kicker{margin:0 0 9px;letter-spacing:1.8px;font-size:10px;font-weight:850;color:#A6EED1}
.if-ct-hero h1{font-size:clamp(26px,2.4vw,34px)!important;font-weight:840!important;
  line-height:1.15!important;letter-spacing:-.75px!important;margin:0!important;color:#FFF!important}
.if-ct-hero p{max-width:680px;font-size:13px;line-height:1.7;color:#D7F1E8;
  margin:11px 0 0}
.if-ct-intro-row{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;margin:17px 0 8px}
.if-ct-eyebrow{font-size:10px;letter-spacing:1.55px;font-weight:830;color:#087B64}
.if-ct-pill{display:inline-flex;gap:8px;align-items:center;border-radius:99px;
  color:#0A745C;background:#EAF8F1;border:1px solid #C9ECDD;
  font-size:11px;font-weight:750;padding:8px 13px}
.if-ct-pill:before{content:"";width:7px;height:7px;border-radius:50%;background:#0BAA7D}
/* Business metrics */
.if-contact-stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:15px;
  margin:20px 0 28px;padding:5px 1px 7px}
.if-contact-stat{min-width:0;min-height:148px;box-sizing:border-box;background:#FFF;
  border:1px solid #DFE9E8;border-radius:18px;padding:21px 21px;
  box-shadow:0 6px 19px rgba(14,51,61,.04);position:relative;
  transition:box-shadow .17s ease}
.if-contact-stat:hover{box-shadow:0 11px 26px rgba(13,61,56,.09)}
.if-contact-stat.featured{background:linear-gradient(128deg,#155547,#07896D);
  border-color:transparent;box-shadow:0 11px 23px rgba(14,120,90,.14)}
.if-ct-stat-top{display:flex;align-items:center;justify-content:space-between;gap:8px}
.if-contact-stat-label{color:#617C88;font-size:12px;font-weight:740}
.if-ct-stat-symbol{display:grid;place-items:center;width:33px;height:33px;border-radius:10px;
  background:#EFF8F5;border:1px solid #E0EDE8;color:#087961;font-size:16px;line-height:1}
.if-contact-stat-value{color:#153846;font-size:30px;font-weight:860;line-height:1.1;margin:15px 0 9px}
.if-contact-stat-note{color:#8599A1;font-size:11px;line-height:1.6}
.if-contact-stat.featured .if-contact-stat-label,.if-contact-stat.featured .if-contact-stat-note{color:#D7F0E6}
.if-contact-stat.featured .if-contact-stat-value{color:#FFF}
.if-contact-stat.featured .if-ct-stat-symbol{color:#E6FFF4;background:#FFFFFF20;border-color:#FFFFFF35}
/* Section headings */
.if-contact-heading{margin:21px 0 18px}
.if-ct-section-kicker{color:#099178;letter-spacing:1.35px;font-size:10px;font-weight:820;margin:0 0 8px}
.if-contact-heading h3{font-size:21px!important;font-weight:820!important;letter-spacing:-.38px!important;
  color:#193849!important;margin:0 0 6px!important}
.if-contact-heading p{color:#78909B;font-size:12px;line-height:1.7;margin:0}
/* Tab row: only inside the contacts page */
.st-key-if_contacts_workspace [data-testid="stTabs"] [role="tablist"] {
  background:transparent!important;display:flex!important;flex-wrap:wrap!important;gap:9px!important;
  padding:4px 0 14px!important;border:0!important}
.st-key-if_contacts_workspace [data-testid="stTabs"] [role="tab"]{
  display:inline-flex!important;justify-content:center!important;align-items:center!important;
  border:1px solid #D9E7E2!important;background:#FFF!important;
  border-radius:11px!important;min-height:42px!important;padding:10px 17px!important;
  color:#486673!important;font-size:12px!important;font-weight:720!important;
  transition:background .17s ease,border-color .17s ease,color .17s ease!important}
.st-key-if_contacts_workspace [data-testid="stTabs"] [role="tab"] p{color:inherit!important;font:inherit!important}
.st-key-if_contacts_workspace [data-testid="stTabs"] [role="tab"]:hover{background:#EFF9F4!important;border-color:#AFDCC9!important;color:#05785E!important}
.st-key-if_contacts_workspace [data-testid="stTabs"] [role="tab"][aria-selected="true"]{
  border-color:#8FCDB3!important;background:#E7F7EF!important;color:#04785E!important}
.st-key-if_contacts_workspace [data-baseweb="tab-highlight"],
.st-key-if_contacts_workspace [data-baseweb="tab-border"]{display:none!important}
/* Panels, forms, and directory */
.st-key-if_contacts_workspace .st-key-contacts_add_panel,
.st-key-if_contacts_workspace .st-key-contacts_edit_panel,
.st-key-if_contacts_workspace .st-key-contacts_archive_panel,
.st-key-if_contacts_workspace .st-key-contacts_restore_panel,
.st-key-if_contacts_workspace .st-key-contacts_filter_panel,
.st-key-if_contacts_workspace .st-key-contacts_directory_table,
.st-key-if_contacts_workspace .st-key-contacts_archived_table{
  border:1px solid #DCE8E4!important;background:#FFF!important;border-radius:18px!important;
  box-shadow:0 7px 23px rgba(16,57,66,.035)!important;padding:18px 20px!important}
.st-key-if_contacts_workspace [data-testid="stForm"]{border:0!important;padding:0!important}
.st-key-if_contacts_workspace [data-testid="stDataFrame"]{
  overflow:hidden;border:1px solid #DAE7E4!important;border-radius:12px!important}
.st-key-if_contacts_workspace [data-testid="stTextInput"] input,
.st-key-if_contacts_workspace [data-testid="stSelectbox"] [data-baseweb="select"]{
  border-radius:10px!important}
.if-ct-form-intro{margin:0 0 17px;display:flex;align-items:flex-start;gap:13px;
  padding:15px 17px;border-radius:13px;background:#F1FAF6;border:1px solid #DEEEE6}
.if-ct-form-icon{display:grid;place-items:center;width:40px;height:40px;border-radius:12px;
  background:#DFF3E9;color:#087D63;flex-shrink:0;font-size:19px}
.if-ct-form-title{font-size:14px;font-weight:800;color:#183C48;margin:1px 0 5px}
.if-ct-form-sub{font-size:12px;line-height:1.65;color:#6E8994}
.if-ct-steps{display:flex;gap:9px;align-items:center;flex-wrap:wrap;margin:10px 0 19px}
.if-ct-step{background:#EFF8F5;color:#0B8066;border:1px solid #D8EDE2;
  border-radius:99px;padding:7px 12px;font-size:11px;font-weight:750}
.if-ct-step-sep{color:#A8B8BD;font-size:12px}
.if-contact-preview{display:flex;align-items:center;justify-content:space-between;gap:19px;
  margin:18px 0 6px;padding:19px 22px;border:1px solid #D8E9E2;border-radius:17px;
  background:linear-gradient(120deg,#FFF,#F3FBF7);box-shadow:0 4px 13px rgba(16,50,57,.035)}
.if-ct-profile-row{display:flex;align-items:center;gap:14px;min-width:0}
.if-ct-avatar{flex-shrink:0;width:50px;height:50px;display:grid;place-items:center;
 border-radius:14px;background:linear-gradient(135deg,#145F4F,#0E9274);
 color:#FFF;font-size:22px;font-weight:850;box-shadow:0 7px 18px rgba(7,114,89,.13)}
.if-ct-profile-kicker{font-size:10px;color:#0B8B70;font-weight:820;letter-spacing:1.2px;margin-bottom:5px}
.if-contact-preview-title{font-size:17px;font-weight:810;color:#193847;overflow-wrap:anywhere;margin-bottom:7px}
.if-contact-preview-meta{font-size:12px;line-height:1.9;color:#69838E;overflow-wrap:anywhere}
.if-contact-tag{white-space:nowrap;background:#E5F6EB;border:1px solid #CBE9D9;
  border-radius:99px;padding:7px 12px;color:#08785E;font-size:11px;font-weight:780}
.if-contact-empty{display:flex;gap:16px;align-items:center;background:linear-gradient(115deg,#FFF,#F3FBF7);
  padding:27px 25px;border:1px solid #DDEAE4;border-radius:17px;margin:19px 0;
  box-shadow:0 4px 16px rgba(16,50,57,.025)}
.if-contact-empty-icon{display:grid;place-items:center;flex-shrink:0;width:52px;height:52px;
  background:#E6F7EE;border-radius:15px;color:#078467;font-size:23px}
.if-contact-empty-title{font-weight:810;font-size:16px;color:#193847;margin-bottom:5px}
.if-contact-empty-description{color:#7A919A;font-size:12px;line-height:1.65}
.if-contact-note{padding:14px 17px;background:#F1FAF6;border:1px solid #DDEEE6;
  border-radius:12px;color:#547A6C;font-size:12px;line-height:1.75;margin:6px 0 17px}
.if-ct-warning{background:#FFFAF2;border:1px solid #F3E3C8;border-radius:12px;
  padding:14px 17px;color:#8A6027;font-size:12px;line-height:1.7;margin:0 0 15px}
.if-ct-count-bar{display:flex;justify-content:space-between;align-items:center;gap:12px;
  flex-wrap:wrap;margin:12px 0 15px;color:#738B96;font-size:12px}
.if-ct-count{color:#08795F;font-weight:770;font-size:11px;background:#EAF8F1;border:1px solid #D0EADD;
  border-radius:10px;padding:7px 11px}
.st-key-if_contacts_workspace [data-testid="stFormSubmitButton"] button[kind="primary"],
.st-key-if_contacts_workspace .st-key-contacts_restore_button button[kind="primary"]{
  background:linear-gradient(100deg,#11886E,#08785E)!important;border:0!important;
  color:white!important;border-radius:10px!important;min-height:43px!important;font-weight:760!important}
.st-key-if_contacts_workspace [data-testid="stFormSubmitButton"] button[kind="primary"]:hover,
.st-key-if_contacts_workspace .st-key-contacts_restore_button button[kind="primary"]:hover{
  background:#086B55!important;box-shadow:0 5px 12px rgba(9,123,95,.14)!important}
.st-key-if_contacts_workspace .st-key-contacts_archive_button button{
  background:#FFF0DF!important;border:1px solid #E9BC86!important;
  color:#965B1B!important;border-radius:10px!important;font-weight:760!important}
.st-key-if_contacts_workspace .st-key-contacts_archive_button button:disabled{
  background:#F8F4ED!important;border-color:#E9DED1!important;color:#B1A18E!important}
@media(max-width:1100px){.if-contact-stats{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:650px){.if-ct-hero-wrap{padding:10px 1px 7px}.if-ct-hero{padding:24px 23px;min-height:130px}
  .if-contact-stats{grid-template-columns:1fr}.if-contact-preview{flex-direction:column;align-items:flex-start}
  .if-contact-empty{padding:18px;align-items:flex-start}.if-ct-form-intro{flex-direction:column}
  .st-key-if_contacts_workspace .st-key-contacts_add_panel,
  .st-key-if_contacts_workspace .st-key-contacts_edit_panel,
  .st-key-if_contacts_workspace .st-key-contacts_archive_panel,
  .st-key-if_contacts_workspace .st-key-contacts_restore_panel,
  .st-key-if_contacts_workspace .st-key-contacts_filter_panel,
  .st-key-if_contacts_workspace .st-key-contacts_directory_table,
  .st-key-if_contacts_workspace .st-key-contacts_archived_table{padding:15px!important}}
@media(prefers-reduced-motion:reduce){.if-contact-stat,
  .st-key-if_contacts_workspace [data-testid="stTabs"] [role="tab"]{transition:none!important}}
</style>
"""


# ============================================================
# PRESENTATION HELPERS
# ============================================================

def heading(title, description):
    st.html(
        '<div class="if-contact-heading">'
        '<div class="if-ct-section-kicker">CONTACT WORKSPACE</div>'
        f'<h3>{escape(title)}</h3>'
        f'<p>{escape(description)}</p>'
        '</div>'
    )


def empty_state(title, description, symbol="▤"):
    st.html(
        '<section class="if-contact-empty">'
        f'<div class="if-contact-empty-icon" aria-hidden="true">{escape(symbol)}</div>'
        '<div>'
        f'<div class="if-contact-empty-title">{escape(title)}</div>'
        f'<div class="if-contact-empty-description">{escape(description)}</div>'
        '</div></section>'
    )


def overview_cards(active, archived):
    customers = sum(item["contact_type"] == "Customer" for item in active)
    suppliers = sum(item["contact_type"] == "Supplier" for item in active)
    values = [
        ("Active Contacts", len(active), "Available in your directory", "▤"),
        ("Customers", customers, "Active customer records", "◉"),
        ("Suppliers", suppliers, "Active supplier records", "▦"),
        ("Archived Contacts", len(archived), "Available for restoration", "◷"),
    ]
    blocks = []
    for index, (label, number, note, symbol) in enumerate(values):
        modifier = " featured" if index == 0 else ""
        blocks.append(
            f'<article class="if-contact-stat{modifier}">'
            '<div class="if-ct-stat-top">'
            f'<div class="if-contact-stat-label">{escape(label)}</div>'
            f'<div class="if-ct-stat-symbol" aria-hidden="true">{escape(symbol)}</div>'
            '</div>'
            f'<div class="if-contact-stat-value">{int(number)}</div>'
            f'<div class="if-contact-stat-note">{escape(note)}</div>'
            '</article>'
        )
    st.html(
        '<section class="if-contact-stats" aria-label="Contact overview">'
        + "".join(blocks)
        + '</section>'
    )


def display_table(contacts, *, key):
    """Render contact records; return selected row index or None."""

    records = [
        {
            "ID": item["id"],
            "Type": item["contact_type"],
            "Name": item["name"],
            "Email": item["email"] or "—",
            "Phone": item["phone"] or "—",
        }
        for item in contacts
    ]

    signature = "|".join(str(item["id"]) for item in contacts)

    signature_hash = hashlib.sha256(
        signature.encode("utf-8")
    ).hexdigest()[:12]

    event = st.dataframe(
        records,
        hide_index=True,
        width="stretch",
        row_height=39,
        on_select="rerun",
        selection_mode="single-row",
        key=f"{key}_{signature_hash}",
        column_config={
            "ID": st.column_config.NumberColumn("ID", width="small"),
            "Type": st.column_config.TextColumn("Type", width="small"),
            "Name": st.column_config.TextColumn("Contact Name", width="large"),
            "Email": st.column_config.TextColumn("Email", width="large"),
            "Phone": st.column_config.TextColumn("Phone", width="medium"),
        },
    )

    selected = event.selection.rows

    if selected and 0 <= selected[0] < len(contacts):
        return selected[0]

    return None


def contact_preview(contact):
    name = escape(str(contact["name"]))
    kind = escape(str(contact["contact_type"]))
    email = escape(str(contact.get("email") or "Not provided"))
    phone = escape(str(contact.get("phone") or "Not provided"))
    initial = escape(str(contact["name"]).strip()[:1].upper() or "?")

    st.html(
        '<section class="if-contact-preview" aria-label="Selected contact preview">'
        '<div class="if-ct-profile-row">'
        f'<div class="if-ct-avatar" aria-hidden="true">{initial}</div>'
        '<div>'
        '<div class="if-ct-profile-kicker">CONTACT PROFILE</div>'
        f'<div class="if-contact-preview-title">{name}</div>'
        '<div class="if-contact-preview-meta">'
        f'Email: {email} · Phone: {phone}'
        '</div></div></div>'
        f'<span class="if-contact-tag">{kind}</span>'
        '</section>'
    )
    st.caption(
        "To update or archive this record, open the Manage Contacts tab."
    )


def reset_directory_filters():
    st.session_state["contacts_search"] = ""
    st.session_state["contacts_type_filter"] = "All"
    st.session_state["contacts_sort"] = "Name (A–Z)"


# ============================================================
# TAB 1 — ACTIVE DIRECTORY
# ============================================================

def render_directory(contacts):

    heading(
        "Contact Directory",
        "Search, review and organize your active business contacts.",
    )

    if not contacts:
        empty_state(
            "No active contacts",
            "Use Add Contact to create your first customer or supplier.",
        )
        return

    with st.container(key="contacts_filter_panel"):
        search_col, type_col, sort_col, reset_col = st.columns(
            [2.2, 1.1, 1.3, .8]
        )

        with search_col:
            search = st.text_input(
                "Search contacts",
                placeholder="Name, email or phone",
                key="contacts_search",
            ).strip().casefold()

        with type_col:
            contact_type = st.selectbox(
                "Contact type",
                ["All", "Customer", "Supplier"],
                key="contacts_type_filter",
            )

        with sort_col:
            sorting = st.selectbox(
                "Sort by",
                ["Name (A–Z)", "Name (Z–A)", "Newest added"],
                key="contacts_sort",
            )

        with reset_col:
            st.button(
                "Reset",
                key="contacts_reset_filters",
                on_click=reset_directory_filters,
                use_container_width=True,
            )

    filtered = [
        contact
        for contact in contacts
        if (
            contact_type == "All"
            or contact["contact_type"] == contact_type
        )
        and (
            not search
            or search in (
                f"{contact['name']} "
                f"{contact['email']} "
                f"{contact['phone']}"
            ).casefold()
        )
    ]

    if sorting == "Newest added":
        filtered.sort(
            key=lambda contact: contact["id"],
            reverse=True,
        )
    else:
        filtered.sort(
            key=lambda contact: str(contact["name"]).casefold(),
            reverse=sorting == "Name (Z–A)",
        )

    st.html(
        '<div class="if-ct-count-bar">'
        '<span>Search results · Select a row to preview its details</span>'
        f'<span class="if-ct-count">{len(filtered)} / {len(contacts)} contacts</span>'
        '</div>'
    )

    if not filtered:
        empty_state(
            "No matching contacts",
            "Try another search or reset the filters.",
            "⌕",
        )
        return

    with st.container(key="contacts_directory_table"):
        selected_index = display_table(
            filtered,
            key="contacts_active_table",
        )

    st.caption("Click a row to preview the contact details.")

    if selected_index is not None:
        contact_preview(filtered[selected_index])


# ============================================================
# TAB 2 — CREATE CONTACT
# ============================================================

def render_create_contact():

    heading(
        "Add Contact",
        "Create a new customer or supplier for your invoice workspace.",
    )

    st.html(
        '<div class="if-ct-steps">'
        '<span class="if-ct-step">01 · Choose type</span>'
        '<span class="if-ct-step-sep">→</span>'
        '<span class="if-ct-step">02 · Enter details</span>'
        '<span class="if-ct-step-sep">→</span>'
        '<span class="if-ct-step">03 · Save contact</span>'
        '</div>'
    )
    with st.container(border=True, key="contacts_add_panel"):
        st.html(
            '<div class="if-ct-form-intro">'
            '<div class="if-ct-form-icon" aria-hidden="true">＋</div>'
            '<div><div class="if-ct-form-title">New business contact</div>'
            '<div class="if-ct-form-sub">Add a customer or supplier. '
            'You can edit or archive the record whenever needed.</div></div></div>'
        )

        with st.form(
            "contacts_add_form",
            clear_on_submit=True,
        ):

            contact_type = st.selectbox(
                "Contact type",
                ["Customer", "Supplier"],
            )

            name = st.text_input(
                "Contact name",
                placeholder="Company or full name",
            )

            email_col, phone_col = st.columns(2)

            with email_col:
                email = st.text_input(
                    "Email (optional)",
                    placeholder="contact@example.com",
                )

            with phone_col:
                phone = st.text_input(
                    "Phone (optional)",
                    placeholder="+355 ...",
                )

            submitted = st.form_submit_button(
                "Save Contact",
                type="primary",
                use_container_width=True,
            )

    if submitted:

        try:
            create_contact(
                contact_type,
                name,
                email,
                phone,
            )

        except ValueError as error:
            st.error(str(error))

        else:
            st.session_state["contact_notice"] = (
                "Contact created successfully."
            )
            st.rerun()


# ============================================================
# TAB 3 — EDIT AND ARCHIVE
# ============================================================

def render_manage_contacts(contacts):

    heading(
        "Manage Contacts",
        "Update contact information or move a record to the archive.",
    )

    if not contacts:
        empty_state(
            "No contacts to manage",
            "Add a contact before editing or archiving.",
        )
        return

    labels = {
        contact["id"]: (
            f"{contact['name']} ({contact['contact_type']})"
        )
        for contact in contacts
    }

    edit_tab, archive_tab = st.tabs([
        "Edit Details",
        "Archive Contact",
    ])

    # --------------------------------------------------------
    # EDIT DETAILS
    # --------------------------------------------------------

    with edit_tab:
        st.html(
            '<div class="if-ct-form-intro">'
            '<div class="if-ct-form-icon" aria-hidden="true">✎</div>'
            '<div><div class="if-ct-form-title">Update contact details</div>'
            '<div class="if-ct-form-sub">Changes are saved to your private cloud directory.</div>'
            '</div></div>'
        )

        selected_id = st.selectbox(
            "Select contact to edit",
            options=list(labels),
            format_func=lambda contact_id: labels[contact_id],
            key="contacts_edit_selected",
        )

        selected = next(
            item
            for item in contacts
            if item["id"] == selected_id
        )

        with st.container(
            border=True,
            key="contacts_edit_panel",
        ):

            with st.form(f"contacts_edit_form_{selected_id}"):

                edited_type = st.selectbox(
                    "Contact type",
                    ["Customer", "Supplier"],
                    index=(
                        0
                        if selected["contact_type"] == "Customer"
                        else 1
                    ),
                    key=f"contacts_edit_type_{selected_id}",
                )

                edited_name = st.text_input(
                    "Contact name",
                    value=selected["name"],
                    key=f"contacts_edit_name_{selected_id}",
                )

                edit_email_col, edit_phone_col = st.columns(2)

                with edit_email_col:
                    edited_email = st.text_input(
                        "Email (optional)",
                        value=selected["email"],
                        key=f"contacts_edit_email_{selected_id}",
                    )

                with edit_phone_col:
                    edited_phone = st.text_input(
                        "Phone (optional)",
                        value=selected["phone"],
                        key=f"contacts_edit_phone_{selected_id}",
                    )

                updated = st.form_submit_button(
                    "Save Changes",
                    type="primary",
                    use_container_width=True,
                )

        if updated:

            try:
                update_contact(
                    selected_id,
                    edited_type,
                    edited_name,
                    edited_email,
                    edited_phone,
                )

            except ValueError as error:
                st.error(str(error))

            else:
                st.session_state["contact_notice"] = (
                    "Contact updated successfully."
                )
                st.rerun()

    # --------------------------------------------------------
    # ARCHIVE CONTACT
    # --------------------------------------------------------

    with archive_tab:
        st.html(
            '<div class="if-ct-warning">'
            '<strong>Archive, don’t delete.</strong> '
            'This contact can be restored later. Existing invoice links are preserved.'
            '</div>'
        )

        archive_id = st.selectbox(
            "Select contact to archive",
            options=list(labels),
            format_func=lambda contact_id: labels[contact_id],
            key="contacts_archive_selected",
        )

        with st.container(
            border=True,
            key="contacts_archive_panel",
        ):

            st.html(
                '<div class="if-contact-note">'
                'Archiving hides this contact from the active directory '
                'and from new invoice contact selection. '
                'Existing invoices remain stored, and the contact '
                'can be restored later.'
                '</div>'
            )

            confirmed = st.checkbox(
                "I understand this contact will be archived.",
                key=f"contacts_confirm_archive_{archive_id}",
            )

            archive_clicked = st.button(
                "Archive Contact",
                disabled=not confirmed,
                key="contacts_archive_button",
                use_container_width=True,
            )

        if archive_clicked:

            try:
                archive_contact(archive_id)

            except ValueError as error:
                st.error(str(error))

            else:
                st.session_state["contact_notice"] = (
                    "Contact archived successfully."
                )
                st.rerun()


# ============================================================
# TAB 4 — ARCHIVED CONTACTS & RESTORE
# ============================================================

def render_archived_contacts(archived):

    heading(
        "Archived Contacts",
        "Review inactive contacts and restore them when needed.",
    )

    if not archived:

        empty_state(
            "Your archive is empty",
            "Archived customers and suppliers will appear here.",
            "▤",
        )
        return

    st.html(
        '<div class="if-contact-preview">'
        '<div>'
        '<div class="if-contact-preview-title">'
        'Archived Contact Records'
        '</div>'
        '<div class="if-contact-preview-meta">'
        'Contacts stored safely and available for restoration.'
        '</div></div>'
        f'<span class="if-contact-tag">{len(archived)}</span>'
        '</div>'
    )

    with st.container(key="contacts_archived_table"):
        display_table(
            archived,
            key="contacts_archived_table",
        )

    archived_labels = {
        item["id"]: (
            f"{item['name']} ({item['contact_type']})"
        )
        for item in archived
    }

    with st.container(
        border=True,
        key="contacts_restore_panel",
    ):
        st.html(
            '<div class="if-ct-form-intro">'
            '<div class="if-ct-form-icon" aria-hidden="true">↺</div>'
            '<div><div class="if-ct-form-title">Restore a contact</div>'
            '<div class="if-ct-form-sub">Move a record back to your active directory.</div>'
            '</div></div>'
        )

        st.caption(
            "Return an archived contact to the active directory. "
            "Existing invoice links are preserved."
        )

        selected_id = st.selectbox(
            "Select contact to restore",
            options=list(archived_labels),
            format_func=lambda contact_id: archived_labels[contact_id],
            key="contacts_restore_selected",
        )

        restore_clicked = st.button(
            "Restore Contact",
            type="primary",
            key="contacts_restore_button",
            use_container_width=True,
        )

    if restore_clicked:

        try:
            restore_contact(selected_id)

        except ValueError as error:
            st.error(str(error))

        else:
            st.session_state["contact_notice"] = (
                "Contact restored successfully."
            )
            st.rerun()


# ============================================================
# PAGE INITIALIZATION — AUTHENTICATED SUPABASE ONLY
# ============================================================

initialize_database()  # Authentication check; does not use SQLite.
apply_hover_effects()
st.html(CONTACTS_CSS)

with st.container(key="if_contacts_workspace"):
    st.html("""
    <div class="if-ct-hero-wrap">
      <header class="if-ct-hero">
        <div class="if-ct-kicker">INVOICEFLOW PRO / RELATIONSHIP MANAGEMENT</div>
        <h1>Customers &amp; Suppliers</h1>
        <p>Keep every customer and supplier organized in one secure,
           connected business workspace.</p>
      </header>
    </div>
    """)

    notice = st.session_state.pop("contact_notice", None)
    if notice:
        st.success(notice)

    active_contacts = list_contacts()
    archived_contacts = list_archived_contacts()

    st.html(
        '<div class="if-ct-intro-row">'
        '<div class="if-ct-eyebrow">YOUR RELATIONSHIP OVERVIEW</div>'
        '<div class="if-ct-pill">Private cloud workspace</div>'
        '</div>'
    )
    overview_cards(active_contacts, archived_contacts)

    directory_tab, add_tab, manage_tab, archived_tab = st.tabs([
        "Contact Directory", "Add Contact", "Manage Contacts", "Archived Contacts",
    ])

    with directory_tab:
        render_directory(active_contacts)
    with add_tab:
        render_create_contact()
    with manage_tab:
        render_manage_contacts(active_contacts)
    with archived_tab:
        render_archived_contacts(archived_contacts)
