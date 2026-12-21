# ============================================================
# Chaîne son -> image (spectrogramme) -> vecteur de caractéristiques
# ============================================================
import numpy as np
import librosa
from skimage.feature import local_binary_pattern

from config import SR, DUREE, N_FFT, HOP, N_MELS, N_MFCC, N_ZONES, LBP_ECHELLES


# ---------- Étape 1 : prétraitement ----------
def charger_son(chemin):
    """Lit un fichier audio, le rééchantillonne à SR et l'ajuste à DUREE secondes."""
    y, _ = librosa.load(chemin, sr=SR, mono=True)          # lecture + rééchantillonnage
    return librosa.util.fix_length(y, size=int(SR * DUREE))  # coupe ou complète par du silence


# ---------- Étape 2 : son -> image ----------
def spectrogramme_db(y):
    """Spectrogramme de Mel en décibels : image de N_MELS lignes x ~216 colonnes."""
    S = librosa.feature.melspectrogram(y=y, sr=SR, n_fft=N_FFT, hop_length=HOP, n_mels=N_MELS)
    return librosa.power_to_db(S, ref=np.max)   # le point le plus fort vaut 0 dB, le reste est négatif


# ---------- Méthode A : statistiques du spectrogramme de Mel ----------
def vecteur_mel(S_db):
    """Moyenne et variance de chaque bande de fréquence (sur le temps) -> 2 x N_MELS valeurs."""
    return np.concatenate([S_db.mean(axis=1), S_db.var(axis=1)])


# ---------- Méthode A' : statistiques des MFCC ----------
def vecteur_mfcc(S_db):
    """Moyenne et variance de N_MFCC coefficients -> 2 x N_MFCC valeurs."""
    mfcc = librosa.feature.mfcc(S=S_db, n_mfcc=N_MFCC)   # calculés à partir du même spectrogramme
    return np.concatenate([mfcc.mean(axis=1), mfcc.var(axis=1)])


# ---------- Méthode B : texture LBP de l'image ----------
def en_image(S_db):
    """Convertit le spectrogramme (de -80 à 0 dB) en image en niveaux de gris (0 à 255)."""
    S = np.clip(S_db, -80, 0)
    return ((S + 80) / 80 * 255).astype(np.uint8)


def vecteur_lbp(S_db):
    """Histogrammes LBP par zone de fréquence et par échelle."""
    image = en_image(S_db)
    zones = np.array_split(image, N_ZONES, axis=0)   # découpage en bandes horizontales (graves -> aigus)
    histogrammes = []
    for zone in zones:
        for P, R in LBP_ECHELLES:
            codes = local_binary_pattern(zone, P, R, method='uniform')   # un code de texture par pixel
            hist, _ = np.histogram(codes, bins=P + 2, range=(0, P + 2), density=True)
            histogrammes.append(hist)
    return np.concatenate(histogrammes)


# ---------- Tout en une fois ----------
def toutes_caracteristiques(y):
    """Calcule les trois vecteurs pour un signal déjà chargé."""
    S_db = spectrogramme_db(y)
    return vecteur_mel(S_db), vecteur_mfcc(S_db), vecteur_lbp(S_db)
