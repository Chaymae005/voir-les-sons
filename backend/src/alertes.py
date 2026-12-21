# ============================================================
# Informations sur les 50 classes : nom français, famille, niveau d'alerte
# ============================================================

ALERTE, ATTENTION, INFORMATION = 'alerte', 'attention', 'information'

# Seuil de probabilité pour déclencher une alerte rouge (choisi dans le notebook 04)
SEUIL_ALERTE = 0.40

# nom anglais (ESC-50) : (nom français, famille, niveau)
CLASSES = {
    # --- Animaux ---
    'dog':              ('un chien qui aboie',         'animaux',    ATTENTION),
    'rooster':          ('un coq',                     'animaux',    INFORMATION),
    'pig':              ('un cochon',                  'animaux',    INFORMATION),
    'cow':              ('une vache',                  'animaux',    INFORMATION),
    'frog':             ('une grenouille',             'animaux',    INFORMATION),
    'cat':              ('un chat',                    'animaux',    INFORMATION),
    'hen':              ('une poule',                  'animaux',    INFORMATION),
    'insects':          ('des insectes',               'animaux',    INFORMATION),
    'sheep':            ('un mouton',                  'animaux',    INFORMATION),
    'crow':             ('un corbeau',                 'animaux',    INFORMATION),
    # --- Nature et eau ---
    'rain':             ('de la pluie',                'nature',     INFORMATION),
    'sea_waves':        ('des vagues',                 'nature',     INFORMATION),
    'crackling_fire':   ('un feu qui crépite',         'nature',     ALERTE),
    'crickets':         ('des grillons',               'nature',     INFORMATION),
    'chirping_birds':   ('des oiseaux qui chantent',   'nature',     INFORMATION),
    'water_drops':      ("des gouttes d'eau",          'nature',     INFORMATION),
    'wind':             ('du vent',                    'nature',     INFORMATION),
    'pouring_water':    ("de l'eau qu'on verse",       'nature',     INFORMATION),
    'toilet_flush':     ("une chasse d'eau",           'nature',     INFORMATION),
    'thunderstorm':     ('un orage',                   'nature',     ATTENTION),
    # --- Sons humains non vocaux ---
    'crying_baby':      ('un bébé qui pleure',         'humains',    ALERTE),
    'sneezing':         ('un éternuement',             'humains',    ATTENTION),
    'clapping':         ('des applaudissements',       'humains',    INFORMATION),
    'breathing':        ('une respiration',            'humains',    INFORMATION),
    'coughing':         ('quelqu\'un qui tousse',     'humains',    ATTENTION),
    'footsteps':        ('des bruits de pas',          'humains',    ATTENTION),
    'laughing':         ('des rires',                  'humains',    INFORMATION),
    'brushing_teeth':   ('un brossage de dents',       'humains',    INFORMATION),
    'snoring':          ('des ronflements',            'humains',    INFORMATION),
    'drinking_sipping': ("quelqu'un qui boit",         'humains',    INFORMATION),
    # --- Maison ---
    'door_wood_knock':  ('on frappe à la porte',       'maison',     ATTENTION),
    'mouse_click':      ('des clics de souris',        'maison',     INFORMATION),
    'keyboard_typing':  ('quelqu\'un qui tape au clavier', 'maison', INFORMATION),
    'door_wood_creaks': ('une porte qui grince',       'maison',     ATTENTION),
    'can_opening':      ("une canette qu'on ouvre",    'maison',     INFORMATION),
    'washing_machine':  ('une machine à laver',        'maison',     INFORMATION),
    'vacuum_cleaner':   ('un aspirateur',              'maison',     INFORMATION),
    'clock_alarm':      ('un réveil qui sonne',        'maison',     ALERTE),
    'clock_tick':       ("le tic-tac d'une horloge",   'maison',     INFORMATION),
    'glass_breaking':   ('du verre qui se brise',      'maison',     ALERTE),
    # --- Ville et extérieur ---
    'helicopter':       ('un hélicoptère',             'exterieur',  INFORMATION),
    'chainsaw':         ('une tronçonneuse',           'exterieur',  ATTENTION),
    'siren':            ('une sirène',                 'exterieur',  ALERTE),
    'car_horn':         ('un klaxon',                  'exterieur',  ALERTE),
    'engine':           ('un moteur',                  'exterieur',  ATTENTION),
    'train':            ('un train',                   'exterieur',  ATTENTION),
    'church_bells':     ("des cloches d'église",       'exterieur',  INFORMATION),
    'airplane':         ('un avion',                   'exterieur',  INFORMATION),
    'fireworks':        ("des feux d'artifice",        'exterieur',  INFORMATION),
    'hand_saw':         ('une scie à main',            'exterieur',  INFORMATION),
}


def nom_fr(classe):
    return CLASSES[classe][0]

def famille(classe):
    return CLASSES[classe][1]

def niveau(classe):
    return CLASSES[classe][2]
