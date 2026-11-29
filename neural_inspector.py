"""
Neural Inspector Engine for DigitVision AI.

Extracts real, verifiable intermediate activations from the trained Keras CNN
model layer-by-layer without fabricating or synthesizing any internal values.
"""

import base64
import io
import time
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image
import tensorflow as tf
from tensorflow.keras.models import Model, load_model


def preprocess_digit_image(image_data: str) -> Tuple[np.ndarray, List[List[float]], str]:
    """
    Standard MNIST preprocessing pipeline matching the model's training distribution:
    1. Decode base64 image (white stroke on black background)
    2. Threshold noise (pixel > 30 -> 255)
    3. Detect bounding box of the digit
    4. Crop tightly to digit bounds
    5. Resize preserving aspect ratio to fit within 20x20 box (LANCZOS)
    6. Center into 28x28 black canvas
    7. Normalize pixel intensities to [0.0, 1.0] float32

    Returns:
        tensor: np.ndarray shape (1, 28, 28, 1) ready for model
        grid: 28x28 list of floats [0.0, 1.0] rounded to 4 decimals for frontend pixel grid
        preview_base64: Data URL of the centered 28x28 image for instant preview
    """
    if not image_data or not isinstance(image_data, str):
        raise ValueError("No image data provided. Please draw a digit.")

    if "," in image_data:
        image_data = image_data.split(",", 1)[1]

    try:
        raw_bytes = base64.b64decode(image_data, validate=True)
        img = Image.open(io.BytesIO(raw_bytes)).convert("L")
    except Exception as exc:
        raise ValueError("Invalid image encoding.") from exc

    # Threshold low-intensity noise
    thresholded = img.point(lambda p: 255 if p > 30 else 0)
    bbox = thresholded.getbbox()

    if bbox is None:
        raise ValueError("Canvas is blank. Please draw a digit first.")

    # Crop and thumbnail to 20x20
    digit_crop = thresholded.crop(bbox)
    digit_crop.thumbnail((20, 20), Image.Resampling.LANCZOS)

    # Center into 28x28 canvas
    canvas = Image.new("L", (28, 28), 0)
    offset_x = (28 - digit_crop.width) // 2
    offset_y = (28 - digit_crop.height) // 2
    canvas.paste(digit_crop, (offset_x, offset_y))

    # Convert to float32 normalized array
    np_arr = np.asarray(canvas, dtype=np.float32) / 255.0
    tensor = np_arr.reshape(1, 28, 28, 1)

    # 28x28 grid rounded for inspection
    grid = np.round(np_arr, 4).tolist()

    # Generate small preview PNG data URL
    buf = io.BytesIO()
    canvas.save(buf, format="PNG")
    preview_base64 = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

    return tensor, grid, preview_base64


