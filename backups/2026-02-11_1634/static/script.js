document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const processBtn = document.getElementById('btn-process');
    const fileInfo = document.getElementById('file-info');
    const filenameDisplay = document.getElementById('filename-display');

    let currentFilename = null;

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

        // Update Ratings
        document.getElementById('current-score').textContent = data.rating.original.score;
        document.getElementById('new-score').textContent = data.rating.upgraded.score;

        updateStars('current-stars', data.rating.original.score);
        updateStars('new-stars', data.rating.upgraded.score);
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

        fetch(`/download/${format}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ filename: currentFilename })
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
