import { useRef, useState, type DragEvent } from 'react';
import { useMicro } from '../audio/useMicro';
import { DUREE_MAX, type SonBrut } from '../audio/wav';
import { chrono } from '../niveaux';
import { IconeFichier, IconeMicro, IconeOndes, IconeStop } from './Icones';
import { VuMetre } from './VuMetre';

export type Mode = 'enregistrer' | 'importer' | 'continu';

interface Props {
  mode: Mode;
  onMode: (mode: Mode) => void;
  occupe: boolean;
  /** Un son complet à analyser (enregistrement terminé ou fichier importé). */
  onSon: (son: SonBrut, origine: string) => void;
  onFichier: (fichier: File) => void;
  /** Une tranche de 5 s en écoute continue. */
  onTranche: (son: SonBrut) => void;
  onEcoute: (active: boolean) => void;
  apercu: { url: string; origine: string } | null;
}

const ONGLETS: { id: Mode; libelle: string }[] = [
  { id: 'enregistrer', libelle: 'Enregistrer' },
  { id: 'importer', libelle: 'Importer' },
  { id: 'continu', libelle: 'Écoute continue' },
];

export function Capture({ mode, onMode, occupe, onSon, onFichier, onTranche, onEcoute, apercu }: Props) {
  const micro = useMicro({
    conserver: mode === 'enregistrer',
    dureeMax: mode === 'enregistrer' ? DUREE_MAX : undefined,
    onFin: (son) => onSon(son, 'Enregistrement au micro'),
    onTranche: mode === 'continu' ? onTranche : undefined,
    dureeTranche: 5,
  });
  const actif = micro.etat !== 'inactif';

  const [survol, setSurvol] = useState(false);
  const champFichier = useRef<HTMLInputElement>(null);

  const deposer = (evenement: DragEvent<HTMLLabelElement>) => {
    evenement.preventDefault();
    setSurvol(false);
    const fichier = evenement.dataTransfer.files[0];
    if (fichier) onFichier(fichier);
  };

  const basculerEcoute = async () => {
    if (actif) {
      micro.arreter();
      onEcoute(false);
    } else {
      if (await micro.demarrer()) onEcoute(true);
    }
  };

  return (
    <section className="capture" aria-label="Source du son">
      <div className="onglets" role="tablist" aria-label="Mode de capture">
        {ONGLETS.map((onglet) => (
          <button key={onglet.id} role="tab" type="button" aria-selected={mode === onglet.id}
                  className={mode === onglet.id ? 'onglet onglet--actif' : 'onglet'}
                  disabled={actif || occupe} onClick={() => onMode(onglet.id)}>
            {onglet.libelle}
          </button>
        ))}
      </div>

      {mode === 'enregistrer' && (
        <div className="panneau" role="tabpanel">
          <button type="button" className={actif ? 'bouton-micro bouton-micro--actif' : 'bouton-micro'}
                  onClick={() => (actif ? micro.arreter() : void micro.demarrer())} disabled={occupe || micro.etat === 'demarrage'}
                  aria-label={actif ? 'Arrêter et analyser' : 'Commencer l’enregistrement'}>
            {actif ? <IconeStop taille={40} /> : <IconeMicro taille={44} />}
          </button>
          {actif ? (
            <>
              <p className="panneau__titre">
                <span className="compteur">{chrono(micro.duree)}</span> sur {chrono(DUREE_MAX)}
              </p>
              <VuMetre niveau={micro.niveau} />
              <p className="panneau__aide">Appuyez à nouveau pour arrêter : l’analyse démarre aussitôt.</p>
            </>
          ) : (
            <>
              <p className="panneau__titre">Commencer l’enregistrement</p>
              <p className="panneau__aide">Jusqu’à une minute. Le son est découpé en tranches de 5 secondes, chacune est analysée.</p>
            </>
          )}
        </div>
      )}

      {mode === 'importer' && (
        <div className="panneau" role="tabpanel">
          <label className={survol ? 'depot depot--survol' : 'depot'}
                 onDragOver={(e) => { e.preventDefault(); setSurvol(true); }}
                 onDragLeave={() => setSurvol(false)} onDrop={deposer}>
            <IconeFichier taille={36} />
            <span className="depot__titre">Déposez un fichier ici</span>
            <span className="depot__aide">ou cliquez pour le choisir</span>
            <input ref={champFichier} type="file" accept="audio/*,video/*" className="masque" disabled={occupe}
                   onChange={(e) => {
                     const fichier = e.target.files?.[0];
                     if (fichier) onFichier(fichier);
                     e.target.value = '';
                   }} />
          </label>
          <p className="panneau__aide">Audio ou vidéo : wav, mp3, m4a, ogg, mp4, webm. Seule la première minute est analysée.</p>
        </div>
      )}

      {mode === 'continu' && (
        <div className="panneau" role="tabpanel">
          <button type="button" className={actif ? 'bouton-micro bouton-micro--actif' : 'bouton-micro'}
                  onClick={basculerEcoute} disabled={micro.etat === 'demarrage'}
                  aria-label={actif ? 'Arrêter l’écoute' : 'Démarrer l’écoute continue'}>
            {actif ? <IconeStop taille={40} /> : <IconeOndes taille={44} />}
          </button>
          {actif ? (
            <>
              <p className="panneau__titre">Écoute en cours depuis <span className="compteur">{chrono(micro.duree)}</span></p>
              <VuMetre niveau={micro.niveau} />
              <p className="panneau__aide">Une analyse toutes les 5 secondes. Une alerte fait clignoter l’écran et vibrer le téléphone.</p>
            </>
          ) : (
            <>
              <p className="panneau__titre">Démarrer l’écoute continue</p>
              <p className="panneau__aide">L’application écoute en permanence et vous prévient dès qu’un son important est reconnu.</p>
            </>
          )}
        </div>
      )}

      {micro.erreur && <p className="message message--erreur" role="alert">{micro.erreur}</p>}

      {apercu && mode !== 'continu' && (
        <div className="apercu">
          <p className="apercu__titre">{apercu.origine}</p>
          <audio controls src={apercu.url} className="apercu__lecteur" />
        </div>
      )}
    </section>
  );
}
