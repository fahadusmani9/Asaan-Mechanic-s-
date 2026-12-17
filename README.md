# Asaan Mechanic's

A mobile-first Streamlit app for breakdown guidance and workshop discovery in Pakistan. AI guidance is not a vehicle inspection or an emergency service. Use the hackathon demo for judging; it does not use live services or require credentials.

## Laptop walkthrough (Windows)

Extract the ZIP, then double-click `Start-Asaan-Mechanics.cmd` to open the local sample walkthrough. It creates a virtual environment and installs dependencies the first time. Python 3.11 or newer is required. For the real local app, run `Start-Asaan-Mechanics.cmd live` from Command Prompt. Your Streamlit Cloud Secrets stay in the cloud; they are not included in this ZIP and are not automatically available locally.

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
- Live workshop discovery uses OpenStreetMap Overpass. Workshop details may be missing or outdated. Live search does not include fictional or unverified built-in listings. WhatsApp appears only when a supported number is tagged as WhatsApp and opens a draft for the user to review.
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


## Live release checklist

1. Point Streamlit at `app.py`. Keep the sample-only `demo_app.py` as a separate deployment if needed.
2. Keep `GROQ_API_KEY` only in Streamlit Secrets. It enables AI features, not sign-in.
3. Configure Google sign-in using the official [Streamlit OIDC setup](https://docs.streamlit.io/develop/api-reference/user/st.login) or configure a verified email sender if using Gmail codes. Keep existing working secrets. Before enabling public email OTP at scale, add an abuse-control policy that is not limited to one browser session.
4. Verify a real sign-in, a short text check, optional photo/voice permissions, and workshop search from a known city on a phone. The automated tests use fake provider responses; they do not prove that your credentials are working.
5. Verify the sign-out flow. Community Cloud local storage is not durable; use a managed store before promising persistent user profiles.


## Pakistan-wide place search

Open **Find a workshop**, type a city, district, town, village or known landmark, then select the right match and set a radius of 5, 10, 15 or 25 km. The bundled [GeoNames](https://www.geonames.org/) index has more than 160,000 Pakistani place records, runs locally, and needs no geocoding API key. If no place matches, use browser GPS, choose a nearby city or enter coordinates. Map workshop results come from OpenStreetMap, so availability and listing coverage vary; being able to select a location does not guarantee a workshop is mapped there.

The lookup data is a modified [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) extract. See `data/README.md` for source and regeneration details.
