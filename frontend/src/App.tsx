import { useCallback, useRef, useState } from 'react';
import { analyserSon } from './api';
import { decoderFichier, preparerEnvoi, type SonBrut } from './audio/wav';
import { Capture, type Mode } from './components/Capture';
import { FilContinu, type ElementFil } from './components/FilContinu';
import { Legende } from './components/Legende';
import { Resultat } from './components/Resultat';
import { StatutModele } from './components/StatutModele';
import type { InfosModele, ReponseAnalyse } from './types';

type Etat =
  | { type: 'vide' }
  | { type: 'chargement'; message: string }
  | { type: 'ok'; reponse: ReponseAnalyse }
  | { type: 'erreur'; message: string };

const messageDe = (e: unknown) => (e instanceof Error ? e.message : 'Une erreur inattendue est survenue.');

export function App() {
  const [mode, setMode] = useState<Mode>('enregistrer');
  const [infos, setInfos] = useState<InfosModele | null>(null);
  const [etat, setEtat] = useState<Etat>({ type: 'vide' });
  const [apercu, setApercu] = useState<{ url: string; origine: string } | null>(null);
  const [fil, setFil] = useState<ElementFil[]>([]);
  const [ecoute, setEcoute] = useState(false);
  const [erreurContinu, setErreurContinu] = useState<string | null>(null);
  const [flash, setFlash] = useState(false);
  const requetesEnCours = useRef(0);
  const compteur = useRef(0);

  const onInfos = useCallback((i: InfosModele | null) => setInfos(i), []);

  const definirApercu = useCallback((wav: Blob, origine: string) => {
    setApercu((precedent) => {
      if (precedent) URL.revokeObjectURL(precedent.url);
      return { url: URL.createObjectURL(wav), origine };
    });
  }, []);

  // Alerte rouge : l'écran clignote et le téléphone vibre (pour une personne qui n'entend pas)
  const signalerAlerte = useCallback((reponse: ReponseAnalyse) => {
    if (reponse.resultat?.niveau !== 'alerte') return;
    setFlash(true);
    navigator.vibrate?.([300, 150, 300, 150, 300]);
    window.setTimeout(() => setFlash(false), 1800);
  }, []);

  const analyser = useCallback(async (son: SonBrut, origine: string) => {
    setEtat({ type: 'chargement', message: 'Analyse du son…' });
    try {
      const { wav } = await preparerEnvoi(son);
      definirApercu(wav, origine);
      const reponse = await analyserSon(wav);
      setEtat({ type: 'ok', reponse });
      signalerAlerte(reponse);
    } catch (e) {
      setEtat({ type: 'erreur', message: messageDe(e) });
    }
  }, [definirApercu, signalerAlerte]);

  const importer = useCallback(async (fichier: File) => {
    setEtat({ type: 'chargement', message: `Lecture de « ${fichier.name} »…` });
    try {
      const son = await decoderFichier(fichier);
      await analyser(son, `Fichier importé : ${fichier.name}`);
    } catch (e) {
      setEtat({ type: 'erreur', message: messageDe(e) });
    }
  }, [analyser]);

  const analyserTranche = useCallback(async (son: SonBrut) => {
    if (requetesEnCours.current >= 2) return; // le serveur est en retard : on saute cette tranche
    requetesEnCours.current += 1;
    try {
      const { wav } = await preparerEnvoi(son);
      const reponse = await analyserSon(wav);
      compteur.current += 1;
      const element = { id: compteur.current, heure: new Date(), reponse };
      setFil((precedent) => [element, ...precedent].slice(0, 60));
      setErreurContinu(null);
      signalerAlerte(reponse);
    } catch (e) {
      setErreurContinu(messageDe(e));
    } finally {
      requetesEnCours.current -= 1;
    }
  }, [signalerAlerte]);

  const changerEcoute = useCallback((active: boolean) => {
    setEcoute(active);
    if (active) {
      setFil([]);
      setErreurContinu(null);
    }
  }, []);

  return (
    <>
      <div className={flash ? 'flash flash--actif' : 'flash'} aria-hidden="true" />

      <header className="entete">
        <div className="marque">
          <img src="/icone.svg" alt="" className="marque__logo" />
          <div>
            <h1 className="marque__nom">Voir les sons</h1>
            <p className="marque__slogan">Les bruits de votre environnement, rendus visibles</p>
          </div>
        </div>
        <StatutModele onInfos={onInfos} />
      </header>

      <main className="page">
        <aside className="colonne-capture">
          <Capture mode={mode} onMode={setMode} occupe={etat.type === 'chargement'} onSon={analyser}
                   onFichier={importer} onTranche={analyserTranche} onEcoute={changerEcoute} apercu={apercu} />
          <Legende seuil={infos?.seuil_alerte ?? null} />
        </aside>

        <div className="colonne-resultat">
          {mode === 'continu' ? (
            <>
              {erreurContinu && <p className="message message--erreur" role="alert">{erreurContinu}</p>}
              <FilContinu fil={fil} ecoute={ecoute} />
            </>
          ) : etat.type === 'vide' ? (
            <section className="accueil">
              <h2 className="accueil__titre">Que se passe-t-il autour de vous ?</h2>
              <p className="accueil__texte">
                Enregistrez quelques secondes de son, importez un fichier audio ou vidéo, ou lancez l’écoute continue.
                L’application affiche le son reconnu avec une couleur selon l’urgence, une scène dessinée et une description.
              </p>
            </section>
          ) : etat.type === 'chargement' ? (
            <section className="attente" aria-busy="true" aria-live="polite">
              <span className="attente__onde" aria-hidden="true"><span /><span /><span /><span /><span /></span>
              <p>{etat.message}</p>
            </section>
          ) : etat.type === 'erreur' ? (
            <section className="message message--erreur message--grand" role="alert">
              <h2>L’analyse n’a pas abouti</h2>
              <p>{etat.message}</p>
            </section>
          ) : (
            <Resultat reponse={etat.reponse} />
          )}
        </div>
      </main>

      <footer className="bas-de-page">
        Projet de vision par ordinateur : chaque son est converti en spectrogramme de Mel, une image décrite
        par des statistiques et des textures LBP, puis classée par un modèle entraîné sur la base ESC-50.
      </footer>
    </>
  );
}
