// DOM Elements
const promptInput = document.getElementById('promptInput');
const generateBtn = document.getElementById('generateBtn');
const clearBtn = document.getElementById('clearBtn');
const wordCount = document.getElementById('wordCount');
const statusMessage = document.getElementById('statusMessage');
const downloadSection = document.getElementById('downloadSection');
const downloadBtn = document.getElementById('downloadBtn');
const btnText = document.getElementById('btnText');
const btnLoader = document.getElementById('btnLoader');

let downloadUrl = null;

// Word counter
promptInput.addEventListener('input', () => {
    const text = promptInput.value.trim();
    const words = text ? text.split(/\s+/).length : 0;
    wordCount.textContent = `Words: ${words}/500`;
    
    // Disable generate button if empty
    if (text.length === 0) {
        generateBtn.disabled = true;
    } else {
        generateBtn.disabled = false;
    }
});

// Clear button
clearBtn.addEventListener('click', () => {
    promptInput.value = '';
    wordCount.textContent = 'Words: 0/500';
    hideStatus();
    hideDownload();
    generateBtn.disabled = true;
});

// Generate button
generateBtn.addEventListener('click', async () => {
    const prompt = promptInput.value.trim();
    
    if (!prompt) {
        showStatus('Please enter a prompt', 'error');
        return;
    }
    
    // Disable button and show loader
    generateBtn.disabled = true;
    btnText.style.display = 'none';
    btnLoader.style.display = 'block';
    
    hideStatus();
    hideDownload();
    
    try {
        const response = await fetch('/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ prompt }),
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            downloadUrl = data.download_url;
            showDownload();
            showStatus('Document generated successfully! Click below to download.', 'info');
        } else {
            showStatus(data.error || 'An error occurred while generating the document', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showStatus('Network error. Please check your connection and try again.', 'error');
    } finally {
        // Re-enable button and hide loader
        generateBtn.disabled = false;
        btnText.style.display = 'block';
        btnLoader.style.display = 'none';
    }
});

// Download button
downloadBtn.addEventListener('click', () => {
    if (downloadUrl) {
        window.location.href = downloadUrl;
    }
});

// Helper functions
function showStatus(message, type) {
    statusMessage.textContent = message;
    statusMessage.className = `status-message ${type}`;
    statusMessage.style.display = 'block';
}

function hideStatus() {
    statusMessage.style.display = 'none';
}

function showDownload() {
    downloadSection.style.display = 'block';
}

function hideDownload() {
    downloadSection.style.display = 'none';
}

// Initialize
generateBtn.disabled = true;
