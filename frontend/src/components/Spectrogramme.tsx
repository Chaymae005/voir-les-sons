import { useEffect, useRef } from 'react';

// Palette « magma » (la même que celle de librosa / matplotlib), du plus faible au plus fort
const MAGMA: [number, number, number][] = [
  [0, 0, 4], [28, 16, 68], [79, 18, 123], [129, 37, 129], [181, 54, 122],
  [229, 80, 100], [251, 135, 97], [254, 194, 135], [252, 253, 191],
];

const TABLE = Array.from({ length: 256 }, (_, v) => {
  const x = (v / 255) * (MAGMA.length - 1);
  const i = Math.min(Math.floor(x), MAGMA.length - 2);
  const t = x - i;
  return MAGMA[i].map((c, k) => Math.round(c + (MAGMA[i + 1][k] - c) * t)) as [number, number, number];
});

/** Dessine le spectrogramme renvoyé par l'API (valeurs 0-255, ligne 0 = graves) dans un canvas. */
export function Spectrogramme({ valeurs, duree }: { valeurs: number[][]; duree: number }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const hauteur = valeurs.length;
  const largeur = valeurs[0]?.length ?? 0;

  useEffect(() => {
    const contexte = canvas.current?.getContext('2d');
    if (!contexte || !largeur) return;
    const image = contexte.createImageData(largeur, hauteur);
    for (let y = 0; y < hauteur; y++) {
      const ligne = valeurs[hauteur - 1 - y]; // graves en bas
      for (let x = 0; x < largeur; x++) {
        const [r, g, b] = TABLE[ligne[x]];
        const p = (y * largeur + x) * 4;
        image.data[p] = r;
        image.data[p + 1] = g;
        image.data[p + 2] = b;
        image.data[p + 3] = 255;
      }
    }
    contexte.putImageData(image, 0, 0);
  }, [valeurs, largeur, hauteur]);

  return (
    <figure className="spectro">
      <div className="spectro__cadre">
        <span className="spectro__axe-y spectro__axe-y--haut">Aigu</span>
        <canvas ref={canvas} width={largeur} height={hauteur} className="spectro__image"
                role="img" aria-label="Spectrogramme de Mel du son analysé" />
        <span className="spectro__axe-y spectro__axe-y--bas">Grave</span>
      </div>
      <div className="spectro__axe-x">
        <span>0 s</span>
        <span>{duree} s</span>
      </div>
      <figcaption className="legende">
        L’image que le modèle analyse : le temps de gauche à droite, les fréquences de bas en haut, l’énergie en couleur.
      </figcaption>
    </figure>
  );
}
