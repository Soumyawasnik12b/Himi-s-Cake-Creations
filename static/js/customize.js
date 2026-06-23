// Image Upload Functions
function handleImageUpload(input) {
    const file = input.files[0];
    if (!file) return;
    const allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp'];
    if (!allowedTypes.includes(file.type)) {
        alert('Please upload a valid image file (JPG, PNG, GIF, or WebP)');
        return;
    }
    if (file.size > 16 * 1024 * 1024) {
        alert('File size must be less than 16MB');
        return;
    }
    const formData = new FormData();
    formData.append('reference_image', file);
    const uploadArea = document.getElementById('uploadArea');
    uploadArea.innerHTML = '<p><i class="fas fa-spinner fa-spin"></i> Uploading...</p>';
    fetch('/customize/upload-reference', {method: 'POST', body: formData})
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            document.getElementById('uploadPrompt').style.display = 'none';
            document.getElementById('previewContainer').style.display = 'block';
            document.getElementById('imagePreview').src = data.url;
            document.getElementById('referenceImageFilename').value = data.filename;
            document.getElementById('aiAnalyzerSection').style.display = 'block';
            uploadArea.style.border = '2px dashed #11998e';
            uploadArea.innerHTML = '<input type="file" id="referenceImage" name="reference_image" accept="image/*" style="display:none;" onchange="handleImageUpload(this)"><div id="uploadPrompt" style="display:none;"><i class="fas fa-cloud-upload-alt" style="font-size:2rem;color:#D4AF37;"></i></div><div id="previewContainer"><img id="imagePreview" src="' + data.url + '" style="max-width:100%;max-height:200px;border-radius:10px;"><button type="button" class="btn btn-sm btn-outline-danger mt-2" onclick="removeImage(event)">Remove</button></div>';
        } else {
            alert('Upload failed: ' + data.error);
            location.reload();
        }
    })
    .catch(error => { console.error('Error:', error); alert('Upload failed'); location.reload(); });
}

function removeImage(event) {
    event.stopPropagation();
    document.getElementById('referenceImage').value = '';
    document.getElementById('referenceImageFilename').value = '';
    document.getElementById('aiAnalyzerSection').style.display = 'none';
    document.getElementById('analysisResults').innerHTML = '';
    const uploadArea = document.getElementById('uploadArea');
    uploadArea.style.border = '2px dashed #ddd';
    uploadArea.innerHTML = '<input type="file" id="referenceImage" name="reference_image" accept="image/*" style="display:none;" onchange="handleImageUpload(this)"><div id="uploadPrompt"><i class="fas fa-cloud-upload-alt" style="font-size:2rem;color:#D4AF37;"></i></div><div id="previewContainer" style="display:none;"><img id="imagePreview" style="max-width:100%;max-height:200px;border-radius:10px;"><button type="button" class="btn btn-sm btn-outline-danger mt-2" onclick="removeImage(event)">Remove</button></div>';
}

function analyzeReferenceImage() {
    const filename = document.getElementById('referenceImageFilename').value;
    if (!filename) { alert('Please upload an image first'); return; }
    const formData = new FormData();
    formData.append('reference_image', document.getElementById('referenceImage').files[0]);
    const resultsDiv = document.getElementById('analysisResults');
    resultsDiv.innerHTML = '<p><i class="fas fa-spinner fa-spin"></i> Analyzing your cake design...</p>';
    fetch('/customize/ai-image-analyzer', {method: 'POST', body: formData})
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            let html = '<div class="alert alert-success"><strong>' + data.message + '</strong></div>';
            data.suggestions.forEach((s, i) => { 
                const imgEmoji = getDesignEmoji(s.design);
                html += '<div class="card mb-3"><div class="card-body"><div style="text-align:center;font-size:3rem;margin-bottom:10px;">' + imgEmoji + '</div><h6 class="text-center">' + s.design.toUpperCase() + ' Design</h6><p>' + s.description + '</p><small class="text-muted">' + s.match_reason + '</small><div class="mt-2 text-center"><button class="btn btn-primary btn-sm" data-design="' + s.design + '">Apply This Design</button></div></div></div>'; 
            });
            resultsDiv.innerHTML = html;
            resultsDiv.querySelectorAll('button[data-design]').forEach(btn => {
                btn.onclick = function() { applyDesignSuggestion(this.getAttribute('data-design')); };
            });
        } else { resultsDiv.innerHTML = '<div class="alert alert-danger">Analysis failed</div>'; }
    })
    .catch(error => { resultsDiv.innerHTML = '<div class="alert alert-danger">Error: ' + error.message + '</div>'; });
}

// Get visual emoji representation for design types
function getDesignEmoji(designType) {
    const emojis = {
        'simple': '🎂',
        'elegant': '🏰',
        'premium': '👑',
        'ultra': '💎',
        'floral': '🌸',
        'butterfly': '🦋',
        'unicorn': '🦄',
        'princess': '👸',
        'superhero': '🦸',
        'minion': '😜'
    };
    return emojis[designType] || '🎂';
}

