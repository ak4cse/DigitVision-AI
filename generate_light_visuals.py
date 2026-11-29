"""
Generates clean, crisp LIGHT-MODE (pure white background) diagrams, plots,
and real cheque scan images for the Academic Project Report.
"""

import base64
import gzip
import struct
from pathlib import Path
import cv2
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import tensorflow as tf
from PIL import Image, ImageDraw
from sklearn.metrics import confusion_matrix
from cheque_scanner import ChequeScannerEngine

BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"
DATA_DIR = BASE_DIR / "data" / "emnist"
SAMPLES_DIR = BASE_DIR / "static" / "samples"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["axes.edgecolor"] = "#334155"
plt.rcParams["axes.linewidth"] = 1.0


def make_light_architecture():
    fig, ax = plt.subplots(figsize=(11, 3.2), facecolor="#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 32)
    ax.axis("off")

    boxes = [
        (3, 8, 20, 16, "#EFF6FF", "#2563EB", "1. USER INPUT", "Draw Digit/Letter\non Canvas\nOR Upload Cheque"),
        (28, 8, 20, 16, "#F0FDF4", "#16A34A", "2. FLASK SERVER", "Receive Image &\nClean / Crop Borders\nSplit Characters"),
        (53, 8, 20, 16, "#FEF3C7", "#D97706", "3. AI CNN MODELS", "MNIST (0-9 Digits)\nEMNIST (0-9, A-Z)\nPredict Each Char"),
        (78, 8, 20, 16, "#FAF5FF", "#7C3AED", "4. FINAL RESULT", "Show Predicted Text,\nConfidence % & Check\nCheque Rules")
    ]

    for x, y, w, h, bg, border, title, desc in boxes:
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.2",
                                      facecolor=bg, edgecolor=border, linewidth=2)
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 3.2, title, ha="center", va="center", fontsize=10, fontweight="bold", color=border)
        ax.text(x + w / 2, y + 6.0, desc, ha="center", va="center", fontsize=8.5, color="#1E293B", linespacing=1.4)

    for ax_x in [23.8, 48.8, 73.8]:
        ax.annotate("", xy=(ax_x + 3.4, 16), xytext=(ax_x, 16),
                    arrowprops=dict(arrowstyle="->,head_width=0.4,head_length=0.5", color="#475569", lw=2))

    plt.title("DigitVision AI: How the System Works (Step-by-Step Flow)", fontsize=12, fontweight="bold", color="#0F172A", pad=8)
    plt.tight_layout()
    out = RESULTS_DIR / "light_architecture.png"
    plt.savefig(out, dpi=180, facecolor="#FFFFFF")
    plt.close()
    print(f"Saved {out}")


