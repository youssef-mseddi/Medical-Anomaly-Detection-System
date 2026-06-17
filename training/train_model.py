#!/usr/bin/env python3
"""
train_model_ontology_embeddings_with_noise.py
=============================================
Entraînement avancé avec :
- Enrichissement ontologique (OWL / BioPortal)
- Sélection de caractéristiques (Guyon & Elisseeff, 2003)
- Injection de bruit gaussien (Bishop, 1995) pour réduire l'overfitting
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.feature_selection import VarianceThreshold, SelectKBest, mutual_info_classif
from sklearn.metrics import classification_report, accuracy_score
from pathlib import Path
import joblib
import json

# =============================
# Ontologie
# =============================
try:
    from owlready2 import get_ontology
    OWLREADY_AVAILABLE = True
except Exception:
    OWLREADY_AVAILABLE = False


def generate_ontology_embeddings(owl_path: str, uris: list[str]) -> dict:
    """
    Génère des embeddings ontologiques simples (hiérarchie OWL)
    Inspiré de RDF2Vec
    """
    owl_path = Path(owl_path).resolve()
    if not OWLREADY_AVAILABLE or not owl_path.exists():
        print("⚠️ Ontologie indisponible → embeddings nuls.")
        return {uri: np.zeros(5) for uri in uris}

    ont = get_ontology(str(owl_path)).load()
    print(f"🧬 Ontologie chargée : {len(list(ont.classes()))} classes.")

    embeddings = {}
    for uri in uris:
        try:
            cls = ont.search_one(iri=uri)
            if cls is None:
                embeddings[uri] = np.zeros(5)
                continue

            depth = len(list(cls.ancestors()))
            subclasses = len(list(cls.subclasses()))
            superclasses = len(list(cls.is_a))
            props = len(list(cls.get_properties()))

            embeddings[uri] = np.array([
                depth,
                subclasses,
                superclasses,
                props,
                1.0
            ])
        except Exception:
            embeddings[uri] = np.zeros(5)

    print("✅ Embeddings ontologiques générés.")
   
    print(embeddings)
    return embeddings


# =============================
# Bruit gaussien (Bishop, 1995)
# =============================
def add_gaussian_noise(X, noise_level=0.5, random_state=42):
    """
    Ajoute du bruit gaussien proportionnel à l'écart-type
    """
    rng = np.random.default_rng(random_state)
    std = X.std(axis=0)
    noise = rng.normal(0, noise_level * std, X.shape)
    return X + noise


# =============================
# Entraînement principal
# =============================
def train_model(
    data_path="data/enriched_dataset_bioportal.csv",
    owl_path="data/mesh.owl",
    output_dir="backend/models",
    noise_symptoms=0.17,
    noise_ontology=0
):
    # Resolve paths relative to the script directory
    script_dir = Path(__file__).parent
    data_path = script_dir / data_path
    owl_path = script_dir / owl_path
    output_dir = script_dir / output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"📊 Chargement des données : {data_path}")
    df = pd.read_csv(data_path)

    # -------------------------
    # Vérification
    # -------------------------
    required_cols = {"prognosis", "mesh_uri"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Colonnes manquantes : {missing}")

    symptom_cols = [
        c for c in df.columns
        if c not in ["prognosis", "mesh_uri", "mesh_preferred_label"]
    ]

    X = df[symptom_cols].fillna(0).astype(int)
    y = df["prognosis"].astype(str)

    print(f"🧩 {len(symptom_cols)} features symptomatiques.")

    # -------------------------
    # Embeddings ontologiques
    # -------------------------
    uris = df["mesh_uri"].unique()
    embeddings = generate_ontology_embeddings(owl_path, uris)

    emb_matrix = np.array([embeddings[u] for u in df["mesh_uri"]])
    emb_cols = [f"ont_emb_{i}" for i in range(emb_matrix.shape[1])]
    emb_df = pd.DataFrame(emb_matrix, columns=emb_cols)

    X = pd.concat(
        [X.reset_index(drop=True), emb_df.reset_index(drop=True)],
        axis=1
    )

    print(f"🔗 +{len(emb_cols)} features ontologiques.")

    # -------------------------
    # Variance threshold
    # -------------------------
    print("⚙️ Filtrage de variance...")
    var_filter = VarianceThreshold(0.01)
    X_var = var_filter.fit_transform(X)
    kept_features = X.columns[var_filter.get_support()]

    # -------------------------
    # SelectKBest
    # -------------------------
    print("🎯 Sélection par information mutuelle...")
    selector = SelectKBest(mutual_info_classif, k=min(70, X_var.shape[1]))
    X_selected = selector.fit_transform(X_var, y)
    selected_features = kept_features[selector.get_support()]

    print(f"🎯 {len(selected_features)} features finales.")

    # -------------------------
    # Split
    # -------------------------
    X_train, X_test, y_train, y_test = train_test_split(
        X_selected, y,
        test_size=0.3,
        stratify=y,
        random_state=42
    )

    # -------------------------
    # Bruit différencié
    # -------------------------
    print("🔊 Injection de bruit (train uniquement)...")

    ont_idx = [
        i for i, f in enumerate(selected_features)
        if f.startswith("ont_emb")
    ]
    sym_idx = [
        i for i in range(len(selected_features))
        if i not in ont_idx
    ]

    X_train_noisy = X_train.copy()

    # Bruit symptômes
    X_train_noisy[:, sym_idx] = add_gaussian_noise(
        X_train[:, sym_idx],
        noise_level=noise_symptoms
    )

    # Bruit ontologie (plus faible)
    X_train_noisy[:, ont_idx] = add_gaussian_noise(
        X_train[:, ont_idx],
        noise_level=noise_ontology
    )

    # -------------------------
    # Modèle
    # -------------------------
    print("🌲 Entraînement RandomForest régularisé...")
    model = RandomForestClassifier(
        n_estimators=150,
        max_depth=12,
        min_samples_leaf=2,
        class_weight="balanced_subsample",
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train_noisy, y_train)

    # -------------------------
    # Évaluation
    # -------------------------
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)

    print(f"✅ Accuracy test : {acc:.4f}")
    print(classification_report(y_test, y_pred))

    cv_scores = cross_val_score(model, X_train_noisy, y_train, cv=3)
    print(f"📈 CV : {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

    # -------------------------
    # Importances
    # -------------------------
    feat_df = pd.DataFrame({
        "feature": selected_features,
        "importance": model.feature_importances_
    }).sort_values("importance", ascending=False)

    feat_df.to_csv(output_dir / "feature_importances.csv", index=False)

    # -------------------------
    # Sauvegarde
    # -------------------------
    joblib.dump(model, output_dir / "medical_model_ontology_noise.joblib")

    metadata = {
        "selected_features": selected_features.tolist(),
        "ontology_features": emb_cols,
        "noise_symptoms": noise_symptoms,
        "noise_ontology": noise_ontology,
        "accuracy": float(acc),
        "cv_mean": float(cv_scores.mean()),
        "cv_std": float(cv_scores.std())
    }

    with open(output_dir / "metadata_ontology_noise.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print("💾 Modèle + métadonnées sauvegardés.")
    return model, metadata


# =============================
# Main
# =============================
if __name__ == "__main__":
    train_model()
