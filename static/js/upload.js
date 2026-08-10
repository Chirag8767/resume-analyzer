document.addEventListener("DOMContentLoaded", () => {
    const dropzone = document.getElementById("dropzone");
    const input = document.getElementById("resume-input");
    const filenameDisplay = document.getElementById("filename-display");
    const submitBtn = document.getElementById("submit-btn");

    if (!dropzone || !input) return;

    function showFile(file) {
        if (!file) return;
        filenameDisplay.textContent = `Selected: ${file.name}`;
        submitBtn.disabled = false;
    }

    input.addEventListener("change", () => showFile(input.files[0]));

    ["dragenter", "dragover"].forEach(evt => {
        dropzone.addEventListener(evt, (e) => {
            e.preventDefault();
            dropzone.classList.add("dragover");
        });
    });

    ["dragleave", "drop"].forEach(evt => {
        dropzone.addEventListener(evt, (e) => {
            e.preventDefault();
            dropzone.classList.remove("dragover");
        });
    });

    dropzone.addEventListener("drop", (e) => {
        const file = e.dataTransfer.files[0];
        if (file) {
            input.files = e.dataTransfer.files;
            showFile(file);
        }
    });
});
