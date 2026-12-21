# Voir les sons

Application de reconnaissance des sons de l'environnement, pensée pour les personnes sourdes ou malentendantes.
Chaque son est converti en image (spectrogramme de Mel), décrit par des statistiques et des textures LBP, puis classé
par un modèle XGBoost entraîné sur la base ESC-50 (50 classes). Le résultat est restitué par un niveau d'alerte,
une scène dessinée et une phrase descriptive.

## Organisation du projet

```
C:\vision\
├── backend\            API Python (FastAPI) qui fait l'analyse
│   ├── src\            le moteur créé dans les notebooks (config, caracteristiques, alertes, analyse, texte, scene)
│   ├── models\         le modèle entraîné (modele_final.ubj + modele_final.json)
│   ├── main.py         les routes de l'API
│   ├── moteur.py       découpage en tranches, choix de la tranche principale, images pour le navigateur
│   ├── verifier_modele.py
│   └── requirements.txt
├── frontend\           application React (ce que voit l'utilisateur)
│   ├── public\         icône, processeur audio du micro (capture-micro.js)
│   └── src\            composants React, accès au micro, préparation des fichiers audio
└── notebooks\          les notebooks Colab 00 à 06 (exploration, entraînement, évaluation…)
```

## Fonctionnement

```
Navigateur (React, port 5173)                         API Python (FastAPI, port 8000)
- micro, import audio/vidéo                            - lit le WAV, découpe en tranches de 5 s
- décodage, mono, 22 050 Hz, encodage WAV  ──POST──▶   - spectrogramme -> descripteurs -> XGBoost
- affichage : signal, scène, texte,        ◀──JSON──   - règle d'alerte, phrase, scène (PNG)
  probabilités, spectrogramme, chronologie
```

Routes de l'API : `GET /api/sante`, `GET /api/classes`, `POST /api/analyser`. Documentation : http://localhost:8000/docs

## Installation (Windows, une seule fois)

### Backend

Dans un terminal VS Code :

```powershell
cd C:\vision\backend
py -3.13 -m venv .venv            # seulement si .venv n'existe pas encore
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python verifier_modele.py         # vérifie que le modèle se charge
```

### Frontend

Dans un **deuxième** terminal :

```powershell
cd C:\vision\frontend
npm install
```

## Lancer l'application pendant le développement

Deux terminaux, ouverts en même temps :

```powershell
# Terminal 1 : l'API
cd C:\vision\backend
.venv\Scripts\Activate.ps1
python -m uvicorn main:app --reload --port 8000
```

```powershell
# Terminal 2 : React
cd C:\vision\frontend
npm run dev
```

Ouvrir **http://localhost:5173**. Les appels à `/api` sont redirigés vers le port 8000 par Vite.

## Version finale (pour la soutenance)

Compiler le frontend une fois :

```powershell
cd C:\vision\frontend
npm run build
```

Ensuite, un seul terminal suffit : l'API sert aussi l'application compilée (`frontend\dist`).

```powershell
cd C:\vision\backend
.venv\Scripts\Activate.ps1
python -m uvicorn main:app --port 8000
```

Ouvrir **http://localhost:8000**. Aucune connexion Internet n'est nécessaire.

## Remarques

- Le micro du navigateur fonctionne sur `http://localhost` (adresse considérée comme sûre). Les traitements
  automatiques du navigateur (réduction de bruit, annulation d'écho, gain automatique) sont désactivés, car ils
  effaceraient les bruits de l'environnement que l'on veut reconnaître.
- Les fichiers audio et vidéo sont décodés par le navigateur, puis envoyés en WAV mono 22 050 Hz : le serveur
  reçoit toujours le même format, sans avoir besoin de ffmpeg.
- Les versions de numpy, scikit-learn et XGBoost sont fixées dans `requirements.txt` pour correspondre à Colab.
