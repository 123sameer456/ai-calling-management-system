// Modal Functions
function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

function openModal(modalId) {
    document.getElementById(modalId).style.display = 'block';
}

// Close modal when clicking outside
window.onclick = function(event) {
    if (event.target.classList.contains('modal')) {
        event.target.style.display = 'none';
    }
}

// Show Conversation Modal
function showConversation(index) {
    const call = callsData[index];
    const content = document.getElementById('conversationContent');
    
    let html = '';
    
    if (call.messages && call.messages.length > 0) {
        call.messages.forEach(msg => {
            if (msg.message) {
                const roleClass = `message-${msg.role}`;
                html += `
                    <div class="message ${roleClass}">
                        <div class="message-role">${msg.role}</div>
                        <div class="message-text">${escapeHtml(msg.message)}</div>
                    </div>
                `;
            }
        });
    } else {
        html = '<p>No conversation data available.</p>';
    }
    
    content.innerHTML = html;
    openModal('conversationModal');
}

// Show Summary Modal
function showSummary(index) {
    const call = callsData[index];
    const content = document.getElementById('summaryContent');
    
    let html = `
        <div class="stats-grid">
            <div class="stat-item">
                <div class="stat-label">Call ID</div>
                <div class="stat-value" style="font-size: 12px; word-break: break-all;">${call.id || 'N/A'}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Status</div>
                <div class="stat-value">${call.status || 'N/A'}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Ended Reason</div>
                <div class="stat-value" style="font-size: 14px;">${call.endedReason || 'N/A'}</div>
            </div>
        </div>
        <div style="margin-top: 25px;">
            <div class="stat-label" style="font-size: 14px; margin-bottom: 10px;">Summary</div>
            <div style="background: #f7fafc; padding: 15px; border-radius: 8px; line-height: 1.6;">
                ${call.summary || 'No summary available.'}
            </div>
        </div>
    `;
    
    content.innerHTML = html;
    openModal('summaryModal');
}

// Show Transcript Modal
function showTranscript(index) {
    const call = callsData[index];
    const content = document.getElementById('transcriptContent');
    
    let html = '';
    
    if (call.transcript) {
        const lines = call.transcript.split('\n').filter(line => line.trim());
        lines.forEach(line => {
            let roleClass = 'message-user';
            if (line.startsWith('AI:')) {
                roleClass = 'message-bot';
            } else if (line.startsWith('User:')) {
                roleClass = 'message-user';
            }
            
            html += `
                <div class="message ${roleClass}">
                    <div class="message-text">${escapeHtml(line)}</div>
                </div>
            `;
        });
    } else {
        html = '<p>No transcript available.</p>';
    }
    
    content.innerHTML = html;
    openModal('transcriptModal');
}

// Show Stats Modal
function showStats(index) {
    const call = callsData[index];
    const content = document.getElementById('statsContent');
    
    const startedAt = call.startedAt ? new Date(call.startedAt).toLocaleString() : 'N/A';
    const endedAt = call.endedAt ? new Date(call.endedAt).toLocaleString() : 'N/A';
    
    let duration = 'N/A';
    if (call.startedAt && call.endedAt) {
        const start = new Date(call.startedAt);
        const end = new Date(call.endedAt);
        const diff = Math.abs(end - start) / 1000; // seconds
        const minutes = Math.floor(diff / 60);
        const seconds = Math.floor(diff % 60);
        duration = `${minutes}m ${seconds}s`;
    }
    
    let html = `
        <div class="stats-grid">
            <div class="stat-item">
                <div class="stat-label">Call ID</div>
                <div class="stat-value" style="font-size: 11px; word-break: break-all;">${call.id || 'N/A'}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Assistant ID</div>
                <div class="stat-value" style="font-size: 11px; word-break: break-all;">${call.assistantId || 'N/A'}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Status</div>
                <div class="stat-value">${call.status || 'N/A'}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Ended Reason</div>
                <div class="stat-value" style="font-size: 13px;">${call.endedReason || 'N/A'}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Cost</div>
                <div class="stat-value">$${call.cost ? call.cost.toFixed(4) : '0.0000'}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Duration</div>
                <div class="stat-value">${duration}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Started At</div>
                <div class="stat-value" style="font-size: 12px;">${startedAt}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Ended At</div>
                <div class="stat-value" style="font-size: 12px;">${endedAt}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Phone Number</div>
                <div class="stat-value" style="font-size: 14px;">${call.phoneNumber || 'N/A'}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">Messages Count</div>
                <div class="stat-value">${call.messages ? call.messages.length : 0}</div>
            </div>
        </div>
    `;
    
    if (call.recordingUrl) {
        html += `
            <div style="margin-top: 25px;">
                <div class="stat-label" style="font-size: 14px; margin-bottom: 10px;">Recording</div>
                <audio controls style="width: 100%; margin-top: 10px;">
                    <source src="${call.recordingUrl}" type="audio/wav">
                    Your browser does not support the audio element.
                </audio>
            </div>
        `;
    }
    
    content.innerHTML = html;
    openModal('statsModal');
}

// Helper function to escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
