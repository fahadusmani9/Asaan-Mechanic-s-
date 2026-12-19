import io
import json
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from streamlit.testing.v1 import AppTest

from app import build_whatsapp_draft_url, build_workshop_contact_message, fetch_free_osm_nearby_mechanics


class WorkshopContactTest(unittest.TestCase):
    def test_draft_default_and_independent_choices(self):
        coords = (24.744, 69.801)
        issue = "Flat tyre & needs assistance"
        for include_location, include_issue in ((False, False), (False, True), (True, False), (True, True)):
            with self.subTest(location=include_location, issue=include_issue):
                message = build_workshop_contact_message(
                    "Sample workshop", "Car", issue_summary=issue if include_issue else "",
                    search_coords=coords if include_location else None, search_label="Mithi",
                )
                url = urlsplit(build_whatsapp_draft_url("03001234567", message))
                self.assertEqual(url.netloc, "wa.me")
                self.assertEqual(url.path, "/923001234567")
                self.assertEqual(parse_qs(url.query)["text"], [message])
                self.assertEqual("24.744,69.801" in message, include_location)
                self.assertEqual("Mithi" in message, include_location)
                self.assertEqual(issue in message, include_issue)
        with self.assertRaises(ValueError):
            build_whatsapp_draft_url("", "Hello")

    def test_map_types_do_not_infer_services(self):
        elements = [
            {"id": 1, "lat": 24.74, "lon": 69.8, "tags": {"name": "Sample Tyres", "shop": "tyres"}},
            {"id": 2, "lat": 24.74, "lon": 69.8, "tags": {"name": "Sample Garage", "craft": "car_repair"}},
        ]
        with patch("app.urlopen", return_value=io.BytesIO(json.dumps({"elements": elements}).encode())):
            shops = fetch_free_osm_nearby_mechanics(24.74, 69.8, radius_m=5000)
        self.assertEqual([shop["services"] for shop in shops], [["Tyre shop"], ["Car repair workshop"]])
        self.assertNotIn("vehicle_types", shops[0])

    def test_visitor_must_prepare_link_and_chooses_fields(self):
        app = AppTest.from_string("""
from app import render_whatsapp_contact
render_whatsapp_contact(
    {"name": "Sample Tyres"}, "03001234567", "Car", "Private issue",
    (24.744, 69.801), "Mithi", "test",
)
""").run()
        self.assertFalse(app.exception)
        self.assertEqual([box.value for box in app.checkbox], [False, False])
        self.assertFalse(app.get("link_button"))
        self.assertNotIn("Private issue", app.text[0].value)
        self.assertNotIn("24.744", app.text[0].value)
        app.checkbox(key="test_issue").check().run()
        self.assertIn("Private issue", app.text[0].value)
        self.assertNotIn("24.744", app.text[0].value)
        app.button(key="test_prepare").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.get("link_button")), 1)
        draft_url = app.get("link_button")[0].proto.url
        self.assertEqual(parse_qs(urlsplit(draft_url).query)["text"], [app.text[0].value])
        app.checkbox(key="test_issue").uncheck().run()
        self.assertFalse(app.get("link_button"))
