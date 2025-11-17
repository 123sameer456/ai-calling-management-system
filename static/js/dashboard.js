// Dashboard JavaScript

function initCharts(data) {
    // Initialize Status Chart
    if (data.statusCounts && Object.keys(data.statusCounts).length > 0) {
        createStatusChart(data.statusCounts);
    }
    
    // Initialize End Reasons Chart
    if (data.endReasons && Object.keys(data.endReasons).length > 0) {
        createEndReasonsChart(data.endReasons);
    }
}

function createStatusChart(statusCounts) {
    const canvas = document.getElementById('statusChart');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const labels = Object.keys(statusCounts);
    const values = Object.values(statusCounts);
    
    const colors = {
        'ended': '#48bb78',
        'in-progress': '#4299e1',
        'failed': '#f56565',
        'queued': '#ed8936'
    };
    
    const backgroundColors = labels.map(label => colors[label] || '#a0aec0');
    
    drawPieChart(ctx, values, backgroundColors, canvas.width, canvas.height);
    createLegend('statusLegend', labels, backgroundColors, values);
}

function createEndReasonsChart(endReasons) {
    const canvas = document.getElementById('endReasonsChart');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const labels = Object.keys(endReasons);
    const values = Object.values(endReasons);
    
    const colors = [
        '#667eea', '#764ba2', '#f093fb', '#4facfe',
        '#43e97b', '#fa709a', '#fee140', '#30cfd0'
    ];
    
    const backgroundColors = labels.map((_, i) => colors[i % colors.length]);
    
    drawPieChart(ctx, values, backgroundColors, canvas.width, canvas.height);
    createLegend('endReasonsLegend', labels, backgroundColors, values);
}

function drawPieChart(ctx, values, colors, width, height) {
    const centerX = width / 2;
    const centerY = height / 2;
    const radius = Math.min(width, height) / 2 - 20;
    
    const total = values.reduce((sum, val) => sum + val, 0);
    let currentAngle = -Math.PI / 2;
    
    // Clear canvas
    ctx.clearRect(0, 0, width, height);
    
    values.forEach((value, index) => {
        const sliceAngle = (value / total) * 2 * Math.PI;
        
        // Draw slice
        ctx.beginPath();
        ctx.arc(centerX, centerY, radius, currentAngle, currentAngle + sliceAngle);
        ctx.lineTo(centerX, centerY);
        ctx.fillStyle = colors[index];
        ctx.fill();
        
        // Draw border
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 2;
        ctx.stroke();
        
        currentAngle += sliceAngle;
    });
    
    // Draw center circle for donut effect
    ctx.beginPath();
    ctx.arc(centerX, centerY, radius * 0.6, 0, 2 * Math.PI);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
}

function createLegend(containerId, labels, colors, values) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    container.innerHTML = '';
    
    labels.forEach((label, index) => {
        const item = document.createElement('div');
        item.className = 'legend-item';
        
        const colorBox = document.createElement('div');
        colorBox.className = 'legend-color';
        colorBox.style.backgroundColor = colors[index];
        
        const text = document.createElement('span');
        text.textContent = `${formatLabel(label)}: ${values[index]}`;
        
        item.appendChild(colorBox);
        item.appendChild(text);
        container.appendChild(item);
    });
}

function formatLabel(label) {
    // Format labels to be more readable
    return label
        .split('-')
        .map(word => word.charAt(0).toUpperCase() + word.slice(1))
        .join(' ');
}

// Auto-resize canvas on window resize
window.addEventListener('resize', function() {
    const statusCanvas = document.getElementById('statusChart');
    const endReasonsCanvas = document.getElementById('endReasonsChart');
    
    if (statusCanvas) {
        statusCanvas.width = statusCanvas.offsetWidth;
        statusCanvas.height = statusCanvas.offsetHeight;
    }
    
    if (endReasonsCanvas) {
        endReasonsCanvas.width = endReasonsCanvas.offsetWidth;
        endReasonsCanvas.height = endReasonsCanvas.offsetHeight;
    }
    
    // Redraw charts if data exists
    if (typeof dashboardData !== 'undefined') {
        initCharts(dashboardData);
    }
});

// Initialize canvas sizes
document.addEventListener('DOMContentLoaded', function() {
    const canvases = document.querySelectorAll('canvas');
    canvases.forEach(canvas => {
        const parent = canvas.parentElement;
        canvas.width = parent.offsetWidth - 32; // Account for padding
        canvas.height = 250;
    });
});
