// Configuration
const API_ENDPOINT = 'YOUR_HUGGINGFACE_SPACE_URL/predict'; // Update this after deploying to HF Spaces
const DEBOUNCE_DELAY = 300;

// Canvas setup
const canvas = document.getElementById('drawingCanvas');
const ctx = canvas.getContext('2d');
let isDrawing = false;
let debounceTimer = null;

// UI elements
const clearButton = document.getElementById('clearButton');
const toggleCodeButton = document.getElementById('toggleCodeButton');
const codeViewer = document.getElementById('codeViewer');
const loadingState = document.getElementById('loadingState');
const predictionResult = document.getElementById('predictionResult');
const predictedDigit = document.getElementById('predictedDigit');
const top3Container = document.getElementById('top3Container');

// Initialize canvas
ctx.strokeStyle = '#000000';
ctx.lineWidth = 4;
ctx.lineCap = 'round';
ctx.lineJoin = 'round';

// Drawing functions
function startDrawing(e) {
    isDrawing = true;
    const pos = getMousePos(e);
    ctx.beginPath();
    ctx.moveTo(pos.x, pos.y);
}

function draw(e) {
    if (!isDrawing) return;

    e.preventDefault();
    const pos = getMousePos(e);
    ctx.lineTo(pos.x, pos.y);
    ctx.stroke();

    // Debounce prediction
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
        makePrediction();
    }, DEBOUNCE_DELAY);
}

function stopDrawing() {
    isDrawing = false;
}

function getMousePos(e) {
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;

    let clientX, clientY;

    if (e.type.startsWith('touch')) {
        clientX = e.touches[0].clientX;
        clientY = e.touches[0].clientY;
    } else {
        clientX = e.clientX;
        clientY = e.clientY;
    }

    return {
        x: (clientX - rect.left) * scaleX,
        y: (clientY - rect.top) * scaleY
    };
}

function clearCanvas() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    clearTimeout(debounceTimer);
    hideResults();
}

// Mouse events
canvas.addEventListener('mousedown', startDrawing);
canvas.addEventListener('mousemove', draw);
canvas.addEventListener('mouseup', stopDrawing);
canvas.addEventListener('mouseout', stopDrawing);

// Touch events
canvas.addEventListener('touchstart', startDrawing);
canvas.addEventListener('touchmove', draw);
canvas.addEventListener('touchend', stopDrawing);

// Clear button
clearButton.addEventListener('click', clearCanvas);

// Code viewer toggle
let codeExpanded = false;
toggleCodeButton.addEventListener('click', () => {
    codeExpanded = !codeExpanded;
    if (codeExpanded) {
        codeViewer.classList.add('expanded');
        toggleCodeButton.textContent = 'HIDE TRAINING CODE';
    } else {
        codeViewer.classList.remove('expanded');
        toggleCodeButton.textContent = 'VIEW TRAINING CODE';
    }
});

// Prediction functions
async function makePrediction() {
    // Check if canvas is empty
    const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
    const pixels = imageData.data;
    let hasDrawing = false;

    for (let i = 0; i < pixels.length; i += 4) {
        if (pixels[i + 3] > 0) { // Check alpha channel
            hasDrawing = true;
            break;
        }
    }

    if (!hasDrawing) {
        hideResults();
        return;
    }

    // Show loading state
    showLoading();

    // Convert canvas to base64
    const imageBase64 = canvas.toDataURL('image/png').split(',')[1];

    try {
        const response = await fetch(API_ENDPOINT, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                image: imageBase64
            })
        });

        if (!response.ok) {
            throw new Error('Prediction failed');
        }

        const data = await response.json();
        displayPrediction(data);
    } catch (error) {
        console.error('Error making prediction:', error);
        hideResults();
        // For development without backend, you can uncomment this to test UI:
        // displayMockPrediction();
    }
}

function showLoading() {
    loadingState.classList.remove('hidden');
    predictionResult.classList.add('hidden');
}

function hideResults() {
    loadingState.classList.add('hidden');
    predictionResult.classList.add('hidden');
}

function displayPrediction(data) {
    loadingState.classList.add('hidden');
    predictionResult.classList.remove('hidden');

    // Display predicted digit
    predictedDigit.textContent = data.digit;

    // Display top 3 predictions
    top3Container.innerHTML = '';
    data.top3.forEach(pred => {
        const item = document.createElement('div');
        item.className = 'prediction-item';

        const digit = document.createElement('div');
        digit.className = 'prediction-digit';
        digit.textContent = pred.digit;

        const barContainer = document.createElement('div');
        barContainer.className = 'prediction-bar-container';

        const bar = document.createElement('div');
        bar.className = 'prediction-bar';
        bar.style.width = '0%';
        setTimeout(() => {
            bar.style.width = `${pred.confidence * 100}%`;
        }, 10);

        const confidence = document.createElement('div');
        confidence.className = 'prediction-confidence';
        confidence.textContent = `${(pred.confidence * 100).toFixed(1)}%`;

        barContainer.appendChild(bar);
        item.appendChild(digit);
        item.appendChild(barContainer);
        item.appendChild(confidence);
        top3Container.appendChild(item);
    });
}

// Mock prediction for testing UI without backend
function displayMockPrediction() {
    const mockData = {
        digit: 7,
        probabilities: [0.02, 0.01, 0.03, 0.05, 0.01, 0.02, 0.01, 0.82, 0.02, 0.01],
        top3: [
            { digit: 7, confidence: 0.82 },
            { digit: 3, confidence: 0.05 },
            { digit: 2, confidence: 0.03 }
        ]
    };
    displayPrediction(mockData);
}
