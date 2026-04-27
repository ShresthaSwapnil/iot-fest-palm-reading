document.addEventListener('DOMContentLoaded', () => {
    // View Elements
    const views = {
        landing: document.getElementById('view-landing'),
        capture: document.getElementById('view-capture'),
        scanning: document.getElementById('view-scanning'),
        results: document.getElementById('view-results')
    };

    // Buttons
    const btnStart = document.getElementById('btn-start');
    const btnCapture = document.getElementById('btn-capture');
    const btnRestart = document.getElementById('btn-restart');
    const btnExportPdf = document.getElementById('btn-export-pdf');
    const fileUpload = document.getElementById('file-upload');

    // Video/Canvas
    const video = document.getElementById('webcam');
    const canvas = document.getElementById('capture-canvas');
    const statusText = document.getElementById('capture-status');

    let stream = null;

    // Switch View Utility
    function showView(viewName) {
        Object.values(views).forEach(v => v.classList.remove('active'));
        views[viewName].classList.add('active');
    }

    // Camera Management
    async function startCamera() {
        try {
            stream = await navigator.mediaDevices.getUserMedia({ 
                video: { facingMode: 'user', width: { ideal: 1280 }, height: { ideal: 720 } } 
            });
            video.srcObject = stream;
            statusText.textContent = "Please align your palm with the guide.";
        } catch (err) {
            console.error("Camera error:", err);
            statusText.textContent = "Camera access denied. Please use the upload option.";
        }
    }

    function stopCamera() {
        if (stream) {
            stream.getTracks().forEach(track => track.stop());
            stream = null;
        }
    }

    // Event Listeners
    btnStart.addEventListener('click', () => {
        showView('capture');
        startCamera();
    });

    btnRestart.addEventListener('click', () => {
        showView('landing');
    });

    if (btnExportPdf) {
        btnExportPdf.addEventListener('click', () => {
            const element = document.querySelector('.dashboard');
            
            // Temporarily hide buttons during export
            const headerBtns = document.querySelector('.dashboard-header div');
            if (headerBtns) headerBtns.style.display = 'none';

            const opt = {
                margin:       10,
                filename:     'palm-reading.pdf',
                image:        { type: 'jpeg', quality: 0.98 },
                html2canvas:  { scale: 2, useCORS: true },
                jsPDF:        { unit: 'mm', format: 'a4', orientation: 'portrait' }
            };

            html2pdf().set(opt).from(element).save().then(() => {
                // Restore buttons
                if (headerBtns) headerBtns.style.display = 'block';
            });
        });
    }

    btnCapture.addEventListener('click', () => {
        if (!stream) return;
        
        // Capture frame
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        const ctx = canvas.getContext('2d');
        
        // Mirror context to match video display
        ctx.translate(canvas.width, 0);
        ctx.scale(-1, 1);
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        const base64Image = canvas.toDataURL('image/jpeg', 0.8);
        stopCamera();
        processImage(base64Image);
    });

    fileUpload.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (!file) return;

        const reader = new FileReader();
        reader.onload = (e) => {
            stopCamera();
            processImage(e.target.result);
        };
        reader.readAsDataURL(file);
    });

    // API Interaction
    async function processImage(base64Image) {
        showView('scanning');
        
        try {
            const response = await fetch('/api/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ image: base64Image })
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || 'Analysis failed');
            }

            const data = await response.json();
            displayResults(data);
            showView('results');
            
        } catch (err) {
            alert("Error: " + err.message);
            showView('capture');
            startCamera();
        }
    }

    // Render Results
    function displayResults(data) {
        // Image
        document.getElementById('result-image').src = data.annotated_image;
        
        // Metrics
        document.getElementById('res-element').textContent = data.metrics.hand_type || 'Unknown';
        document.getElementById('res-symmetry').textContent = `${data.metrics.symmetry_score || 0}%`;
        document.getElementById('res-heart').textContent = data.metrics.heart_line || '-';
        document.getElementById('res-life').textContent = data.metrics.life_line || '-';
        
        // Narrative
        document.getElementById('res-analysis').textContent = `"${data.reading.analysis}"`;
        document.getElementById('res-personality').textContent = data.reading.personality;
        document.getElementById('res-emotional').textContent = data.reading.emotional;
        document.getElementById('res-thinking').textContent = data.reading.thinking;
        document.getElementById('res-motivational').textContent = `"${data.reading.motivational}"`;
        
        // Insights
        const insightsList = document.getElementById('res-insights');
        insightsList.innerHTML = '';
        (data.reading.insights || []).forEach(insight => {
            const li = document.createElement('li');
            li.textContent = insight;
            insightsList.appendChild(li);
        });
    }

    // Simple Particle System for background (optional enhancement)
    // Could integrate particles.js here if desired
});
