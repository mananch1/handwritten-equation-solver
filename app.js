const canvas = document.getElementById('board');
const ctx = canvas.getContext('2d');
const clearBtn = document.getElementById('clear-btn');
const solveBtn = document.getElementById('solve-btn');
const loadingOverlay = document.getElementById('loading');
const equationDisplay = document.getElementById('equation-display');
const resultDisplay = document.getElementById('result-display');

let isDrawing = false;
let lastX = 0;
let lastY = 0;
let isEraser = false;

const penBtn = document.getElementById('pen-btn');
const eraserBtn = document.getElementById('eraser-btn');

// Initialize canvas with white background
function initCanvas() {
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    // Setup drawing styles according to current tool
    ctx.strokeStyle = isEraser ? '#ffffff' : '#000000';
    ctx.lineWidth = isEraser ? 30 : 4;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
}

initCanvas();

// Helper to get coordinates
function getPos(e) {
    const rect = canvas.getBoundingClientRect();
    // Handle touch events
    if (e.touches && e.touches.length > 0) {
        return [
            (e.touches[0].clientX - rect.left) * (canvas.width / rect.width),
            (e.touches[0].clientY - rect.top) * (canvas.height / rect.height)
        ];
    }
    // Handle mouse events
    return [
        (e.clientX - rect.left) * (canvas.width / rect.width),
        (e.clientY - rect.top) * (canvas.height / rect.height)
    ];
}

// Drawing events
function startDrawing(e) {
    e.preventDefault();
    isDrawing = true;
    const [x, y] = getPos(e);
    lastX = x;
    lastY = y;
}

function draw(e) {
    e.preventDefault();
    if (!isDrawing) return;
    const [x, y] = getPos(e);
    ctx.beginPath();
    ctx.moveTo(lastX, lastY);
    ctx.lineTo(x, y);
    ctx.stroke();
    lastX = x;
    lastY = y;
}

function stopDrawing() {
    isDrawing = false;
}

// Mouse events
canvas.addEventListener('mousedown', startDrawing);
canvas.addEventListener('mousemove', draw);
canvas.addEventListener('mouseup', stopDrawing);
canvas.addEventListener('mouseout', stopDrawing);

// Touch events
canvas.addEventListener('touchstart', startDrawing, {passive: false});
canvas.addEventListener('touchmove', draw, {passive: false});
canvas.addEventListener('touchend', stopDrawing);
canvas.addEventListener('touchcancel', stopDrawing);

// Clear function
clearBtn.addEventListener('click', () => {
    initCanvas();
    equationDisplay.textContent = '--';
    resultDisplay.textContent = '--';
});

// Tool switching
penBtn.addEventListener('click', () => {
    isEraser = false;
    penBtn.classList.add('active');
    eraserBtn.classList.remove('active');
    ctx.strokeStyle = '#000000';
    ctx.lineWidth = 4;
});

eraserBtn.addEventListener('click', () => {
    isEraser = true;
    eraserBtn.classList.add('active');
    penBtn.classList.remove('active');
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 30; // Thicker line for easier erasing
});

// Solve function (API Call)
solveBtn.addEventListener('click', async () => {
    // Show loading
    loadingOverlay.classList.remove('hidden');
    equationDisplay.textContent = '...';
    resultDisplay.textContent = '...';
    
    try {
        const dataUrl = canvas.toDataURL('image/png');
        
        const response = await fetch('http://localhost:8000/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ image: dataUrl })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            equationDisplay.textContent = data.equation || 'None';
            resultDisplay.textContent = data.result !== undefined ? data.result : 'Error';
        } else {
            console.error('Server error:', data.detail);
            equationDisplay.textContent = 'Error';
            resultDisplay.textContent = 'Check console';
        }
    } catch (err) {
        console.error('Network error:', err);
        equationDisplay.textContent = 'Network Error';
        resultDisplay.textContent = 'Check backend';
    } finally {
        loadingOverlay.classList.add('hidden');
    }
});
