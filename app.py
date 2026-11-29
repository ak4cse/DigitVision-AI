import json
import os
from flask import Flask, jsonify, render_template, request

from neural_inspector import NeuralInspectionEngine, preprocess_digit_image
from cheque_scanner import ChequeScannerEngine, EMNIST_MAPPING

app = Flask(__name__)

MODEL_PATH = "models/digitvision.keras"
METRICS_PATH = "results/metrics.json"
EMNIST_METRICS_PATH = "results/metrics_emnist.json"

# Load model and initialize neural inspection pipeline once at startup
print("[DigitVision AI] Loading neural inspection engine...")
neural_engine = NeuralInspectionEngine(MODEL_PATH)
model = neural_engine.model
print("[DigitVision AI] Neural inspection engine ready.")

# Initialize Bank Cheque OCR & Verification Engine
print("[DigitVision AI] Loading Cheque Scanner Engine...")
cheque_scanner = ChequeScannerEngine()
print("[DigitVision AI] Cheque Scanner Engine ready.")


@app.route("/")
def home():
    """Renders the standard digit recognition dashboard."""
    return render_template("index.html")


@app.route("/simulation")
def simulation():
    """Renders the cinematic Neural Lab single-screen interactive visualizer."""
    model_summary = neural_engine.get_summary()
    return render_template("neural_lab.html", model_summary=model_summary)


@app.route("/cheque")
def cheque():
    """Renders the Bank Cheque Scanner and automated CTS-2010 OCR verification dashboard."""
    return render_template("cheque_scanner.html")


@app.route("/api/metrics")
def metrics():
    """Returns evaluation metrics on held-out test data."""
    try:
        with open(METRICS_PATH, "r", encoding="utf-8") as file:
            return jsonify(json.load(file))
    except (OSError, json.JSONDecodeError):
        return jsonify({"error": "Metrics file could not be loaded"}), 500


@app.route("/api/metrics-alphanumeric")
def metrics_alphanumeric():
    """Returns EMNIST alphanumeric evaluation metrics on held-out test data."""
    try:
        with open(EMNIST_METRICS_PATH, "r", encoding="utf-8") as file:
            return jsonify(json.load(file))
    except (OSError, json.JSONDecodeError):
        return jsonify({"error": "EMNIST metrics file could not be loaded"}), 500


@app.route("/api/cheque/samples")
def cheque_samples():
    """Returns available sample cheques for quick 1-click testing."""
    samples = [
        {
            "id": "cheque_sbi.png",
            "bank": "State Bank of India (SBI)",
            "amount": "₹75,000",
            "payee": "ANKUSH SHARMA",
            "date": "18/08/2026",
            "cheque_no": "042189",
        },
        {
            "id": "cheque_hdfc.png",
            "bank": "HDFC Bank",
            "amount": "₹125,000",
            "payee": "PRIYA VERMA",
            "date": "05/12/2026",
            "cheque_no": "110452",
        },
        {
            "id": "cheque_icici.png",
            "bank": "ICICI Bank",
            "amount": "₹48,500",
            "payee": "CHANDIGARH UNIVERSITY",
            "date": "12/01/2027",
            "cheque_no": "009231",
        },
        {
            "id": "cheque_real_sbi.png",
            "bank": "Real SBI Cheque (Photo Upload)",
            "amount": "₹1,000",
            "payee": "Dilu Ranjan",
            "date": "10/02/2015",
            "cheque_no": "309085",
        },
    ]
    return jsonify({"samples": samples})


@app.route("/api/cheque/scan", methods=["POST"])
def scan_cheque():
    """
    Scans a bank cheque image (base64) using morphological character segmentation
    and the deep EMNIST alphanumeric CNN classifier.
    """
    try:
        payload = request.get_json(silent=True) or {}
        image_data = payload.get("image", "")
        custom_box = payload.get("custom_box")

        if not image_data:
            return jsonify({"error": "No cheque image provided."}), 400

        result = cheque_scanner.scan_cheque(image_data, custom_crop_box=custom_box)
        return jsonify(result)

    except ValueError as val_err:
        return jsonify({"error": str(val_err)}), 400
    except Exception:
        app.logger.exception("Cheque scanning failed")
        return jsonify({"error": "Cheque scanning pipeline error. Check terminal logs."}), 500


@app.route("/api/model-info")
def model_info():
    """Returns static architecture metadata and layer specifications."""
    try:
        return jsonify(neural_engine.get_summary())
    except Exception:
        app.logger.exception("Failed to retrieve model info")
        return jsonify({"error": "Failed to retrieve model info"}), 500


@app.route("/api/predict", methods=["POST"])
def predict():
    """
    Standard digit & alphanumeric recognition endpoint.
    Supports mode='digit' (MNIST 10-class) and mode='alphanumeric' (EMNIST 47-class).
    Uses the same verified preprocessing as Neural Lab.
    """
    try:
        payload = request.get_json(silent=True) or {}
        image_data = payload.get("image", "")
        mode = payload.get("mode", "digit")

        if not image_data:
            return jsonify({"error": "Please draw a character first"}), 400

        try:
            pixels, _, _ = preprocess_digit_image(image_data)
        except ValueError as val_err:
            return jsonify({"error": str(val_err)}), 400

        if mode == "alphanumeric" and cheque_scanner.emnist_model is not None:
            probabilities = cheque_scanner.emnist_model.predict(pixels, verbose=0)[0]
            best_idx = int(probabilities.argmax())
            char_symbol = EMNIST_MAPPING.get(best_idx, str(best_idx))
            
            # Top 10 predictions for chart
            top_indices = probabilities.argsort()[::-1][:10]
            top_classes = [
                {
                    "class": EMNIST_MAPPING.get(int(idx), str(idx)),
                    "probability": round(float(probabilities[idx]) * 100, 2),
                }
                for idx in top_indices
            ]

            return jsonify({
                "mode": "alphanumeric",
                "digit": char_symbol,
                "character": char_symbol,
                "confidence": round(float(probabilities[best_idx]) * 100, 2),
                "probabilities": [round(float(p) * 100, 2) for p in probabilities[:10]],
                "top_classes": top_classes,
            })
        else:
            probabilities = model.predict(pixels, verbose=0)[0]
            digit = int(probabilities.argmax())

            return jsonify({
                "mode": "digit",
                "digit": digit,
                "character": str(digit),
                "confidence": round(float(probabilities[digit]) * 100, 2),
                "probabilities": [
                    round(float(p) * 100, 2) for p in probabilities
                ]
            })

    except Exception:
        app.logger.exception("Prediction failed")
        return jsonify({"error": "Prediction failed. Check the server terminal."}), 500


@app.route("/api/inspect", methods=["POST"])
def inspect():
    """
    Intermediate activation inspection endpoint.
    Runs the preprocessed input through the genuine intermediate-output Keras model
    and returns full layer activations, feature maps, and statistics.
    """
    try:
        payload = request.get_json(silent=True) or {}
        image_data = payload.get("image", "")

        if not image_data:
            return jsonify({"error": "Please draw a digit first"}), 400

        try:
            inspection_results = neural_engine.inspect_inference(image_data)
        except ValueError as val_err:
            return jsonify({"error": str(val_err)}), 400

        return jsonify(inspection_results)

    except Exception:
        app.logger.exception("Activation inspection failed")
        return jsonify({"error": "Internal server error during neural activation extraction."}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    host = "0.0.0.0" if "PORT" in os.environ else "127.0.0.1"
    debug = "PORT" not in os.environ
    app.run(debug=debug, host=host, port=port)
