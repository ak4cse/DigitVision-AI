const canvas = document.getElementById("drawingCanvas");
const ctx = canvas.getContext("2d");

const clearBtn = document.getElementById("clearBtn");
const predictBtn = document.getElementById("predictBtn");
const message = document.getElementById("message");
const canvasHint = document.getElementById("canvasHint");

let drawing = false;
let hasInk = false;
let currentMode = "digit";

const modeButtons = document.querySelectorAll(".mode-btn");
const drawHeading = document.getElementById("drawHeading");
const inputDomainTag = document.getElementById("inputDomainTag");

modeButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
        modeButtons.forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        currentMode = btn.dataset.mode;

        if (currentMode === "alphanumeric") {
            if (drawHeading) drawHeading.textContent = "Draw character";
            if (inputDomainTag) inputDomainTag.textContent = "0–9, A–Z";
            predictBtn.innerHTML = "Recognize character <span aria-hidden='true'> →</span>";
            loadMetrics("/api/metrics-alphanumeric", "results/metrics_emnist.json (EMNIST 47-Class)");
        } else {
            if (drawHeading) drawHeading.textContent = "Draw a digit";
            if (inputDomainTag) inputDomainTag.textContent = "0–9";
            predictBtn.innerHTML = "Recognize digit <span aria-hidden='true'> →</span>";
            loadMetrics("/api/metrics", "results/metrics.json (MNIST 10-Class)");
        }
    });
});

function paintBackground() {
    ctx.fillStyle = "#000000";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
}

function resetCanvas() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    paintBackground();
    hasInk = false;
    canvasHint.classList.remove("hidden");
    message.textContent = "";
    message.classList.remove("error");
}

function getPosition(event) {
    const rect = canvas.getBoundingClientRect();
    return {
        x: (event.clientX - rect.left) * canvas.width / rect.width,
        y: (event.clientY - rect.top) * canvas.height / rect.height
    };
}

canvas.addEventListener("pointerdown", (event) => {
    event.preventDefault();
    drawing = true;
    hasInk = true;
    canvasHint.classList.add("hidden");
    canvas.setPointerCapture(event.pointerId);

    const pos = getPosition(event);
    ctx.beginPath();
    ctx.moveTo(pos.x, pos.y);
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 18;
    ctx.lineTo(pos.x + 0.1, pos.y + 0.1);
    ctx.stroke();
});

canvas.addEventListener("pointermove", (event) => {
    if (!drawing) return;
    event.preventDefault();

    const pos = getPosition(event);
    ctx.lineTo(pos.x, pos.y);
    ctx.stroke();
});

function stopDrawing() {
    drawing = false;
    ctx.beginPath();
}

canvas.addEventListener("pointerup", stopDrawing);
canvas.addEventListener("pointercancel", stopDrawing);
canvas.addEventListener("lostpointercapture", stopDrawing);

clearBtn.addEventListener("click", resetCanvas);

function showProbabilities(values, predictedLabel, topClasses = null) {
    const container = document.getElementById("probabilities");
    container.replaceChildren();

    if (topClasses && topClasses.length > 0) {
        topClasses.forEach((item) => {
            const row = document.createElement("div");
            row.className = "probability-row" + (String(item.class) === String(predictedLabel) ? " top" : "");

            const label = document.createElement("span");
            label.className = "probability-digit";
            label.textContent = item.class;

            const track = document.createElement("div");
            track.className = "probability-track";

            const fill = document.createElement("div");
            fill.className = "probability-fill";
            fill.style.width = `${Math.max(0, Math.min(100, item.probability))}%`;
            track.appendChild(fill);

            const score = document.createElement("span");
            score.className = "probability-value";
            score.textContent = `${Number(item.probability).toFixed(2)}%`;

            row.append(label, track, score);
            container.appendChild(row);
        });
        return;
    }

    values.forEach((value, digit) => {
        const row = document.createElement("div");
        row.className = "probability-row" +
            (String(digit) === String(predictedLabel) ? " top" : "");

        const label = document.createElement("span");
        label.className = "probability-digit";
        label.textContent = digit;

        const track = document.createElement("div");
        track.className = "probability-track";

        const fill = document.createElement("div");
        fill.className = "probability-fill";
        fill.style.width = `${Math.max(0, Math.min(100, value))}%`;
        track.appendChild(fill);

        const score = document.createElement("span");
        score.className = "probability-value";
        score.textContent = `${Number(value).toFixed(2)}%`;

        row.append(label, track, score);
        container.appendChild(row);
    });
}

