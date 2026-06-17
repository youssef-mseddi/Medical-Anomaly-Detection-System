import os
from pathlib import Path

class Config:
    # Paths
    BASE_DIR = Path(__file__).parent
    MODEL_DIR = BASE_DIR / "models"
    
    # Model files
    TFIDF_FILE = MODEL_DIR / "tfidf.joblib"
    CLASSIFIER_FILE = MODEL_DIR / "classifier.joblib"
    METADATA_FILE = MODEL_DIR / "metadata.json"
    ONTOLOGY_FILE = MODEL_DIR / "medical_ontology.owl"
    
    # API settings
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", "5000"))
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    
    # CORS
    CORS_ORIGINS = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000"
    ]