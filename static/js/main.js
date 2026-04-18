document.addEventListener('DOMContentLoaded', () => {
    // --- Navigation Logic ---
    const navItems = document.querySelectorAll('.nav-links li');
    const sections = document.querySelectorAll('.view-section');
    const pageTitle = document.getElementById('page-title');

    const sectionTitles = {
        'live-feed': 'Real-Time Dash',
        'attendance-logs': 'Attendance Logs',
        'register-user': 'Register Employee',
        'batch-upload': 'Batch Processing'
    };

    navItems.forEach(item => {
        item.addEventListener('click', () => {
            // Remove active class from all nav items
            navItems.forEach(nav => nav.classList.remove('active'));
            // Add active class to clicked item
            item.classList.add('active');

            // Get target section id
            const targetId = item.getAttribute('data-target');
            
            // Hide all sections
            sections.forEach(section => {
                section.classList.remove('active');
            });

            // Show target section
            document.getElementById(targetId).classList.add('active');
            
            // Update page title
            pageTitle.textContent = sectionTitles[targetId];

            // If navigating to logs, refresh them
            if (targetId === 'attendance-logs') {
                fetchLogs();
            }
        });
    });

    // --- File Upload UI Interactions ---
    const fileInputs = document.querySelectorAll('.file-input');
    fileInputs.forEach(input => {
        const dropArea = input.closest('.file-drop-area');
        const fileMsg = dropArea.querySelector('.file-msg');

        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            dropArea.addEventListener(eventName, preventDefaults, false);
        });

        function preventDefaults(e) {
            e.preventDefault();
            e.stopPropagation();
        }

        ['dragenter', 'dragover'].forEach(eventName => {
            dropArea.addEventListener(eventName, () => {
                dropArea.classList.add('dragover');
            }, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropArea.addEventListener(eventName, () => {
                dropArea.classList.remove('dragover');
            }, false);
        });

        input.addEventListener('change', function() {
            if (this.files && this.files.length > 0) {
                fileMsg.textContent = this.files[0].name;
            } else {
                fileMsg.textContent = 'or drag and drop here';
            }
        });
    });

    // --- Fetch Attendance Logs ---
    const logsTbody = document.getElementById('logs-table-body');
    const refreshBtn = document.getElementById('refresh-logs');

    async function fetchLogs() {
        try {
            logsTbody.innerHTML = '<tr><td colspan="4" class="text-center">Loading logs...</td></tr>';
            const response = await fetch('/api/logs');
            const data = await response.json();
            
            logsTbody.innerHTML = '';
            
            if (data.length === 0) {
                logsTbody.innerHTML = '<tr><td colspan="4" class="text-center">No attendance logs found.</td></tr>';
                return;
            }

            data.forEach(log => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>#${log.id}</td>
                    <td>${log.name}</td>
                    <td>${log.timestamp}</td>
                    <td><span class="badge-success">Logged</span></td>
                `;
                logsTbody.appendChild(tr);
            });
        } catch (error) {
            console.error('Error fetching logs:', error);
            logsTbody.innerHTML = '<tr><td colspan="4" class="text-center" style="color:var(--accent-danger)">Failed to load logs.</td></tr>';
        }
    }

    refreshBtn.addEventListener('click', () => {
        refreshBtn.style.transform = 'rotate(180deg)';
        setTimeout(() => refreshBtn.style.transform = 'rotate(0deg)', 300);
        fetchLogs();
    });

    // --- Form Submissions ---
    // Registration
    const registerForm = document.getElementById('register-form');
    const registerStatus = document.getElementById('register-status');
    const btnRegister = document.getElementById('btn-register');

    registerForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(registerForm);
        
        // Show loading
        const origText = btnRegister.innerHTML;
        btnRegister.innerHTML = '<span class="loader"></span> Validating...';
        btnRegister.disabled = true;
        
        try {
            const response = await fetch('/api/register', {
                method: 'POST',
                body: formData
            });
            const result = await response.json();

            if (result.success) {
                registerStatus.textContent = result.message;
                registerStatus.className = 'status-message success';
                registerForm.reset();
                document.querySelector('#register-form .file-msg').textContent = 'or drag and drop here';
            } else {
                registerStatus.textContent = result.error || 'Registration failed';
                registerStatus.className = 'status-message error';
            }
        } catch (error) {
            registerStatus.textContent = 'Server error occurred.';
            registerStatus.className = 'status-message error';
        } finally {
            btnRegister.innerHTML = origText;
            btnRegister.disabled = false;
        }
    });

    // Batch Upload
    const batchForm = document.getElementById('batch-form');
    const batchStatus = document.getElementById('batch-status');
    const batchResult = document.getElementById('batch-result');
    const batchResultImage = document.getElementById('batch-result-image');
    const btnBatch = document.getElementById('btn-batch');

    batchForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(batchForm);

        // Show loading
        const origText = btnBatch.innerHTML;
        btnBatch.innerHTML = '<span class="loader"></span> Processing Target...';
        btnBatch.disabled = true;
        batchResult.style.display = 'none';

        try {
            const response = await fetch('/api/batch_upload', {
                method: 'POST',
                body: formData
            });
            const result = await response.json();

            if (result.success) {
                batchStatus.textContent = result.message;
                batchStatus.className = 'status-message success';
                
                // Display processed image
                batchResultImage.src = result.annotated_image;
                batchResult.style.display = 'block';
                
                batchForm.reset();
                document.querySelector('#batch-form .file-msg').textContent = 'or drag and drop here';
            } else {
                batchStatus.textContent = result.error || 'Processing failed';
                batchStatus.className = 'status-message error';
            }
        } catch (error) {
            batchStatus.textContent = 'Server error occurred.';
            batchStatus.className = 'status-message error';
        } finally {
            btnBatch.innerHTML = origText;
            btnBatch.disabled = false;
        }
    });
    
    // Initial fetch for logs
    // fetchLogs(); // Handled by active tab loading if needed, or user click
});
