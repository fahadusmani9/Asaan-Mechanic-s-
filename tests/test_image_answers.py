import unittest
from unittest.mock import patch
from io import BytesIO
from PIL import Image
from xml.etree import ElementTree as ET

from streamlit.testing.v1 import AppTest

from visual_guide import illustrated_steps, representative_vehicle
from app import clean_diagnosis_text


class ImageAnswerTest(unittest.TestCase):
    def test_vehicle_graphics_are_distinct_and_preserve_safety_advice(self):
        car = illustrated_steps("Car", "overheating")
        bike = illustrated_steps("Motorcycle / Bike", "tyre")
        self.assertEqual(len(car), 3)
        self.assertEqual(len(bike), 3)
        self.assertNotEqual(car[0][0], bike[0][0])
        self.assertEqual(representative_vehicle("Car", "my bike is not starting"), "Motorcycle / Bike")
        self.assertEqual(representative_vehicle("Car", "میری بائیک خراب ہے"), "Motorcycle / Bike")
        self.assertEqual(representative_vehicle("Car", "warning light"), "Car")
        for art, title, tip in car + bike:
            self.assertEqual(ET.fromstring(art).tag, "{http://www.w3.org/2000/svg}svg")
            self.assertNotIn("<text", art)
            self.assertTrue(title and tip)
        self.assertIn("Do not open a hot radiator", car[1][2])
        self.assertIn("Do not keep driving on a flat", bike[1][2])
        self.assertEqual(illustrated_steps("Car", "brakes", urgent=True)[2][1], "Arrange roadside help")
        self.assertIn("بیٹری", illustrated_steps("Car", "battery", "اردو (Urdu)")[1][2])

    def test_user_can_receive_ai_result_as_image_and_switch_back(self):
        driver = AppTest.from_string("from app import main\nmain()", default_timeout=15)
        driver.session_state.is_authenticated = True
        driver.session_state.page = "2. AI Vehicle Diagnosis"
        with patch("app.get_api_key", return_value="test-key"), patch(
            "app.call_groq_assistant", return_value=("## **Safety**\n* Pull over safely. Do not open a hot radiator cap.", True)
        ) as ai:
            driver.run()
            driver.radio(key="diagnosis_answer_format").set_value("Image answer").run()
            next(w for w in driver.text_input if w.label == "Ask AI").set_value("Engine temperature warning")
            next(b for b in driver.button if b.label == "Check symptoms").click().run()
            self.assertFalse(driver.exception)
            self.assertEqual(len(driver.get("image")), 3)
            self.assertTrue(any("Example vehicle" in c.value for c in driver.caption))
            self.assertTrue(any("Do not open a hot radiator" in t.value and "*" not in t.value for t in driver.text))
            driver.radio(key="diagnosis_answer_format").set_value("Text answer").run()
            self.assertEqual(ai.call_count, 1)
            self.assertTrue(any("Do not open a hot radiator" in t.value and "*" not in t.value for t in driver.markdown))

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
            self.assertTrue(any("Example vehicle" in c.value for c in driver.caption))
            self.assertTrue(any("picture alone cannot confirm" in t.value for t in driver.text))
            self.assertGreaterEqual(len(driver.get("image")), 3)

    def test_voice_input_and_result_actions(self):
        from io import BytesIO
        import wave
        audio = BytesIO()
        with wave.open(audio, "wb") as recording:
            recording.setnchannels(1)
            recording.setsampwidth(2)
            recording.setframerate(16000)
            recording.writeframes(b"\x00\x00" * 1000)
        driver = AppTest.from_string("from app import main\nmain()", default_timeout=15)
        driver.session_state.is_authenticated = True
        driver.session_state.page = "2. AI Vehicle Diagnosis"
        with patch("app.get_api_key", return_value="test-key"), patch(
            "app.transcribe_voice_with_groq", return_value=("My vehicle clicks but will not start.", None)
        ) as voice, patch(
            "app.call_groq_assistant", return_value=("A low battery is possible, not confirmed.", False)
        ) as reply:
            driver.run()
            driver.audio_input(key="voice_mic_input").upload("test.wav", audio.getvalue(), "audio/wav").run()
            driver.button(key="send_voice_btn").click().run()
            self.assertFalse(driver.exception)
            self.assertEqual(voice.call_count, 1)
            self.assertEqual(reply.call_count, 1)
            self.assertEqual(driver.button(key="result_new_check").label, "Start a new check")
            self.assertEqual(driver.button(key="result_find_workshop").label, "Find a nearby workshop")
            self.assertTrue(any("not a confirmed fault" in m.value for m in driver.markdown))
            driver.button(key="result_new_check").click().run()
            self.assertFalse(driver.session_state.chat_history)

    def test_answer_cleanup_keeps_plain_wording(self):
        text = "### **Likely cause**\n* Weak battery\n- _Test first_\n**\n`Call a mechanic`"
        result = clean_diagnosis_text(text)
        self.assertIn("Likely cause\n• Weak battery\n• Test first", result)
        self.assertTrue(result.endswith("Call a mechanic"))
        self.assertNotIn("*", result)
        self.assertNotIn("`", result)
        self.assertEqual(clean_diagnosis_text("انجن کا درجہ حرارت"), "انجن کا درجہ حرارت")
