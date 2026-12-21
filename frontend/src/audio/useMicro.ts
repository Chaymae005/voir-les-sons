import { useCallback, useEffect, useRef, useState } from 'react';
import { concatener, type SonBrut } from './wav';

export type EtatMicro = 'inactif' | 'demarrage' | 'actif';

interface Options {
  /** Garder tout l'enregistrement pour le rendre à l'arrêt (mode « Enregistrer »). */
  conserver: boolean;
  /** Arrêt automatique après cette durée, en secondes. */
  dureeMax?: number;
  /** Appelée à l'arrêt avec l'enregistrement complet (si conserver = true). */
  onFin?: (son: SonBrut) => void;
  /** Appelée toutes les `dureeTranche` secondes (mode « Écoute continue »). */
  onTranche?: (son: SonBrut) => void;
  dureeTranche?: number;
}

interface Session {
  contexte: AudioContext | null;
  flux: MediaStream | null;
  noeud: AudioWorkletNode | null;
  morceaux: Float32Array[];
  total: number;
  tranche: Float32Array[];
  totalTranche: number;
  frequence: number;
}

function messageErreur(erreur: unknown): string {
  if (erreur instanceof DOMException) {
    if (erreur.name === 'NotAllowedError')
      return 'L’accès au micro a été refusé. Autorisez-le dans le navigateur (icône à gauche de l’adresse), puis réessayez.';
    if (erreur.name === 'NotFoundError') return 'Aucun micro n’a été détecté sur cet appareil.';
    if (erreur.name === 'NotReadableError') return 'Le micro est déjà utilisé par une autre application.';
  }
  return 'Le micro n’a pas pu être démarré.';
}

/**
 * Capture du micro avec la Web Audio API.
 * Les traitements automatiques du navigateur (réduction de bruit, annulation d'écho,
 * gain automatique) sont désactivés : ils sont faits pour la voix et effaceraient
 * justement les bruits de l'environnement que l'on veut reconnaître.
 */
export function useMicro(options: Options) {
  const [etat, setEtat] = useState<EtatMicro>('inactif');
  const [niveau, setNiveau] = useState(0);
  const [duree, setDuree] = useState(0);
  const [erreur, setErreur] = useState<string | null>(null);

  const opts = useRef(options);
  opts.current = options;

  const session = useRef<Session>({
    contexte: null, flux: null, noeud: null, morceaux: [], total: 0, tranche: [], totalTranche: 0, frequence: 48000,
  });

  const liberer = useCallback(() => {
    const s = session.current;
    if (s.noeud) {
      s.noeud.port.onmessage = null;
      s.noeud.disconnect();
    }
    s.flux?.getTracks().forEach((piste) => piste.stop());
    if (s.contexte && s.contexte.state !== 'closed') void s.contexte.close();
    s.contexte = null;
    s.flux = null;
    s.noeud = null;
  }, []);

  const arreter = useCallback(() => {
    const s = session.current;
    if (!s.contexte) return;
    const son = opts.current.conserver && s.total > 0
      ? { samples: concatener(s.morceaux, s.total), sampleRate: s.frequence }
      : null;
    liberer();
    s.morceaux = [];
    s.tranche = [];
    s.totalTranche = 0;
    setEtat('inactif');
    setNiveau(0);
    if (son) opts.current.onFin?.(son);
  }, [liberer]);

  const recevoir = useCallback((bloc: Float32Array) => {
    const s = session.current;
    if (opts.current.conserver) s.morceaux.push(bloc);
    s.total += bloc.length;

    let somme = 0;
    for (let i = 0; i < bloc.length; i++) somme += bloc[i] * bloc[i];
    setNiveau(Math.min(1, Math.sqrt(somme / bloc.length) * 5));
    setDuree(s.total / s.frequence);

    if (opts.current.onTranche) {
      s.tranche.push(bloc);
      s.totalTranche += bloc.length;
      if (s.totalTranche >= (opts.current.dureeTranche ?? 5) * s.frequence) {
        const son = { samples: concatener(s.tranche, s.totalTranche), sampleRate: s.frequence };
        s.tranche = [];
        s.totalTranche = 0;
        opts.current.onTranche(son);
      }
    }

    const max = opts.current.dureeMax;
    if (max && s.total >= max * s.frequence) arreter();
  }, [arreter]);

  /** Renvoie true si le micro a bien démarré. */
  const demarrer = useCallback(async (): Promise<boolean> => {
    if (session.current.contexte) return true;
    setErreur(null);
    if (!navigator.mediaDevices?.getUserMedia) {
      setErreur('Le micro n’est accessible que sur une adresse sécurisée (http://localhost ou https).');
      return false;
    }
    setEtat('demarrage');
    try {
      const flux = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false, channelCount: 1 },
      });
      session.current.flux = flux;
      const contexte = new AudioContext();
      session.current.contexte = contexte;
      await contexte.audioWorklet.addModule('/capture-micro.js');

      const source = contexte.createMediaStreamSource(flux);
      const noeud = new AudioWorkletNode(contexte, 'capture-micro');
      const muet = contexte.createGain(); // relié à la sortie pour que le traitement tourne, sans son
      muet.gain.value = 0;
      source.connect(noeud);
      noeud.connect(muet);
      muet.connect(contexte.destination);
      noeud.port.onmessage = (evenement: MessageEvent<Float32Array>) => recevoir(evenement.data);

      Object.assign(session.current, {
        noeud, morceaux: [], total: 0, tranche: [], totalTranche: 0, frequence: contexte.sampleRate,
      });
      setDuree(0);
      setEtat('actif');
      return true;
    } catch (e) {
      liberer();
      setEtat('inactif');
      setErreur(messageErreur(e));
      return false;
    }
  }, [liberer, recevoir]);

  useEffect(() => liberer, [liberer]);

  return { etat, niveau, duree, erreur, demarrer, arreter };
}
