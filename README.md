# DigitVision AI

**Deep Learning Handwritten Alphanumeric Recognition, Neural Activation Lab & Automated Bank Cheque Scanner**

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.16%2B-FF6F00?logo=tensorflow&logoColor=white)](https://www.tensorflow.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0%2B-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.8%2B-5C3EE8?logo=opencv&logoColor=white)](https://opencv.org/)

> **Major Capstone Project** — Department of Computer Science & Engineering, Chandigarh University.

---

## Live Preview & Repository

- **Live Demo:** [https://digitvision-ai-ihmk.onrender.com](https://digitvision-ai-ihmk.onrender.com)
- **GitHub Repository:** [https://github.com/ak4cse/DigitVision-AI](https://github.com/ak4cse/DigitVision-AI)

> _Note: Hosted on Render's free tier — the first request after inactivity may take ~30–60 seconds to wake up._

---

## Overview

**DigitVision AI** is a full-stack computer vision web application built with **TensorFlow/Keras**, **OpenCV**, and **Flask**. It combines three interactive modules in a single web interface:

1. **Handwritten Digit & Alphanumeric Recognition (`/`)**
   - Draw any digit (`0–9`) or alphanumeric character (`0–9`, `A–Z`, and 11 lowercase letters across 47 EMNIST Balanced classes) on an HTML5 canvas.
   - Real-time center-of-mass preprocessing to `28×28` grayscale input with confidence scores and top-class probability distribution.

2. **Neural Lab — Interactive Activation Visualizer (`/simulation`)**
   - Inspects intermediate Convolutional Neural Network (CNN) layer activations and feature maps during live inference via `neural_inspector.py`.
   - Visualizes how edge detectors, spatial filters, and dense layers respond to your drawn input.

3. **Automated Bank Cheque Scanner (`/cheque`)**
   - Supports 1-click testing on built-in sample cheques (SBI, HDFC, ICICI, and a real SBI cheque photo) as well as custom cheque image uploads.
   - Performs automatic outer-border de-padding, morphological character segmentation, CTS-2010 field extraction (Payee, Date, Amount, Account No., Cheque No.), and CNN classification.

---

## Model Performance

| Model | Dataset | Classes | Test Accuracy | Macro F1 | Epochs | Saved Model |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Digit CNN** | MNIST (10,000 test) | 10 | **99.01%** | 0.9900 | 8 | `models/digitvision.keras` |
| **Alphanumeric CNN** | EMNIST Balanced (112,800 train / 18,800 test) | 47 | **87.91%** | 0.8780 | 6 | `models/digitvision_emnist.keras` |

### Architecture & Visuals

| CNN Architecture | Bank Cheque Annotation |
| :---: | :---: |
| ![CNN Architecture](results/diagram_architecture.png) | ![Annotated Cheque](results/light_cheque_icici_annotated.png) |

| MNIST Training History | EMNIST Training History |
| :---: | :---: |
| ![MNIST Training](results/training_history.png) | ![EMNIST Training](results/training_history_emnist.png) |

---

## Quick Start (Local)

### 1. Clone the repository
```bash
git clone https://github.com/ak4cse/DigitVision-AI.git
cd DigitVision-AI
```

### 2. Install dependencies & run
- **Windows (one-click):** Double-click `run.bat`
- **Command Line:**
  ```bash
  python -m venv .venv
  # Windows: .venv\Scripts\activate
  # macOS/Linux: source .venv/bin/activate
  pip install -r requirements.txt
  python app.py
  ```

### 3. Open in Browser
Navigate to `http://127.0.0.1:5000`:
- `/` — Digit & Alphanumeric Drawing Dashboard
- `/simulation` — Neural Lab Activation Visualizer
- `/cheque` — Bank Cheque Scanner

---

## REST API Endpoints

| Endpoint | Method | Description |
| :--- | :---: | :--- |
| `/api/predict` | `POST` | Predicts drawn character (`mode`: `"digit"` or `"alphanumeric"`) from base64 image |
| `/api/inspect` | `POST` | Returns intermediate Keras layer activations and feature maps |
| `/api/cheque/scan` | `POST` | Scans an uploaded/sample cheque image and extracts structured fields |
| `/api/cheque/samples` | `GET` | Lists built-in sample cheques |
| `/api/metrics` | `GET` | Returns MNIST test evaluation metrics |
| `/api/metrics-alphanumeric` | `GET` | Returns EMNIST Balanced test evaluation metrics |
| `/api/model-info` | `GET` | Returns CNN architecture metadata and layer specifications |

---

## Project Structure

```text
DigitVision-AI/
├── app.py                        # Flask web server & REST API
├── neural_inspector.py           # Preprocessing & intermediate CNN activation engine
├── cheque_scanner.py             # Bank cheque border cropping, segmentation & OCR engine
├── cheque_generator.py           # Synthetic bank cheque generator for testing
├── train_model.py                # MNIST Digit CNN training script
├── train_alphanumeric.py         # EMNIST 47-class Alphanumeric CNN training script
├── models/
│   ├── digitvision.keras         # Trained MNIST Digit CNN
│   └── digitvision_emnist.keras  # Trained EMNIST Alphanumeric CNN
├── results/                      # Evaluation metrics JSON & training/architecture plots
├── templates/                    # HTML templates (index, neural_lab, cheque_scanner)
├── static/                       # CSS, JS, and sample cheque images
├── Dockerfile                    # Container configuration for cloud deployment
├── Procfile                      # Gunicorn entrypoint for PaaS deployment
└── requirements.txt              # Python dependencies
```

---

## Docker Deployment

```bash
docker build -t digitvision-ai .
docker run -p 7860:7860 digitvision-ai
```
Then open `http://localhost:7860`.
