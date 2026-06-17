# 🩺 Détection d'Anomalies Médicales

Ce projet a pour objectif de détecter des **anomalies médicales (maladies)** à partir de **symptômes patients**, en utilisant un modèle de Machine Learning basé sur un **Random Forest**.

---

## 🚀 Installation et Exécution du Projet

### 1️⃣ Cloner le dépôt

```bash
git clone https://github.com/youssef-mseddi/AnomalyDetectionSystem.git
cd AnomalyDetectionSystem
2️⃣ Lancer le backend
Le backend contient le serveur principal de prédiction.
Depuis la racine du projet :

cd backend
## Prérequis

- Python 3.11.9

pip install -r requirements.txt
cd training 
python train_model.py
cd ..
cd backend
python app.py
Le serveur se lance ensuite sur :

http://127.0.0.1:5000/
3️⃣ Utilisation de l'API
Une fois lancé, le serveur permet d’envoyer des symptômes et d’obtenir une prédiction de maladie.
Exemple de requête avec curl :


curl -X POST http://127.0.0.1:5000/predict \
     -H "Content-Type: application/json" \
     -d '{"fever": 1, "cough": 0, "fatigue": 1}'
Réponse attendue :
{
  "prediction": "Grippe"
}
🧠 À propos du modèle
Modèle : RandomForestClassifier

Bruit ajouté sur X et y pour réduire le surapprentissage

Cross-validation 5-fold pour évaluer la robustesse

Accuracy réaliste (inférieure à 1.0)


🩺 Symptômes généraux

Le patient ressent des frissons ou des tremblements.

Le patient présente une fatigue persistante.

Le patient a des maux de tête fréquents.

Le patient souffre de perte d’appétit.

Le patient a de la fièvre ou une fièvre élevée.

Le patient ressent une sueur excessive.

Le patient présente une déshydratation.

Le patient souffre de nausées ou de vomissements.

Le patient rapporte une perte de poids ou un gain de poids inhabituel.

Le patient se sent léthargique ou épuisé.

Le patient a un rythme cardiaque rapide (palpitations).

Le patient ressent une douleur abdominale ou stomacale.

😷 Symptômes respiratoires

Le patient a une toux persistante.

Le patient souffre de difficultés à respirer (essoufflement).

Le patient a une irritation de la gorge ou une gorge sèche.

Le patient présente une congestion nasale ou un nez qui coule.

Le patient a des éternuements fréquents.

Le patient se plaint de mucus ou de crachats (phlegme).

Le patient ressent une douleur thoracique.

🌡️ Symptômes cutanés et dermatologiques

Le patient présente des démangeaisons.

Le patient a une éruption cutanée ou des plaques rouges.

Le patient a des boutons remplis de pus ou des croûtes jaunes.

Le patient a des peaux qui pèlent.

Le patient présente des ongles fragiles ou inflammés.

Le patient a des dents ou tâches argentées sur la peau (psoriasis).

Le patient a des patchs décolorés sur la peau.

🤕 Symptômes articulaires et musculaires

Le patient souffre de douleurs articulaires.

Le patient a des crampes musculaires.

Le patient ressent une faiblesse musculaire.

Le patient a des douleurs au dos, au genou ou à la hanche.

Le patient présente une raideur du cou ou des mouvements limités.

Le patient ressent une douleur lors de la marche.

🧠 Symptômes neurologiques / psychologiques

Le patient présente des étourdissements ou une perte d’équilibre.

Le patient a des troubles de la concentration.

Le patient souffre de tristesse, dépression ou irritabilité.

Le patient a des troubles de la parole (bégaiement, lenteur).

Le patient est sujet à des mouvements involontaires ou une perte de coordination.

Le patient se sent confus ou désorienté (altération sensorielle).

🍽️ Symptômes digestifs

Le patient a des ballonnements ou une distension abdominale.

Le patient souffre de constipation ou de diarrhée.

Le patient ressent une brûlure d’estomac ou une acidité gastrique.

Le patient a des ulcères sur la langue.

Le patient a des gaz fréquents.

Le patient présente un sang dans les selles.

💧 Symptômes urinaires / rénaux

Le patient ressent une douleur pendant la miction.

Le patient remarque une urine foncée ou jaune.

Le patient a une fréquence urinaire élevée.

Le patient perçoit une mauvaise odeur d’urine.

Le patient a une sensation d’inconfort dans la vessie.

👁️ Symptômes oculaires / sensoriels

Le patient a des yeux rouges ou irrités.

Le patient souffre de vision floue.

Le patient a des larmoiements fréquents.

Le patient ressent une douleur derrière les yeux.

Le patient a une perte d’odorat.

🩸 Symptômes spécifiques ou rares

Le patient a un jaunissement de la peau ou des yeux (ictère).

Le patient présente une enflure du visage, du cou ou des jambes.

Le patient souffre d’un goitre (thyroïde visible).

Le patient a reçu une transfusion sanguine récente.

Le patient consomme fréquemment de l’alcool.

Le patient a des antécédents familiaux de maladie.

Le patient présente des règles anormales.
