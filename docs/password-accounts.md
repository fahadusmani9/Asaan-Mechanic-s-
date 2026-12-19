# Enable Gmail and password accounts

Asaan Mechanics uses **Supabase Auth** for password verification, email confirmation,
password resets, and durable user profiles. Passwords and verification codes are
not written to Streamlit's local files. Existing Gmail-code and Google access
remain available while the new password flow is disabled.

1. Use an owner-controlled Supabase project. Enable email/password with **Confirm email**
   on. Configure a minimum password length of at least 12 characters and appropriate
   auth rate limits. Enable leaked-password protection if your plan supports it.
2. Configure [custom SMTP](https://supabase.com/docs/guides/auth/auth-smtp), using
   a verified sender. The built-in Supabase email service is not intended for
   production. Under [Email Templates](https://supabase.com/docs/guides/auth/auth-email-templates),
   put `{{ .Token }}` in **Confirm signup** and **Reset password** so the app can
   accept a one-time code for these two flows. Set an appropriately short OTP expiry.
   Set the Site URL to the deployed Streamlit address.
3. In **Streamlit → Manage app → Settings → Secrets**, add the project URL and
   the **publishable** key. Leave all existing settings in place. Do not add a
   Supabase secret/service-role key, an email password, or a user's actual password
   to GitHub. To activate, set:

   ```toml
   SUPABASE_URL = "https://yourprojectref.supabase.co"
   SUPABASE_PUBLISHABLE_KEY = "sb_publishable_replace_me"
   ASAAN_PASSWORD_AUTH_ENABLED = "true"
   ```

4. With a consenting test inbox, verify: register, enter the confirmation code,
   sign in with Gmail and password (no code), add a vehicle, sign out, sign back in
   and confirm the vehicle remains. Test an incorrect password and a password reset.
   Google remains an alternative and should be tested separately.

Users who previously signed in with a Gmail code can register the same Gmail address
for password access and verify it once. No old password can be migrated because
there never was one. The phone and first vehicle are optional and aren't used to
authenticate. The app stores those fields in user-owned auth metadata; never rely
on that metadata for permission decisions.

To roll back an account configuration problem, remove
`ASAAN_PASSWORD_AUTH_ENABLED` or set it to `"false"`. Existing Google and legacy
Gmail-code access return without deleting any Supabase accounts.