predictBtn.addEventListener("click", async () => {
    if (!hasInk) {
        message.textContent = `Draw a ${currentMode === 'alphanumeric' ? 'character' : 'digit'} on the canvas first.`;
        message.classList.add("error");
        return;
    }

    predictBtn.disabled = true;
    predictBtn.textContent = "Analyzing...";
    message.textContent = "The model is analyzing your handwriting.";
    message.classList.remove("error");

    const warmupMessages = [
        "Servers heating up (first prediction takes ~30–35s)...",
        "Loading TensorFlow neural network weights...",
        "Initializing CNN layers for inference...",
        "Almost ready — processing your handwriting..."
    ];
    let msgIndex = 0;
    const statusTimer = setInterval(() => {
        if (msgIndex < warmupMessages.length) {
            message.textContent = warmupMessages[msgIndex++];
        }
    }, 6000);

    try {
        const response = await fetch("/api/predict", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                image: canvas.toDataURL("image/png"),
                mode: currentMode
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Prediction request failed.");
        }

        const charResult = data.character || data.digit;
        document.getElementById("predictedDigit").textContent = charResult;
        document.getElementById("resultLabel").textContent =
            `The model predicts '${charResult}'`;
        document.getElementById("confidenceValue").textContent =
            `${Number(data.confidence).toFixed(2)}%`;
        document.getElementById("confidenceBar").style.width =
            `${Math.max(0, Math.min(100, data.confidence))}%`;

        showProbabilities(data.probabilities, charResult, data.top_classes);
        message.textContent = "Prediction completed successfully.";
    } catch (error) {
        message.textContent = error.message ||
            "Could not connect to the model. Check that Flask is running.";
        message.classList.add("error");
    } finally {
        clearInterval(statusTimer);
        predictBtn.disabled = false;
        predictBtn.innerHTML = `${currentMode === 'alphanumeric' ? 'Recognize character' : 'Recognize digit'} <span aria-hidden='true'> →</span>`;
    }
});

async function loadMetrics(endpoint = "/api/metrics", label = "results/metrics.json") {
    const note = document.getElementById("metricsMessage");

    try {
        const response = await fetch(endpoint);
        const data = await response.json();

        if (!response.ok || data.error) {
            throw new Error(data.error || "Metrics unavailable.");
        }

        const accuracy = data.test_accuracy ?? data.accuracy;
        const f1 = data.macro_f1 ?? data.f1_macro ?? data.f1_score;
        const loss = data.test_loss ?? data.loss;
        const samples = data.test_samples ?? data.test_size;

        document.getElementById("accuracyMetric").textContent =
            accuracy == null ? "N/A" : `${(Number(accuracy) * 100).toFixed(2)}%`;
        document.getElementById("f1Metric").textContent =
            f1 == null ? "N/A" : Number(f1).toFixed(4);
        document.getElementById("lossMetric").textContent =
            loss == null ? "N/A" : Number(loss).toFixed(4);
        document.getElementById("samplesMetric").textContent =
            samples == null ? "N/A" : Number(samples).toLocaleString();

        note.textContent = `Values are loaded from ${label}.`;
    } catch (error) {
        note.textContent = `Could not load evaluation metrics from ${label}.`;
    }
}

paintBackground();
loadMetrics();
