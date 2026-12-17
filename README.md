# Asaan Mechanic's

A mobile-first Streamlit app for breakdown guidance and workshop discovery in Pakistan. AI guidance is not a vehicle inspection or an emergency service. Use the hackathon demo for judging; it does not use live services or require credentials.

## Run the hackathon demo

From the project directory, with Python 3.11 or newer:

```sh
python -m pip install -r requirements.txt
```

**Windows PowerShell**

```powershell
$env:ASAAN_ENABLE_DEMO = "1"
python -m streamlit run app.py
```

**macOS / Linux**

```sh
ASAAN_ENABLE_DEMO=1 python -m streamlit run app.py
```

Open the localhost URL printed by Streamlit. Select **Open hackathon demo** → **Start a breakdown check** → **Show example: engine overheating** → **Find a sample workshop**. Raise the radius from 5 to 10 km to reveal the second fictional listing. Exit the demo to return to sign-in. No sign-in is performed and workshop contacts are disabled in this walkthrough.

## Integrations and limitations

- Normal sign-in remains in place. Leave `ASAAN_ENABLE_DEMO` unset for a normal deployment.
- Supply `GROQ_API_KEY` via environment variables or Streamlit Secrets for live text, photo and voice features. Test provider responses before your event.
- Google OAuth and Gmail verification require separately configured credentials; email requires a verified provider sender. Never commit API keys, SMTP credentials, real user records, or `.streamlit/secrets.toml`.
- Live workshop discovery uses OpenStreetMap Overpass. Workshop details may be missing or outdated. Unverified built-in listings do not offer call or directions actions. WhatsApp appears only when a supported number is tagged as WhatsApp and opens a draft for the user to review.
- Only enter real location or symptom details in the normal app if you are comfortable sharing them with the relevant providers.
- Use HTTPS (or localhost) for browser location, camera and microphone.
- Production sign-in, provider integrations, real workshop availability and device permissions require separate deployment testing.

## Tests

```sh
python -m unittest discover -s tests -v
```

For the optional Chromium smoke test, install the Playwright package and its Chromium browser. Run the demo server on port 8765, then run `python tests/browser_smoke.py`.

Project credits: Muhammad Fahad Usmani (application development, testing, prompt engineering and analytics).

## Public hackathon walkthrough

For a sample-data-only deployment, set the Streamlit Community Cloud entry point to `demo_app.py`. It opens the walkthrough directly, has no user sign-in or live service calls, and does not need secrets. For the regular app, use `app.py` and configure and test its integrations separately.