// Generate AI Image
function generateAIImage() {
    const description = document.getElementById('aiDesignInput').value.trim();
    if (!description) { 
        alert('Please describe your dream cake first');
        return; 
    }
    
    // Get selected flavour and design
    const flavourInput = document.querySelector('input[name="flavour"]:checked');
    const designInput = document.querySelector('input[name="design_level"]:checked');
    
    const flavour = flavourInput ? flavourInput.value : 'chocolate';
    const designLevel = designInput ? designInput.value : 'elegant';
    
    const resultsDiv = document.getElementById('aiDesignResults');
    resultsDiv.innerHTML = '<div style="text-align:center;padding:20px;"><p><i class="fas fa-spinner fa-spin"></i> Generating your custom cake image...</p><p class="text-muted">This may take a few seconds...</p></div>';
    
    fetch('/customize/generate-image', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            description: description,
            flavour: flavour,
            design_level: designLevel
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Show the generated image
            let html = '<div class="alert alert-success"><strong>' + data.message + '</strong></div>';
            html += '<div class="card mb-3">';
            html += '<div class="card-body">';
            html += '<h6 class="text-center">Your AI-Generated Cake Design</h6>';
            html += '<p class="text-center text-muted">"' + description + '"</p>';
            html += '<div style="text-align:center;margin:20px 0;">';
            html += '<img src="' + data.image_url + '" style="max-width:100%;border-radius:10px;box-shadow:0 4px 8px rgba(0,0,0,0.1);" alt="AI Generated Cake">';
            html += '</div>';
            html += '<p class="text-center text-muted"><small>Image generated by AI. Final product may vary slightly.</small></p>';
            html += '</div></div>';
            resultsDiv.innerHTML = html;
        } else {
            // Show error or message about API key
            let html = '<div class="alert alert-warning">';
            html += '<strong>AI Image Generation</strong>';
            html += '<p>' + data.error + '</p>';
            html += '<hr>';
            html += '<p class="mb-0">To enable AI image generation:</p>';
            html += '<ol class="text-left">';
            html += '<li>Get an OpenAI API key from <a href="https://platform.openai.com/api-keys" target="_blank">platform.openai.com</a></li>';
            html += '<li>Set it as environment variable: <code>set OPENAI_API_KEY=your-api-key</code></li>';
            html += '<li>Or edit app.py to add your API key</li>';
            html += '</ol>';
            html += '</div>';
            resultsDiv.innerHTML = html;
        }
    })
    .catch(error => { 
        resultsDiv.innerHTML = '<div class="alert alert-danger">Error: ' + error.message + '</div>'; 
    });
}

function generateAIDesign() {
    const description = document.getElementById('aiDesignInput').value.trim();
    if (!description) { alert('Please describe your dream cake'); return; }
    const event = document.querySelector('input[name="event"]:checked')?.value || 'birthday';
    const resultsDiv = document.getElementById('aiDesignResults');
    resultsDiv.innerHTML = '<p><i class="fas fa-spinner fa-spin"></i> Creating your design vision...</p>';
    fetch('/customize/ai-design-generator', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({description: description, event: event})})
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            let html = '<div class="alert alert-info"><strong>' + data.message + '</strong></div>';
            
            // Add Generate AI Image button
            html += '<div class="text-center mb-3">';
            html += '<button class="btn btn-success" onclick="generateAIImage()">';
            html += '<i class="fas fa-magic"></i> Generate AI Image';
            html += '</button>';
            html += '</div>';
            
            // Add visual cake preview
            html += '<div style="text-align:center;margin:20px 0;padding:30px;background:linear-gradient(135deg,#f5f5f5,#e0e0e0);border-radius:15px;">';
            html += '<div style="font-size:4rem;margin-bottom:10px;">🎂</div>';
            html += '<p style="font-style:italic;">"' + description + '"</p>';
            html += '</div>';
            data.suggestions.forEach((s, i) => { 
                const imgEmoji = getDesignEmoji(s.design);
                html += '<div class="card mb-3"><div class="card-body"><div style="text-align:center;font-size:3rem;margin-bottom:10px;">' + imgEmoji + '</div><h6 class="text-center">' + s.design.toUpperCase() + ' (+₹' + s.price + ')</h6><p>' + s.description + '</p><div class="mt-2 text-center"><button class="btn btn-primary btn-sm" data-design="' + s.design + '">Apply This Design</button></div></div></div>'; 
            });
            resultsDiv.innerHTML = html;
            resultsDiv.querySelectorAll('button[data-design]').forEach(btn => {
                btn.onclick = function() { applyDesignSuggestion(this.getAttribute('data-design')); };
            });
        } else { resultsDiv.innerHTML = '<div class="alert alert-danger">Failed to generate suggestions</div>'; }
    })
    .catch(error => { resultsDiv.innerHTML = '<div class="alert alert-danger">Error: ' + error.message + '</div>'; });
}

function applyDesignSuggestion(designId) {
    const card = document.querySelector('input[name="design_level"][value="' + designId + '"]');
    if (card) {
        card.checked = true;
        const optionCard = card.closest('.option-card');
        if (optionCard) {
            document.querySelectorAll('.option-card').forEach(c => c.classList.remove('selected'));
            optionCard.classList.add('selected');
        }
        if (typeof updatePreview === 'function') {
            updatePreview();
        }
        alert('Design applied: ' + designId.toUpperCase() + '! The price will update when you proceed.');
    } else {
        alert('Could not find design option: ' + designId);
    }
}
