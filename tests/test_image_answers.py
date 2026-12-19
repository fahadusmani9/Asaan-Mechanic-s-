import unittest
from unittest.mock import patch
from io import BytesIO
from PIL import Image
from xml.etree import ElementTree as ET

from streamlit.testing.v1 import AppTest

from app import build_diagnosis_card_images


class ImageAnswerTest(unittest.TestCase):
    def test_pages_escape_text_and_keep_safety_advice(self):
        original = "\n".join([f"Step {i}: Do not open a hot radiator & keep clear <danger>" for i in range(14)])
        images = build_diagnosis_card_images(original, "overheating", urgent=True)
        self.assertGreater(len(images), 1)
        for image in images:
            node = ET.fromstring(image)
            self.assertEqual(node.tag, "{http://www.w3.org/2000/svg}svg")
            self.assertIn("SAFETY FIRST", image)
            self.assertNotIn("<danger>", image)
        self.assertIn("&amp;", "".join(images))
        self.assertIn("&lt;danger&gt;", "".join(images))
        self.assertIn("Step 13", "".join(images))
        self.assertIn('direction="rtl"', build_diagnosis_card_images("گاڑی گرم ہو رہی ہے", "overheating")[0])

    def test_user_can_receive_ai_result_as_image_and_switch_back(self):
        driver = AppTest.from_string("from app import main\nmain()", default_timeout=15)
        driver.session_state.is_authenticated = True
        driver.session_state.page = "2. AI Vehicle Diagnosis"
        with patch("app.get_api_key", return_value="test-key"), patch(
            "app.call_groq_assistant", return_value=("Pull over safely. Do not open a hot radiator cap.", True)
        ) as ai:
            driver.run()
            driver.radio(key="diagnosis_answer_format").set_value("Image answer").run()
            next(w for w in driver.text_input if w.label == "Ask AI").set_value("Engine temperature warning")
            next(b for b in driver.button if b.label == "Check symptoms").click().run()
            self.assertFalse(driver.exception)
            self.assertTrue(driver.get("image"))
            self.assertTrue(any("Illustrated AI guidance" in c.value for c in driver.caption))
            self.assertTrue(any("Do not open a hot radiator" in t.value for t in driver.text))
            driver.radio(key="diagnosis_answer_format").set_value("Text answer").run()
            self.assertEqual(ai.call_count, 1)
            self.assertTrue(any("Do not open a hot radiator" in t.value for t in driver.markdown))

    def test_photo_upload_can_return_an_image_answer(self):
        photo = BytesIO()
        Image.new("RGB", (80, 64), "#36545e").save(photo, format="PNG")
        driver = AppTest.from_string("from app import main\nmain()", default_timeout=15)
        driver.session_state.is_authenticated = True
        driver.session_state.page = "2. AI Vehicle Diagnosis"
        driver.session_state.diagnosis_entry = "media"
        with patch("app.get_api_key", return_value="test-key"), patch(
            "app.analyze_vehicle_photo_with_groq",
            return_value=("The picture alone cannot confirm a fault. If there is smoke, stop safely.", True),
        ) as ai:
            driver.run()
            driver.radio(key="diagnosis_answer_format").set_value("Image answer").run()
            driver.file_uploader(key="vis_up").upload("example.png", photo.getvalue(), "image/png")
            next(b for b in driver.button if b.label == "Check photo").click().run()
            self.assertFalse(driver.exception)
            self.assertEqual(ai.call_count, 1)
            self.assertTrue(any("Illustrated AI guidance" in c.value for c in driver.caption))
            self.assertTrue(any("picture alone cannot confirm" in t.value for t in driver.text))
