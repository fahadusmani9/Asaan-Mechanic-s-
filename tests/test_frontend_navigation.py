import unittest
import re
from pathlib import Path

from streamlit.testing.v1 import AppTest


class FrontendNavigationTest(unittest.TestCase):
    def driver(self):
        app = AppTest.from_string("from app import main\nmain()", default_timeout=15)
        app.session_state.is_authenticated = True
        app.session_state.page = "1. Home"
        return app.run()

    def test_sidebar_profile_and_sign_in_spacing(self):
        driver = self.driver()
        driver.session_state.user_account = {"name": "<Driver>", "email": "x@example.com", "provider": "Gmail code"}
        driver.run()
        markup = "\n".join(el.value for el in driver.sidebar.markdown)
        self.assertIn("am-driver-brand", markup)
        self.assertIn("Driver profile", markup)
        self.assertIn("&lt;Driver&gt;", markup)
        self.assertIn("x@example.com", markup)
        self.assertFalse(any("100% Free Visual" in el.value for el in driver.sidebar.caption))
        signed_out = AppTest.from_string("from app import main\nmain()", default_timeout=15).run()
        self.assertFalse(signed_out.exception)
        self.assertFalse(any("Step-by-step vehicle pictures" in el.value for el in signed_out.caption))
        self.assertTrue(any(b.label == "Continue with Google" for b in signed_out.button))

    def test_home_routes_into_expected_feature(self):
        driver = self.driver()
        self.assertTrue(any("Check symptoms. See what to do next." in part.value for part in driver.markdown))
        artwork = [part.value for part in driver.markdown if '<div class="am-object-art"' in part.value]
        self.assertEqual(len(set(artwork)), 3)
        notes = [part.value for part in driver.markdown if '<p class="am-object-note"' in part.value]
        self.assertEqual(len(notes), 3)
        self.assertTrue(all(len(re.sub(r"<[^>]+>", "", n).split()) <= 8 for n in notes))
        driver.button(key="home_obj_photo").click().run()
        self.assertFalse(driver.exception)
        self.assertEqual([tab.label for tab in driver.tabs], ["Type symptoms", "Photo", "Voice & shortcuts"])
        driver.button(key="nav_home_btn").click().run()
        driver.button(key="home_obj_media").click().run()
        self.assertFalse(driver.exception)
        self.assertEqual([tab.label for tab in driver.tabs], ["Photo", "Voice & shortcuts", "Type symptoms"])

    def test_workshop_location_choices_remain_available(self):
        driver = self.driver()
        driver.button(key="home_obj_gps").click().run()
        self.assertFalse(driver.exception)
        self.assertTrue(any("Turn on Location" in obj.value for obj in driver.markdown))
        self.assertTrue(any(obj.label == "City, town or landmark" for obj in driver.text_input))
        self.assertTrue(any(obj.label == "Latitude" for obj in driver.text_input))
        self.assertFalse(any("GeoNames" in el.value for el in driver.caption))
        credits = next(el for el in driver.expander if el.label == "Map data credits")
        self.assertTrue(any("GeoNames" in el.value for el in credits.markdown))
        driver.button(key="btn_sync_gps").click().run()
        self.assertTrue(any("First detect GPS" in note.value for note in driver.info))

    def test_home_palettes_are_distinct_and_readable(self):
        source = Path(__file__).resolve().parents[1].joinpath("app.py").read_text()
        def luminance(hexcolor):
            colors = [int(hexcolor[i:i + 2], 16) / 255 for i in (0, 2, 4)]
            rgb = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in colors]
            return sum(weight * c for weight, c in zip((.2126, .7152, .0722), rgb))
        def ratio(color, background):
            low, high = sorted((luminance(color), luminance(background)))
            return (high + .05) / (low + .05)
        shades = []
        for idx in range(3):
            # Extract just the three CSS variables from the relevant home card rule.
            rule = source.split(f".stApp .st-key-desktop_action_{idx}", 1)[1].split("}}", 1)[0]
            bg, ink, accent = [re.search(fr"--tile-{key}:#([0-9a-f]{{6}})", rule).group(1)
                               for key in ("bg", "ink", "accent")]
            shades.append(bg)
            self.assertGreaterEqual(ratio(ink, bg), 7)
            self.assertGreaterEqual(ratio("ffffff", accent), 4.5)
        self.assertEqual(len(set(shades)),3)
