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
            statusText.textContent = "Align your open palm within the golden guide…";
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
            const headerActions = document.querySelector('.header-actions');
            if (headerActions) headerActions.style.display = 'none';

            const opt = {
                margin:       10,
                filename:     'fortune-reading-by-madame-seraphina.pdf',
                image:        { type: 'jpeg', quality: 0.98 },
                html2canvas:  { scale: 2, useCORS: true, backgroundColor: '#0a0a14' },
                jsPDF:        { unit: 'mm', format: 'a4', orientation: 'portrait' }
            };

            html2pdf().set(opt).from(element).save().then(() => {
                // Restore buttons
                if (headerActions) headerActions.style.display = 'flex';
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

    // Scanning messages cycle
    let scanMsgInterval = null;
    const scanMessages = [
        "Reading the lines of destiny…",
        "Consulting the celestial charts…",
        "The spirits are whispering secrets…",
        "Your future is crystallizing…",
        "Decoding the mysteries of your palm…",
        "The stars reveal hidden truths…",
        "Channeling ancient wisdom…",
        "Your fortune takes shape…"
    ];

    function startScanMessages() {
        const progressText = document.getElementById('scan-progress-text');
        let idx = 0;
        progressText.style.opacity = 1;
        progressText.textContent = scanMessages[0];
        
        scanMsgInterval = setInterval(() => {
            idx = (idx + 1) % scanMessages.length;
            progressText.style.opacity = 0;
            setTimeout(() => {
                progressText.textContent = scanMessages[idx];
                progressText.style.opacity = 1;
            }, 400);
        }, 3000);
    }

    function stopScanMessages() {
        if (scanMsgInterval) {
            clearInterval(scanMsgInterval);
            scanMsgInterval = null;
        }
    }

    // API Interaction
    async function processImage(base64Image) {
        showView('scanning');
        startScanMessages();
        
        try {
            const response = await fetch('/api/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ image: base64Image })
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || 'The spirits could not read your palm. Try again.');
            }

            const data = await response.json();
            stopScanMessages();
            displayResults(data);
            showView('results');
            
        } catch (err) {
            stopScanMessages();
            alert("🔮 " + err.message);
            showView('capture');
            startCamera();
        }
    }

    // Render Fortune Results
    function displayResults(data) {
        const reading = data.reading;
        const metrics = data.metrics;

        // Palm image
        document.getElementById('result-image').src = data.annotated_image;
        
        // Metrics
        document.getElementById('res-element').textContent = metrics.hand_type || 'Unknown';
        document.getElementById('res-symmetry').textContent = `${metrics.symmetry_score || 0}%`;
        document.getElementById('res-heart').textContent = metrics.heart_line || '-';
        document.getElementById('res-life').textContent = metrics.life_line || '-';
        
        // Prophecy
        document.getElementById('res-prophecy').textContent = reading.prophecy || '—';
        
        // Fortune Cards
        document.getElementById('res-love').textContent = reading.love_fortune || '—';
        document.getElementById('res-career').textContent = reading.career_fortune || '—';
        document.getElementById('res-health').textContent = reading.health_fortune || '—';
        document.getElementById('res-destiny').textContent = reading.destiny_fortune || '—';
        
        // Warning
        document.getElementById('res-warning').textContent = reading.warning || '—';
        
        // Lucky Stats
        const luckyNums = reading.lucky_numbers || [];
        document.getElementById('res-lucky-numbers').textContent = luckyNums.join('  •  ');
        document.getElementById('res-lucky-color').textContent = reading.lucky_color || '—';
        document.getElementById('res-power-element').textContent = reading.power_element || '—';
        
        // Fortune Rating — render as stars
        const rating = reading.fortune_rating || 0;
        const fullStars = Math.floor(rating);
        const halfStar = rating % 1 >= 0.5 ? 1 : 0;
        let starsStr = '★'.repeat(fullStars) + (halfStar ? '½' : '') + '☆'.repeat(10 - fullStars - halfStar);
        document.getElementById('res-fortune-rating').textContent = `${rating}/10`;
        document.getElementById('res-fortune-rating').title = starsStr;
    }
});
