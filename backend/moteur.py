"""
Moteur d'analyse de l'API.

Il réutilise SANS LES MODIFIER les fichiers de src/ (créés dans les notebooks)
et ajoute ce dont l'API a besoin : découpage en tranches, choix de la tranche
principale, conversion de la scène et du spectrogramme pour le navigateur.
"""
import base64
import io
import threading
import time

import numpy as np
import librosa
from matplotlib.figure import Figure

import alertes
from config import SR, DUREE
from analyse import analyser, mesurer_signal
from texte import generer_texte, nom
from scene import dessiner_scene

TAILLE_TRANCHE = int(SR * DUREE)   # 5 secondes, comme les extraits d'ESC-50
DUREE_MAX = 60                     # on analyse au maximum 60 secondes
SEUIL_SILENCE = 0.05               # en dessous de cette intensité, la tranche est un silence
ORDRE_NIVEAU = {alertes.ALERTE: 0, alertes.ATTENTION: 1, alertes.INFORMATION: 2}

# matplotlib n'aime pas dessiner dans plusieurs fils en même temps :
# ce verrou garantit qu'une seule scène est dessinée à la fois
_verrou_dessin = threading.Lock()


def scene_en_png(resultat):
    """Dessine la scène (scene.py) et la renvoie en image PNG encodée en base64."""
    with _verrou_dessin:
        fig = Figure(figsize=(8, 4.8), dpi=110)     # Figure() : pas gardée en mémoire par matplotlib
        dessiner_scene(resultat, fig.add_subplot())
        tampon = io.BytesIO()                       # un « fichier » en mémoire
        fig.savefig(tampon, format='png', bbox_inches='tight', pad_inches=0.02)
    return 'data:image/png;base64,' + base64.b64encode(tampon.getvalue()).decode('ascii')


def spectrogramme_compact(S_db):
    """Spectrogramme converti en entiers 0-255 (de -80 dB à 0 dB) : plus léger à envoyer."""
    valeurs = ((np.clip(S_db, -80, 0) + 80) / 80 * 255).round().astype(np.uint8)
    return valeurs.tolist()   # liste de 128 lignes ; ligne 0 = bande la plus grave


def candidat(classe, probabilite):
    """Un des 5 sons les plus probables, prêt pour le JSON."""
    return {'classe': classe, 'nom': nom(classe),
            'probabilite': round(float(probabilite), 4), 'niveau': alertes.niveau(classe)}


def analyser_fichier(contenu, modele, fiche):
    """Analyse un fichier audio (ses octets) et renvoie un dictionnaire prêt pour le JSON."""
    t0 = time.perf_counter()

    # 1. Lecture + rééchantillonnage à SR Hz, en mono
    y, _ = librosa.load(io.BytesIO(contenu), sr=SR, mono=True)
    if len(y) < SR // 2:
        raise ValueError("L'enregistrement est trop court (moins d'une demi-seconde).")
    duree = len(y) / SR
    y = y[:SR * DUREE_MAX]

    # 2. Découpage en tranches de 5 s, analyse de chaque tranche
    tranches, resultats = [], []
    for debut in range(0, len(y), TAILLE_TRANCHE):
        morceau = y[debut:debut + TAILLE_TRANCHE]
        if len(morceau) < SR and tranches:      # dernier bout de moins d'1 s : ignoré
            break
        morceau = librosa.util.fix_length(morceau, size=TAILLE_TRANCHE)   # complété par du silence
        t_debut = debut / SR
        t_fin = min(t_debut + DUREE, duree)

        intensite, _ = mesurer_signal(morceau)
        if intensite < SEUIL_SILENCE:           # trop faible : on ne demande rien au modèle
            tranches.append({'debut': t_debut, 'fin': t_fin, 'silence': True,
                             'classe': None, 'nom': None, 'confiance': None, 'niveau': None})
            continue

        r = analyser(morceau, modele, fiche)    # spectrogramme -> modèle -> règle d'alerte
        r['debut'] = t_debut
        resultats.append(r)
        tranches.append({'debut': t_debut, 'fin': t_fin, 'silence': False,
                         'classe': r['classe'], 'nom': nom(r['classe']),
                         'confiance': round(r['confiance'], 4), 'niveau': r['niveau']})

    reponse = {'duree': round(duree, 2), 'tranches': tranches, 'resultat': None, 'resume': ''}

    if not resultats:
        reponse['resume'] = "Aucun son assez fort pour être analysé n'a été détecté."
    else:
        # 3. Tranche principale : le niveau le plus urgent, puis la plus forte confiance
        r = min(resultats, key=lambda x: (ORDRE_NIVEAU[x['niveau']], -x['confiance']))

        # Résumé des sons détectés, dans l'ordre, sans répétition
        if len(tranches) > 1:
            detectes = []
            for x in resultats:
                if nom(x['classe']) not in detectes:
                    detectes.append(nom(x['classe']))
            reponse['resume'] = (f"Sur cet enregistrement de {duree:.0f} secondes, "
                                 f"j'ai détecté : {', '.join(detectes)}.")

        # 4. Tout ce dont l'interface a besoin pour la tranche principale
        reponse['resultat'] = {
            'classe': r['classe'],
            'nom': nom(r['classe']),
            'confiance': round(r['confiance'], 4),
            'niveau': r['niveau'],
            'alerte_prioritaire': r['alerte_prioritaire'],
            'intensite': round(r['intensite'], 3),
            'regularite': round(r['regularite'], 3),
            'debut': r['debut'],
            'texte': generer_texte(r),
            'top': [candidat(c, p) for c, p in r['top']],
            'scene': scene_en_png(r),
            'spectrogramme': {'valeurs': spectrogramme_compact(r['spectrogramme']), 'duree': DUREE},
        }

    reponse['temps_ms'] = round(1000 * (time.perf_counter() - t0))   # temps d'analyse
    return reponse
