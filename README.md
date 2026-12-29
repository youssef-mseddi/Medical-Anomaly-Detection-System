# Medical Anomaly Detection System

Web application that suggests a possible condition, among 41, from symptoms described in free text in French or English.

> Academic project. It does not provide a medical diagnosis and must not replace a doctor.

## How it works

1. The user describes symptoms in a sentence.
2. The text is matched against 133 known symptoms, using their English names and a dictionary of French synonyms.
3. A Random Forest model predicts the condition from the symptoms found.
4. The application returns the prediction, its confidence and a short piece of advice.

## Installation

Requirements: Python 3.11.

```bash
git clone https://github.com/youssef-mseddi/Medical-Anomaly-Detection-System.git
cd Medical-Anomaly-Detection-System
python -m venv .venv
```

Activate the environment:

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate
```

Install the dependencies and start the application:

```bash
cd backend
pip install -r requirements.txt
python app.py
```

The application opens at http://localhost:5001. The trained model is included, so no training is needed.

## API

| Endpoint | Role |
|---|---|
| `GET /health` | Check that the model is loaded |
| `POST /predict` | Predict a condition from a text |

Example request:

```bash
curl -X POST http://localhost:5001/predict \
     -H "Content-Type: application/json" \
     -d '{"text": "high fever, chills, vomiting, headache, sweating, muscle pain"}'
```

Response, shortened (`probabilities` and `clean_text` are also returned):

```json
{
  "prediction": "Malaria",
  "confidence": 0.90,
  "solution": "Consulter un médecin pour un test sanguin et traitement antipaludéen."
}
```

## Training experiments and MeSH ontology

`training/train_model.py` explores ways to make the model more robust:

- **MeSH ontology:** conditions are linked to MeSH concepts, and features are computed from their position in the hierarchy with owlready2.
- **Feature selection:** variance threshold, then mutual information.
- **Gaussian noise** added to the training data to reduce overfitting.

These experiments are separate from the application, which uses a Random Forest trained on symptoms only. The ontology file `training/data/mesh.owl` is not included in the repository. Without it, the ontology features are set to zero and removed by the feature selection.

## Project structure

| Path | Role |
|---|---|
| `backend/app.py` | Flask server and API |
| `backend/anomaly_model.py` | Text matching and prediction |
| `backend/symptom_mapping.py` | French synonyms for the symptoms |
| `backend/frontend/` | Web interface |
| `backend/models/` | Model used by the application |
| `training/` | Datasets, training script and experimental models |

## Technologies

Python, Scikit-learn, Flask, owlready2, HTML, JavaScript

## Limitations

- The recorded test accuracy is 100%, but it is not a reliable measure: 4,616 of the 4,920 rows in the dataset are duplicates, so the same cases appear in both training and test data.
- Symptoms are found by exact expression, so spelling mistakes and unlisted synonyms are missed.
- The model always returns a condition, even when no symptom is recognized.
