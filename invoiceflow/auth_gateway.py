"""Reusable Supabase authentication gateway for InvoiceFlow Pro cloud pilot.

No Streamlit page config or navigation is executed on import.
Only instantiated in app_cloud.py (separate from existing app.py).
"""
from __future__ import annotations

import secrets
import threading
import time

import streamlit as st
from supabase import create_client, ClientOptions

def app_redirect_url():
    from urllib.parse import urlsplit

    parts = urlsplit(st.context.url)

    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise ValueError("Invalid application URL")

    return f"{parts.scheme}://{parts.netloc}/"


# Visual assets are separate files, not 37 KB of escaped string literals.
from pathlib import Path
_AUTH_ASSETS = Path(__file__).resolve().parent / 'ui' / 'assets'
AUTH_HTML = (_AUTH_ASSETS / 'auth.html').read_text(encoding='utf-8')
AUTH_CSS = (_AUTH_ASSETS / 'auth.css').read_text(encoding='utf-8')
AUTH_JS = (_AUTH_ASSETS / 'auth.js').read_text(encoding='utf-8')



class PendingFlows:
    """Short-lived, single-use PKCE clients for browser redirects.

    Development-only: all entries disappear when the process restarts.
    """

    def __init__(self):
        self.lock = threading.Lock()
        self.items = {}

    def remember(self, client):
        key = secrets.token_urlsafe(32)
        now = time.monotonic()
        with self.lock:
            for old_key, (_, expires) in list(self.items.items()):
                if expires <= now:
                    self.items.pop(old_key, None)
            self.items[key] = (client, now + 3600)
        return key

    def take(self, key):
        if not isinstance(key, str) or len(key) > 128:
            return None
        with self.lock:
            item = self.items.pop(key, None)
        return item[0] if item and item[1] > time.monotonic() else None

    def discard(self, key):
        with self.lock:
            self.items.pop(key, None)


@st.cache_resource(show_spinner=False)
def pending_flows():
    return PendingFlows()


def get_client():
    if "if_auth_client" not in st.session_state:
        try:
            config = st.secrets["supabase"]
            client = create_client(
                str(config["url"]),
                str(config["publishable_key"]),
                options=ClientOptions(flow_type="pkce"),
            )
        except (KeyError, FileNotFoundError):
            st.error("Supabase configuration missing in .streamlit/secrets.toml")
            st.stop()
        st.session_state["if_auth_client"] = client
    return st.session_state["if_auth_client"]


def set_message(message, kind="ok", view=None):
    st.session_state["if_message"] = message
    st.session_state["if_message_type"] = kind
    if view is not None:
        st.session_state["if_view"] = view


def clear_login():
    """Discard ALL state from the previous authenticated browser session.

    Includes temporary spreadsheet uploads, filters, user-scoped Supabase clients,
    page state and password reset inputs, not only if_cloud_* keys.
    """
    epoch = st.session_state.get('if_auth_epoch', 0) + 1
    for key in list(st.session_state.keys()):
        st.session_state.pop(key, None)
    st.session_state['if_auth_epoch'] = epoch



def prepare_auth() -> bool:
    """Complete callbacks, validate session and return current sign-in state."""
    client = get_client()

    # OAuth / confirmation / password recovery callback.
    code = st.query_params.get("code")
    flow_id = st.query_params.get("if_flow")
    if code:
        waiting = pending_flows().take(flow_id)
        if waiting is not None:
            try:
                result = waiting.auth.exchange_code_for_session({"auth_code": code})
                if not result.session or not result.user:
                    raise ValueError("Authentication returned no session")
                st.session_state["if_auth_client"] = waiting
                st.session_state["if_auth_user"] = result.user
                if st.query_params.get("purpose") == "reset":
                    st.session_state["if_reset_mode"] = True
                    set_message("Enter your new password to finish recovery.", view="reset_update")
                else:
                    st.session_state.pop("if_reset_mode", None)
                    set_message("Email or Google account verified successfully.")
            except Exception:
                set_message("This sign-in link could not be completed. Please try again.", "error")
        else:
            set_message("The sign-in link expired or was already used. Please sign in again.", "error")
        st.query_params.clear()
        st.rerun()

    if st.query_params.get("error"):
        st.query_params.clear()
        set_message("Google authentication was cancelled or could not be completed.", "error")
        st.rerun()

    if st.session_state.get("if_auth_user") is not None:
        try:
            valid_user = client.auth.get_user().user
            if valid_user is None:
                clear_login()
            else:
                st.session_state["if_auth_user"] = valid_user
        except Exception:
            clear_login()

    user = st.session_state.get("if_auth_user")
    if user is not None and not st.session_state.get('if_reset_mode'):
        # Clear transient success notices: the authenticated user should
        # see the real workspace, not a stale login message.
        st.session_state.pop('if_message', None)
        st.session_state.pop('if_message_type', None)
        st.session_state.pop('if_redirect_url', None)
    return user is not None
    


def get_google_oauth_url():
    """Create and cache a temporary Google OAuth URL."""
    cached = st.session_state.get("if_google_oauth_link")

    if cached and cached["expires_at"] > time.monotonic():
        return cached["url"]

    if cached:
        pending_flows().discard(cached["flow_id"])
        st.session_state.pop("if_google_oauth_link", None)

    flow = None
    try:
        config = st.secrets["supabase"]
        oauth_client = create_client(
            str(config["url"]),
            str(config["publishable_key"]),
            options=ClientOptions(flow_type="pkce"),
        )

        flow = pending_flows().remember(oauth_client)

        response = oauth_client.auth.sign_in_with_oauth({
            "provider": "google",
            "options": {
                "redirect_to": f"{app_redirect_url()}?if_flow={flow}"
            },
        })

        if not response.url:
            raise ValueError("Missing Google OAuth URL")

        st.session_state["if_google_oauth_link"] = {
            "url": response.url,
            "flow_id": flow,
            "expires_at": time.monotonic() + 2700,
        }

        return response.url

    except Exception:
        if flow:
            pending_flows().discard(flow)
        return ""



