const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const previewSection = document.getElementById('previewSection');
const previewImage = document.getElementById('previewImage');
const removeImageBtn = document.getElementById('removeImage');
const detectBtn = document.getElementById('detectBtn');
const resultSection = document.getElementById('resultSection');
const loading = document.getElementById('loading');
const error = document.getElementById('error');
const modelLoadingSection = document.getElementById('modelLoadingSection');
const modelLogsTerminal = document.getElementById('modelLogsTerminal');

let selectedFile = null;
let modelStatusCheckInterval = null;

// Click to upload
uploadArea.addEventListener('click', () => {
    fileInput.click();
});

// File input change
fileInput.addEventListener('change', (e) => {
    handleFile(e.target.files[0]);
});

// Drag and drop
uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('dragover');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('dragover');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    const file = e.dataTransfer.files[0];
    if (file) {
        handleFile(file);
    }
});

function handleFile(file) {
    if (!file.type.startsWith('image/')) {
        showError('Please select an image file');
        return;
    }

    if (file.size > 10 * 1024 * 1024) {
        showError('File size must be less than 10MB');
        return;
    }

    selectedFile = file;
    const reader = new FileReader();
    
    reader.onload = (e) => {
        previewImage.src = e.target.result;
        previewSection.style.display = 'block';
        uploadArea.style.display = 'none';
        detectBtn.disabled = false;
        hideError();
        hideResult();
        
        // Clear canvas when new image is loaded
        const canvas = document.getElementById('boundingBoxCanvas');
        if (canvas) {
            const ctx = canvas.getContext('2d');
            ctx.clearRect(0, 0, canvas.width, canvas.height);
        }
    };
    
    reader.readAsDataURL(file);
}

removeImageBtn.addEventListener('click', () => {
    selectedFile = null;
    fileInput.value = '';
    previewSection.style.display = 'none';
    uploadArea.style.display = 'block';
    detectBtn.disabled = true;
    hideError();
    hideResult();
    
    // Clear canvas
    const canvas = document.getElementById('boundingBoxCanvas');
    if (canvas) {
        const ctx = canvas.getContext('2d');
        ctx.clearRect(0, 0, canvas.width, canvas.height);
    }
});

detectBtn.addEventListener('click', async () => {
    if (!selectedFile) return;

    const formData = new FormData();
    formData.append('image', selectedFile);

    showLoading();
    hideError();
    hideResult();

    try {
        const response = await fetch('/api/detect', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Failed to detect ripeness');
        }

        displayResult(data.result);
    } catch (err) {
        showError(err.message);
    } finally {
        hideLoading();
    }
});

function drawBoundingBoxes(boundingBoxes, imageDimensions) {
    const canvas = document.getElementById('boundingBoxCanvas');
    const img = document.getElementById('previewImage');
    
    if (!canvas || !img || !boundingBoxes || boundingBoxes.length === 0) {
        return;
    }
    
    // Wait for image to load
    if (!img.complete) {
        img.onload = () => drawBoundingBoxes(boundingBoxes, imageDimensions);
        return;
    }
    
    // Get displayed image dimensions
    const displayWidth = img.offsetWidth;
    const displayHeight = img.offsetHeight;
    
    // Get original image dimensions
    const originalWidth = imageDimensions.width || img.naturalWidth;
    const originalHeight = imageDimensions.height || img.naturalHeight;
    
    // Calculate scaling factors
    const scaleX = displayWidth / originalWidth;
    const scaleY = displayHeight / originalHeight;
    
    // Set canvas size to match displayed image (accounting for container padding)
    canvas.width = displayWidth;
    canvas.height = displayHeight;
    
    // Account for container padding (30px top, 10px left)
    const paddingTop = 30;
    const paddingLeft = 10;
    
    const ctx = canvas.getContext('2d');
    
    // Use bright green for all bounding boxes for better visibility
    const boxColor = '#00ff00';  // Bright green
    const labelBgColor = '#00cc00';  // Darker green for label background
    
    // Draw each bounding box
    boundingBoxes.forEach((box, index) => {
        const x1 = box.x1 * scaleX;
        const y1 = box.y1 * scaleY;
        const x2 = box.x2 * scaleX;
        const y2 = box.y2 * scaleY;
        const width = x2 - x1;
        const height = y2 - y1;
        
        // Draw bounding box in bright green with thicker line
        ctx.strokeStyle = boxColor;
        ctx.lineWidth = 4;
        ctx.strokeRect(x1, y1, width, height);
        
        // Draw label
        const labelText = `${box.class} ${(box.confidence * 100).toFixed(0)}%`;
        ctx.font = 'bold 16px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif';
        ctx.textBaseline = 'top';
        
        const textMetrics = ctx.measureText(labelText);
        const textWidth = textMetrics.width;
        const textHeight = 24;
        const labelPadding = 8;
        
        // Calculate label position - place inside the box if near top edge, otherwise above
        let labelY = y1 - textHeight - labelPadding;
        const minLabelY = 5; // Minimum Y position to avoid cropping at top
        if (labelY < minLabelY) {
            // If label would be cropped at top, place it inside the box at the top
            labelY = y1 + 5;
        }
        
        // Ensure label doesn't go outside canvas bounds
        if (labelY + textHeight > canvas.height) {
            labelY = canvas.height - textHeight - 5;
        }
        
        // Draw label background
        ctx.fillStyle = labelBgColor;
        ctx.fillRect(x1, labelY, textWidth + labelPadding * 2, textHeight);
        
        // Draw label text in white with shadow for better readability
        ctx.shadowColor = 'rgba(0, 0, 0, 0.9)';
        ctx.shadowBlur = 6;
        ctx.shadowOffsetX = 2;
        ctx.shadowOffsetY = 2;
        ctx.fillStyle = '#ffffff';
        ctx.fillText(labelText, x1 + labelPadding, labelY + 4);
        
        // Reset shadow
        ctx.shadowColor = 'transparent';
        ctx.shadowBlur = 0;
        ctx.shadowOffsetX = 0;
        ctx.shadowOffsetY = 0;
    });
}

