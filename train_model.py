
import json
from pathlib import Path

import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay,
)

# Reproducibility
np.random.seed(42)
tf.random.set_seed(42)

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"
RESULTS_DIR = BASE_DIR / "results"

MODEL_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)

print("Loading MNIST dataset...")

# MNIST contains 60,000 training and 10,000 test images.
(x_train, y_train), (x_test, y_test) = (
    tf.keras.datasets.mnist.load_data()
)

# Normalize pixels and add the grayscale channel.
x_train = x_train.astype("float32") / 255.0
x_test = x_test.astype("float32") / 255.0

x_train = np.expand_dims(x_train, axis=-1)
x_test = np.expand_dims(x_test, axis=-1)

print("Training images:", x_train.shape)
print("Testing images:", x_test.shape)

# Build a Convolutional Neural Network.
model = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(28, 28, 1)),

    tf.keras.layers.Conv2D(
        32, kernel_size=3, activation="relu"
    ),
    tf.keras.layers.MaxPooling2D(pool_size=2),

    tf.keras.layers.Conv2D(
        64, kernel_size=3, activation="relu"
    ),
    tf.keras.layers.MaxPooling2D(pool_size=2),

    tf.keras.layers.Flatten(),
    tf.keras.layers.Dense(64, activation="relu"),
    tf.keras.layers.Dropout(0.25),
    tf.keras.layers.Dense(10, activation="softmax"),
])

model.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"],
)

model.summary()

# Train the model.
callbacks = [
    tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=2,
        restore_best_weights=True,
    )
]

print("\nTraining started...")

history = model.fit(
    x_train,
    y_train,
    epochs=8,
    batch_size=128,
    validation_split=0.1,
    callbacks=callbacks,
    verbose=1,
)

# Evaluate on the untouched MNIST test set.
print("\nEvaluating on test data...")

test_loss, keras_accuracy = model.evaluate(
    x_test, y_test, verbose=0
)

probabilities = model.predict(x_test, verbose=0)
y_pred = np.argmax(probabilities, axis=1)

accuracy = accuracy_score(y_test, y_pred)
report = classification_report(
    y_test,
    y_pred,
    output_dict=True,
    zero_division=0,
)

print(f"\nTest accuracy: {accuracy * 100:.2f}%")
print(f"Test loss: {test_loss:.4f}")
print("\nClassification report:")
print(classification_report(y_test, y_pred, zero_division=0))

# Save model.
model_path = MODEL_DIR / "digitvision.keras"
model.save(model_path)

# Save evaluation metrics.
metrics = {
    "test_accuracy": float(accuracy),
    "test_loss": float(test_loss),
    "macro_precision": float(report["macro avg"]["precision"]),
    "macro_recall": float(report["macro avg"]["recall"]),
    "macro_f1": float(report["macro avg"]["f1-score"]),
    "test_samples": int(len(y_test)),
    "epochs_trained": len(history.history["loss"]),
}

with open(RESULTS_DIR / "metrics.json", "w") as f:
    json.dump(metrics, f, indent=4)

# Save confusion matrix.
cm = confusion_matrix(y_test, y_pred)
display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=list(range(10)),
)
display.plot(cmap="Blues", values_format="d")
plt.title("DigitVision AI - Test Confusion Matrix")
plt.tight_layout()
plt.savefig(RESULTS_DIR / "confusion_matrix.png", dpi=160)
plt.close()

# Save training history plot.
plt.figure(figsize=(10, 4))

plt.subplot(1, 2, 1)
plt.plot(history.history["accuracy"], label="Training")
plt.plot(history.history["val_accuracy"], label="Validation")
plt.title("Model Accuracy")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.legend()

plt.subplot(1, 2, 2)
plt.plot(history.history["loss"], label="Training")
plt.plot(history.history["val_loss"], label="Validation")
plt.title("Model Loss")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.legend()

plt.tight_layout()
plt.savefig(RESULTS_DIR / "training_history.png", dpi=160)
plt.close()

print("\nTraining complete!")
print("Model saved to:", model_path)
print("Metrics saved to:", RESULTS_DIR / "metrics.json")
print("Confusion matrix saved to:", RESULTS_DIR / "confusion_matrix.png")
print("Training plots saved to:", RESULTS_DIR / "training_history.png")
