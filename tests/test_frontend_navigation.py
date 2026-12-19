import unittest

from streamlit.testing.v1 import AppTest


class FrontendNavigationTest(unittest.TestCase):
    def driver(self):
        app = AppTest.from_string("from app import main\nmain()", default_timeout=15)
        app.session_state.is_authenticated = True
        app.session_state.page = "1. Home"
        return app.run()

    def test_home_routes_into_expected_feature(self):
        driver = self.driver()
        self.assertTrue(any("Car won’t start" in part.value for part in driver.caption))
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
        self.assertTrue(any("turn on Location" in obj.value for obj in driver.markdown))
        self.assertTrue(any(obj.label == "Place name" for obj in driver.text_input))
        self.assertTrue(any(obj.label == "Latitude" for obj in driver.text_input))
        driver.button(key="btn_sync_gps").click().run()
        self.assertTrue(any("First detect GPS" in note.value for note in driver.info))
