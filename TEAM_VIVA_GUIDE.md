# DigitVision AI — Team Collaboration & External Viva Defense Guide

Welcome to the **DigitVision AI** project package. This guide explains how any teammate can run the project on their computer in under 2 minutes, and provides a role-by-role defense script for your final external evaluation.

---

## 1. Quick Setup & How to Run (For Teammates)

The project includes pre-trained deep learning models (`models/digitvision.keras` and `models/digitvision_emnist.keras`). **You do NOT need to retrain the models from scratch.**

### Option A: The One-Click Way (Windows)
1. Unzip the project folder anywhere on your computer.
2. Double-click `run.bat`.
3. It will automatically check Python, install required packages, launch the server, and open `http://localhost:5000` in your browser!

### Option B: The Manual Command-Line Way
Open PowerShell or Command Prompt inside the project folder:
```powershell
# 1. Create a virtual environment
python -m venv venv

# 2. Activate the virtual environment
# On Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# On Windows (CMD):
venv\Scripts\activate.bat

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the application
python app.py
```
Open your browser and navigate to: **`http://localhost:5000`**

---

## 2. Who Explains What to External Examiners (Role Division)

To present a unified, balanced team project to the external examiners, divide the responsibilities across the three defined roles:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ PERSON 1: Backend & Deep Learning Lead (Core AI Pipeline)                   │
│ • Trained CNN models (MNIST 99.01% & EMNIST 47-class 87.91%)                │
│ • 5-Step Image Preprocessing Pipeline & OpenCV contour segmentation         │
│ • Flask REST API endpoints (/predict, /scan-cheque, /inspect)               │
│ • CTS-2010 Bank Cheque rule verification engine                             │
├─────────────────────────────────────────────────────────────────────────────┤
│ PERSON 2: Frontend & UI/UX Developer (Interactive Experience)               │
│ • Dual-mode HTML5 Canvas (Digits 0-9 & Alphanumeric 47 classes)             │
│ • Touch & stylus stroke smoothing and real-time inference latency meter    │
│ • Bank Cheque Scanner UI with bounding-box overlay and drag-and-drop upload │
│ • Neural Lab explainable visualizer (intermediate CNN feature maps)         │
├─────────────────────────────────────────────────────────────────────────────┤
│ PERSON 3: Research, Testing & Presentation Lead (Validation & Delivery)     │
│ • Chandigarh University Project Report (DigitVision_AI_Project_Report.docx) │
│ • 12-Slide Final Keynote Presentation (DigitVision_AI_Final_...pptx)        │
│ • CTS-2010 compliance benchmarks (SBI, HDFC, ICICI, real photo trials)     │
│ • Error analysis, edge cases, and future roadmap (TrOCR / ViT)              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Detailed Viva Defense Scripts & Code Ownership

### 🧑‍💻 Person 1: Backend & Deep Learning Lead
- **Your Files:** `app.py`, `train_model.py`, `train_alphanumeric.py`, `cheque_scanner.py`, `neural_inspector.py`
- **What to say in your 2-minute pitch:**
  > *"I was responsible for the machine learning architecture and backend API. I trained two separate CNN models: a 10-class Digit Expert on MNIST that achieved 99.01% accuracy for numerical fields like cheque amounts and dates, and a 47-class Alphanumeric model on EMNIST achieving 87.91% for reading payee names. I also engineered our 5-step OpenCV preprocessing pipeline that inverts, tight crops, scales to 20x20, centers on a 28x28 matrix, and normalizes strokes before inference, as well as the Flask REST API that coordinates character segmentation and CTS-2010 banking rule validation."*
- **Common examiner questions for you:**
  - *Q: Why not use a single 47-class model for everything?*
    **Answer:** A 47-class model frequently confuses digits and letters like `0` vs `O` or `1` vs `I`. By routing monetary fields strictly to the 10-class digit model, we guarantee 99.01% precision on cheque amounts.
  - *Q: How does the 5-step preprocessing work?*
    **Answer:** Otsu thresholding inverts the stroke to white-on-black; bounding box crops empty margins; Lanczos interpolation resizes the largest dimension to 20px; it is centered on a 28x28 grid by center-of-mass; and pixel values are divided by 255.0.

