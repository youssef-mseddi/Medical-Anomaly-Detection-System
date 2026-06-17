from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from anomaly_model import MedicalAnomalyDetector
import os

# Configuration du Flask
app = Flask(__name__, static_folder="frontend")  # dossier frontend pour HTML/CSS/JS
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
detector = MedicalAnomalyDetector(os.path.join(BASE_DIR, "models"))

# --- SERVIR LE FRONT-END ---
@app.route('/')
def home_page():
    # Sert index.html
    return send_from_directory(app.static_folder, "index.html")

@app.route('/<path:path>')
def static_files(path):
    # Sert CSS, JS, images etc.
    return send_from_directory(app.static_folder, path)

# --- ENDPOINTS API ---
@app.route('/health')
def health():
    return jsonify({
        "status": "healthy" if detector.loaded else "loading",
        "models_loaded": detector.loaded
    })

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({"error": "Le texte est requis"}), 400

        text = data['text'].strip()
        if not text:
            return jsonify({"error": "Le texte ne peut pas être vide"}), 400

        # Prédiction
        result = detector.predict(text)
        return jsonify(result)

    except Exception as e:
        return jsonify({"error": f"Erreur interne: {str(e)}"}), 500

@app.route('/load_models', methods=['POST'])
def load_models():
    success = detector.load_models()
    return jsonify({
        "success": success,
        "message": "Modèles rechargés" if success else "Erreur lors du chargement"
    })

if __name__ == '__main__':
    print("🚀 Démarrage de l'API de détection d'anomalies médicales...")
    detector.load_models()
    app.run(host='0.0.0.0', port=5001, debug=True)