class NeuralInspectionEngine:
    """
    Manages the loaded Keras model and intermediate activation extraction.
    Constructs a real Keras intermediate output graph and keeps it warm.
    """

    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = load_model(model_path)

        # Build intermediate model mapping every real layer output
        self.layer_map: Dict[str, tf.keras.layers.Layer] = {}
        outputs: Dict[str, Any] = {}

        for layer in self.model.layers:
            self.layer_map[layer.name] = layer
            outputs[layer.name] = layer.output

        self.intermediate_model = Model(inputs=self.model.inputs, outputs=outputs)

        # Warm up the models with a dummy zero pass to compile graph
        dummy = np.zeros((1, 28, 28, 1), dtype=np.float32)
        _ = self.model.predict(dummy, verbose=0)
        _ = self.intermediate_model.predict(dummy, verbose=0)

        # Extract static architecture metadata
        self.architecture = self._inspect_architecture()

    def _inspect_architecture(self) -> List[Dict[str, Any]]:
        """Inspect and return static metadata about each layer."""
        arch = []
        for idx, layer in enumerate(self.model.layers):
            arch.append({
                "index": idx,
                "name": layer.name,
                "type": type(layer).__name__,
                "output_shape": [int(dim) if dim is not None else None for dim in layer.output.shape],
                "params": layer.count_params(),
                "is_trainable": layer.trainable,
            })
        return arch

    def get_summary(self) -> Dict[str, Any]:
        """Return model metadata for the frontend header."""
        total_params = self.model.count_params()
        return {
            "model_name": "DigitVision CNN",
            "dataset": "MNIST (28x28 grayscale)",
            "total_params": total_params,
            "layers": self.architecture,
            "architecture_flow": [
                f"{layer['type']}{'(' + str(layer['output_shape'][-1]) + ')' if 'Dense' in layer['type'] or 'Conv' in layer['type'] else ''}"
                for layer in self.architecture
                if layer["type"] != "Dropout"
            ]
        }

    def inspect_inference(self, image_data: str) -> Dict[str, Any]:
        """
        Executes genuine intermediate activation inference for the given image.
        Returns full inspection payload including layer-by-layer tensors,
        channel maps, statistics, and classification probabilities.
        """
        tensor, grid, preview_b64 = preprocess_digit_image(image_data)

        # Measure server inference timing precisely
        start_time = time.perf_counter()
        raw_outputs = self.intermediate_model.predict(tensor, verbose=0)
        end_time = time.perf_counter()
        inference_time_ms = round((end_time - start_time) * 1000, 2)

        # Final prediction layer: dense_1
        softmax_probs = raw_outputs["dense_1"][0]
        predicted_digit = int(np.argmax(softmax_probs))
        confidence = round(float(softmax_probs[predicted_digit]) * 100, 2)
        probabilities = [round(float(p) * 100, 2) for p in softmax_probs]
        probabilities_raw = [round(float(p), 6) for p in softmax_probs]

        # Verify against base model
        base_probs = self.model.predict(tensor, verbose=0)[0]
        if not np.allclose(softmax_probs, base_probs, atol=1e-4):
            app_warning = "Discrepancy detected between intermediate and standard model output."
        else:
            app_warning = None

        stages: Dict[str, Any] = {}

        # 0. INPUT STAGE
        stages["input"] = {
            "stage_id": "input",
            "name": "Input Image",
            "type": "InputTensor",
            "shape": [1, 28, 28, 1],
            "spatial": [28, 28],
            "channels": 1,
            "stats": {
                "min": round(float(tensor.min()), 4),
                "max": round(float(tensor.max()), 4),
                "mean": round(float(tensor.mean()), 4),
                "active_pixels": int(np.count_nonzero(tensor > 0.05)),
            },
            "grid": grid,
            "preview_url": preview_b64,
        }

        # 1. CONV 1 (conv2d): (1, 26, 26, 32)
        conv1_tensor = raw_outputs["conv2d"][0]  # shape: (26, 26, 32)
        stages["conv1"] = self._format_conv_layer(
            tensor=conv1_tensor,
            layer_name="conv2d",
            layer_type="Conv2D",
            stage_id="conv1",
            display_title="Convolution Layer 1",
            max_channels_return=16,
            activation_func="ReLU",
        )

        # 2. POOL 1 (max_pooling2d): (1, 13, 13, 32)
        pool1_tensor = raw_outputs["max_pooling2d"][0]  # shape: (13, 13, 32)
        # Match exact channels selected in conv1 for direct spatial comparison
        conv1_selected_indices = stages["conv1"]["selected_channel_indices"]
        stages["pool1"] = self._format_conv_layer(
            tensor=pool1_tensor,
            layer_name="max_pooling2d",
            layer_type="MaxPooling2D",
            stage_id="pool1",
            display_title="Max Pooling Layer 1",
            channel_indices=conv1_selected_indices,
            pool_factor="2x2 (Downsampled 26x26 -> 13x13)",
        )

        # 3. CONV 2 (conv2d_1): (1, 11, 11, 64)
        conv2_tensor = raw_outputs["conv2d_1"][0]  # shape: (11, 11, 64)
        stages["conv2"] = self._format_conv_layer(
            tensor=conv2_tensor,
            layer_name="conv2d_1",
            layer_type="Conv2D",
            stage_id="conv2",
            display_title="Convolution Layer 2",
            max_channels_return=16,
            activation_func="ReLU",
        )

        # 4. POOL 2 (max_pooling2d_1): (1, 5, 5, 64)
        pool2_tensor = raw_outputs["max_pooling2d_1"][0]  # shape: (5, 5, 64)
        conv2_selected_indices = stages["conv2"]["selected_channel_indices"]
        stages["pool2"] = self._format_conv_layer(
            tensor=pool2_tensor,
            layer_name="max_pooling2d_1",
            layer_type="MaxPooling2D",
            stage_id="pool2",
            display_title="Max Pooling Layer 2",
            channel_indices=conv2_selected_indices,
            pool_factor="2x2 (Downsampled 11x11 -> 5x5)",
        )

        # 5. FLATTEN (flatten): (1, 1600)
        flatten_tensor = raw_outputs["flatten"][0]  # shape: (1600,)
        stages["flatten"] = self._format_flatten_layer(flatten_tensor)

        # 6. DENSE (dense): (1, 64)
        dense_tensor = raw_outputs["dense"][0]  # shape: (64,)
        stages["dense"] = self._format_dense_layer(dense_tensor)

        # 7. DROPOUT (dropout): (1, 64) - Identity in inference
        stages["dropout"] = {
            "stage_id": "dropout",
            "name": "dropout",
            "type": "Dropout",
            "status": "Inactive during inference (Identity passthrough, rate=0.25)",
        }

        # 8. SOFTMAX (dense_1): (1, 10)
        stages["softmax"] = {
            "stage_id": "softmax",
            "name": "dense_1",
            "type": "Dense (Softmax)",
            "shape": [1, 10],
            "units": 10,
            "predicted_digit": predicted_digit,
            "confidence": confidence,
            "probabilities": probabilities,
            "probabilities_raw": probabilities_raw,
            "classes": [
                {
                    "digit": d,
                    "probability_pct": probabilities[d],
                    "probability_raw": probabilities_raw[d],
                    "is_winner": bool(d == predicted_digit),
                }
                for d in range(10)
            ],
        }

        return {
            "success": True,
            "digit": predicted_digit,
            "confidence": confidence,
            "probabilities": probabilities,
            "probabilities_raw": probabilities_raw,
            "inference_time_ms": inference_time_ms,
            "warning": app_warning,
            "stages": stages,
        }

    def _format_conv_layer(
        self,
        tensor: np.ndarray,
        layer_name: str,
        layer_type: str,
        stage_id: str,
        display_title: str,
        max_channels_return: int = 16,
        channel_indices: List[int] = None,
        activation_func: str = None,
        pool_factor: str = None,
    ) -> Dict[str, Any]:
        """
        Formats real conv / pooling feature maps.
        Extracts representative channels based on activation energy (L2 norm)
        or matches specified channel indices for comparative visualization.
        """
        height, width, total_channels = tensor.shape

        # Compute energy (sum of squares) for every channel
        energies = [float(np.sum(tensor[:, :, c] ** 2)) for c in range(total_channels)]

        if channel_indices is None:
            # Deterministically select top channels with highest energy
            sorted_indices = list(np.argsort(energies)[::-1])
            selected_indices = [int(i) for i in sorted_indices[: min(max_channels_return, total_channels)]]
            selection_method = "highest_activation_energy"
        else:
            selected_indices = [int(i) for i in channel_indices]
            selection_method = "paired_with_conv_source"

        # Overall layer stats across all channels
        layer_min = float(tensor.min())
        layer_max = float(tensor.max())
        layer_mean = float(tensor.mean())
        layer_sparsity = float(np.mean(tensor == 0.0) * 100.0)

        # Build channel payload
        channels_data = []
        for ch_idx in selected_indices:
            ch_raw = tensor[:, :, ch_idx]
            ch_min = float(ch_raw.min())
            ch_max = float(ch_raw.max())
            ch_mean = float(ch_raw.mean())
            ch_energy = energies[ch_idx]

            # High-contrast 0-255 normalization for display
            if ch_max > ch_min:
                ch_norm = ((ch_raw - ch_min) / (ch_max - ch_min) * 255.0).astype(np.uint8)
            else:
                ch_norm = np.zeros_like(ch_raw, dtype=np.uint8)

            channels_data.append({
                "channel_index": int(ch_idx),
                "raw_values": np.round(ch_raw, 4).tolist(),
                "display_values": ch_norm.tolist(),
                "stats": {
                    "min": round(ch_min, 4),
                    "max": round(ch_max, 4),
                    "mean": round(ch_mean, 4),
                    "energy": round(ch_energy, 4),
                },
            })

        return {
            "stage_id": stage_id,
            "name": layer_name,
            "type": layer_type,
            "display_title": display_title,
            "shape": [1, height, width, total_channels],
            "spatial": [height, width],
            "total_channels": total_channels,
            "rendered_channels_count": len(channels_data),
            "selected_channel_indices": selected_indices,
            "selection_method": selection_method,
            "activation_function": activation_func,
            "pool_factor": pool_factor,
            "layer_stats": {
                "min": round(layer_min, 4),
                "max": round(layer_max, 4),
                "mean": round(layer_mean, 4),
                "sparsity_pct": round(layer_sparsity, 2),
            },
            "channels": channels_data,
        }

    def _format_flatten_layer(self, tensor: np.ndarray) -> Dict[str, Any]:
        """Formats the Flatten layer: (1600,) tensor statistics and sampled bins."""
        total_units = int(tensor.shape[0])
        raw_min = float(tensor.min())
        raw_max = float(tensor.max())
        raw_mean = float(tensor.mean())
        raw_l2 = float(np.linalg.norm(tensor))
        sparsity = float(np.mean(tensor == 0.0) * 100.0)

        # 64 sampled bins (averaging chunks of 25 consecutive elements)
        bin_count = 64
        chunk_size = total_units // bin_count
        sampled_bins = []
        for b in range(bin_count):
            chunk = tensor[b * chunk_size : (b + 1) * chunk_size]
            sampled_bins.append(round(float(chunk.mean()), 4))

        # Top 32 active neuron indices
        top_indices = np.argsort(tensor)[::-1][:32]
        top_active = [
            {"index": int(i), "value": round(float(tensor[i]), 4)}
            for i in top_indices
            if tensor[i] > 0
        ]

        # First 64 preview values
        preview_values = np.round(tensor[:64], 4).tolist()

        return {
            "stage_id": "flatten",
            "name": "flatten",
            "type": "Flatten",
            "display_title": "Flatten Layer",
            "shape": [1, total_units],
            "total_units": total_units,
            "stats": {
                "min": round(raw_min, 4),
                "max": round(raw_max, 4),
                "mean": round(raw_mean, 4),
                "l2_norm": round(raw_l2, 4),
                "sparsity_pct": round(sparsity, 2),
            },
            "sampled_bins": sampled_bins,
            "preview_64": preview_values,
            "top_active": top_active,
        }

    def _format_dense_layer(self, tensor: np.ndarray) -> Dict[str, Any]:
        """Formats the Dense layer: all 64 real neuron activations."""
        raw_values = np.round(tensor, 4).tolist()
        t_min = float(tensor.min())
        t_max = float(tensor.max())
        t_mean = float(tensor.mean())
        active_count = int(np.count_nonzero(tensor > 0.0))

        # 0.0 to 1.0 normalized for display
        if t_max > t_min:
            norm_values = np.round((tensor - t_min) / (t_max - t_min), 4).tolist()
        else:
            norm_values = [0.0] * len(tensor)

        # Top 8 most active neurons
        top_indices = np.argsort(tensor)[::-1][:8]
        top_neurons = [
            {"neuron_index": int(i), "raw_value": round(float(tensor[i]), 4)}
            for i in top_indices
        ]

        return {
            "stage_id": "dense",
            "name": "dense",
            "type": "Dense",
            "display_title": "Dense Layer (ReLU)",
            "shape": [1, 64],
            "units": 64,
            "stats": {
                "min": round(t_min, 4),
                "max": round(t_max, 4),
                "mean": round(t_mean, 4),
                "active_count": active_count,
                "sparsity_pct": round((64 - active_count) / 64 * 100.0, 2),
            },
            "raw_activations": raw_values,
            "display_activations": norm_values,
            "top_neurons": top_neurons,
        }
