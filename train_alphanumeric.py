"""
DigitVision AI - Alphanumeric Model Training Pipeline (EMNIST Balanced)
Trains a high-performance Convolutional Neural Network on 47 alphanumeric classes
(Digits 0-9, Uppercase A-Z, and distinct Lowercase letters a, b, d, e, f, g, h, n, q, r, t).
"""

import gzip
import json
import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import tensorflow as tf

# Reproducibility
np.random.seed(42)
tf.random.set_seed(42)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "emnist"
MODEL_DIR = BASE_DIR / "models"
RESULTS_DIR = BASE_DIR / "results"

MODEL_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)

# 47 Class Mapping for EMNIST Balanced
EMNIST_MAPPING = {}
for i in range(10):
    EMNIST_MAPPING[i] = str(i)
for i in range(26):
    EMNIST_MAPPING[10 + i] = chr(65 + i)  # 'A' - 'Z'
LOWERCASE_EXTRAS = ['a', 'b', 'd', 'e', 'f', 'g', 'h', 'n', 'q', 'r', 't']
for i, ch in enumerate(LOWERCASE_EXTRAS):
    EMNIST_MAPPING[36 + i] = ch

CLASS_LABELS = [EMNIST_MAPPING[i] for i in range(47)]


def load_emnist_images(filepath: Path) -> np.ndarray:
    """Loads EMNIST images and corrects rotation via transpose."""
    with gzip.open(filepath, "rb") as f:
        f.read(16)  # header
        images = np.frombuffer(f.read(), dtype=np.uint8).reshape(-1, 28, 28)
    # EMNIST raw data is rotated 90 deg counter-clockwise and flipped horizontally.
    # Transposing axes (0, 2, 1) or img.T brings it upright to match MNIST.
    return images.transpose(0, 2, 1)


def load_emnist_labels(filepath: Path) -> np.ndarray:
    """Loads EMNIST label indices."""
    with gzip.open(filepath, "rb") as f:
        f.read(8)  # header
        labels = np.frombuffer(f.read(), dtype=np.uint8)
    return labels


