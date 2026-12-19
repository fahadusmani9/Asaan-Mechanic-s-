import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from pakistan_places import get_index, search_places


class CountrywideLookupTest(unittest.TestCase):
    def test_nationwide_index_finds_places_outside_suggested_cities(self):
        self.assertGreater(len(get_index()), 160_000)
        for query, region in (("Mithi", "Sindh"), ("Astore", "Gilgit-Baltistan"),
                              ("Khuzdar", "Balochistan"), ("D I Khan", "Khyber Pakhtunkhwa"),
                              ("Orangi Town", "Sindh"), ("لاہور", "Punjab")):
            with self.subTest(query=query):
                self.assertEqual(search_places(query)[0].province, region)

    def test_no_matches_and_short_inputs(self):
        self.assertEqual(search_places("ZZZ-aaab-noppp-lolzzz"), ())
        self.assertEqual(search_places("a"), ())

    def test_select_a_place_then_filter_workshops_by_radius(self):
        app = AppTest.from_string("from app import main\nmain()")
        app.session_state.is_authenticated = True
        app.session_state.page = "3. Find Mechanics & Map"
        app.run()
        self.assertFalse(app.exception)
        next(w for w in app.text_input if w.label == "City, town or landmark").set_value("Mithi")
        app.selectbox(key="country_search_radius").set_value(5.0)
        next(b for b in app.button if b.label == "Search places").click().run()
        self.assertIsNone(app.session_state.user_gps)
        self.assertIn("Thar Parkar", next(w for w in app.selectbox if w.label == "Choose a matching place").value.label)
        sample = search_places("Mithi")[0]
        def shop(name, distance):
            return {"name": name, "lat": sample.lat, "lon": sample.lon, "distance_km": distance,
                    "city": "Mithi", "area": "Test area", "services": ["Repair"], "phone": ""}
        with patch("app.fetch_free_osm_nearby_mechanics", return_value=[shop("Near test shop", 4.99), shop("Far test shop", 5.01)]) as fetch:
            app.button(key="confirm_pk_place").click().run()
            fetch.assert_called_once_with(sample.lat, sample.lon, radius_m=5000)
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state.user_gps, (sample.lat, sample.lon))
        self.assertEqual([heading.value for heading in app.subheader], ["Near test shop"])
