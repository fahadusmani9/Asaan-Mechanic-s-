"""Managed email/password accounts. Supabase stores and verifies credentials."""
import re
import time

import streamlit as st
from supabase import ClientOptions, create_client

VEHICLE_TYPES = ("Car", "Motorcycle / Bike", "Truck", "Bus")
FUEL_TYPES = ("Not specified", "Petrol", "Diesel", "CNG", "Hybrid", "Electric")


def account_settings(get_setting):
    """Explicit opt-in; never use a Supabase admin credential in this app."""
    if get_setting("ASAAN_PASSWORD_AUTH_ENABLED").strip().lower() != "true":
        return None
    url = get_setting("SUPABASE_URL").strip().rstrip("/")
    key = get_setting("SUPABASE_PUBLISHABLE_KEY").strip()
    if not re.fullmatch(r"https://[a-z0-9]+\.supabase\.co", url):
        return None
    if not re.fullmatch(r"sb_publishable_[A-Za-z0-9_-]{16,}", key):
        return None
    return url, key


def client_for(settings):
    return create_client(*settings, options=ClientOptions(auto_refresh_token=False, persist_session=False))


def gmail(value):
    return bool(re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9.+_\-]{0,62}[A-Za-z0-9])?@gmail\.com", value))


def valid_new_password(value):
    """Length-based passphrases; cap bytes to the provider's bcrypt limit."""
    return len(value.strip()) >= 12 and len(value.encode("utf-8")) <= 72


def validate_phone(value):
    return not value or bool(re.fullmatch(r"\+?\d{10,15}", re.sub(r"[\s()-]", "", value)))


def read_vehicles(meta):
    stored = meta.get("vehicles")
    if not isinstance(stored, list):
        return []
    result = []
    for row in stored[:10]:
        if not isinstance(row, dict) or row.get("type") not in VEHICLE_TYPES:
            continue
        model = str(row.get("model") or "").strip()[:70]
        fuel = row.get("fuel")
        if model:
            result.append({"model": model, "type": row["type"], "fuel": fuel if fuel in FUEL_TYPES else "Not specified"})
    return result


def _consume_code_slot():
    now = time.monotonic()
    if now - st.session_state.get("managed_code_request_after", now - 60) < 0:
        st.warning("Wait a minute before requesting another email.")
        return False
    st.session_state.managed_code_request_after = now + 60
    return True


def _isolated_signout(client):
    try:
        client.auth.sign_out({"scope": "local"})
    except Exception:
        # The ephemeral client is discarded; no local credential survives.
        pass


def _message(message):
    st.session_state.managed_notice = message


def restore_managed_session():
    """Recheck provider session at expiry, without storing credentials on disk."""
    client = st.session_state.get("managed_client")
    if client is None:
        return
    if time.time() < st.session_state.get("managed_expiry", 0) - 45:
        return
    try:
        session = client.auth.get_session()
        expiry = int(session.expires_at or 0) if session else 0
        if expiry <= time.time():
            raise ValueError("Session is no longer valid.")
        st.session_state.managed_expiry = expiry
    except Exception:
        language = st.session_state.get("ui_language", "English")
        st.session_state.clear()
        st.session_state.ui_language = language
        _message("Your session expired. Please sign in again.")
        st.rerun()


def close_managed_session():
    client = st.session_state.get("managed_client")
    if client is not None:
        _isolated_signout(client)


def save_managed_vehicles(candidate):
    client = st.session_state.get("managed_client")
    if client is None:
        return True
    try:
        client.auth.update_user({"data": {"vehicles": candidate}})
        return True
    except Exception:
        st.error("Could not save that change to your account. Try again.")
        return False


def _sign_in(settings):
    st.markdown("#### Sign in")
    st.caption("Use the Gmail address and password you chose at sign-up.")
    with st.form("password_signin", clear_on_submit=True):
        email = st.text_input("Gmail address", max_chars=100, key="pw_login_email").strip().lower()
        password = st.text_input("Password", type="password", max_chars=128, key="pw_login_password")
        submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
    if not submitted:
        return
    if not gmail(email) or not password or len(password.encode("utf-8")) > 72:
        st.error("Enter a valid Gmail address and your password.")
        return
    try:
        client = client_for(settings)
        result = client.auth.sign_in_with_password({"email": email, "password": password})
        verified = client.auth.get_user()
        user = getattr(verified, "user", None)
        if (not result.session or not user or not user.email_confirmed_at
                or str(user.email or "").casefold() != email):
            _isolated_signout(client)
            raise ValueError("No verified session.")
        meta = user.user_metadata if isinstance(user.user_metadata, dict) else {}
        expiry = int(result.session.expires_at or 0)
        if expiry <= time.time():
            _isolated_signout(client)
            raise ValueError("No valid session.")
    except Exception:
        st.error("Could not sign in. Check your Gmail and password, verify your account, or reset your password.")
        return
    st.session_state.managed_client = client
    st.session_state.managed_expiry = expiry
    st.session_state.user_account = {
        "name": str(meta.get("name") or email.split("@")[0])[:70],
        "email": email,
        "provider": "Gmail & password",
    }
    st.session_state.saved_vehicles = read_vehicles(meta)
    st.session_state.is_authenticated = True
    st.session_state.page = "1. Home"
    st.rerun()


