import base64
import io
import unittest
import numpy as np
from PIL import Image, ImageDraw

from app import app


class NeuralLabTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()

    def test_routes_exist(self):
        # 1. Dashboard route
        res_home = self.client.get("/")
        self.assertEqual(res_home.status_code, 200)

        # 2. Simulation route
        res_sim = self.client.get("/simulation")
        self.assertEqual(res_sim.status_code, 200)

        # 3. Metrics route
        res_met = self.client.get("/api/metrics")
        self.assertEqual(res_met.status_code, 200)
        data = res_met.get_json()
        self.assertIn("test_accuracy", data)

        # 4. Model info route
        res_info = self.client.get("/api/model-info")
        self.assertEqual(res_info.status_code, 200)
        info = res_info.get_json()
        self.assertIn("layers", info)
        self.assertEqual(len(info["layers"]), 8)

    def test_blank_canvas_validation(self):
        # Blank black image
        img = Image.new("L", (280, 280), 0)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        b64 = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

        # Test predict with blank
        res_pred = self.client.post("/api/predict", json={"image": b64})
        self.assertEqual(res_pred.status_code, 400)
        self.assertIn("blank", res_pred.get_json()["error"].lower())

        # Test inspect with blank
        res_insp = self.client.post("/api/inspect", json={"image": b64})
        self.assertEqual(res_insp.status_code, 400)
        self.assertIn("blank", res_insp.get_json()["error"].lower())

    def test_real_inference_and_inspection(self):
        # Draw a clean digit '1'
        img = Image.new("L", (280, 280), 0)
        draw = ImageDraw.Draw(img)
        draw.line([(140, 40), (140, 240)], fill=255, width=22)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        b64 = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

        # Normal predict
        res_pred = self.client.post("/api/predict", json={"image": b64})
        self.assertEqual(res_pred.status_code, 200)
        data_pred = res_pred.get_json()
        self.assertEqual(data_pred["digit"], 1)

        # Inspect endpoint
        res_insp = self.client.post("/api/inspect", json={"image": b64})
        self.assertEqual(res_insp.status_code, 200)
        data_insp = res_insp.get_json()

        # Check prediction match
        self.assertEqual(data_insp["digit"], data_pred["digit"])
        self.assertEqual(len(data_insp["probabilities"]), 10)

        # Check probabilities sum to ~100%
        prob_sum = sum(data_insp["probabilities_raw"])
        self.assertAlmostEqual(prob_sum, 1.0, places=4)

        # Check stages
        stages = data_insp["stages"]
        self.assertIn("input", stages)
        self.assertIn("conv1", stages)
        self.assertIn("pool1", stages)
        self.assertIn("conv2", stages)
        self.assertIn("pool2", stages)
        self.assertIn("flatten", stages)
        self.assertIn("dense", stages)
        self.assertIn("softmax", stages)

        # Check Conv 1 feature maps
        self.assertEqual(stages["conv1"]["spatial"], [26, 26])
        self.assertEqual(len(stages["conv1"]["channels"]), 16)

        # Check Pool 1 spatial dimensions
        self.assertEqual(stages["pool1"]["spatial"], [13, 13])
        self.assertEqual(len(stages["pool1"]["channels"]), 16)

        # Check Conv 2 spatial dimensions
        self.assertEqual(stages["conv2"]["spatial"], [11, 11])
        self.assertEqual(len(stages["conv2"]["channels"]), 16)

        # Check Pool 2 spatial dimensions
        self.assertEqual(stages["pool2"]["spatial"], [5, 5])

        # Check Flatten total units
        self.assertEqual(stages["flatten"]["total_units"], 1600)

        # Check Dense units
        self.assertEqual(stages["dense"]["units"], 64)
        self.assertEqual(len(stages["dense"]["raw_activations"]), 64)


if __name__ == "__main__":
    unittest.main()
