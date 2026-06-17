class MedicalAnomalyDetector {
    constructor() {
        this.apiBaseUrl = 'http://localhost:5001';
        this.initializeEventListeners();
        this.checkAPIHealth();
    }

    initializeEventListeners() {
        const analyzeBtn = document.getElementById('analyze-btn');
        const textarea = document.getElementById('symptoms-description');

        analyzeBtn.addEventListener('click', () => this.analyzeSymptoms());
        
        textarea.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && e.ctrlKey) {
                this.analyzeSymptoms();
            }
        });
    }

    async checkAPIHealth() {
        try {
            const response = await fetch(`${this.apiBaseUrl}/health`);
            const data = await response.json();
            
            if (data.models_loaded) {
                this.showNotification('✅ API et modèles prêts', 'success');
            } else {
                this.showNotification('⚠️ Modèles en cours de chargement...', 'warning');
            }
        } catch (error) {
            console.error('API health check failed:', error);
            this.showNotification('❌ API non disponible', 'error');
        }
    }

    async analyzeSymptoms() {
        const text = document.getElementById('symptoms-description').value.trim();
        
        if (!text) {
            this.showNotification('Veuillez décrire les symptômes', 'warning');
            return;
        }

        // Show loading
        this.showLoading(true);
        this.hideResults();

        try {
            const response = await fetch(`${this.apiBaseUrl}/predict`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ text: text })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || 'Erreur lors de l\'analyse');
            }

            this.displayResults(result);
            
        } catch (error) {
            console.error('Analysis error:', error);
            this.showNotification(`Erreur: ${error.message}`, 'error');
        } finally {
            this.showLoading(false);
        }
    }

    displayResults(result) {
        this.displayAnomalyCard(result);
        this.displaySolutions(result);
        this.displayProbabilities(result);
        this.showResults();
    }

    displayAnomalyCard(result) {
        const anomalyCard = document.getElementById('anomaly-card');
        const isAnomaly = result.prediction !== 'Normal';
        
        const cardClass = isAnomaly ? 'bg-red-50 border-l-4 border-red-400' : 'bg-green-50 border-l-4 border-green-400';
        const icon = isAnomaly ? 'alert-triangle' : 'check-circle';
        const iconColor = isAnomaly ? 'text-red-400' : 'text-green-400';
        const title = isAnomaly ? 'Anomalie Médicale Détectée' : 'Aucune Anomalie Détectée';
        const titleColor = isAnomaly ? 'text-red-800' : 'text-green-800';
        
        anomalyCard.innerHTML = `
            <div class="${cardClass} p-4 rounded-r-lg">
                <div class="flex items-start">
                    <div class="flex-shrink-0">
                        <i data-feather="${icon}" class="h-6 w-6 ${iconColor}"></i>
                    </div>
                    <div class="ml-3 flex-1">
                        <h3 class="text-sm font-medium ${titleColor}">
                            ${title}
                        </h3>
                        <div class="mt-2 text-sm">
                            <div class="flex justify-between items-start">
                                <div>
                                    <p class="${isAnomaly ? 'text-red-700' : 'text-green-700'} font-semibold">
                                        ${result.prediction}
                                    </p>
                                    <p class="text-gray-600 text-xs mt-1">
                                        Confiance: <span class="font-mono">${(result.confidence * 100).toFixed(1)}%</span>
                                    </p>
                                </div>
                                ${isAnomaly ? 
                                    '<span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800">URGENT</span>' : 
                                    '<span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">NORMAL</span>'
                                }
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        feather.replace();
    }

    displaySolutions(result) {
        const solutionsList = document.getElementById('solutions-list');
        
        const solutions = result.solution.split('\n').filter(s => s.trim());
        
        solutionsList.innerHTML = solutions.map((solution, index) => `
            <div class="flex items-start p-3 bg-white rounded-lg border border-gray-200 hover:border-blue-300 transition duration-200">
                <div class="flex-shrink-0 mt-1">
                    <div class="w-6 h-6 rounded-full bg-blue-100 flex items-center justify-center">
                        <span class="text-xs font-semibold text-blue-600">${index + 1}</span>
                    </div>
                </div>
                <div class="ml-3">
                    <p class="text-sm text-gray-800">${solution}</p>
                </div>
            </div>
        `).join('');
    }

    displayProbabilities(result) {
        const probabilitiesList = document.getElementById('probabilities-list');
        
        if (!result.probabilities) {
            probabilitiesList.innerHTML = '<p class="text-gray-500">Probabilités non disponibles</p>';
            return;
        }

        const sortedProbabilities = Object.entries(result.probabilities)
            .sort(([,a], [,b]) => b - a);
        
        probabilitiesList.innerHTML = sortedProbabilities.map(([label, prob]) => {
            const percentage = (prob * 100).toFixed(1);
            const width = `${percentage}%`;
            
            return `
                <div class="flex items-center justify-between py-1">
                    <span class="text-sm font-medium text-gray-700 w-40 truncate">${label}</span>
                    <div class="flex-1 mx-3">
                        <div class="w-full bg-gray-200 rounded-full h-2">
                            <div class="bg-gradient-to-r from-blue-500 to-purple-600 h-2 rounded-full transition-all duration-500" 
                                 style="width: ${width}"></div>
                        </div>
                    </div>
                    <span class="text-sm font-mono text-gray-600 w-12 text-right">${percentage}%</span>
                </div>
            `;
        }).join('');
    }

    showLoading(show) {
        const loading = document.getElementById('loading');
        const analyzeBtn = document.getElementById('analyze-btn');
        
        if (show) {
            loading.classList.remove('hidden');
            analyzeBtn.disabled = true;
            analyzeBtn.innerHTML = '<i data-feather="loader" class="animate-spin mr-2"></i>Analyse en cours...';
        } else {
            loading.classList.add('hidden');
            analyzeBtn.disabled = false;
            analyzeBtn.innerHTML = '<i data-feather="search" class="mr-2"></i>Analyser les Symptômes';
        }
        feather.replace();
    }

    showResults() {
        document.getElementById('results').classList.remove('hidden');
        // Smooth scroll to results
        document.getElementById('results').scrollIntoView({ 
            behavior: 'smooth', 
            block: 'start' 
        });
    }

    hideResults() {
        document.getElementById('results').classList.add('hidden');
    }

    showNotification(message, type = 'info') {
        // Remove existing notifications
        const existingNotifications = document.querySelectorAll('.custom-notification');
        existingNotifications.forEach(notif => notif.remove());

        const types = {
            success: 'bg-green-50 border-green-400 text-green-800',
            error: 'bg-red-50 border-red-400 text-red-800',
            warning: 'bg-yellow-50 border-yellow-400 text-yellow-800',
            info: 'bg-blue-50 border-blue-400 text-blue-800'
        };

        const notification = document.createElement('div');
        notification.className = `custom-notification fixed top-4 right-4 ${types[type]} border-l-4 p-4 rounded shadow-lg z-50 max-w-sm`;
        notification.innerHTML = `
            <div class="flex items-center">
                <i data-feather="${type === 'success' ? 'check-circle' : type === 'error' ? 'x-circle' : type === 'warning' ? 'alert-triangle' : 'info'}" 
                   class="mr-2"></i>
                <span>${message}</span>
            </div>
        `;

        document.body.appendChild(notification);
        feather.replace();

        // Auto remove after 5 seconds
        setTimeout(() => {
            notification.remove();
        }, 5000);
    }
}

// Components
class NavBar extends HTMLElement {
    connectedCallback() {
        this.innerHTML = `
            <nav class="bg-white shadow-lg border-b border-gray-200">
                <div class="max-w-7xl mx-auto px-4">
                    <div class="flex justify-between items-center h-16">
                        <div class="flex items-center space-x-3">
                            <div class="bg-blue-600 p-2 rounded-lg">
                                <i data-feather="activity" class="h-6 w-6 text-white"></i>
                            </div>
                            <div>
                                <h1 class="text-xl font-bold text-gray-800">Medical Owl Detective</h1>
                                <p class="text-xs text-gray-500">Détection d'Anomalies Médicales</p>
                            </div>
                        </div>
                        <div class="flex items-center space-x-4">
                            <span id="api-status" class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                                <span class="w-2 h-2 bg-green-400 rounded-full mr-1"></span>
                                API Connectée
                            </span>
                        </div>
                    </div>
                </div>
            </nav>
        `;
    }
}

class Footer extends HTMLElement {
    connectedCallback() {
        this.innerHTML = `
            <footer class="bg-white border-t border-gray-200 mt-12">
                <div class="max-w-7xl mx-auto py-8 px-4">
                    <div class="text-center text-gray-600">
                        <p class="flex items-center justify-center space-x-2">
                            <i data-feather="shield" class="h-4 w-4"></i>
                            <span>Systeme de détection d'anomalies médicales - Outil d'aide à la décision</span>
                        </p>
                        <p class="text-sm mt-2 text-gray-500">
                            ⚠️ Cet outil ne remplace pas un diagnostic médical professionnel
                        </p>
                    </div>
                </div>
            </footer>
        `;
    }
}

// Register custom elements
customElements.define('custom-navbar', NavBar);
customElements.define('custom-footer', Footer);

// Initialize application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new MedicalAnomalyDetector();
    feather.replace();
});