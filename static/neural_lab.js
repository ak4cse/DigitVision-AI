/**
 * DIGITVISION AI — NEURAL LAB
 * Interactive Intermediate-Activation Visualizer & Simulation Engine
 */

(function () {
    "use strict";

    // --- DOM Elements ---
    const drawingCanvas = document.getElementById("nlDrawingCanvas");
    const drawCtx = drawingCanvas.getContext("2d");
    const canvasGuide = document.getElementById("nlCanvasGuide");
    const clearBtn = document.getElementById("nlClearCanvasBtn");
    const runInferenceBtn = document.getElementById("nlRunInferenceBtn");
    const noticeBar = document.getElementById("nlInputNotice");
    const noticeText = document.getElementById("nlNoticeText");

    // Toggles
    const tabCanvas = document.getElementById("nlTabCanvas");
    const tabTensor = document.getElementById("nlTabTensor");
    const canvasContainer = document.getElementById("nlCanvasContainer");
    const tensorContainer = document.getElementById("nlTensorContainer");
    const pixelGridCanvas = document.getElementById("nlPixelGridCanvas");
    const pixelGridCtx = pixelGridCanvas.getContext("2d");
    const gridCrosshair = document.getElementById("nlGridCrosshair");
    const pixelCoordX = document.getElementById("nlPixelCoordX");
    const pixelCoordY = document.getElementById("nlPixelCoordY");
    const pixelIntensity = document.getElementById("nlPixelIntensity");

    // Telemetry
    const preprocImg = document.getElementById("nlPreprocPreviewImg");
    const statActivePixels = document.getElementById("nlStatActivePixels");
    const statIntensityMean = document.getElementById("nlStatIntensityMean");
    const statLatency = document.getElementById("nlStatLatency");

    // Playback Controls
    const playPauseBtn = document.getElementById("nlPlayPauseBtn");
    const playPauseIcon = document.getElementById("nlPlayPauseIcon");
    const replayBtn = document.getElementById("nlReplayBtn");
    const skipBtn = document.getElementById("nlSkipBtn");
    const resetBtn = document.getElementById("nlResetBtn");
    const speedButtons = document.querySelectorAll(".nl-speed-btn");
    const stageIndicatorText = document.getElementById("nlStageText");

    // Highway & Stages
    const highwayTrack = document.getElementById("nlHighwayTrack");
    const stageCards = document.querySelectorAll(".nl-stage-card");
    const archSteps = document.querySelectorAll(".nl-arch-step");

    // Inspector
    const inspTitle = document.getElementById("nlInspTitle");
    const inspTypeTag = document.getElementById("nlInspTypeTag");
    const inspShape = document.getElementById("nlInspShape");
    const inspParams = document.getElementById("nlInspParams");
    const inspMax = document.getElementById("nlInspMax");
    const inspSparsity = document.getElementById("nlInspSparsity");
    const inspDetailContainer = document.getElementById("nlInspDetailContainer");

    // Decision Area
    const predictedDigitEl = document.getElementById("nlPredictedDigit");
    const confidencePctEl = document.getElementById("nlConfidencePct");
    const confidenceFillEl = document.getElementById("nlConfidenceFill");
    const confidenceNoteEl = document.getElementById("nlConfidenceNote");
    const winnerBadge = document.getElementById("nlWinnerBadge");
    const probsListEl = document.getElementById("nlProbsList");

    // --- State Variables ---
    let isDrawing = false;
    let hasInk = false;
    let currentInferenceData = null; // Cached inspection payload for replay
    let simTimer = null;
    let isSimPlaying = false;
    let isSimPaused = false;
    let currentSimStep = 0;
    let simSpeedMultiplier = 1.0;
    let activeInspectedStage = "input";
    let activeChannelIndex = 0;

    const STAGE_SEQUENCE = [
        "input",
        "conv1",
        "pool1",
        "conv2",
        "pool2",
        "flatten",
        "dense",
        "softmax",
        "decision"
    ];

    const BASE_STEP_DURATIONS = {
        input: 600,
        conv1: 1000,
        pool1: 800,
        conv2: 1000,
        pool2: 800,
        flatten: 700,
        dense: 800,
        softmax: 600,
        decision: 500
    };

    // --- Canvas Drawing Management ---
    function initDrawingCanvas() {
        drawCtx.fillStyle = "#000000";
        drawCtx.fillRect(0, 0, drawingCanvas.width, drawingCanvas.height);
        drawCtx.lineCap = "round";
        drawCtx.lineJoin = "round";
        drawCtx.strokeStyle = "#ffffff";
        drawCtx.lineWidth = 18;
    }

    function resetDrawingCanvas() {
        drawCtx.fillRect(0, 0, drawingCanvas.width, drawingCanvas.height);
        hasInk = false;
        canvasGuide.classList.remove("hidden");
        setNotice("Draw any single digit in the center reticle.", false);
    }

    function getCanvasCoordinates(event) {
        const rect = drawingCanvas.getBoundingClientRect();
        return {
            x: ((event.clientX - rect.left) / rect.width) * drawingCanvas.width,
            y: ((event.clientY - rect.top) / rect.height) * drawingCanvas.height
        };
    }

    drawingCanvas.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        isDrawing = true;
        hasInk = true;
        canvasGuide.classList.add("hidden");
        drawingCanvas.setPointerCapture(e.pointerId);

        const pos = getCanvasCoordinates(e);
        drawCtx.beginPath();
        drawCtx.moveTo(pos.x, pos.y);
        drawCtx.lineTo(pos.x + 0.1, pos.y + 0.1);
        drawCtx.stroke();
    });

    drawingCanvas.addEventListener("pointermove", (e) => {
        if (!isDrawing) return;
        e.preventDefault();
        const pos = getCanvasCoordinates(e);
        drawCtx.lineTo(pos.x, pos.y);
        drawCtx.stroke();
    });

    function stopDrawing() {
        if (isDrawing) {
            isDrawing = false;
            drawCtx.beginPath();
        }
    }

    drawingCanvas.addEventListener("pointerup", stopDrawing);
    drawingCanvas.addEventListener("pointercancel", stopDrawing);
    drawingCanvas.addEventListener("lostpointercapture", stopDrawing);

    clearBtn.addEventListener("click", () => {
        resetDrawingCanvas();
        resetSimulationState(true);
    });

    // --- Input View Mode Toggles (Canvas vs. 28x28 Grid) ---
    tabCanvas.addEventListener("click", () => {
        tabCanvas.classList.add("active");
        tabCanvas.setAttribute("aria-selected", "true");
        tabTensor.classList.remove("active");
        tabTensor.setAttribute("aria-selected", "false");
        canvasContainer.classList.remove("nl-hidden");
        tensorContainer.classList.add("nl-hidden");
    });

    tabTensor.addEventListener("click", () => {
        tabTensor.classList.add("active");
        tabTensor.setAttribute("aria-selected", "true");
        tabCanvas.classList.remove("active");
        tabCanvas.setAttribute("aria-selected", "false");
        tensorContainer.classList.remove("nl-hidden");
        canvasContainer.classList.add("nl-hidden");
        renderPixelGrid();
    });

    // --- Magnified 28x28 Pixel Grid Inspector ---
    function renderPixelGrid() {
        pixelGridCtx.fillStyle = "#000000";
        pixelGridCtx.fillRect(0, 0, pixelGridCanvas.width, pixelGridCanvas.height);

        if (!currentInferenceData || !currentInferenceData.stages.input.grid) {
            pixelGridCtx.fillStyle = "#334155";
            pixelGridCtx.font = "12px monospace";
            pixelGridCtx.textAlign = "center";
            pixelGridCtx.fillText("Run inference to populate 28x28 matrix", pixelGridCanvas.width / 2, pixelGridCanvas.height / 2);
            return;
        }

        const grid = currentInferenceData.stages.input.grid;
        const cellW = pixelGridCanvas.width / 28;
        const cellH = pixelGridCanvas.height / 28;

        for (let r = 0; r < 28; r++) {
            for (let c = 0; c < 28; c++) {
                const val = grid[r][c];
                const gray = Math.round(val * 255);
                pixelGridCtx.fillStyle = `rgb(${gray}, ${gray}, ${gray})`;
                pixelGridCtx.fillRect(c * cellW, r * cellH, cellW, cellH);

                // Grid lines
                pixelGridCtx.strokeStyle = "rgba(45, 62, 117, 0.25)";
                pixelGridCtx.strokeRect(c * cellW, r * cellH, cellW, cellH);
            }
        }
    }

    pixelGridCanvas.addEventListener("pointermove", (e) => {
        if (!currentInferenceData || !currentInferenceData.stages.input.grid) return;
        const rect = pixelGridCanvas.getBoundingClientRect();
        const mouseX = e.clientX - rect.left;
        const mouseY = e.clientY - rect.top;

        const cellW = rect.width / 28;
        const cellH = rect.height / 28;

        const col = Math.floor(mouseX / cellW);
        const row = Math.floor(mouseY / cellH);

        if (col >= 0 && col < 28 && row >= 0 && row < 28) {
            gridCrosshair.style.display = "block";
            gridCrosshair.style.left = `${col * cellW}px`;
            gridCrosshair.style.top = `${row * cellH}px`;
            gridCrosshair.style.width = `${cellW}px`;
            gridCrosshair.style.height = `${cellH}px`;

            const val = currentInferenceData.stages.input.grid[row][col];
            pixelCoordX.textContent = col;
            pixelCoordY.textContent = row;
            pixelIntensity.textContent = Number(val).toFixed(4);
        }
    });

    pixelGridCanvas.addEventListener("pointerleave", () => {
        gridCrosshair.style.display = "none";
        pixelCoordX.textContent = "—";
        pixelCoordY.textContent = "—";
        pixelIntensity.textContent = "—";
    });

    // --- Notice Bar Helper ---
    function setNotice(message, isError) {
        noticeText.textContent = message;
        if (isError) {
            noticeBar.classList.add("nl-error");
        } else {
            noticeBar.classList.remove("nl-error");
        }
    }

    // --- Probability Bars Renderer ---
    function renderProbabilityBars(probabilities, winnerDigit) {
        probsListEl.innerHTML = "";
        probabilities.forEach((prob, digit) => {
            const row = document.createElement("div");
            row.className = "nl-prob-row" + (digit === winnerDigit ? " top" : "");

            const digitSpan = document.createElement("span");
            digitSpan.className = "nl-prob-digit";
            digitSpan.textContent = digit;

            const track = document.createElement("div");
            track.className = "nl-prob-track";

            const bar = document.createElement("div");
            bar.className = "nl-prob-bar";
            bar.style.width = `${Math.max(0, Math.min(100, prob))}%`;
            track.appendChild(bar);

            const valSpan = document.createElement("span");
            valSpan.className = "nl-prob-val";
            valSpan.textContent = `${Number(prob).toFixed(1)}%`;

            row.append(digitSpan, track, valSpan);
            probsListEl.appendChild(row);
        });
    }

    // --- Run Inference Action ---
    runInferenceBtn.addEventListener("click", async () => {
        if (!hasInk) {
            setNotice("Draw a digit before running inference.", true);
            return;
        }

        runInferenceBtn.disabled = true;
        setNotice("Processing drawing and computing intermediate activations...", false);
        stageIndicatorText.textContent = "Computing neural activations...";

        try {
            const imageData = drawingCanvas.toDataURL("image/png");
            const response = await fetch("/api/inspect", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ image: imageData })
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.error || "Neural activation inspection failed.");
            }

            // Cache data
            currentInferenceData = data;

            // Update telemetry
            statLatency.textContent = `${data.inference_time_ms} ms`;
            statActivePixels.textContent = data.stages.input.stats.active_pixels;
            statIntensityMean.textContent = Number(data.stages.input.stats.mean).toFixed(3);
            preprocImg.src = data.stages.input.preview_url;

            // Render 28x28 input stage canvas
            draw28x28InputCanvas(data.stages.input.grid);

            // Enable playback controls
            playPauseBtn.disabled = false;
            replayBtn.disabled = false;
            skipBtn.disabled = false;

            // Auto-switch to tensor grid preview if selected
            if (tabTensor.classList.contains("active")) {
                renderPixelGrid();
            }

            setNotice(`Inference completed in ${data.inference_time_ms} ms. Visualizing signal propagation...`, false);

            // Start simulation timeline
            startSimulation();

        } catch (err) {
            setNotice(err.message || "Failed to contact neural engine.", true);
            stageIndicatorText.textContent = "Inference Error";
        } finally {
            runInferenceBtn.disabled = false;
        }
    });

    function draw28x28InputCanvas(grid) {
        const stageCanvas = document.getElementById("nlStageCanvas_input");
        const ctx = stageCanvas.getContext("2d");
        const cellW = stageCanvas.width / 28;
        const cellH = stageCanvas.height / 28;

        for (let r = 0; r < 28; r++) {
            for (let c = 0; c < 28; c++) {
                const gray = Math.round(grid[r][c] * 255);
                ctx.fillStyle = `rgb(${gray}, ${gray}, ${gray})`;
                ctx.fillRect(c * cellW, r * cellH, cellW, cellH);
            }
        }
    }

    // --- Simulation Timeline Engine ---
    function startSimulation() {
        stopSimulationTimer();
        clearStageVisualState();
        currentSimStep = 0;
        isSimPlaying = true;
        isSimPaused = false;
        playPauseIcon.textContent = "⏸";

        executeNextSimStep();
    }

    function executeNextSimStep() {
        if (!isSimPlaying || isSimPaused) return;

        if (currentSimStep >= STAGE_SEQUENCE.length) {
            // Simulation finished
            isSimPlaying = false;
            stageIndicatorText.textContent = "Inference Complete";
            playPauseIcon.textContent = "▶";
            return;
        }

        const stageName = STAGE_SEQUENCE[currentSimStep];
        activateStage(stageName);

        const duration = (BASE_STEP_DURATIONS[stageName] || 600) / simSpeedMultiplier;

        simTimer = setTimeout(() => {
            currentSimStep++;
            executeNextSimStep();
        }, duration);
    }

    function stopSimulationTimer() {
        if (simTimer) {
            clearTimeout(simTimer);
            simTimer = null;
        }
    }

    function clearStageVisualState() {
        stageCards.forEach((c) => {
            c.classList.remove("nl-active-sim", "nl-selected-insp");
        });
        document.querySelectorAll(".nl-flow-node").forEach((n) => n.classList.remove("active"));
        document.querySelectorAll(".nl-stage-scanline").forEach((s) => s.classList.remove("scanning"));
        archSteps.forEach((s) => s.classList.remove("active"));
    }

    function activateStage(stageName) {
        clearStageVisualState();

        // Highlight ribbon in command bar
        const ribbonStep = document.querySelector(`.nl-arch-step[data-target-stage="${stageName}"]`);
        if (ribbonStep) ribbonStep.classList.add("active");

        // Highway indicator
        stageIndicatorText.textContent = `Propagating: ${stageName.toUpperCase()}`;

        // Stage Card
        const card = document.getElementById(`stageCard_${stageName}`);
        if (card) {
            card.classList.add("nl-active-sim");
            // Auto scroll highway track to keep active card in view smoothly
            card.scrollIntoView({ behavior: "smooth", inline: "center", block: "nearest" });
        }

        // Render stage-specific graphics
        if (!currentInferenceData) return;
        const stages = currentInferenceData.stages;

        switch (stageName) {
            case "input":
                inspectLayer("input");
                break;

            case "conv1":
                document.getElementById("node_c1")?.classList.add("active");
                document.getElementById("scan_conv1")?.classList.add("scanning");
                renderFeatureTiles("grid_conv1", stages.conv1.channels, 26);
                inspectLayer("conv1");
                break;

            case "pool1":
                document.getElementById("node_p1")?.classList.add("active");
                renderFeatureTiles("grid_pool1", stages.pool1.channels, 13);
                inspectLayer("pool1");
                break;

            case "conv2":
                document.getElementById("node_c2")?.classList.add("active");
                document.getElementById("scan_conv2")?.classList.add("scanning");
                renderFeatureTiles("grid_conv2", stages.conv2.channels, 11);
                inspectLayer("conv2");
                break;

            case "pool2":
                document.getElementById("node_p2")?.classList.add("active");
                renderFeatureTiles("grid_pool2", stages.pool2.channels, 5);
                inspectLayer("pool2");
                break;

            case "flatten":
                document.getElementById("node_flat")?.classList.add("active");
                renderFlattenStrip(stages.flatten.sampled_bins);
                inspectLayer("flatten");
                break;

            case "dense":
                document.getElementById("node_dense")?.classList.add("active");
                renderDenseNeurons(stages.dense.display_activations);
                inspectLayer("dense");
                break;

            case "softmax":
                document.getElementById("node_soft")?.classList.add("active");
                renderSoftmaxMini(stages.softmax.probabilities, stages.softmax.predicted_digit);
                inspectLayer("softmax");
                break;

            case "decision":
                revealFinalDecision(currentInferenceData);
                break;
        }
    }

    // --- Feature Tile Matrix Renderer (Conv & Pool) ---
    function renderFeatureTiles(containerId, channels, spatialDim) {
        const container = document.getElementById(containerId);
        if (!container) return;
        container.innerHTML = "";

        channels.slice(0, 16).forEach((ch) => {
            const tileCanvas = document.createElement("canvas");
            tileCanvas.className = "nl-feature-tile-canvas";
            tileCanvas.width = spatialDim;
            tileCanvas.height = spatialDim;
            tileCanvas.title = `Channel ${ch.channel_index} | Energy: ${ch.stats.energy}`;

            const ctx = tileCanvas.getContext("2d");
            const imgData = ctx.createImageData(spatialDim, spatialDim);

            // Render display_values (0-255)
            for (let r = 0; r < spatialDim; r++) {
                for (let c = 0; c < spatialDim; c++) {
                    const idx = (r * spatialDim + c) * 4;
                    const val = ch.display_values[r][c];
                    // Cyan-tinted scientific heatmap
                    imgData.data[idx] = Math.round(val * 0.1);     // R
                    imgData.data[idx + 1] = Math.round(val * 0.85); // G
                    imgData.data[idx + 2] = val;                   // B
                    imgData.data[idx + 3] = 255;                   // Alpha
                }
            }
            ctx.putImageData(imgData, 0, 0);

            // Clicking any tile selects that channel in inspection panel
            tileCanvas.addEventListener("click", (e) => {
                e.stopPropagation();
                activeChannelIndex = ch.channel_index;
                inspectLayer(containerId.includes("conv1") ? "conv1" : (containerId.includes("pool1") ? "pool1" : (containerId.includes("conv2") ? "conv2" : "pool2")));
            });

            container.appendChild(tileCanvas);
        });
    }

    // --- Flatten Strip Renderer ---
    function renderFlattenStrip(bins) {
        const container = document.getElementById("flattenBinsStrip");
        if (!container) return;
        container.innerHTML = "";

        const maxVal = Math.max(...bins, 0.001);

        bins.forEach((b) => {
            const cell = document.createElement("div");
            cell.className = "nl-bin-cell";
            const norm = Math.min(1, b / maxVal);
            cell.style.background = `rgba(0, 240, 255, ${0.1 + norm * 0.9})`;
            container.appendChild(cell);
        });
    }

    // --- Dense Layer Neurons Renderer ---
    function renderDenseNeurons(activations) {
        const matrix = document.getElementById("denseNodesMatrix");
        if (!matrix) return;
        matrix.innerHTML = "";

        activations.forEach((act, idx) => {
            const dot = document.createElement("div");
            dot.className = "nl-neuron-dot";
            dot.title = `Neuron ${idx}: ${(act * 100).toFixed(1)}%`;

            if (act > 0.05) {
                dot.classList.add("nl-firing");
                dot.style.background = `rgba(0, 240, 255, ${0.2 + act * 0.8})`;
                dot.style.boxShadow = `0 0 ${Math.round(act * 8)}px var(--nl-cyan)`;
            } else {
                dot.style.background = "#111827";
            }
            matrix.appendChild(dot);
        });
    }

    // --- Softmax Mini Renderer ---
    function renderSoftmaxMini(probabilities, winnerDigit) {
        const list = document.getElementById("softmaxNodesList");
        if (!list) return;
        list.innerHTML = "";

        probabilities.forEach((p, d) => {
            const row = document.createElement("div");
            row.className = "nl-softmax-mini-row" + (d === winnerDigit ? " winner" : "");
            row.innerHTML = `<span>D${d}</span><span>${Number(p).toFixed(1)}%</span>`;
            list.appendChild(row);
        });
    }

    // --- Reveal Final Decision ---
    function revealFinalDecision(data) {
        const digit = data.digit;
        const confidence = data.confidence;

        predictedDigitEl.textContent = digit;
        confidencePctEl.textContent = `${confidence.toFixed(2)}%`;
        confidenceFillEl.style.width = `${Math.max(0, Math.min(100, confidence))}%`;
        winnerBadge.textContent = `CLASS ${digit} · ${confidence.toFixed(1)}%`;

        let note = "Clean classification with high confidence.";
        if (confidence < 70) {
            note = "Moderate confidence; stroke ambiguous or stylistically distinct.";
        }
        confidenceNoteEl.textContent = note;

        renderProbabilityBars(data.probabilities, digit);
        stageIndicatorText.textContent = `Predicted Digit: ${digit} (${confidence.toFixed(1)}%)`;
    }

    // --- Live Layer Inspection Panel ---
    function inspectLayer(stageKey) {
        if (!currentInferenceData) return;
        activeInspectedStage = stageKey;

        // Visual selection indicator on cards
        stageCards.forEach((c) => {
            if (c.dataset.stage === stageKey) {
                c.classList.add("nl-selected-insp");
            } else {
                c.classList.remove("nl-selected-insp");
            }
        });

        const stage = currentInferenceData.stages[stageKey];
        if (!stage) return;

        inspTitle.textContent = stage.display_title || stage.name;
        inspTypeTag.textContent = stage.type;
        inspShape.textContent = `[${stage.shape ? stage.shape.join(", ") : "—"}]`;

        if (stage.layer_stats) {
            inspMax.textContent = stage.layer_stats.max;
            inspSparsity.textContent = `${stage.layer_stats.sparsity_pct}%`;
        } else if (stage.stats) {
            inspMax.textContent = stage.stats.max;
            inspSparsity.textContent = `${stage.stats.sparsity_pct ?? (100 - (stage.stats.active_count ? (stage.stats.active_count/64*100) : 0)).toFixed(1)}%`;
        } else {
            inspMax.textContent = "—";
            inspSparsity.textContent = "—";
        }

        // Params count
        const paramsMap = {
            input: 0,
            conv1: 320,
            pool1: 0,
            conv2: 18496,
            pool2: 0,
            flatten: 0,
            dense: 102464,
            dropout: 0,
            softmax: 650
        };
        inspParams.textContent = (paramsMap[stageKey] ?? 0).toLocaleString();

        // Render Detail View
        renderInspectionDetails(stageKey, stage);
    }

    function renderInspectionDetails(stageKey, stage) {
        inspDetailContainer.innerHTML = "";

        if (stageKey === "conv1" || stageKey === "pool1" || stageKey === "conv2" || stageKey === "pool2") {
            renderConvPoolInspector(stage);
        } else if (stageKey === "flatten") {
            renderFlattenInspector(stage);
        } else if (stageKey === "dense") {
            renderDenseInspector(stage);
        } else if (stageKey === "softmax") {
            renderSoftmaxInspector(stage);
        } else if (stageKey === "input") {
            renderInputInspector(stage);
        }
    }

    function renderConvPoolInspector(stage) {
        const wrap = document.createElement("div");
        wrap.className = "nl-channel-magnifier-view";

        // Tab strip for 16 channels
        const tabs = document.createElement("div");
        tabs.className = "nl-channel-tabs";

        const channels = stage.channels;
        let selectedCh = channels.find(c => c.channel_index === activeChannelIndex) || channels[0];
        activeChannelIndex = selectedCh.channel_index;

        channels.forEach((ch) => {
            const btn = document.createElement("button");
            btn.className = "nl-ch-tab-btn" + (ch.channel_index === activeChannelIndex ? " active" : "");
            btn.textContent = `Ch ${ch.channel_index}`;
            btn.addEventListener("click", () => {
                activeChannelIndex = ch.channel_index;
                renderConvPoolInspector(stage);
            });
            tabs.appendChild(btn);
        });

        wrap.appendChild(tabs);

        // Magnified view of chosen channel
        const magRow = document.createElement("div");
        magRow.className = "nl-mag-row";

        const canvasWrap = document.createElement("div");
        canvasWrap.className = "nl-mag-canvas-wrap";

        const magCanvas = document.createElement("canvas");
        magCanvas.id = "nlMagCanvas";
        const dim = stage.spatial[0];
        magCanvas.width = dim;
        magCanvas.height = dim;
        canvasWrap.appendChild(magCanvas);

        const ctx = magCanvas.getContext("2d");
        const imgData = ctx.createImageData(dim, dim);
        for (let r = 0; r < dim; r++) {
            for (let c = 0; c < dim; c++) {
                const idx = (r * dim + c) * 4;
                const val = selectedCh.display_values[r][c];
                imgData.data[idx] = Math.round(val * 0.1);
                imgData.data[idx + 1] = Math.round(val * 0.85);
                imgData.data[idx + 2] = val;
                imgData.data[idx + 3] = 255;
            }
        }
        ctx.putImageData(imgData, 0, 0);

        const readout = document.createElement("div");
        readout.className = "nl-mag-readout";
        readout.innerHTML = `
            <div>Channel Index: <strong>#${selectedCh.channel_index}</strong></div>
            <div>Spatial Dim: <strong>${dim} × ${dim}</strong></div>
            <div>Raw Max: <strong class="nl-cyan-text">${selectedCh.stats.max}</strong></div>
            <div>Raw Mean: <strong>${selectedCh.stats.mean}</strong></div>
            <div>L2 Energy: <strong>${selectedCh.stats.energy}</strong></div>
            <div>Selection: <em>${stage.selection_method}</em></div>
        `;

        magRow.append(canvasWrap, readout);
        wrap.appendChild(magRow);
        inspDetailContainer.appendChild(wrap);
    }

    function renderFlattenInspector(stage) {
        const wrap = document.createElement("div");
        wrap.style.display = "flex";
        wrap.style.flexDirection = "column";
        wrap.style.gap = "8px";

        wrap.innerHTML = `
            <div style="font-size:11px; font-family:monospace; color:var(--nl-text-muted);">
                Total 1D Latents: <strong>${stage.total_units}</strong><br>
                Vector L2 Norm: <strong>${stage.stats.l2_norm}</strong><br>
                Sparsity: <strong>${stage.stats.sparsity_pct}% inactive (ReLU)</strong>
            </div>
            <div style="font-size:10px; font-weight:700; color:var(--nl-cyan); margin-top:4px;">TOP ACTIVE LATENTS:</div>
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:4px; font-family:monospace; font-size:10px;">
                ${stage.top_active.slice(0, 10).map(item => `
                    <div style="background:rgba(12,20,50,0.7); padding:2px 6px; border-radius:3px;">
                        #${item.index}: <span style="color:var(--nl-cyan);">${item.value}</span>
                    </div>
                `).join("")}
            </div>
        `;
        inspDetailContainer.appendChild(wrap);
    }

    function renderDenseInspector(stage) {
        const wrap = document.createElement("div");
        wrap.style.display = "flex";
        wrap.style.flexDirection = "column";
        wrap.style.gap = "8px";

        wrap.innerHTML = `
            <div style="font-size:11px; font-family:monospace; color:var(--nl-text-muted);">
                Fully Connected Units: <strong>${stage.units}</strong><br>
                Active Neurons (>0): <strong>${stage.stats.active_count} / 64</strong><br>
                Layer Sparsity: <strong>${stage.stats.sparsity_pct}%</strong>
            </div>
            <div style="font-size:10px; font-weight:700; color:var(--nl-cyan); margin-top:4px;">HIGHEST FIRING NEURONS:</div>
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:4px; font-family:monospace; font-size:10px;">
                ${stage.top_neurons.map(item => `
                    <div style="background:rgba(12,20,50,0.7); padding:2px 6px; border-radius:3px;">
                        Neuron #${item.neuron_index}: <span style="color:var(--nl-cyan);">${item.raw_value}</span>
                    </div>
                `).join("")}
            </div>
        `;
        inspDetailContainer.appendChild(wrap);
    }

    function renderSoftmaxInspector(stage) {
        const wrap = document.createElement("div");
        wrap.style.display = "flex";
        wrap.style.flexDirection = "column";
        wrap.style.gap = "6px";
        wrap.innerHTML = `
            <div style="font-size:11px; font-family:monospace; color:var(--nl-text-muted);">
                Softmax Units: <strong>10</strong><br>
                Sum of Probabilities: <strong>${stage.probabilities_raw.reduce((a,b)=>a+b, 0).toFixed(4)}</strong><br>
                Winner: <strong class="nl-cyan-text">Digit ${stage.predicted_digit} (${stage.confidence}%)</strong>
            </div>
        `;
        inspDetailContainer.appendChild(wrap);
    }

    function renderInputInspector(stage) {
        const wrap = document.createElement("div");
        wrap.style.fontSize = "11px";
        wrap.style.fontFamily = "monospace";
        wrap.style.color = "var(--nl-text-muted)";
        wrap.innerHTML = `
            <div>Spatial: <strong>28 × 28 (784 pixels)</strong></div>
            <div>Active Pixels: <strong>${stage.stats.active_pixels}</strong></div>
            <div>Pixel Intensity Range: <strong>${stage.stats.min} – ${stage.stats.max}</strong></div>
            <div>Average Intensity: <strong>${stage.stats.mean}</strong></div>
        `;
        inspDetailContainer.appendChild(wrap);
    }

    // --- Interactive Highway Stage Clicking ---
    stageCards.forEach((card) => {
        card.addEventListener("click", () => {
            const stage = card.dataset.stage;
            if (stage && currentInferenceData) {
                inspectLayer(stage);
            }
        });
    });

    archSteps.forEach((step) => {
        step.addEventListener("click", () => {
            const stage = step.dataset.targetStage;
            if (stage && currentInferenceData) {
                inspectLayer(stage);
            }
        });
    });

    // --- Playback Controls Handlers ---
    playPauseBtn.addEventListener("click", () => {
        if (!currentInferenceData) return;
        if (isSimPlaying && !isSimPaused) {
            // Pause
            isSimPaused = true;
            stopSimulationTimer();
            playPauseIcon.textContent = "▶";
            stageIndicatorText.textContent = "Simulation Paused";
        } else {
            // Resume
            isSimPaused = false;
            isSimPlaying = true;
            playPauseIcon.textContent = "⏸";
            executeNextSimStep();
        }
    });

    replayBtn.addEventListener("click", () => {
        if (!currentInferenceData) return;
        startSimulation();
    });

    skipBtn.addEventListener("click", () => {
        if (!currentInferenceData) return;
        stopSimulationTimer();
        isSimPlaying = false;
        isSimPaused = false;
        playPauseIcon.textContent = "▶";

        // Render all layers immediately
        const stages = currentInferenceData.stages;
        renderFeatureTiles("grid_conv1", stages.conv1.channels, 26);
        renderFeatureTiles("grid_pool1", stages.pool1.channels, 13);
        renderFeatureTiles("grid_conv2", stages.conv2.channels, 11);
        renderFeatureTiles("grid_pool2", stages.pool2.channels, 5);
        renderFlattenStrip(stages.flatten.sampled_bins);
        renderDenseNeurons(stages.dense.display_activations);
        renderSoftmaxMini(stages.softmax.probabilities, stages.softmax.predicted_digit);
        revealFinalDecision(currentInferenceData);
        inspectLayer("softmax");
    });

    resetBtn.addEventListener("click", () => {
        resetDrawingCanvas();
        resetSimulationState(true);
    });

    function resetSimulationState(clearData) {
        stopSimulationTimer();
        isSimPlaying = false;
        isSimPaused = false;
        currentSimStep = 0;
        playPauseIcon.textContent = "⏸";
        playPauseBtn.disabled = true;
        replayBtn.disabled = true;
        skipBtn.disabled = true;

        clearStageVisualState();

        if (clearData) {
            currentInferenceData = null;
            predictedDigitEl.textContent = "—";
            confidencePctEl.textContent = "—";
            confidenceFillEl.style.width = "0%";
            confidenceNoteEl.textContent = "Draw a digit and initiate inference.";
            winnerBadge.textContent = "SOFTMAX";
            probsListEl.innerHTML = "";
            statLatency.textContent = "—";
            statActivePixels.textContent = "—";
            statIntensityMean.textContent = "—";
            preprocImg.src = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='28' height='28'%3E%3Crect width='28' height='28' fill='%23050814'/%3E%3C/svg%3E";
            stageIndicatorText.textContent = "Awaiting inference...";
            inspDetailContainer.innerHTML = '<div class="nl-empty-insp-msg">Run inference or select a layer along the highway to view full intermediate tensors.</div>';
            inspTitle.textContent = "Layer Inspector";
            inspTypeTag.textContent = "Standby";
            inspShape.textContent = "—";
            inspParams.textContent = "—";
            inspMax.textContent = "—";
            inspSparsity.textContent = "—";

            // Clear canvases in stages
            const inCtx = document.getElementById("nlStageCanvas_input")?.getContext("2d");
            if (inCtx) inCtx.clearRect(0, 0, 84, 84);
            document.getElementById("grid_conv1").innerHTML = "";
            document.getElementById("grid_pool1").innerHTML = "";
            document.getElementById("grid_conv2").innerHTML = "";
            document.getElementById("grid_pool2").innerHTML = "";
            document.getElementById("flattenBinsStrip").innerHTML = "";
            document.getElementById("denseNodesMatrix").innerHTML = "";
            document.getElementById("softmaxNodesList").innerHTML = "";
        }
    }

    // Speed Controls
    speedButtons.forEach((btn) => {
        btn.addEventListener("click", () => {
            speedButtons.forEach((b) => b.classList.remove("active"));
            btn.classList.add("active");
            simSpeedMultiplier = parseFloat(btn.dataset.speed) || 1.0;
        });
    });

    // Keyboard Shortcuts
    window.addEventListener("keydown", (e) => {
        if (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA") return;
        if (e.code === "Space") {
            e.preventDefault();
            playPauseBtn.click();
        } else if (e.code === "KeyR") {
            e.preventDefault();
            replayBtn.click();
        } else if (e.code === "KeyC") {
            e.preventDefault();
            clearBtn.click();
        } else if (e.code === "Enter") {
            e.preventDefault();
            runInferenceBtn.click();
        }
    });

    // Initial setup
    initDrawingCanvas();

})();
