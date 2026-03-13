document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const processBtn = document.getElementById('btn-process');
    const fileInfo = document.getElementById('file-info');
    const filenameDisplay = document.getElementById('filename-display');

    let currentFilename = null;
    let currentUpgradedData = null;

    // Drag & Drop
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        handleFiles(e.dataTransfer.files);
    });

    dropZone.addEventListener('click', () => {
        // Only click input if not clicking buttons inside
        // Helper handled in HTML onclick
    });

    fileInput.addEventListener('change', (e) => {
        handleFiles(e.target.files);
    });

    function handleFiles(files) {
        if (files.length > 0) {
            const file = files[0];
            uploadFile(file);
        }
    }

    function uploadFile(file) {
        const formData = new FormData();
        formData.append('file', file);

        fetch('/upload', {
            method: 'POST',
            body: formData
        })
            .then(response => response.json())
            .then(data => {
                if (data.filename) {
                    currentFilename = data.filename;
                    showFileInfo(data.filename);
                    processBtn.disabled = false;
                } else {
                    alert('Upload failed: ' + (data.error || 'Unknown error'));
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Upload error.');
            });
    }

    function showFileInfo(name) {
        dropZone.classList.add('d-none');
        fileInfo.classList.remove('d-none');
        filenameDisplay.textContent = name;
    }

    window.resetUpload = function () {
        currentFilename = null;
        fileInfo.classList.add('d-none');
        dropZone.classList.remove('d-none');
        processBtn.disabled = true;
        fileInput.value = '';
    }

    // Process Resume
    processBtn.addEventListener('click', () => {
        if (!currentFilename) return;

        // UI Transition
        document.getElementById('step-upload').classList.add('d-none');
        document.getElementById('step-processing').classList.remove('d-none');

        // Progress Bar Simulation
        const progressBar = document.querySelector('.progress-bar');
        const statusText = document.getElementById('processing-status');
        let width = 0;
        const interval = setInterval(() => {
            width += 5;
            progressBar.style.width = width + '%';

            if (width === 30) statusText.textContent = "Extracting key achievements...";
            if (width === 60) statusText.textContent = "Applying premium formatting...";
            if (width === 80) statusText.textContent = "Calculating global rating...";

            if (width >= 100) {
                clearInterval(interval);
            }
        }, 100);

        // API Call
        fetch('/process', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ filename: currentFilename })
        })
            .then(response => {
                if (!response.ok) {
                    return response.json().then(err => { throw new Error(err.error || 'Processing error'); });
                }
                return response.json();
            })
            .then(data => {
                // Wait for animation to finish
                setTimeout(() => {
                    showResults(data);
                }, 2500);
            })
            .catch(error => {
                console.error('Error:', error);
                alert(error.message);
                location.reload();
            });
    });

    function showResults(data) {
        document.getElementById('step-processing').classList.add('d-none');
        document.getElementById('step-results').classList.remove('d-none');

        currentUpgradedData = data.upgraded_data;

        // Update Ratings
        document.getElementById('current-score').textContent = data.rating.original.score;
        document.getElementById('new-score').textContent = data.rating.upgraded.score;

        updateStars('current-stars', data.rating.original.score);
        updateStars('new-stars', data.rating.upgraded.score);

        // Update Save button status
        const saveBtn = document.getElementById('btn-save');
        if (data.is_saved) {
            saveBtn.innerHTML = '<i class="fas fa-check-double me-2"></i>Profile Saved';
            saveBtn.classList.replace('btn-success', 'btn-outline-success');
        } else {
            saveBtn.innerHTML = '<i class="fas fa-save me-2"></i>Save Profile Data';
            saveBtn.classList.replace('btn-outline-success', 'btn-success');
        }

        // Triple Color Pickers
        const sidebarPicker = document.getElementById('sidebar-color-picker');
        const accentPicker = document.getElementById('accent-color-picker');
        const mainBgPicker = document.getElementById('main-bg-picker');

        if (sidebarPicker && accentPicker && mainBgPicker) {
            updateColorLabel('sidebar-color-hex', sidebarPicker.value);
            updateColorLabel('accent-color-hex', accentPicker.value);
            updateColorLabel('main-bg-hex', mainBgPicker.value);

            sidebarPicker.addEventListener('input', (e) => updateColorLabel('sidebar-color-hex', e.target.value));
            accentPicker.addEventListener('input', (e) => updateColorLabel('accent-color-hex', e.target.value));
            mainBgPicker.addEventListener('input', (e) => updateColorLabel('main-bg-hex', e.target.value));
        }
    }

    function updateColorLabel(elementId, hex) {
        const label = document.getElementById(elementId);
        if (label) {
            label.textContent = hex.toUpperCase();
        }
    }

    window.saveProfile = function () {
        if (!currentFilename || !currentUpgradedData) return;

        const saveBtn = document.getElementById('btn-save');
        const originalHtml = saveBtn.innerHTML;
        saveBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Saving...';
        saveBtn.disabled = true;

        fetch('/save', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                filename: currentFilename,
                content: currentUpgradedData
            })
        })
            .then(response => response.json())
            .then(data => {
                if (data.message) {
                    saveBtn.innerHTML = '<i class="fas fa-check-double me-2"></i>Profile Saved';
                    saveBtn.classList.replace('btn-success', 'btn-outline-success');
                    alert("Profile data has been locked in. All future downloads will use this 'undisturbed' version.");
                } else {
                    alert("Save failed: " + data.error);
                    saveBtn.innerHTML = originalHtml;
                    saveBtn.disabled = false;
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert("Connection error while saving.");
                saveBtn.innerHTML = originalHtml;
                saveBtn.disabled = false;
            });
    }

    function updateStars(elementId, score) {
        const container = document.getElementById(elementId);
        container.innerHTML = '';
        const fullStars = Math.floor(score);
        const halfStar = score % 1 >= 0.5;
        const emptyStars = 5 - fullStars - (halfStar ? 1 : 0);

        for (let i = 0; i < fullStars; i++) {
            container.innerHTML += '<i class="fas fa-star"></i>';
        }
        if (halfStar) {
            container.innerHTML += '<i class="fas fa-star-half-alt"></i>';
        }
        for (let i = 0; i < emptyStars; i++) {
            container.innerHTML += '<i class="far fa-star"></i>';
        }
    }

    // Download Handler
    window.downloadResume = function (format) {
        if (!currentFilename) return;

        // Trigger download
        const button = event.currentTarget;
        const originalText = button.innerHTML;
        button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Downloading...';
        button.disabled = true;

        const sidebarColor = document.getElementById('sidebar-color-picker').value;
        const accentColor = document.getElementById('accent-color-picker').value;
        const mainBgColor = document.getElementById('main-bg-picker').value;

        fetch(`/download/${format}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                filename: currentFilename,
                sidebar_color: sidebarColor,
                accent_color: accentColor,
                main_bg_color: mainBgColor
            })
        })
            .then(response => {
                if (response.ok) return response.blob();
                throw new Error('Network response was not ok.');
            })
            .then(blob => {
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.style.display = 'none';
                a.href = url;
                // Name download properly
                a.download = `Premium_Resume_${currentFilename.split('.')[0]}.${format}`;
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);

                button.innerHTML = originalText;
                button.disabled = false;

                // Re-assess notification (visual feedback)
                alert("Your resume has been re-assessed and upgraded for this download!");
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Download failed.');
                button.innerHTML = originalText;
                button.disabled = false;
            });
    }
});