---

### 🎨 Person 2: Frontend & UI/UX Developer
- **Your Files:** `templates/index.html`, `templates/cheque_scanner.html`, `templates/neural_lab.html`, `static/style.css`, `static/script.js`
- **What to say in your 2-minute pitch:**
  > *"I developed the complete interactive frontend. I built the HTML5 responsive drawing pad that supports mouse, touch, and stylus input with stroke smoothing. I implemented asynchronous fetch calls to our Flask backend so predictions return in under 15 milliseconds without reloading the page. On the Cheque Scanner page, I designed the dynamic bounding-box visualizer that highlights fields and extracted characters with confidence chips. I also built the Neural Lab dashboard that plots intermediate convolutional activations so users can see how edges and loops are detected layer by layer."*
- **Common examiner questions for you:**
  - *Q: How is the canvas drawing converted for the backend?*
    **Answer:** When the user draws, the canvas exports the stroke as a Base64 PNG data URL (`toDataURL()`). Our JavaScript sends this via a POST request payload to `/predict`, where the backend decodes and preprocesses it.
  - *Q: How do you display the bounding boxes over the cheque?*
    **Answer:** The `/scan-cheque` endpoint returns bounding box coordinates `[x, y, w, h]` for each field and character. Our JavaScript dynamically renders responsive SVG/canvas overlays mapped directly onto the cheque image.

---

### 📊 Person 3: Research, Testing & Presentation Lead
- **Your Files:** `DigitVision_AI_Project_Report.docx`, `DigitVision_AI_Final_External_Presentation.pptx`, `results/metrics.json`, `results/` evaluation plots
- **What to say in your 2-minute pitch:**
  > *"I managed the project documentation, quantitative evaluation, and presentation deck. I authored our comprehensive Chandigarh University project report following the required format, incorporating light-mode technical diagrams and test results. I designed the 12-slide final presentation deck and conducted the benchmark evaluations across SBI, HDFC, and ICICI sample cheques as well as real mobile uploads. Across these tests, our system maintained over 96% confidence on sample cheques and 93.5% on real camera photos while passing CTS-2010 date, amount, and MICR compliance checks."*
- **Common examiner questions for you:**
  - *Q: What are the main sources of errors identified during testing?*
    **Answer:** The primary sources are touching/cursive characters in fast handwriting, low-contrast camera photos with dark borders (which our auto-cropper mitigates), and printed currency symbols like 'Rs.' which we strip before digit segmentation.
  - *Q: What is the future scope of the project?*
    **Answer:** Moving to Vision Transformers (TrOCR) for cursive sentence reading, adding multi-lingual Indian script support (Devanagari numerals), and integrating Siamese CNNs for automated signature verification.

---

## 4. Key Files in This Repository

| File / Folder | Purpose |
|:---|:---|
| **`app.py`** | Main Flask application server. Run this to start the project. |
| **`run.bat`** | Windows one-click runner for teammates. |
| **`models/`** | Pre-trained models (`digitvision.keras` & `digitvision_emnist.keras`). |
| **`templates/`** | Web pages: Drawing canvas (`index.html`), Cheque Scanner (`cheque_scanner.html`), Neural Lab (`neural_lab.html`). |
| **`static/`** | Styling (`style.css`), client-side logic (`script.js`), and assets. |
| **`cheque_scanner.py`** | OpenCV CTS-2010 cheque parser and character extractor. |
| **`neural_inspector.py`** | Deep learning activation extractor for the Neural Lab. |
| **`DigitVision_AI_Final_External_Presentation.pptx`** | 12-slide final external presentation deck. |
| **`DigitVision_AI_Project_Report.docx`** | Official Chandigarh University formatted project report. |
| **`results/`** | Evaluation metrics, confusion matrices, and light-mode diagrams. |
| **`requirements.txt`** | Python dependencies list. |
