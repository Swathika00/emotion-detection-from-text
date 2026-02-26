const API_URL = 'http://localhost:5000';

// Check API health on load
window.addEventListener('DOMContentLoaded', () => {
    checkHealth();
});

async function checkHealth() {
    try {
        const response = await fetch(`${API_URL}/health`);
        const data = await response.json();
        
        if (!data.model_loaded || !data.tokenizer_loaded) {
            showError('Model or tokenizer not loaded. Please ensure the model is trained and files are available.');
        }
    } catch (error) {
        console.error('Health check failed:', error);
        showError('Cannot connect to the API server. Please ensure the Flask server is running on port 5000.');
    }
}

async function analyzeEmotion() {
    const textInput = document.getElementById('textInput');
    const text = textInput.value.trim();
    
    // Hide previous results/errors
    document.getElementById('resultSection').style.display = 'none';
    document.getElementById('errorSection').style.display = 'none';
    
    // Validate input
    if (!text) {
        showError('Please enter some text to analyze.');
        return;
    }
    
    // Show loading state
    const btn = document.getElementById('analyzeBtn');
    const btnText = document.getElementById('btnText');
    const btnLoader = document.getElementById('btnLoader');
    
    btn.disabled = true;
    btnText.textContent = 'Analyzing...';
    btnLoader.style.display = 'inline-block';
    
    try {
        const response = await fetch(`${API_URL}/predict`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ text: text })
        });
        
        const data = await response.json();
        
        if (data.success) {
            displayResult(data);
        } else {
            showError(data.error || 'An error occurred during analysis.');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Failed to connect to the server. Please ensure the Flask server is running.');
    } finally {
        // Reset button state
        btn.disabled = false;
        btnText.textContent = 'Analyze Emotion';
        btnLoader.style.display = 'none';
    }
}

function displayResult(data) {
    const { emotion, confidence, probabilities, text } = data;
    
    // Update emotion badge
    const emotionBadge = document.getElementById('emotionBadge');
    const emotionText = document.getElementById('emotionText');
    
    emotionBadge.className = `emotion-badge ${emotion.toLowerCase()}`;
    emotionText.textContent = emotion;
    
    // Update confidence
    document.getElementById('confidenceValue').textContent = confidence;
    
    // Update analyzed text
    document.getElementById('analyzedText').textContent = text;
    
    // Update probabilities
    const probabilitiesList = document.getElementById('probabilitiesList');
    probabilitiesList.innerHTML = '';
    
    // Sort probabilities by value (descending)
    const sortedProbs = Object.entries(probabilities)
        .sort((a, b) => b[1] - a[1]);
    
    sortedProbs.forEach(([emotionName, prob]) => {
        const probItem = document.createElement('div');
        probItem.className = 'probability-item';
        
        const label = document.createElement('div');
        label.className = 'probability-label';
        label.innerHTML = `
            <span>${emotionName}</span>
            <span>${(prob * 100).toFixed(2)}%</span>
        `;
        
        const barContainer = document.createElement('div');
        barContainer.className = 'probability-bar-container';
        
        const bar = document.createElement('div');
        bar.className = `probability-bar ${emotionName.toLowerCase()}`;
        bar.style.width = `${prob * 100}%`;
        bar.textContent = prob > 0.05 ? `${(prob * 100).toFixed(1)}%` : '';
        
        barContainer.appendChild(bar);
        probItem.appendChild(label);
        probItem.appendChild(barContainer);
        probabilitiesList.appendChild(probItem);
    });
    
    // Show result section
    document.getElementById('resultSection').style.display = 'block';
    
    // Scroll to result
    document.getElementById('resultSection').scrollIntoView({ 
        behavior: 'smooth', 
        block: 'nearest' 
    });
}

function showError(message) {
    const errorSection = document.getElementById('errorSection');
    const errorMessage = document.getElementById('errorMessage');
    
    errorMessage.textContent = message;
    errorSection.style.display = 'block';
    
    // Scroll to error
    errorSection.scrollIntoView({ 
        behavior: 'smooth', 
        block: 'nearest' 
    });
}

// Allow Enter key to submit (Ctrl+Enter or Cmd+Enter)
document.getElementById('textInput').addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        analyzeEmotion();
    }
});