function displayResult(result) {
    const ripenessBadge = document.getElementById('ripenessBadge');
    const confidenceValue = document.getElementById('confidenceValue');
    const detectionsCount = document.getElementById('detectionsCount');
    const detectionsValue = document.getElementById('detectionsValue');

    // Set ripeness badge
    ripenessBadge.className = `ripeness-badge ${result.ripeness}`;
    ripenessBadge.innerHTML = `<span>${result.ripeness}</span>`;

    // Set confidence
    confidenceValue.textContent = `${(result.confidence * 100).toFixed(0)}%`;
    confidenceValue.style.color = result.confidence > 0.7 ? '#4caf50' : result.confidence > 0.5 ? '#ff9800' : '#f44336';

    // Set detections count if available
    if (result.detections_count !== undefined) {
        detectionsValue.textContent = result.detections_count;
        detectionsCount.style.display = 'block';
    } else {
        detectionsCount.style.display = 'none';
    }

    // Draw bounding boxes if available
    if (result.bounding_boxes && result.bounding_boxes.length > 0) {
        drawBoundingBoxes(result.bounding_boxes, result.image_dimensions || {});
    } else {
        // Clear canvas if no bounding boxes
        const canvas = document.getElementById('boundingBoxCanvas');
        if (canvas) {
            const ctx = canvas.getContext('2d');
            ctx.clearRect(0, 0, canvas.width, canvas.height);
        }
    }

    resultSection.style.display = 'block';
    resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function showLoading() {
    loading.style.display = 'block';
    detectBtn.disabled = true;
}

function hideLoading() {
    loading.style.display = 'none';
    detectBtn.disabled = false;
}

function showError(message) {
    error.textContent = message;
    error.style.display = 'block';
}

function hideError() {
    error.style.display = 'none';
}

function hideResult() {
    resultSection.style.display = 'none';
}

function updateModelLogs(logs) {
    if (!modelLogsTerminal) return;
    
    modelLogsTerminal.innerHTML = '';
    logs.forEach(log => {
        const line = document.createElement('div');
        line.className = 'terminal-line';
        
        // Color code different log types
        if (log.startsWith('ERROR:')) {
            line.style.color = '#ff6b6b';
        } else if (log.startsWith('WARN:')) {
            line.style.color = '#ffa500';
        } else {
            line.style.color = '#00ff00';
        }
        
        line.textContent = log;
        modelLogsTerminal.appendChild(line);
    });
    
    // Auto-scroll to bottom
    modelLogsTerminal.scrollTop = modelLogsTerminal.scrollHeight;
}

function checkModelStatus() {
    fetch('/api/model-status')
        .then(response => response.json())
        .then(data => {
            // Update logs
            if (data.logs && data.logs.length > 0) {
                updateModelLogs(data.logs);
            }
            
            // Show/hide loading section
            if (data.loading || !data.ready) {
                modelLoadingSection.style.display = 'block';
                uploadArea.classList.add('disabled');
                fileInput.disabled = true;
                detectBtn.disabled = true;
            } else {
                modelLoadingSection.style.display = 'none';
                uploadArea.classList.remove('disabled');
                fileInput.disabled = false;
                
                // Stop polling if model is ready
                if (modelStatusCheckInterval) {
                    clearInterval(modelStatusCheckInterval);
                    modelStatusCheckInterval = null;
                }
            }
        })
        .catch(err => {
            console.error('Error checking model status:', err);
        });
}

// Start checking model status on page load
document.addEventListener('DOMContentLoaded', () => {
    // Check immediately
    checkModelStatus();
    
    // Poll every 500ms for model status
    modelStatusCheckInterval = setInterval(checkModelStatus, 500);
});

