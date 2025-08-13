/**
 * DataPilot Base JavaScript
 * Core functionality for all DataPilot tools
 */

// Global DataPilot namespace
window.DataPilot = window.DataPilot || {};

// Configuration
DataPilot.config = {
    apiBaseUrl: '/datapilot/',
    maxFileSize: 10 * 1024 * 1024, // 10MB
    allowedFileTypes: ['csv', 'xlsx', 'xls', 'json'],
    toastDuration: 5000
};

// Utility Functions
DataPilot.utils = {
    /**
     * Show toast notification
     */
    showToast: function(message, type = 'success') {
        const toastContainer = document.querySelector('.toast-container') || this.createToastContainer();
        
        const toast = document.createElement('div');
        toast.className = `toast toast-${type} show`;
        toast.innerHTML = `
            <div class="toast-body d-flex align-items-center">
                <i class="fas fa-${this.getToastIcon(type)} me-2"></i>
                <span class="flex-grow-1">${message}</span>
                <button type="button" class="btn-close btn-close-white ms-2" data-bs-dismiss="toast"></button>
            </div>
        `;
        
        toastContainer.appendChild(toast);
        
        // Auto-remove after duration
        setTimeout(() => {
            if (toast.parentNode) {
                toast.remove();
            }
        }, DataPilot.config.toastDuration);
        
        return toast;
    },
    
    createToastContainer: function() {
        const container = document.createElement('div');
        container.className = 'toast-container';
        document.body.appendChild(container);
        return container;
    },
    
    getToastIcon: function(type) {
        const icons = {
            success: 'check-circle',
            error: 'exclamation-circle',
            warning: 'exclamation-triangle',
            info: 'info-circle'
        };
        return icons[type] || 'info-circle';
    },
    
    /**
     * Format file size in human readable format
     */
    formatFileSize: function(bytes) {
        if (bytes === 0) return '0 B';
        
        const k = 1024;
        const sizes = ['B', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        
        return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
    },
    
    /**
     * Validate file before upload
     */
    validateFile: function(file) {
        const errors = [];
        
        // Check file size
        if (file.size > DataPilot.config.maxFileSize) {
            errors.push(`File too large. Maximum size is ${this.formatFileSize(DataPilot.config.maxFileSize)}.`);
        }
        
        // Check file type
        const extension = file.name.split('.').pop().toLowerCase();
        if (!DataPilot.config.allowedFileTypes.includes(extension)) {
            errors.push(`Invalid file type. Supported: ${DataPilot.config.allowedFileTypes.join(', ').toUpperCase()}`);
        }
        
        return {
            valid: errors.length === 0,
            errors: errors
        };
    },
    
    /**
     * Copy text to clipboard
     */
    copyToClipboard: function(text, button = null) {
        navigator.clipboard.writeText(text).then(() => {
            this.showToast('Code copied to clipboard!', 'success');
            
            if (button) {
                const originalText = button.textContent;
                button.textContent = 'Copied!';
                button.classList.add('btn-success');
                
                setTimeout(() => {
                    button.textContent = originalText;
                    button.classList.remove('btn-success');
                }, 2000);
            }
        }).catch(err => {
            this.showToast('Failed to copy to clipboard', 'error');
            console.error('Copy failed:', err);
        });
    },
    
    /**
     * Make API request with error handling
     */
    apiRequest: function(url, options = {}) {
        const defaultOptions = {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
            }
        };
        
        const finalOptions = { ...defaultOptions, ...options };
        
        return fetch(url, finalOptions)
            .then(response => {
                if (!response.ok) {
                    throw new Error(`HTTP ${response.status}: ${response.statusText}`);
                }
                return response.json();
            })
            .catch(error => {
                console.error('API Request failed:', error);
                this.showToast(`Request failed: ${error.message}`, 'error');
                throw error;
            });
    },
    
    /**
     * Debounce function calls
     */
    debounce: function(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }
};

