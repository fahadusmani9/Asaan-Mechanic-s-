import io
import json
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from app import fetch_free_osm_nearby_mechanics
from pakistan_places import search_places


class DirectoryTest(unittest.TestCase):
    def test_provider_fallback_and_named_branches(self):
        bad = {"remark": "runtime error: timeout", "elements": []}
        shops = {"elements": [
            {"type": "relation", "id": 1, "center": {"lat": 34.15, "lon": 73.22},
             "tags": {"shop": "car_repair", "name": "Test branch"}},
            {"type": "node", "id": 2, "lat": 34.16, "lon": 73.22,
             "tags": {"shop": "car_repair", "name": "Test branch"}},
        ]}
        responses = [io.BytesIO(json.dumps(data).encode()) for data in (bad, shops)]
        with patch("app.urlopen", side_effect=responses) as fetch:
            results = fetch_free_osm_nearby_mechanics(34.15, 73.22, radius_m=25001)
        self.assertEqual(len(results), 2)
        self.assertIn("overpass.private.coffee", fetch.call_args.args[0].full_url)

    def test_abbottabad_results_appear_below_map_inside_app(self):
        app = AppTest.from_string("from app import main\nmain()", default_timeout=15)
        app.session_state.is_authenticated = True
        app.session_state.page = "3. Find Mechanics & Map"
        app.run()
        next(w for w in app.text_input if w.label == "City, town or landmark").set_value("Abbottabad")
        next(b for b in app.button if b.label == "Search places").click().run()
        matches = next(w for w in app.selectbox if w.label == "Choose a matching place")
        self.assertIn("Abbottabad", matches.value.label)
        selected = matches.value
        sample = [
            {"id": str(i), "name": f"Workshop {i:02}", "lat": selected.lat + 0.001 * i, "lon": selected.lon,
             "city": "Abbottabad", "area": "", "services": ["Car repair workshop"], "distance_km": i / 4,
             "availability": "Mo-Sa 09:00-17:00" if i == 0 else "", "phone": ""}
            for i in reversed(range(18))
        ]
        with patch("app.fetch_free_osm_nearby_mechanics", return_value=sample):
            app.button(key="confirm_pk_place").click().run()
            self.assertFalse(app.exception)
            self.assertEqual([h.value for h in app.subheader], [f"Workshop {i:02}" for i in range(15)])
            self.assertTrue(any("18 mapped results" in cap.value for cap in app.caption))
            self.assertTrue(any("Mo-Sa 09:00-17:00" in cap.value for cap in app.caption))
            app.checkbox(key="workshop_show_all").check().run()
            self.assertEqual(len(app.subheader), 18)
        with patch("app.fetch_free_osm_nearby_mechanics", return_value=None):
            app.run()
            self.assertTrue(any("data service is unavailable" in w.value for w in app.warning))
        with patch("app.fetch_free_osm_nearby_mechanics", return_value=[]):
            app.run()
            self.assertTrue(any("No workshops are mapped" in notice.value for notice in app.info))
