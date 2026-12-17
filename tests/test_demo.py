import os
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from app import haversine_km, parse_coordinates


class DemoTest(unittest.TestCase):
    def test_demo_hidden_by_default(self):
        with patch.dict(os.environ, {"ASAAN_ENABLE_DEMO": "0"}):
            app = AppTest.from_file("../app.py").run()
            self.assertFalse(app.exception)
            self.assertNotIn("Open hackathon demo", [b.label for b in app.button])
            self.assertEqual(sum("Muhammad Fahad Usmani" in m.value for m in app.markdown), 1)

    def test_demo_walkthrough(self):
        with patch.dict(os.environ, {"ASAAN_ENABLE_DEMO": "1"}):
            app = AppTest.from_file("../app.py").run()
            app.button(key="enter_demo").click().run()
            self.assertFalse(app.exception)
            self.assertFalse(app.session_state.is_authenticated)
            self.assertEqual(sum("Muhammad Fahad Usmani" in m.value for m in app.markdown), 1)
            app.button(key="home_obj_photo").click().run()
            app.button(key="demo_check").click().run()
            self.assertTrue(any("radiator cap" in item.value for item in app.markdown))
            app.button(key="demo_find").click().run()
            self.assertEqual([h.value for h in app.subheader], ["Sample workshop A"])
            app.select_slider[0].set_value(10).run()
            self.assertEqual(len(app.subheader), 2)
            app.button(key="exit_demo").click().run()
            self.assertFalse(app.session_state.demo_mode)
            self.assertFalse(app.session_state.is_authenticated)
            self.assertFalse(app.exception)

    def test_hosted_entrypoint_is_sample_only(self):
        app = AppTest.from_file("../demo_app.py").run()
        self.assertFalse(app.exception)
        self.assertTrue(app.session_state.demo_mode)
        self.assertFalse(app.session_state.is_authenticated)
        labels = [button.label for button in app.button]
        self.assertIn("Start a breakdown check", labels)
        self.assertNotIn("Exit demo", labels)
        self.assertFalse(any("Sign in" in label for label in labels))

    def test_coordinates_and_exact_distance(self):
        self.assertEqual(parse_coordinates("31.4697", "74.2728"), (31.4697, 74.2728))
        for lat, lon in [("nan", "74"), ("91", "74"), ("31", "181")]:
            with self.assertRaises(ValueError):
                parse_coordinates(lat, lon)
        # A point slightly beyond 5 km must not round into the result set.
        self.assertGreater(haversine_km(0, 0, 0, 0.04505), 5)


if __name__ == "__main__":
    unittest.main()
