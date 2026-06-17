import os
import json
import joblib
import numpy as np
import pandas as pd
import re
from pathlib import Path

# ✅ Import du fichier de synonymes français
from symptom_mapping import symptom_mapping

# --- Ontologie (facultatif)
try:
    from owlready2 import get_ontology, sync_reasoner_pellet
    OWLREADY2_AVAILABLE = True
except Exception:
    OWLREADY2_AVAILABLE = False


class MedicalOntologyHelper:
    def __init__(self, owl_path=None):
        self.owl_path = owl_path
        self.ont = None
        if owl_path and OWLREADY2_AVAILABLE:
            try:
                self.ont = get_ontology(Path(owl_path).as_uri()).load()
                print("[ONT] Ontologie chargée:", owl_path)
            except Exception as e:
                print("[ONT] Erreur chargement:", e)
                self.ont = None
        else:
            self.ont = None

    def suggest_solution(self, predicted_label):
        fallback = {
            "Fungal infection": "Traitement antifongique recommandé (topique ou oral). Consulter un dermatologue.",
            "Malaria": "Consulter un médecin pour un test sanguin et traitement antipaludéen.",
            "Diabetes": "Vérifier le taux de sucre et consulter un endocrinologue.",
            "Normal": "Aucune anomalie détectée.",
        }
        return fallback.get(predicted_label, "Consultation médicale recommandée pour diagnostic précis.")


class MedicalAnomalyDetector:
    def __init__(self, model_dir="backend/models", owl_path=None):
        self.model_dir = Path(model_dir)
        self.model = None
        self.metadata = None
        self.loaded = False
        self.ontology = MedicalOntologyHelper(owl_path)
        self.symptom_terms = {}
        self.french_mapping = symptom_mapping  # 🔥 ajout du dictionnaire FR
        self.load_models()

    def load_models(self):
        try:
            model_path = self.model_dir / "medical_model.joblib"
            meta_path = self.model_dir / "metadata.json"
            if not model_path.exists() or not meta_path.exists():
                raise FileNotFoundError("Modèle ou metadata absent. Exécute train_model.py avant.")

            self.model = joblib.load(model_path)
            with open(meta_path, "r", encoding="utf-8") as f:
                self.metadata = json.load(f)

            # Colonnes des symptômes
            symptom_cols = self.metadata.get("symptom_columns", [])
            for col in symptom_cols:
                variants = set()
                variants.add(col)
                variants.add(col.replace("_", " ").lower())
                variants = {v.strip() for v in variants if v}
                self.symptom_terms[col] = sorted(list(variants))

            self.loaded = True
            print(f"✅ Modèle chargé ({len(self.symptom_terms)} symptômes)")
            return True
        except Exception as e:
            print("❌ Erreur chargement modèle:", e)
            self.loaded = False
            return False

    def clean_text(self, text):
        txt = text.lower()
        txt = re.sub(r"[^a-zàâçéèêëîïôûùüÿñæœ\s\-']", " ", txt)
        txt = re.sub(r"\s+", " ", txt).strip()
        return txt

    def text_to_symptom_vector(self, text):
        if not self.loaded:
            raise RuntimeError("Modèle non chargé.")

        text_clean = self.clean_text(text)
        vec = []

        # 🔥 Pour chaque symptôme du modèle (en anglais)
        for symptom_col in self.symptom_terms.keys():
            found = 0

            # Vérifie si le mot-clé anglais ou français est présent
            en_variants = self.symptom_terms[symptom_col]
            fr_variants = self.french_mapping.get(symptom_col, [])

            all_terms = set(en_variants) | set(fr_variants)

            for term in all_terms:
                if len(term) < 3:
                    continue
                pattern = r'\b' + re.escape(term.lower()) + r'\b'
                if re.search(pattern, text_clean):
                    found = 1
                    break

            vec.append(found)

        return np.array(vec).reshape(1, -1), text_clean

    def predict(self, text):
        if not self.loaded:
            return {"error": "Modèle non chargé"}

        x_vec, cleaned = self.text_to_symptom_vector(text)
        probs = self.model.predict_proba(x_vec)[0]
        pred = self.model.predict(x_vec)[0]
        confidence = float(np.max(probs))

        proba_map = {cls: float(p) for cls, p in zip(self.model.classes_, probs)}
        solution = self.ontology.suggest_solution(pred)

        return {
            "prediction": str(pred),
            "confidence": confidence,
            "probabilities": proba_map,
            "clean_text": cleaned,
            "solution": solution
        }
