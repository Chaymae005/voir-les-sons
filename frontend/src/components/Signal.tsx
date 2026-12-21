import { NIVEAUX, majuscule, pourcentage } from '../niveaux';
import type { Niveau } from '../types';
import { IconeNiveau } from './Icones';

interface Props {
  niveau: Niveau;
  nom: string;
  confiance: number;
  precaution?: boolean;
  compact?: boolean;
}

/** Le panneau de signal : la première chose que voit l'utilisateur, colorée selon l'urgence. */
export function Signal({ niveau, nom, confiance, precaution = false, compact = false }: Props) {
  const infos = NIVEAUX[niveau];
  return (
    <section className={`signal signal--${niveau}${compact ? ' signal--compact' : ''}`} role="status" aria-live="assertive">
      <div className="signal__icone">
        <IconeNiveau niveau={niveau} taille={compact ? 30 : 44} />
      </div>
      <div className="signal__corps">
        <p className="signal__niveau">
          <strong>{infos.libelle}</strong> {infos.description}
        </p>
        <h2 className="signal__son">{majuscule(nom)}</h2>
        <p className="signal__details">
          <span>Confiance {pourcentage(confiance)}</span>
          {precaution && <span className="signal__pastille">Déclenchée par précaution</span>}
        </p>
      </div>
    </section>
  );
}

export function SignalSilence() {
  return (
    <section className="signal signal--silence" role="status" aria-live="polite">
      <div className="signal__corps">
        <p className="signal__niveau"><strong>Silence</strong></p>
        <h2 className="signal__son">Aucun son détecté</h2>
        <p className="signal__details"><span>Le volume était trop faible pour être analysé.</span></p>
      </div>
    </section>
  );
}
