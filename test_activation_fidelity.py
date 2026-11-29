import base64
import io
import unittest
import numpy as np
from PIL import Image, ImageDraw

from app import app


def draw_digit_b64(digit_type: str) -> str:
    img = Image.new("L", (280, 280), 0)
    d = ImageDraw.Draw(img)
    if digit_type == "1":
        d.line([(140, 50), (140, 230)], fill=255, width=22)
    elif digit_type == "0":
        d.ellipse([70, 50, 210, 230], outline=255, width=22)
    elif digit_type == "8":
        d.ellipse([80, 50, 200, 140], outline=255, width=20)
        d.ellipse([75, 130, 205, 230], outline=255, width=20)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


class ActivationFidelityTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()

    def test_feature_maps_change_with_different_inputs(self):
        """Verifies CNN intermediate feature maps genuinely respond to input variations."""
        b64_1 = draw_digit_b64("1")
        b64_0 = draw_digit_b64("0")

        res_1 = self.client.post("/api/inspect", json={"image": b64_1})
        res_0 = self.client.post("/api/inspect", json={"image": b64_0})

        self.assertEqual(res_1.status_code, 200)
        self.assertEqual(res_0.status_code, 200)

        data_1 = res_1.get_json()
        data_0 = res_0.get_json()

        # Digits should be different
        self.assertNotEqual(data_1["digit"], data_0["digit"])

        # Conv1 activations should differ substantially
        conv1_vals_1 = data_1["stages"]["conv1"]["channels"][0]["raw_values"]
        conv1_vals_0 = data_0["stages"]["conv1"]["channels"][0]["raw_values"]
        self.assertNotEqual(conv1_vals_1, conv1_vals_0)

        # Dense layer activations should differ substantially
        dense_1 = data_1["stages"]["dense"]["raw_activations"]
        dense_0 = data_0["stages"]["dense"]["raw_activations"]
        self.assertNotEqual(dense_1, dense_0)

    def test_softmax_probabilities_properties(self):
        """Verifies probability constraints: finite, >= 0, sums to 1.0."""
        b64 = draw_digit_b64("8")
        res = self.client.post("/api/inspect", json={"image": b64})
        self.assertEqual(res.status_code, 200)

        data = res.get_json()
        raw_probs = data["probabilities_raw"]
        self.assertEqual(len(raw_probs), 10)

        for p in raw_probs:
            self.assertGreaterEqual(p, 0.0)
            self.assertLessEqual(p, 1.0)

        self.assertAlmostEqual(sum(raw_probs), 1.0, places=4)
        self.assertGreater(data["inference_time_ms"], 0)

    def test_reproducibility_and_model_agreement(self):
        """Verifies intermediate model prediction exactly matches normal prediction."""
        b64 = draw_digit_b64("0")
        res_pred = self.client.post("/api/predict", json={"image": b64}).get_json()
        res_insp = self.client.post("/api/inspect", json={"image": b64}).get_json()

        self.assertEqual(res_pred["digit"], res_insp["digit"])
        self.assertEqual(res_pred["confidence"], res_insp["confidence"])
        self.assertEqual(res_pred["probabilities"], res_insp["probabilities"])


if __name__ == "__main__":
    unittest.main()
