/**
 * DigitVision AI - Cheque Scanner Client-Side Controller
 * Handles image upload, sample cheque switching, automated field extraction,
 * interactive character inspection, and custom region cropping.
 */

(function () {
    "use strict";

    // Elements
    const fileInput = document.getElementById("chqFileInput");
    const previewImg = document.getElementById("chqPreviewImg");
    const sampleButtons = document.querySelectorAll(".chq-sample-btn");
    const scanStatusText = document.getElementById("chqScanStatus");
    const overallConfBadge = document.getElementById("chqOverallConf");
    const latencyVal = document.getElementById("chqLatencyVal");
    const fieldsContainer = document.getElementById("chqFieldsContainer");
    const validationList = document.getElementById("chqValidationList");
    const charInspectorBox = document.getElementById("chqCharInspectorBox");
    const inspThumb = document.getElementById("chqInspThumb");
    const inspChar = document.getElementById("chqInspChar");
    const inspConf = document.getElementById("chqInspConf");
    const inspCandidates = document.getElementById("chqInspCandidates");

    // State
    let currentImageBase64 = null;
    let currentScanData = null;

    // Load sample cheque
    async function loadSampleCheque(sampleFileName) {
        scanStatusText.textContent = `Loading ${sampleFileName}...`;
        sampleButtons.forEach((b) => b.classList.remove("active"));
        const activeBtn = document.querySelector(`.chq-sample-btn[data-sample="${sampleFileName}"]`);
        if (activeBtn) activeBtn.classList.add("active");

        try {
            const resp = await fetch(`/static/samples/${sampleFileName}`);
            const blob = await resp.blob();
            const reader = new FileReader();
            reader.onload = function (e) {
                currentImageBase64 = e.target.result;
                executeChequeScan(currentImageBase64);
            };
            reader.readAsDataURL(blob);
        } catch (err) {
            scanStatusText.textContent = "Failed to load sample cheque.";
        }
    }

    // Execute scan
    async function executeChequeScan(base64Image) {
        scanStatusText.textContent = "Scanning fields and segmenting characters...";
        previewImg.src = base64Image;

        const t0 = performance.now();
        try {
            const resp = await fetch("/api/cheque/scan", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ image: base64Image }),
            });

            const data = await resp.json();
            const t1 = performance.now();
            latencyVal.textContent = `${Math.round(t1 - t0)} ms`;

            if (!resp.ok || !data.success) {
                throw new Error(data.error || "Cheque scan failed.");
            }

            currentScanData = data;
            // Update preview to annotated image
            previewImg.src = data.annotated_image;
            overallConfBadge.textContent = `${data.overall_confidence}% CONFIDENCE`;
            scanStatusText.textContent = `Scanned ${data.segmented_characters.length} characters across 5 fields.`;

            renderExtractedFields(data.fields, data.segmented_characters);
            renderValidationChecklist(data.validation_flags);

        } catch (err) {
            scanStatusText.textContent = `Error: ${err.message}`;
            overallConfBadge.textContent = "SCAN ERROR";
        }
    }

    // Render extracted fields
    function renderExtractedFields(fields, allChars) {
        fieldsContainer.innerHTML = "";

        const fieldKeys = ["amount_figures", "date", "payee", "account_no", "cheque_no"];

        fieldKeys.forEach((key) => {
            const field = fields[key];
            if (!field) return;

            const card = document.createElement("div");
            card.className = "chq-field-card";

            const head = document.createElement("div");
            head.className = "chq-field-header";
            head.innerHTML = `
                <span class="chq-field-label">${field.label}</span>
                <span class="chq-field-count">${field.chars_count} Chars</span>
            `;

            const val = document.createElement("div");
            val.className = "chq-field-value";
            val.textContent = field.formatted_value || "—";

            // Filter characters for this field
            const charsForField = allChars.filter((c) => c.field === key);
            const strip = document.createElement("div");
            strip.className = "chq-chips-strip";

            charsForField.forEach((chObj) => {
                const chip = document.createElement("div");
                chip.className = "chq-char-chip";
                chip.title = `Char: ${chObj.char} (${chObj.confidence}%)`;
                chip.innerHTML = `
                    <span class="chq-chip-glyph">${chObj.char}</span>
                    <span class="chq-chip-conf">${Math.round(chObj.confidence)}%</span>
                `;

                chip.addEventListener("click", () => {
                    inspectCharacter(chObj);
                });

                strip.appendChild(chip);
            });

            card.append(head, val, strip);
            fieldsContainer.appendChild(card);
        });
    }

    // Character Inspector
    function inspectCharacter(chObj) {
        charInspectorBox.style.display = "flex";
        inspThumb.src = chObj.thumbnail_url;
        inspChar.textContent = `Detected: '${chObj.char}' (${chObj.confidence}%)`;
        inspConf.textContent = `Field: ${chObj.field_label} | Bounding Box: [${chObj.bbox.join(", ")}]`;

        if (chObj.candidates && chObj.candidates.length > 0) {
            inspCandidates.textContent = "Top Candidates: " + chObj.candidates.map((c) => `'${c.char}' (${c.prob}%)`).join(", ");
        } else {
            inspCandidates.textContent = "";
        }
    }

    // Render validation flags
    function renderValidationChecklist(flags) {
        validationList.innerHTML = "";
        (flags || []).forEach((flag) => {
            const row = document.createElement("div");
            row.className = "chq-val-row";
            row.innerHTML = `
                <span><strong>${flag.name}:</strong> ${flag.msg}</span>
                <span class="chq-val-badge ${flag.status}">${flag.status}</span>
            `;
            validationList.appendChild(row);
        });
    }

    // Handle user upload
    fileInput.addEventListener("change", function () {
        if (!this.files || !this.files[0]) return;
        const file = this.files[0];
        const reader = new FileReader();
        reader.onload = function (e) {
            currentImageBase64 = e.target.result;
            sampleButtons.forEach((b) => b.classList.remove("active"));
            executeChequeScan(currentImageBase64);
        };
        reader.readAsDataURL(file);
    });

    // Sample buttons
    sampleButtons.forEach((btn) => {
        btn.addEventListener("click", () => {
            loadSampleCheque(btn.dataset.sample);
        });
    });

    // Auto-load first sample cheque on start
    loadSampleCheque("cheque_sbi.png");

})();