def _sign_up(settings):
    st.markdown("#### Create your account")
    st.caption("Verify Gmail once. Phone and vehicle details are optional, private profile information.")
    with st.form("password_signup", clear_on_submit=True):
        name = st.text_input("Full name", max_chars=70).strip()
        email = st.text_input("Your Gmail address", max_chars=100).strip().lower()
        phone = st.text_input("Phone number (optional)", max_chars=25).strip()
        vid, model_field, fuel_field = st.columns([1.2, 1.6, 1])
        vehicle = vid.selectbox("Vehicle type", VEHICLE_TYPES)
        model = model_field.text_input("Vehicle model (optional)", max_chars=70).strip()
        fuel = fuel_field.selectbox("Fuel", FUEL_TYPES)
        pw, again = st.columns(2)
        password = pw.text_input("Create a password", type="password", max_chars=72, help="Use a unique password or passphrase of at least 12 characters.")
        confirm = again.text_input("Confirm password", type="password", max_chars=72)
        submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)
    if not submitted:
        return
    if not name or not gmail(email) or not validate_phone(phone):
        st.error("Enter a name, a valid Gmail, and a valid phone number if you include one.")
        return
    if not valid_new_password(password) or password != confirm:
        st.error("Use matching passwords of at least 12 characters, no more than 72 UTF-8 bytes.")
        return
    if not _consume_code_slot():
        return
    meta = {"name": name, "vehicles": [{"type": vehicle, "model": model, "fuel": fuel}] if model else []}
    if phone:
        meta["phone"] = re.sub(r"[\s()-]", "", phone)
    client = None
    try:
        client = client_for(settings)
        result = client.auth.sign_up({"email": email, "password": password, "options": {"data": meta}})
        if result.session:
            _isolated_signout(client)
            st.error("Email confirmation must be enabled before registration can be used.")
            return
    except Exception:
        st.warning("If no verification email arrives, check your details or try again later.")
        return
    st.session_state.managed_verify_email = email
    st.session_state.managed_auth_page = "Verify Gmail"
    _message("If registration succeeded, check Gmail for the verification code.")
    st.rerun()


def _verify(settings):
    st.markdown("#### Verify Gmail")
    with st.form("password_signup_verify", clear_on_submit=True):
        email = st.text_input("Gmail used at sign-up", value=st.session_state.get("managed_verify_email", ""), max_chars=100).strip().lower()
        token = st.text_input("Confirmation code", type="password", max_chars=10).strip()
        submitted = st.form_submit_button("Verify Gmail", type="primary", use_container_width=True)
    if submitted:
        if not gmail(email) or not re.fullmatch(r"\d{6,10}", token):
            st.error("Enter your Gmail and the code from your inbox.")
            return
        try:
            client = client_for(settings)
            response = client.auth.verify_otp({"email": email, "token": token, "type": "email"})
            if not response.user or not response.user.email_confirmed_at:
                raise ValueError("No confirmed email.")
            _isolated_signout(client)
        except Exception:
            st.error("Could not verify that code. Check the most recent message in Gmail.")
            return
        st.session_state.pop("managed_verify_email", None)
        st.session_state.managed_auth_page = "Sign in"
        _message("Gmail verified. Sign in with your password.")
        st.rerun()


def _recover(settings):
    st.markdown("#### Reset your password")
    with st.form("password_reset_send", clear_on_submit=True):
        address = st.text_input("Gmail to recover", max_chars=100).strip().lower()
        request = st.form_submit_button("Send recovery code")
    if request:
        if not gmail(address):
            st.error("Enter a valid Gmail address.")
        elif _consume_code_slot():
            try:
                client_for(settings).auth.reset_password_for_email(address)
            except Exception:
                pass  # Do not disclose whether a given email has an account.
            st.session_state.managed_recovery_email = address
            _message("If that address has an account, check Gmail for a recovery code.")
            st.rerun()
    with st.form("password_reset_verify", clear_on_submit=True):
        email = st.text_input("Your Gmail address", value=st.session_state.get("managed_recovery_email", ""), max_chars=100).strip().lower()
        token = st.text_input("Recovery code", max_chars=10, type="password").strip()
        password = st.text_input("New password (at least 12 characters)", max_chars=72, type="password")
        confirm = st.text_input("Confirm new password", max_chars=72, type="password")
        submitted = st.form_submit_button("Change password", type="primary")
    if not submitted:
        return
    if not gmail(email) or not re.fullmatch(r"\d{6,10}", token) or not valid_new_password(password) or password != confirm:
        st.error("Check the Gmail, code, and matching new passwords.")
        return
    client = None
    try:
        client = client_for(settings)
        result = client.auth.verify_otp({"email": email, "token": token, "type": "recovery"})
        if not result.session:
            raise ValueError("No password recovery session.")
        client.auth.update_user({"password": password})
    except Exception:
        st.error("Could not change the password. Try the latest recovery code.")
        return
    finally:
        if client is not None:
            _isolated_signout(client)
    st.session_state.pop("managed_recovery_email", None)
    st.session_state.managed_auth_page = "Sign in"
    _message("Password changed. Sign in with your new password.")
    st.rerun()


def render_accounts(settings):
    """The Streamlit control contains no API key or provider internals."""
    pages = ["Sign in", "Sign up", "Verify Gmail", "Forgot password"]
    selected = st.session_state.get("managed_auth_page", "Sign in")
    links = st.columns(4)
    for col, page in zip(links, pages):
        if col.button(page, key=f"account_{pages.index(page)}", type="primary" if selected == page else "secondary",
                      use_container_width=True):
            st.session_state.managed_auth_page = page
            st.rerun()
    if notice := st.session_state.pop("managed_notice", None):
        st.info(notice)
    handler = {"Sign in": _sign_in, "Sign up": _sign_up, "Verify Gmail": _verify, "Forgot password": _recover}
    handler.get(selected, _sign_in)(settings)
