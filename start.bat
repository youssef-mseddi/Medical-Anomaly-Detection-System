@echo off
title Medical Anomaly Detection System
echo ========================================
echo    Medical Anomaly Detection System
echo ========================================
echo.

echo 📦 Vérification de l'installation Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python n'est pas installé ou n'est pas dans le PATH
    echo 🔗 Veuillez installer Python depuis python.org
    pause
    exit /b 1
)

echo ✅ Python est installé

echo.
echo 🚀 Démarrage du système...
echo.

echo 1. Installation des dépendances backend...
cd backend
pip install -r requirements.txt

echo.
echo 2. Entraînement du modèle...
cd ..\training
python train_model.py

echo.
echo 3. Démarrage du serveur backend...
start cmd /k "cd ..\backend && python app.py"

echo.
echo 4. Démarrage du serveur frontend...
timeout /t 3 /nobreak >nul
start cmd /k "cd ..\frontend && python -m http.server 8000"

echo.
echo ✅ Système démarré avec succès!
echo 🌐 Frontend: http://localhost:8000
echo 🔧 Backend:  http://localhost:5000
echo.
echo Appuyez sur une touche pour fermer...
pause >nul