def render_auth():
    """Show the existing premium authentication screen and handle form events."""
    st.html("""<style>
      html, body, [data-testid="stApp"], [data-testid="stMain"] {margin:0!important;padding:0!important;background:#f8faf8!important;}
      [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
      [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], #MainMenu, footer {display:none!important;}
      [data-testid="stMainBlockContainer"], .block-container {padding:0!important;margin:0!important;max-width:none!important;width:100%!important;}
      [data-testid="stVerticalBlock"] {gap:0!important;}
      html, body {overflow-x:hidden!important;}
    </style>""")
    

    
    client = get_client()
    user = st.session_state.get("if_auth_user")

    google_auth_url = (
        get_google_oauth_url()
        if user is None and not st.session_state.get("if_reset_mode")
        else ""
    )


    register = st.components.v2.component(
        "invoiceflow_auth_live",
        html=AUTH_HTML,
        css=AUTH_CSS,
        js=AUTH_JS,
    )

    result = register(
        key=f"invoiceflow_auth_live_instance_{st.session_state.get('if_auth_epoch', 0)}",
        data={
            "logged_in": user is not None,
            "user_email": user.email if user else "",
            "reset_mode": bool(st.session_state.get("if_reset_mode")),
            "view": st.session_state.get("if_view", "signin"),
            "message": st.session_state.get("if_message", ""),
            "message_type": st.session_state.get("if_message_type", "ok"),
            "google_auth_url": google_auth_url,


        },
        on_action_change=lambda: None,
    )

    action = result.action
    if action and isinstance(action, dict):
        kind = action.get("kind", "")
        account_email = str(action.get("email") or "").strip()
        pw = str(action.get("password") or "")

        if kind == "logout":
            try:
                client.auth.sign_out()
                # A clean Sign In page needs no success banner.
            except Exception:
                set_message("Local session ended. Remote sign-out could not be verified.", "error", view="signin")
            clear_login()
            st.rerun()

        elif kind in ("signin", "signup", "reset_update") and not ((1 if kind == "signin" else 8) <= len(pw) <= 128):
            set_message("Please enter a valid password (8–128 characters for new passwords).", "error", kind)
            st.rerun()

        elif kind in ("signin", "signup", "reset_request") and (not account_email or "@" not in account_email):
            set_message("Please enter a valid email address.", "error", kind)
            st.rerun()

        elif kind == "signin":
            try:
                response = client.auth.sign_in_with_password({"email": account_email, "password": pw})
                if not response.user or not response.session:
                    raise ValueError("Authentication failed")
                st.session_state["if_auth_user"] = response.user
                st.session_state["if_reset_mode"] = False
                set_message("Signed in successfully.", "ok", "signin")
            except Exception:
                set_message("Sign-in failed. Verify your email, password and confirmation status.", "error", "signin")
            st.rerun()

        elif kind == "signup":
            flow = pending_flows().remember(client)
            try:
                response = client.auth.sign_up({
                    "email": account_email,
                    "password": pw,
                    "options": {"email_redirect_to": f"{app_redirect_url()}?if_flow={flow}"},
                })
                if response.user and response.session:
                    pending_flows().discard(flow)
                    st.session_state["if_auth_user"] = response.user
                    set_message("Account created and signed in.", "ok", "signin")
                else:
                    set_message("If registration is available for this email, check your inbox for a confirmation link.", "ok", "signup")
            except Exception:
                pending_flows().discard(flow)
                set_message("Registration could not be completed. Try again later.", "error", "signup")
            st.rerun()

        elif kind == "google":
            flow = pending_flows().remember(client)
            try:
                response = client.auth.sign_in_with_oauth({
                    "provider": "google",
                    "options": {"redirect_to": f"{app_redirect_url()}?if_flow={flow}"},
                })
                if not response.url:
                    raise ValueError("No redirect URL")
                st.session_state["if_redirect_url"] = response.url
            except Exception:
                pending_flows().discard(flow)
                set_message("Google sign-in is unavailable. Check Google Provider settings.", "error", "signin")
            st.rerun()

        elif kind == "reset_request":
            flow = pending_flows().remember(client)
            try:
                client.auth.reset_password_for_email(
                    account_email,
                    {"redirect_to": f"{app_redirect_url()}?if_flow={flow}&purpose=reset"},
                )
                set_message("If this address is registered, you will receive a password recovery email.", "ok", "reset_request")
            except Exception:
                pending_flows().discard(flow)
                set_message("Unable to send a recovery link right now. Try again later.", "error", "reset_request")
            st.rerun()

        elif kind == "reset_update":
            if not st.session_state.get("if_reset_mode"):
                set_message("Please request a password recovery email first.", "error", "reset_request")
            else:
                try:
                    client.auth.update_user({"password": pw})
                    client.auth.sign_out()
                    clear_login()
                    set_message("Password updated. Please sign in using the new password.", "ok", "signin")
                except Exception:
                    set_message("Password could not be updated. Try again.", "error", "reset_update")
            st.rerun()


def logout():
    """Sign out both Supabase SDK and the browser session."""
    try:
        get_client().auth.sign_out()
    finally:
        clear_login()
