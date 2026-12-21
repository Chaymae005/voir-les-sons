import { NIVEAUX, majuscule, pourcentage } from '../niveaux';
import type { ReponseAnalyse } from '../types';
import { Signal } from './Signal';

export interface ElementFil {
  id: number;
  heure: Date;
  reponse: ReponseAnalyse;
}

const heure = (d: Date) => d.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit', second: '2-digit' });

/** Écoute continue : le dernier son reconnu en grand, puis l'historique des analyses. */
export function FilContinu({ fil, ecoute }: { fil: ElementFil[]; ecoute: boolean }) {
  const dernier = fil.find((e) => e.reponse.resultat !== null);
  const r = dernier?.reponse.resultat;

  return (
    <div className="resultat">
      {r ? (
        <Signal niveau={r.niveau} nom={r.nom} confiance={r.confiance} precaution={r.alerte_prioritaire} />
      ) : (
        <section className="signal signal--silence" role="status">
          <div className="signal__corps">
            <p className="signal__niveau"><strong>{ecoute ? 'À l’écoute' : 'Écoute arrêtée'}</strong></p>
            <h2 className="signal__son">{ecoute ? 'Rien de notable pour l’instant' : 'Aucun son reconnu'}</h2>
            <p className="signal__details"><span>La première analyse arrive 5 secondes après le démarrage.</span></p>
          </div>
        </section>
      )}

      <div className="feuille">
        {r && dernier && (
          <div className="feuille__haut">
            <figure className="scene">
              <img src={r.scene} alt={`Scène dessinée : ${r.nom}`} className="scene__image" />
            </figure>
            <div className="description">
              <p className="description__resume">Dernier son reconnu à {heure(dernier.heure)}</p>
              <p className="description__texte">{r.texte}</p>
            </div>
          </div>
        )}

        <section className="zone">
          <h3 className="zone__titre">Historique de l’écoute</h3>
          {fil.length === 0 ? (
            <p className="legende">Les analyses apparaîtront ici, la plus récente en premier.</p>
          ) : (
            <ol className="historique">
              {fil.map((e) => {
                const x = e.reponse.resultat;
                return (
                  <li key={e.id} className="historique__ligne">
                    <span className="historique__heure">{heure(e.heure)}</span>
                    <span className={`pastille pastille--${x ? x.niveau : 'silence'}`} />
                    <span className="historique__nom">{x ? majuscule(x.nom) : 'Silence'}</span>
                    <span className="historique__niveau">{x ? NIVEAUX[x.niveau].libelle : ''}</span>
                    <span className="historique__confiance">{x ? pourcentage(x.confiance) : ''}</span>
                  </li>
                );
              })}
            </ol>
          )}
        </section>
      </div>
    </div>
  );
}
