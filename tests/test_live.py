import unittest
from types import SimpleNamespace
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from app import call_groq_assistant, detect_reply_language, transcribe_voice_with_groq


class LiveFlowTest(unittest.TestCase):
    def test_provider_failures_never_reach_user(self):
        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(
            create=lambda **kwargs: (_ for _ in ()).throw(RuntimeError("provider-private-response"))
        )))
        with patch("app.get_api_key", return_value="test-only"), patch("app.Groq", return_value=client):
            reply, escalate = call_groq_assistant([], "Engine clicks", "Car", "", "Petrol", "English")
        self.assertTrue(escalate)
        self.assertNotIn("provider-private-response", reply)
        self.assertIn("nearby workshop", reply)

    def test_reply_language_does_not_treat_english_vehicle_words_as_roman_urdu(self):
        self.assertEqual(detect_reply_language("English", "Battery and brake warning"), "English")
        self.assertEqual(detect_reply_language("English", "gari garam ho rahi hai"), "Roman Urdu")
        self.assertEqual(detect_reply_language("English", "گاڑی گرم ہے"), "اردو (Urdu)")

    def test_audio_size_guard(self):
        with patch("app.get_api_key", return_value="test-only"), patch("app.Groq") as client:
            transcript, error = transcribe_voice_with_groq(b"")
        self.assertIsNone(transcript)
        self.assertIn("shorter", error)
        client.assert_not_called()

    def app_as_test_driver(self, page):
        app = AppTest.from_string("from app import main\nmain()")
        app.session_state.is_authenticated = True
        app.session_state.page = page
        return app

    def test_live_user_can_start_a_check_without_demo(self):
        with patch("app.get_api_key", return_value="test-only"), patch(
            "app.call_groq_assistant", return_value=("A test AI reply", False)
        ) as diagnose:
            app = self.app_as_test_driver("2. AI Vehicle Diagnosis").run()
            self.assertFalse(app.exception)
            next(field for field in app.text_input if field.label == "Ask AI").set_value("Car clicks but won't start")
            next(btn for btn in app.button if btn.label == "Check symptoms").click().run()
            self.assertFalse(app.exception)
            self.assertTrue(any("A test AI reply" in item.value for item in app.markdown))
            self.assertEqual(diagnose.call_count, 1)

    def test_no_sample_workshops_in_live_app(self):
        app = self.app_as_test_driver("3. Find Mechanics & Map").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("see real workshop listings" in item.value for item in app.info))
        self.assertEqual(len(app.subheader), 0)

    def test_live_map_displays_service_outage_not_empty_results(self):
        with patch("app.fetch_free_osm_nearby_mechanics", return_value=None), patch(
            "app.load_workshop_snapshot", return_value={}
        ):
            app = self.app_as_test_driver("3. Find Mechanics & Map")
            app.session_state.user_gps = (31.47, 74.27)
            app.run()
        self.assertFalse(app.exception)
        self.assertTrue(any("data service is unavailable" in item.value for item in app.warning))
        self.assertEqual(len(app.subheader), 0)
