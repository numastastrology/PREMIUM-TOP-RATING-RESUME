document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const processBtn = document.getElementById('btn-process');
    const fileInfo = document.getElementById('file-info');
    const filenameDisplay = document.getElementById('filename-display');

    let currentFilename = null;
    let currentUpgradedData = null;
    let currentPhotoFilename = null;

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

        // Include photo if selected
        const photoInput = document.getElementById('photo-input');
        if (photoInput && photoInput.files.length > 0) {
            formData.append('photo', photoInput.files[0]);
        }

        fetch('/upload', {
            method: 'POST',
            body: formData
        })
            .then(response => response.json())
            .then(data => {
                if (data.filename) {
                    currentFilename = data.filename;
                    currentPhotoFilename = data.photo_filename || null;
                    showFileInfo(data.filename);
                    processBtn.disabled = false;
                    // Update photo status badge
                    const photoStatus = document.getElementById('photo-status');
                    if (photoStatus) {
                        if (currentPhotoFilename) {
                            photoStatus.textContent = 'Photo attached';
                            photoStatus.className = 'badge bg-success';
                        } else {
                            photoStatus.textContent = 'No photo';
                            photoStatus.className = 'badge bg-secondary';
                        }
                    }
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
                currentUpgradedData = data.upgraded_data;
                // Wait for animation to finish then move to EDITOR
                setTimeout(() => {
                    showEditor();
                }, 2500);
            })
            .catch(error => {
                console.error('Error:', error);
                alert(error.message);
                location.reload();
            });
    });

    function showEditor() {
        document.getElementById('step-processing').classList.add('d-none');
        document.getElementById('step-editor').classList.remove('d-none');
        renderFullEditor();
    }

    function renderFullEditor() {
        const container = document.getElementById('resumeAccordion');
        container.innerHTML = '';
        const d = currentUpgradedData;

        // Helper: Create Text Input
        const createInput = (label, value, id, isTextarea = false, className = '') => `
            <div class="mb-3">
                <label class="form-label small fw-bold text-muted">${label}</label>
                ${isTextarea ?
                `<textarea class="form-control form-control-sm ${className}" id="${id}" rows="3">${value || ''}</textarea>` :
                `<input type="text" class="form-control form-control-sm ${className}" id="${id}" value="${value || ''}">`}
            </div>
        `;

        // Helper: Create List Editor
        const createListEditor = (label, list, listId) => `
            <div class="mb-3">
                <label class="form-label small fw-bold text-muted">${label}</label>
                <div id="${listId}-container">
                    ${(list || []).map((item, i) => `
                        <div class="item-row">
                            <input type="text" class="form-control form-control-sm border-0 bg-transparent ${listId}-item" value="${item}">
                            <div class="item-remove" onclick="this.parentElement.remove()"><i class="fas fa-times"></i></div>
                        </div>
                    `).join('')}
                </div>
                <button class="add-item-btn mt-2" onclick="addListItem('${listId}')">
                    <i class="fas fa-plus me-1"></i>Add Item
                </button>
            </div>
        `;

        // 1. Personal & Contact
        addAccordionSection(container, 'Personal Information', `
            ${createInput('Full Name', d.Name, 'edit-name')}
            ${createListEditor('Contact Details', d.Contact, 'edit-contact')}
            ${createInput('Address', d.Personal.Address, 'edit-address')}
            <div class="row">
                <div class="col-6">${createInput('Date of Birth', d.Personal.DOB, 'edit-dob')}</div>
                <div class="col-6">${createInput('Languages', d.Personal.Languages, 'edit-languages')}</div>
            </div>
        `, 'personal', true);

        // 2. Professional Summary
        addAccordionSection(container, 'Professional Summary', `
            ${createListEditor('Summary Bullets', d.Summary, 'edit-summary')}
        `, 'summary');

        // 3. Core Competencies
        addAccordionSection(container, 'Core Competencies', `
            ${createListEditor('Skills', d.CoreCompetencies, 'edit-skills')}
        `, 'skills');

        // 4. Experience
        let expHtml = `<div id="experience-container">`;
        d.Experience.forEach((job, i) => {
            expHtml += `
                <div class="item-row job-block p-3 mb-3 border rounded shadow-sm bg-light">
                    <div class="item-remove" onclick="this.parentElement.remove()"><i class="fas fa-trash"></i></div>
                    <div class="row">
                        <div class="col-md-6">${createInput('Company', job.Company, `job-company-${i}`, false, 'job-company')}</div>
                        <div class="col-md-6">${createInput('Role', job.Role, `job-role-${i}`, false, 'job-role')}</div>
                    </div>
                    <div class="row">
                        <div class="col-md-6">${createInput('Date', job.Date, `job-date-${i}`, false, 'job-date')}</div>
                        <div class="col-md-6">${createInput('Location', job.Location, `job-loc-${i}`, false, 'job-loc')}</div>
                    </div>
                    ${createListEditor('Achievements', job.Points, `job-points-${i}`)}
                </div>
            `;
        });
        expHtml += `</div><button class="add-item-btn" onclick="addJob()"><i class="fas fa-plus me-1"></i>Add New Experience</button>`;
        addAccordionSection(container, 'Professional Experience', expHtml, 'experience');

        // 5. Shared Sections
        addAccordionSection(container, 'Education & Rankings', createListEditor('Education', d.Education, 'edit-edu'), 'education');
        addAccordionSection(container, 'Achievements & Interests', createListEditor('Achievements', d.Achievements, 'edit-ach'), 'achievements');
        addAccordionSection(container, 'Career Highlights', createListEditor('Highlights', d.CareerHighlights, 'edit-highlights'), 'career-highlights');
        addAccordionSection(container, 'Certifications', createListEditor('Certifications', d.Certifications, 'edit-certs'), 'certifications');
        addAccordionSection(container, 'Soft Skills', createListEditor('Soft Skills', d.SoftSkills, 'edit-soft'), 'softskills');
    }

    function addAccordionSection(parent, title, content, id, isOpen = false) {
        const div = document.createElement('div');
        div.className = 'accordion-item border-0 mb-2 shadow-sm rounded-3 overflow-hidden';
        div.innerHTML = `
            <h2 class="accordion-header">
                <button class="accordion-button ${isOpen ? '' : 'collapsed'} fw-bold" type="button" data-bs-toggle="collapse" data-bs-target="#collapse-${id}">
                    <i class="fas fa-folder-open me-2 text-primary opacity-50"></i>${title}
                </button>
            </h2>
            <div id="collapse-${id}" class="accordion-collapse collapse ${isOpen ? 'show' : ''}" data-bs-parent="#resumeAccordion">
                <div class="accordion-body bg-white">
                    ${content}
                </div>
            </div>
        `;
        parent.appendChild(div);
    }

    window.addListItem = function (listId) {
        const container = document.getElementById(`${listId}-container`);
        if (!container) return;
        const div = document.createElement('div');
        div.className = 'item-row';
        div.innerHTML = `
            <input type="text" class="form-control form-control-sm border-0 bg-transparent ${listId}-item" value="" placeholder="New item...">
            <div class="item-remove" onclick="this.parentElement.remove()"><i class="fas fa-times"></i></div>
        `;
        container.appendChild(div);
        div.querySelector('input').focus();
    }

    window.addJob = function () {
        const container = document.getElementById('experience-container');
        const i = Date.now(); // Unique ID
        const div = document.createElement('div');
        div.className = 'item-row job-block p-3 mb-3 border rounded shadow-sm bg-light';
        div.innerHTML = `
            <div class="item-remove" onclick="this.parentElement.remove()"><i class="fas fa-trash"></i></div>
            <div class="row">
                <div class="col-md-6"><div class="mb-2"><label class="small text-muted fw-bold">Company</label><input type="text" class="form-control form-control-sm job-company"></div></div>
                <div class="col-md-6"><div class="mb-2"><label class="small text-muted fw-bold">Role</label><input type="text" class="form-control form-control-sm job-role"></div></div>
            </div>
            <div class="row">
                <div class="col-md-6"><div class="mb-2"><label class="small text-muted fw-bold">Date</label><input type="text" class="form-control form-control-sm job-date"></div></div>
                <div class="col-md-6"><div class="mb-2"><label class="small text-muted fw-bold">Location</label><input type="text" class="form-control form-control-sm job-loc"></div></div>
            </div>
            <div id="job-points-${i}-container"></div>
            <button class="btn btn-sm btn-link text-primary p-0" onclick="addListItem('job-points-${i}')">+ Add Achievement Point</button>
        `;
        container.appendChild(div);
    }

    window.finalizeEdits = function () {
        const btn = document.getElementById('btn-finalize');
        const originalText = btn.innerHTML;
        btn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Compiling...';
        btn.disabled = true;

        const getList = (selector) => Array.from(document.querySelectorAll(selector)).map(i => i.value).filter(v => v.trim());

        // Update currentUpgradedData
        currentUpgradedData.Name = document.getElementById('edit-name').value;
        currentUpgradedData.Contact = getList('.edit-contact-item');
        currentUpgradedData.Personal.Address = document.getElementById('edit-address').value;
        currentUpgradedData.Personal.DOB = document.getElementById('edit-dob').value;
        currentUpgradedData.Personal.Languages = document.getElementById('edit-languages').value;

        currentUpgradedData.Summary = getList('.edit-summary-item');
        currentUpgradedData.CoreCompetencies = getList('.edit-skills-item');
        currentUpgradedData.Education = getList('.edit-edu-item');
        currentUpgradedData.Achievements = getList('.edit-ach-item');
        currentUpgradedData.CareerHighlights = getList('.edit-highlights-item');
        currentUpgradedData.Certifications = getList('.edit-certs-item');
        currentUpgradedData.SoftSkills = getList('.edit-soft-item');

        // Experience
        const jobs = [];
        const jobBlocks = document.querySelectorAll('.job-block');
        jobBlocks.forEach((block) => {
            const company = block.querySelector('.job-company').value;
            const role = block.querySelector('.job-role').value;
            const date = block.querySelector('.job-date').value;
            const loc = block.querySelector('.job-loc').value;

            // Get all points within this specific block
            const pointInputs = block.querySelectorAll('[class*="-item"]');
            const points = Array.from(pointInputs).map(p => p.value).filter(v => v.trim());

            if (company || role) {
                jobs.push({ Company: company, Role: role, Date: date, Location: loc, Points: points });
            }
        });
        currentUpgradedData.Experience = jobs;

        // Move to results
        setTimeout(() => {
            // Re-fetch ratings for the EDITED content
            fetch('/process', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    filename: currentFilename,
                    edited_content: currentUpgradedData
                })
            })
                .then(res => res.json())
                .then(data => {
                    document.getElementById('step-editor').classList.add('d-none');
                    showResults(data);
                    btn.innerHTML = originalText;
                    btn.disabled = false;
                })
                .catch(err => {
                    console.error(err);
                    alert("Error finalizing edits.");
                    btn.innerHTML = originalText;
                    btn.disabled = false;
                });
        }, 1200);
    }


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
                main_bg_color: mainBgColor,
                photo_filename: currentPhotoFilename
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
