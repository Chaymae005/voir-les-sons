import { useEffect, useState } from 'react';
import { lireClasses } from '../api';
import { NIVEAUX, majuscule } from '../niveaux';
import type { InfosClasse, Niveau } from '../types';

/** Explique les trois niveaux d'alerte et, sur demande, la liste des sons concernés. */
export function Legende({ seuil }: { seuil: number | null }) {
  const [classes, setClasses] = useState<InfosClasse[]>([]);

  useEffect(() => {
    if (seuil === null) return; // l'API n'est pas encore joignable
    lireClasses().then(setClasses).catch(() => setClasses([]));
  }, [seuil]);

  const niveaux: Niveau[] = ['alerte', 'attention', 'information'];
  return (
    <section className="legende-niveaux" aria-label="Niveaux d’alerte">
      <h2 className="legende-niveaux__titre">Ce que signifient les couleurs</h2>
      <ul className="legende-niveaux__liste">
        {niveaux.map((n) => {
          const sons = classes.filter((c) => c.niveau === n);
          return (
            <li key={n}>
              <details className="niveau-detail">
                <summary>
                  <span className={`pastille pastille--${n}`} />
                  <strong>{NIVEAUX[n].libelle}</strong>
                  <span className="niveau-detail__desc">{NIVEAUX[n].description}</span>
                </summary>
                {sons.length > 0 && (
                  <p className="niveau-detail__sons">{sons.map((c) => majuscule(c.nom)).join(', ')}.</p>
                )}
              </details>
            </li>
          );
        })}
      </ul>
      {seuil !== null && (
        <p className="legende">
          Un son d’alerte est signalé dès que sa probabilité atteint {Math.round(seuil * 100)} %, même s’il n’est pas le plus probable :
          mieux vaut une fausse alerte qu’une alerte manquée.
        </p>
      )}
    </section>
  );
}