def make_light_preprocessing():
    fig, axes = plt.subplots(1, 5, figsize=(11, 2.8), facecolor="#FFFFFF")
    fig.suptitle("5-Step Image Cleaning Process (Before Sending to AI Model)", fontsize=11.5, fontweight="bold", color="#0F172A", y=0.96)

    # Create a clean white digit '7' drawing (black ink on white paper for light mode)
    raw = Image.new("L", (140, 140), 255)
    draw = ImageDraw.Draw(raw)
    draw.line([(35, 35), (105, 35), (60, 115)], fill=0, width=10)

    # Cropped
    cropped = raw.crop((28, 28, 112, 122))

    # Scaled 20x20
    scaled = cropped.copy()
    scaled.thumbnail((20, 20), Image.Resampling.LANCZOS)

    # Centered 28x28
    centered = Image.new("L", (28, 28), 255)
    centered.paste(scaled, ((28 - scaled.width) // 2, (28 - scaled.height) // 2))

    # Normalized heatmap on light background
    norm_arr = (255.0 - np.asarray(centered, dtype=np.float32)) / 255.0

    steps = [
        (np.asarray(raw), "Step 1: Raw Input\n(Original Drawing)", "gray"),
        (np.asarray(cropped), "Step 2: Remove Borders\n(Tight Crop)", "gray"),
        (np.asarray(scaled), "Step 3: Resize 20x20\n(Keep Shape)", "gray"),
        (np.asarray(centered), "Step 4: Center in 28x28\n(Standard Size)", "gray"),
        (norm_arr, "Step 5: Scaled 0 to 1\n(AI Ready Numbers)", "Blues"),
    ]

    for ax, (img_arr, title, cmap) in zip(axes, steps):
        ax.imshow(img_arr, cmap=cmap)
        ax.set_title(title, fontsize=8.8, fontweight="bold", color="#1E293B", pad=6)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_edgecolor("#94A3B8")
            spine.set_linewidth(1.2)

    plt.tight_layout(rect=[0, 0, 1, 0.90])
    out = RESULTS_DIR / "light_preprocessing.png"
    plt.savefig(out, dpi=180, facecolor="#FFFFFF")
    plt.close()
    print(f"Saved {out}")


def make_light_emnist_training():
    epochs = [1, 2, 3, 4, 5, 6]
    acc = [0.7478, 0.8534, 0.8699, 0.8791, 0.8859, 0.8914]
    val_acc = [0.4983, 0.8713, 0.8691, 0.8730, 0.8758, 0.8717]
    loss = [0.8326, 0.4281, 0.3699, 0.3342, 0.3095, 0.2916]
    val_loss = [1.6268, 0.3552, 0.3530, 0.3545, 0.3441, 0.3572]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0), facecolor="#FFFFFF")

    ax1.set_facecolor("#FFFFFF")
    ax1.plot(epochs, [a * 100 for a in acc], "o-", color="#2563EB", lw=2.2, label="Training Accuracy")
    ax1.plot(epochs, [a * 100 for a in val_acc], "s--", color="#16A34A", lw=2.2, label="Validation Accuracy")
    ax1.set_title("EMNIST Alphanumeric Accuracy (%)", fontsize=11, fontweight="bold", color="#0F172A")
    ax1.set_xlabel("Training Round (Epoch)", fontsize=9.5, color="#334155")
    ax1.set_ylabel("Accuracy (%)", fontsize=9.5, color="#334155")
    ax1.grid(True, linestyle=":", alpha=0.6, color="#CBD5E1")
    ax1.legend(frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", fontsize=8.5)

    ax2.set_facecolor("#FFFFFF")
    ax2.plot(epochs, loss, "o-", color="#DC2626", lw=2.2, label="Training Loss")
    ax2.plot(epochs, val_loss, "s--", color="#D97706", lw=2.2, label="Validation Loss")
    ax2.set_title("EMNIST Alphanumeric Error Loss", fontsize=11, fontweight="bold", color="#0F172A")
    ax2.set_xlabel("Training Round (Epoch)", fontsize=9.5, color="#334155")
    ax2.set_ylabel("Error Loss", fontsize=9.5, color="#334155")
    ax2.grid(True, linestyle=":", alpha=0.6, color="#CBD5E1")
    ax2.legend(frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", fontsize=8.5)

    plt.tight_layout()
    out = RESULTS_DIR / "light_emnist_training.png"
    plt.savefig(out, dpi=180, facecolor="#FFFFFF")
    plt.close()
    print(f"Saved {out}")


def make_light_emnist_confusion():
    # Load test images to build genuine light-mode confusion matrix
    def load_images(path):
        with gzip.open(path, "rb") as f:
            _, num, rows, cols = struct.unpack(">IIII", f.read(16))
            data = np.frombuffer(f.read(), dtype=np.uint8).reshape(num, rows, cols)
            return data.transpose(0, 2, 1)

    def load_labels(path):
        with gzip.open(path, "rb") as f:
            _, num = struct.unpack(">II", f.read(8))
            return np.frombuffer(f.read(), dtype=np.uint8)

    X_test = load_images(DATA_DIR / "test-images.gz").astype("float32") / 255.0
    X_test = np.expand_dims(X_test, -1)
    y_test = load_labels(DATA_DIR / "test-labels.gz")

    model = tf.keras.models.load_model(BASE_DIR / "models" / "digitvision_emnist.keras")
    y_pred = np.argmax(model.predict(X_test, batch_size=512, verbose=0), axis=1)

    CLASS_LABELS = [str(i) for i in range(10)] + [chr(65 + i) for i in range(26)] + ['a', 'b', 'd', 'e', 'f', 'g', 'h', 'n', 'q', 'r', 't']
    cm = confusion_matrix(y_test, y_pred)

    plt.figure(figsize=(8.5, 7.0), facecolor="#FFFFFF")
    plt.imshow(cm, cmap="Blues", interpolation="nearest")
    plt.title("EMNIST 47-Class Confusion Matrix (Light Mode)", fontsize=12, fontweight="bold", color="#0F172A", pad=10)
    plt.colorbar()
    plt.xticks(range(0, 47, 2), [CLASS_LABELS[i] for i in range(0, 47, 2)], fontsize=7.5, color="#1E293B")
    plt.yticks(range(0, 47, 2), [CLASS_LABELS[i] for i in range(0, 47, 2)], fontsize=7.5, color="#1E293B")
    plt.xlabel("Predicted Character", fontsize=9.5, color="#1E293B")
    plt.ylabel("Actual Character", fontsize=9.5, color="#1E293B")
    plt.tight_layout()
    out = RESULTS_DIR / "light_emnist_confusion.png"
    plt.savefig(out, dpi=160, facecolor="#FFFFFF")
    plt.close()
    print(f"Saved {out}")


def make_light_cheque_scan_samples():
    engine = ChequeScannerEngine()

    for name, out_name in [("cheque_icici.png", "light_cheque_icici_annotated.png"),
                           ("cheque_real_sbi.png", "light_cheque_real_sbi_annotated.png")]:
        p = SAMPLES_DIR / name
        b64 = "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode("ascii")
        res = engine.scan_cheque(b64)
        # Decode annotated image and save cleanly
        img_b64 = res["annotated_image"].split(",", 1)[1]
        img_bytes = base64.b64decode(img_b64)
        out_path = RESULTS_DIR / out_name
        out_path.write_bytes(img_bytes)
        print(f"Saved {out_path}")


def make_light_ui_work_preview():
    # Clean light-mode illustration of our web application screens (Drawing Dashboard + Cheque Scanner summary)
    fig, ax = plt.subplots(figsize=(10.5, 4.6), facecolor="#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 46)
    ax.axis("off")

    # Left panel: Light-mode Drawing & Alphanumeric Recognition Preview
    left_frame = patches.FancyBboxPatch((2, 3), 45, 38, boxstyle="round,pad=0.5,rounding_size=1.5",
                                        facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=1.8)
    ax.add_patch(left_frame)
    ax.text(24.5, 38.5, "1. HANDWRITING RECOGNITION WEB APP", ha="center", va="center", fontsize=10, fontweight="bold", color="#1E40AF")

    # Drawing box inside left panel
    draw_box = patches.Rectangle((5, 13), 17, 20, facecolor="#FFFFFF", edgecolor="#94A3B8", linewidth=1.5)
    ax.add_patch(draw_box)
    ax.text(13.5, 23, "A", ha="center", va="center", fontsize=44, fontweight="bold", color="#0F172A")
    ax.text(13.5, 9.5, "Drawing Canvas\n(Digit / Letter Mode)", ha="center", va="center", fontsize=8, color="#475569")

    # Prediction box inside left panel
    pred_box = patches.Rectangle((25, 13), 19, 20, facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=1.2)
    ax.add_patch(pred_box)
    ax.text(34.5, 28, "Predicted: 'A'", ha="center", va="center", fontsize=11, fontweight="bold", color="#15803D")
    ax.text(34.5, 22.5, "Confidence: 98.4%", ha="center", va="center", fontsize=9.5, fontweight="bold", color="#2563EB")
    ax.add_patch(patches.Rectangle((27.5, 17.5), 14, 2.2, facecolor="#DCFCE7", edgecolor="#16A34A"))
    ax.add_patch(patches.Rectangle((27.5, 17.5), 13.5, 2.2, facecolor="#16A34A"))
    ax.text(34.5, 9.5, "Instant AI Result\n(Under 20ms)", ha="center", va="center", fontsize=8, color="#475569")

    # Right panel: Light-mode Bank Cheque Scanner Summary Preview
    right_frame = patches.FancyBboxPatch((52, 3), 46, 38, boxstyle="round,pad=0.5,rounding_size=1.5",
                                         facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=1.8)
    ax.add_patch(right_frame)
    ax.text(75, 38.5, "2. BANK CHEQUE SCANNER OUTPUT", ha="center", va="center", fontsize=10, fontweight="bold", color="#15803D")

    fields = [
        ("Amount in Figures:", "Rs. 48,500  (PASS)", "#16A34A"),
        ("Cheque Date:", "12 / 01 / 2027  (PASS)", "#16A34A"),
        ("Payee Name:", "CHANDIGARH UNIVERSITY", "#1E293B"),
        ("Account Number:", "001401567890", "#1E293B"),
        ("Cheque No (MICR):", "009231  (PASS)", "#16A34A"),
    ]
    y_pos = 31.5
    for lbl, val, col in fields:
        row_box = patches.Rectangle((54.5, y_pos - 2.2), 41, 4.4, facecolor="#FFFFFF", edgecolor="#E2E8F0", linewidth=1)
        ax.add_patch(row_box)
        ax.text(56, y_pos, lbl, ha="left", va="center", fontsize=8.5, fontweight="bold", color="#475569")
        ax.text(94, y_pos, val, ha="right", va="center", fontsize=8.8, fontweight="bold", color=col)
        y_pos -= 5.8

    plt.title("DigitVision AI User Interface & Automated Bank Cheque Results (Light Mode)", fontsize=11.5, fontweight="bold", color="#0F172A", pad=6)
    plt.tight_layout()
    out = RESULTS_DIR / "light_ui_work.png"
    plt.savefig(out, dpi=180, facecolor="#FFFFFF")
    plt.close()
    print(f"Saved {out}")


if __name__ == "__main__":
    make_light_architecture()
    make_light_preprocessing()
    make_light_emnist_training()
    make_light_emnist_confusion()
    make_light_cheque_scan_samples()
    make_light_ui_work_preview()
    print("All light-mode visuals generated successfully!")