def main():
    print("=" * 60)
    print("DIGITVISION AI — EMNIST ALPHANUMERIC TRAINING PIPELINE")
    print("=" * 60)

    print("Loading EMNIST Balanced dataset...")
    train_images_path = DATA_DIR / "train-images.gz"
    train_labels_path = DATA_DIR / "train-labels.gz"
    test_images_path = DATA_DIR / "test-images.gz"
    test_labels_path = DATA_DIR / "test-labels.gz"

    x_train = load_emnist_images(train_images_path)
    y_train = load_emnist_labels(train_labels_path)
    x_test = load_emnist_images(test_images_path)
    y_test = load_emnist_labels(test_labels_path)

    # Normalize to [0.0, 1.0] and add channel dimension
    x_train = x_train.astype("float32") / 255.0
    x_test = x_test.astype("float32") / 255.0
    x_train = np.expand_dims(x_train, axis=-1)
    x_test = np.expand_dims(x_test, axis=-1)

    print(f"Training set:   {x_train.shape} across 47 classes")
    print(f"Test set:       {x_test.shape} across 47 classes")

    # Build CNN Architecture
    model = tf.keras.Sequential([
        tf.keras.layers.Input(shape=(28, 28, 1)),
        tf.keras.layers.Conv2D(32, kernel_size=3, padding="same", activation="relu"),
        tf.keras.layers.BatchNormalization(),
        tf.keras.layers.MaxPooling2D(pool_size=2),

        tf.keras.layers.Conv2D(64, kernel_size=3, padding="same", activation="relu"),
        tf.keras.layers.BatchNormalization(),
        tf.keras.layers.MaxPooling2D(pool_size=2),

        tf.keras.layers.Conv2D(128, kernel_size=3, padding="same", activation="relu"),
        tf.keras.layers.BatchNormalization(),
        tf.keras.layers.MaxPooling2D(pool_size=2),

        tf.keras.layers.Flatten(),
        tf.keras.layers.Dense(256, activation="relu"),
        tf.keras.layers.Dropout(0.35),
        tf.keras.layers.Dense(47, activation="softmax"),
    ])

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )

    model.summary()

    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=2,
            restore_best_weights=True,
        )
    ]

    print("\nStarting CNN training on 112,800 alphanumeric samples...")
    history = model.fit(
        x_train,
        y_train,
        epochs=6,
        batch_size=256,
        validation_split=0.1,
        callbacks=callbacks,
        verbose=1,
    )

    print("\nEvaluating on 18,800 unseen test samples...")
    test_loss, keras_acc = model.evaluate(x_test, y_test, verbose=0)
    probabilities = model.predict(x_test, batch_size=512, verbose=0)
    y_pred = np.argmax(probabilities, axis=1)

    acc = accuracy_score(y_test, y_pred)
    report = classification_report(
        y_test,
        y_pred,
        target_names=CLASS_LABELS,
        output_dict=True,
        zero_division=0,
    )

    print(f"\nFinal Test Accuracy: {acc * 100:.2f}%")
    print(f"Final Test Loss:     {test_loss:.4f}")

    # Save Model
    model_save_path = MODEL_DIR / "digitvision_emnist.keras"
    model.save(model_save_path)
    print(f"Model saved to: {model_save_path}")

    # Save Metrics
    metrics_data = {
        "dataset": "EMNIST Balanced",
        "num_classes": 47,
        "classes": CLASS_LABELS,
        "test_accuracy": float(acc),
        "test_loss": float(test_loss),
        "macro_precision": float(report["macro avg"]["precision"]),
        "macro_recall": float(report["macro avg"]["recall"]),
        "macro_f1": float(report["macro avg"]["f1-score"]),
        "test_samples": int(len(y_test)),
        "train_samples": int(len(y_train)),
        "epochs_trained": len(history.history["loss"]),
    }

    metrics_save_path = RESULTS_DIR / "metrics_emnist.json"
    with open(metrics_save_path, "w", encoding="utf-8") as f:
        json.dump(metrics_data, f, indent=4)
    print(f"Metrics saved to: {metrics_save_path}")

    # Plot Training Curves
    plt.figure(figsize=(11, 4), facecolor="#0B1124")
    plt.subplot(1, 2, 1)
    plt.plot(history.history["accuracy"], label="Training Accuracy", color="#00F0FF", lw=2)
    plt.plot(history.history["val_accuracy"], label="Validation Accuracy", color="#38BDF8", lw=2, linestyle="--")
    plt.title("EMNIST Alphanumeric Accuracy", color="#F8FAFC", fontsize=12, fontweight="bold")
    plt.xlabel("Epoch", color="#94A3B8")
    plt.ylabel("Accuracy", color="#94A3B8")
    plt.grid(True, alpha=0.2)
    plt.legend()
    plt.tick_params(colors="#94A3B8")

    plt.subplot(1, 2, 2)
    plt.plot(history.history["loss"], label="Training Loss", color="#F43F5E", lw=2)
    plt.plot(history.history["val_loss"], label="Validation Loss", color="#FBBF24", lw=2, linestyle="--")
    plt.title("EMNIST Alphanumeric Loss", color="#F8FAFC", fontsize=12, fontweight="bold")
    plt.xlabel("Epoch", color="#94A3B8")
    plt.ylabel("Cross-Entropy Loss", color="#94A3B8")
    plt.grid(True, alpha=0.2)
    plt.legend()
    plt.tick_params(colors="#94A3B8")

    plt.tight_layout()
    history_plot_path = RESULTS_DIR / "training_history_emnist.png"
    plt.savefig(history_plot_path, dpi=160, facecolor="#0B1124")
    plt.close()
    print(f"Training plot saved to: {history_plot_path}")

    # Plot Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    plt.figure(figsize=(10, 8), facecolor="#0B1124")
    plt.imshow(cm, cmap="Blues", interpolation="nearest")
    plt.title("EMNIST Balanced 47-Class Confusion Matrix", color="#F8FAFC", fontsize=13, fontweight="bold", pad=12)
    plt.colorbar()
    plt.xticks(range(0, 47, 2), [CLASS_LABELS[i] for i in range(0, 47, 2)], color="#94A3B8", fontsize=8)
    plt.yticks(range(0, 47, 2), [CLASS_LABELS[i] for i in range(0, 47, 2)], color="#94A3B8", fontsize=8)
    plt.xlabel("Predicted Character", color="#94A3B8", fontsize=10)
    plt.ylabel("True Ground Truth Character", color="#94A3B8", fontsize=10)
    plt.tight_layout()
    cm_plot_path = RESULTS_DIR / "confusion_matrix_emnist.png"
    plt.savefig(cm_plot_path, dpi=160, facecolor="#0B1124")
    plt.close()
    print(f"Confusion matrix saved to: {cm_plot_path}")

    print("\nTraining completed successfully!")


if __name__ == "__main__":
    main()
