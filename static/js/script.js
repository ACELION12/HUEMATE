function previewImage(event) {
    const file = event.target.files[0];
    const imagePreview = document.getElementById("imagePreview");
    const imagePreviewContainer = document.getElementById("imagePreviewContainer");
    const error = document.getElementById("error");
    const resultContainer = document.getElementById("resultContainer");

    if (!file) {
        showError("No file selected.");
        return;
    }

    if (!file.type.startsWith("image/")) {
        showError("Please upload a valid image file (JPG, PNG, or GIF).");
        return;
    }

    error.classList.add("hidden"); // Hide error message

    // Revoke previous URL if a new image is selected
    if (imagePreview.src && imagePreview.src.startsWith("blob:")) {
        URL.revokeObjectURL(imagePreview.src);
    }

    // Create new object URL for the image
    const objectURL = URL.createObjectURL(file);
    imagePreview.src = objectURL;

    imagePreview.onload = function () {
        URL.revokeObjectURL(objectURL); // Revoke URL once image is loaded
    };

    imagePreviewContainer.classList.remove("hidden"); // Show image preview
    resultContainer.classList.add("hidden"); // Hide previous results
}

// Function to show error messages
function showError(message) {
    const error = document.getElementById("error");
    error.textContent = message;
    error.classList.remove("hidden");

    document.getElementById("imagePreviewContainer").classList.add("hidden");
}

async function analyzeSkinTone() {
    let fileInput = document.getElementById("imageUpload");
    let analyzeButton = document.getElementById("analyzeButton");
    let processingText = document.getElementById("processingText"); // Get processing text

    if (!fileInput.files.length) {
        alert("Please upload an image.");
        return;
    }

    if (!analyzeButton) {
        console.error("Analyze button not found!");
        return;
    }

    analyzeButton.disabled = true; 
    processingText.style.display = "block"; // Show "Processing..."
    document.getElementById("resultContainer").classList.add("hidden");

    let formData = new FormData();
    formData.append("file", fileInput.files[0]);

    try {
        let response = await fetch("/analyze", {
            method: "POST",
            body: formData
        });

        if (!response.ok) {
            throw new Error(`Server error! Status: ${response.status}`);
        }

        let data = await response.json();
        console.log("Response Data:", data);

        document.getElementById("skinTone").innerText = data.skin_tone;
        document.getElementById("confidence").innerText = data.confidence.toFixed(2);
        document.getElementById("undertone").innerText = data.undertone;

        let recommendedColors = document.getElementById("recommendedColors");
        recommendedColors.innerHTML = "";

        if (data.recommended_colors.length > 0) {
            data.recommended_colors.forEach(color => {
                let colorBox = document.createElement("div");
                colorBox.classList.add("color-box");
                colorBox.style.backgroundColor = color;
                colorBox.title = `Click to copy ${color}`;

                colorBox.addEventListener("click", () => {
                    navigator.clipboard.writeText(color);
                    showTooltip(colorBox, "Copied!");
                });

                recommendedColors.appendChild(colorBox);
            });
        } else {
            recommendedColors.innerHTML = "<p>No recommended colors available</p>";
        }

        document.getElementById("resultContainer").classList.remove("hidden");

        // Display evaluation metrics
        const metricsTableBody = document.getElementById("metricsTableBody");
        const evaluationMetrics = document.getElementById("evaluationMetrics");
        metricsTableBody.innerHTML = ""; // Clear previous results

        if (data.evaluation_metrics && data.evaluation_metrics.length > 0) {
            data.evaluation_metrics.forEach(([tone, confidence]) => {
                const row = document.createElement("tr");
                const toneCell = document.createElement("td");
                const confidenceCell = document.createElement("td");

                toneCell.textContent = tone;
                confidenceCell.textContent = confidence.toFixed(4); // Format to 4 decimal places

                row.appendChild(toneCell);
                row.appendChild(confidenceCell);
                metricsTableBody.appendChild(row);
            });
            evaluationMetrics.classList.remove("hidden"); // Show the table
        } else {
            evaluationMetrics.classList.add("hidden"); // Hide if no data
        }

    } catch (error) {
        console.error("Error:", error);
        showError("An error occurred while analyzing. Please try again.");
    } finally {
        analyzeButton.disabled = false; // Re-enable button
        processingText.style.display = "none"; // Hide "Processing..."
    }
}

// Tooltip function for copied colors
function showTooltip(element, text) {
    let tooltip = document.createElement("div");
    tooltip.classList.add("tooltip");
    tooltip.innerText = text;

    document.body.appendChild(tooltip);

    let rect = element.getBoundingClientRect();
    tooltip.style.left = `${rect.left + window.scrollX + rect.width / 2}px`;
    tooltip.style.top = `${rect.top + window.scrollY - 30}px`;

    setTimeout(() => {
        tooltip.remove();
    }, 1000);
}
