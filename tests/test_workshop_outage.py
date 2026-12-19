import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from app import fetch_free_osm_nearby_mechanics, saved_workshops_near


class WorkshopOutageTest(unittest.TestCase):
    def test_saved_records_filter_by_distance_and_exclude_contact(self):
        snapshot = {"date": "2026-12-18", "listings": [
            ["OSM-node-1", "Sample nearby", "car_repair", 34.1463, 73.21168, "Abbottabad"],
            ["OSM-node-2", "Sample distant", "tyres", 34.3100, 73.214, ""],
        ]}
        with patch("app.load_workshop_snapshot", return_value=snapshot):
            date, rows = saved_workshops_near(34.1463, 73.21168, 10)
        self.assertEqual(date, "2026-12-18")
        self.assertEqual([r["name"] for r in rows], ["Sample nearby"])
        self.assertNotIn("phone", rows[0])
        self.assertTrue(rows[0]["offline_osm"])

    def test_live_failure_returns_none_instead_of_a_false_empty_list(self):
        with patch("app._fetch_live_osm_workshops", side_effect=[LookupError, []]) as provider:
            self.assertIsNone(fetch_free_osm_nearby_mechanics(31.5, 74.3))
            self.assertEqual(fetch_free_osm_nearby_mechanics(31.5, 74.3), [])
        self.assertEqual(provider.call_count, 2)

    def test_signed_in_map_shows_saved_listing_and_retry_when_live_fails(self):
        app = AppTest.from_string("from app import main\nmain()", default_timeout=15)
        app.session_state.is_authenticated = True
        app.session_state.page = "3. Find Mechanics & Map"
        app.session_state.user_gps = (34.1463, 73.21168)
        app.session_state.gps_label = "Abbottabad"
        sample = {"date": "2026-12-18", "listings": [
            ["OSM-node-1", "Sample fallback location", "tyres", 34.1464, 73.212, ""],
        ]}
        with patch("app.load_workshop_snapshot", return_value=sample), patch(
                "app.fetch_free_osm_nearby_mechanics", side_effect=[None, []]) as provider:
            app.run()
            self.assertFalse(app.exception)
            self.assertEqual(app.subheader[0].value, "Sample fallback location")
            self.assertTrue(any("Showing saved map listings" in w.value for w in app.warning))
            self.assertTrue(any("Phone not included" in c.value for c in app.caption))
            app.button(key="retry_workshop_data").click().run()
            self.assertEqual(provider.call_count, 2)
            self.assertFalse(app.subheader)
            self.assertTrue(any("No workshops are mapped" in n.value for n in app.info))
