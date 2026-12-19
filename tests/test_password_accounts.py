import time
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from streamlit.testing.v1 import AppTest

from account_auth import account_settings, gmail, valid_new_password


class PasswordAccountsTest(unittest.TestCase):
    cfg = ("https://demo123.supabase.co", "sb_publishable_12345678901234567890")

    def test_secure_configuration_and_input(self):
        values = {"SUPABASE_URL": self.cfg[0], "SUPABASE_PUBLISHABLE_KEY": self.cfg[1]}
        get = lambda k: values.get(k, "")
        self.assertIsNone(account_settings(get))
        values["ASAAN_PASSWORD_AUTH_ENABLED"] = "true"
        self.assertEqual(account_settings(get), self.cfg)
        values["SUPABASE_PUBLISHABLE_KEY"] = "sb_secret_not_for_this_app"
        self.assertIsNone(account_settings(get))
        self.assertTrue(gmail("sample.test+tag@gmail.com"))
        self.assertFalse(gmail("sample@gmail.com.example"))
        self.assertTrue(valid_new_password("A unique passphrase"))
        self.assertFalse(valid_new_password("short"))
        self.assertFalse(valid_new_password("é"*40))

    def test_unconfigured_app_keeps_existing_access(self):
        app = AppTest.from_string("from app import main\nmain()", default_timeout=15).run()
        self.assertFalse(app.exception)
        self.assertTrue(any("Password accounts aren’t active yet" in c.value for c in app.caption))
        self.assertTrue(any("6-Digit" in w.label for w in app.text_input))
        self.assertTrue(any("Continue with Google" == w.label for w in app.button))

    def test_verified_password_login_needs_no_code_and_sign_out(self):
        client = Mock()
        client.auth.sign_in_with_password.return_value = SimpleNamespace(
            session=SimpleNamespace(expires_at=int(time.time())+3600))
        client.auth.get_user.return_value = SimpleNamespace(user=SimpleNamespace(
            email="sample@gmail.com", email_confirmed_at="2026-12-01T00:00:00Z",
            user_metadata={"name": "Example Driver", "vehicles": [{"type": "Car", "model": "Sample City", "fuel": "Petrol"}]},
        ))
        with patch("app.account_settings", return_value=self.cfg), patch("account_auth.client_for", return_value=client):
            app = AppTest.from_string("from app import main\nmain()", default_timeout=15).run()
            self.assertFalse(app.exception)
            self.assertFalse(any("6-Digit" in w.label for w in app.text_input))
            app.text_input(key="pw_login_email").set_value("sample@gmail.com")
            app.text_input(key="pw_login_password").set_value("A unique passphrase")
            next(b for b in app.button if b.label == "Sign in" and b.key != "account_0").click().run()
            self.assertTrue(app.session_state.is_authenticated)
            self.assertEqual(app.session_state.saved_vehicles[0]["model"], "Sample City")
            client.auth.verify_otp.assert_not_called()
            app.button(key="sb_logout_btn").click().run()
            self.assertFalse(app.session_state.is_authenticated)
            client.auth.sign_out.assert_called_once_with({"scope": "local"})

    def test_create_then_verify_does_not_sign_user_in(self):
        client = Mock()
        client.auth.sign_up.return_value = SimpleNamespace(session=None)
        client.auth.verify_otp.return_value = SimpleNamespace(user=SimpleNamespace(email_confirmed_at="verified"))
        with patch("app.account_settings", return_value=self.cfg), patch("account_auth.client_for", return_value=client):
            app = AppTest.from_string("from app import main\nmain()", default_timeout=15).run()
            app.button(key="account_1").click().run()
            for label, value in {
                "Full name":"Demo Driver", "Your Gmail address":"sample@gmail.com",
                "Phone number (optional)":"+923001234567", "Vehicle model (optional)":"Sample City",
                "Create a password":"A unique passphrase", "Confirm password":"A unique passphrase",
            }.items():
                next(w for w in app.text_input if w.label == label).set_value(value)
            next(b for b in app.button if b.label == "Create account").click().run()
            self.assertFalse(app.session_state.is_authenticated)
            self.assertEqual(client.auth.sign_up.call_args.args[0]["options"]["data"]["vehicles"][0]["model"], "Sample City")
            next(w for w in app.text_input if w.label == "Confirmation code").set_value("123456")
            next(b for b in app.button if b.label == "Verify Gmail" and b.key != "account_2").click().run()
            self.assertFalse(app.session_state.is_authenticated)
            self.assertEqual(app.session_state.managed_auth_page,"Sign in")
            client.auth.verify_otp.assert_called_once_with({"email":"sample@gmail.com","token":"123456","type":"email"})