// File Upload Handler
DataPilot.fileUpload = {
    init: function() {
        this.setupDragAndDrop();
        this.setupFileInput();
    },
    
    setupDragAndDrop: function() {
        const uploadZones = document.querySelectorAll('.file-upload-zone');
        
        uploadZones.forEach(zone => {
            zone.addEventListener('dragover', this.handleDragOver.bind(this));
            zone.addEventListener('dragleave', this.handleDragLeave.bind(this));
            zone.addEventListener('drop', this.handleDrop.bind(this));
            zone.addEventListener('click', this.handleClick.bind(this));
        });
    },
    
    setupFileInput: function() {
        const fileInputs = document.querySelectorAll('input[type="file"]');
        
        fileInputs.forEach(input => {
            input.addEventListener('change', this.handleFileSelect.bind(this));
        });
    },
    
    handleDragOver: function(e) {
        e.preventDefault();
        e.currentTarget.classList.add('dragover');
    },
    
    handleDragLeave: function(e) {
        e.preventDefault();
        e.currentTarget.classList.remove('dragover');
    },
    
    handleDrop: function(e) {
        e.preventDefault();
        e.currentTarget.classList.remove('dragover');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            this.processFile(files[0], e.currentTarget);
        }
    },
    
    handleClick: function(e) {
        const fileInput = e.currentTarget.querySelector('input[type="file"]') || 
                         document.querySelector('input[type="file"]');
        if (fileInput) {
            fileInput.click();
        }
    },
    
    handleFileSelect: function(e) {
        const file = e.target.files[0];
        if (file) {
            const uploadZone = document.querySelector('.file-upload-zone');
            this.processFile(file, uploadZone);
        }
    },
    
    processFile: function(file, uploadZone) {
        const validation = DataPilot.utils.validateFile(file);
        
        if (!validation.valid) {
            validation.errors.forEach(error => {
                DataPilot.utils.showToast(error, 'error');
            });
            return;
        }
        
        // Update UI to show file selected
        if (uploadZone) {
            uploadZone.innerHTML = `
                <div class="file-selected">
                    <i class="fas fa-file-alt fa-3x text-success mb-3"></i>
                    <h5>${file.name}</h5>
                    <p class="text-muted">${DataPilot.utils.formatFileSize(file.size)}</p>
                    <button type="button" class="btn btn-outline-danger btn-sm" onclick="DataPilot.fileUpload.clearFile(this)">
                        <i class="fas fa-times me-1"></i>
                        Remove
                    </button>
                </div>
            `;
        }
        
        // Trigger file processing if callback exists
        if (window.onFileSelected && typeof window.onFileSelected === 'function') {
            window.onFileSelected(file);
        }
    },
    
    clearFile: function(button) {
        const uploadZone = button.closest('.file-upload-zone');
        if (uploadZone) {
            uploadZone.innerHTML = `
                <div class="upload-content">
                    <i class="fas fa-cloud-upload-alt upload-icon"></i>
                    <h5>Drop your file here</h5>
                    <p class="text-muted">or click to browse files</p>
                    <small class="text-muted">Supported: CSV, Excel, JSON (max 10MB)</small>
                </div>
            `;
        }
        
        // Clear file input
        const fileInput = document.querySelector('input[type="file"]');
        if (fileInput) {
            fileInput.value = '';
        }
    }
};

// Quality Score Animation
DataPilot.qualityGauge = {
    animate: function(element, targetScore) {
        const gauge = element.querySelector('.gauge-fill');
        const scoreText = element.querySelector('.score');
        
        if (!gauge || !scoreText) return;
        
        let currentScore = 0;
        const increment = targetScore / 50; // 50 steps
        
        const animation = setInterval(() => {
            currentScore += increment;
            
            if (currentScore >= targetScore) {
                currentScore = targetScore;
                clearInterval(animation);
            }
            
            gauge.style.setProperty('--score', currentScore);
            scoreText.textContent = Math.round(currentScore);
        }, 20);
    }
};

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    // Initialize file upload
    DataPilot.fileUpload.init();
    
    // Initialize quality gauges
    document.querySelectorAll('.quality-gauge').forEach(gauge => {
        const score = parseInt(gauge.querySelector('.score').textContent);
        DataPilot.qualityGauge.animate(gauge, score);
    });
    
    // Initialize copy buttons
    document.querySelectorAll('.copy-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const codeElement = this.closest('.code-display').querySelector('code') || 
                              this.closest('.code-display');
            const code = codeElement.textContent;
            DataPilot.utils.copyToClipboard(code, this);
        });
    });
    
    // Initialize tooltips
    if (typeof bootstrap !== 'undefined') {
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }
});

// Export for global access
window.DataPilot = DataPilot;