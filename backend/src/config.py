# ============================================================
# Réglages communs à tout le projet
# ============================================================

SR = 22050      # fréquence d'échantillonnage (Hz) après rééchantillonnage
DUREE = 5.0     # durée d'un extrait (secondes)
N_FFT = 2048    # taille d'une fenêtre d'analyse (≈ 93 ms)
HOP = 512       # décalage entre deux fenêtres (≈ 23 ms)
N_MELS = 128    # nombre de bandes de Mel
N_MFCC = 20     # nombre de coefficients MFCC

# Descripteur LBP
N_ZONES = 4                         # découpage de l'image en zones de fréquence
LBP_ECHELLES = [(8, 1), (16, 2)]    # (nombre de voisins P, rayon R)

GRAINE = 42     # graine aléatoire, pour des résultats reproductibles
