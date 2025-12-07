// static/app.js

// Helper: safely get element
function $(id) {
    return document.getElementById(id);
}

// Helper: format bytes to KB/MB string
function formatFileSize(bytes) {
    if (!bytes && bytes !== 0) return "";
    const kb = bytes / 1024;
    if (kb > 1024) {
        return (kb / 1024).toFixed(2) + " MB";
    }
    return kb.toFixed(0) + " KB";
}

// Apply theme (dark / light) + update icons
function applyTheme(theme) {
    const root = document.documentElement;
    const themeToggleBtn = $("theme-toggle");
    if (!themeToggleBtn) return;

    const sunIcon = themeToggleBtn.querySelector(".sun");
    const moonIcon = themeToggleBtn.querySelector(".moon");

    root.setAttribute("data-theme", theme);
    try {
        localStorage.setItem("theme", theme);
    } catch (e) {
        // ignore localStorage errors
    }

    if (sunIcon && moonIcon) {
        if (theme === "light") {
            sunIcon.classList.add("active");
            moonIcon.classList.remove("active");
        } else {
            sunIcon.classList.remove("active");
            moonIcon.classList.add("active");
        }
    }
}

// Initialize everything once DOM is ready
document.addEventListener("DOMContentLoaded", function () {
    // ====== Quality slider label ======
    const qualityInput = $("quality");
    const qualityValue = $("quality-value");

    if (qualityInput && qualityValue) {
        qualityValue.textContent = qualityInput.value;
        qualityInput.addEventListener("input", () => {
            qualityValue.textContent = qualityInput.value;
        });
    }

    // ====== Mode toggle (compress / enhance) ======
    const modeButtons = document.querySelectorAll(".mode-btn");
    const modeHidden = $("mode");
    const modeHint = $("mode-hint");

    if (modeButtons.length && modeHidden && modeHint) {
        modeButtons.forEach((btn) => {
            btn.addEventListener("click", () => {
                modeButtons.forEach((b) => b.classList.remove("active"));
                btn.classList.add("active");

                const mode = btn.getAttribute("data-mode") || "compress";
                modeHidden.value = mode;

                if (mode === "compress") {
                    modeHint.innerHTML =
                        "🔻 <strong>Reduce Size</strong> keeps quality acceptable while making file size much smaller.";
                } else {
                    modeHint.innerHTML =
                        "✨ <strong>Enhance Quality</strong> slightly upscales & sharpens the image, then saves at higher quality.";
                }
            });
        });
    }

    // ====== File input + preview ======
    const fileInput = $("image");
    const preview = $("preview");
    const previewImg = $("preview-img");
    const previewName = $("preview-name");
    const previewSize = $("preview-size");
    const fileInfo = $("file-info");

    if (fileInput && preview && previewImg && previewName && previewSize && fileInfo) {
        fileInput.addEventListener("change", () => {
            const file = fileInput.files && fileInput.files[0];
            if (!file) {
                preview.hidden = true;
                fileInfo.textContent = "JPG, PNG, WebP • up to ~25MB";
                return;
            }

            preview.hidden = false;
            previewName.textContent = file.name;
            previewSize.textContent = formatFileSize(file.size);
            fileInfo.textContent = `Selected: ${file.name}`;

            const reader = new FileReader();
            reader.onload = (e) => {
                previewImg.src = e.target.result;
            };
            reader.readAsDataURL(file);
        });
    }

    // ====== Keep resolution toggle (disable width/height fields) ======
    const keepResCheckbox = $("keep_resolution");
    const maxWidthInput = $("max_width");
    const maxHeightInput = $("max_height");

    function updateResolutionInputsState() {
        if (!keepResCheckbox || !maxWidthInput || !maxHeightInput) return;

        const keep = keepResCheckbox.checked;
        maxWidthInput.disabled = keep;
        maxHeightInput.disabled = keep;

        if (keep) {
            maxWidthInput.classList.add("disabled-input");
            maxHeightInput.classList.add("disabled-input");
        } else {
            maxWidthInput.classList.remove("disabled-input");
            maxHeightInput.classList.remove("disabled-input");
        }
    }

    if (keepResCheckbox && maxWidthInput && maxHeightInput) {
        keepResCheckbox.addEventListener("change", updateResolutionInputsState);
        updateResolutionInputsState(); // initial
    }

    // ====== Theme toggle (dark / light with localStorage) ======
    const themeToggleBtn = $("theme-toggle");
    const root = document.documentElement;

    if (themeToggleBtn && root) {
        let savedTheme = "dark";
        try {
            savedTheme = localStorage.getItem("theme") || "dark";
        } catch (e) {
            savedTheme = "dark";
        }
        applyTheme(savedTheme);

        themeToggleBtn.addEventListener("click", () => {
            const current = root.getAttribute("data-theme") || "dark";
            const next = current === "dark" ? "light" : "dark";
            applyTheme(next);
        });
    }
});
