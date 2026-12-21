// Préparation du son dans le navigateur avant l'envoi à l'API :
// décodage (audio ou vidéo), passage en mono, rééchantillonnage à 22 050 Hz, encodage WAV.
// Le serveur reçoit donc toujours le même format, quelle que soit la source.

export const FREQUENCE_ENVOI = 22050;
export const DUREE_MAX = 60; // secondes

export interface SonBrut {
  samples: Float32Array;
  sampleRate: number;
}

export function concatener(morceaux: Float32Array[], total: number): Float32Array {
  const sortie = new Float32Array(total);
  let position = 0;
  for (const morceau of morceaux) {
    sortie.set(morceau.subarray(0, Math.min(morceau.length, total - position)), position);
    position += morceau.length;
    if (position >= total) break;
  }
  return sortie;
}

/** Décode un fichier audio ou vidéo (wav, mp3, m4a, ogg, mp4, webm…) en un signal mono. */
export async function decoderFichier(fichier: File): Promise<SonBrut> {
  const donnees = await fichier.arrayBuffer();
  const contexte = new AudioContext();
  try {
    const audio = await contexte.decodeAudioData(donnees);
    const mono = new Float32Array(audio.length);
    for (let c = 0; c < audio.numberOfChannels; c++) {
      const canal = audio.getChannelData(c);
      for (let i = 0; i < canal.length; i++) mono[i] += canal[i] / audio.numberOfChannels;
    }
    return { samples: mono, sampleRate: audio.sampleRate };
  } catch {
    throw new Error('Ce fichier ne peut pas être lu. Essayez un fichier wav, mp3, m4a ou mp4.');
  } finally {
    void contexte.close();
  }
}

async function reechantillonner(son: SonBrut): Promise<Float32Array> {
  if (son.sampleRate === FREQUENCE_ENVOI) return son.samples;
  const longueur = Math.ceil((son.samples.length * FREQUENCE_ENVOI) / son.sampleRate);
  const hors_ligne = new OfflineAudioContext(1, longueur, FREQUENCE_ENVOI);
  const tampon = hors_ligne.createBuffer(1, son.samples.length, son.sampleRate);
  tampon.getChannelData(0).set(son.samples);
  const source = hors_ligne.createBufferSource();
  source.buffer = tampon;
  source.connect(hors_ligne.destination);
  source.start();
  const rendu = await hors_ligne.startRendering();
  return rendu.getChannelData(0);
}

function encoderWav(samples: Float32Array, frequence: number): Blob {
  const tampon = new ArrayBuffer(44 + samples.length * 2);
  const vue = new DataView(tampon);
  const texte = (position: number, valeur: string) => {
    for (let i = 0; i < valeur.length; i++) vue.setUint8(position + i, valeur.charCodeAt(i));
  };
  texte(0, 'RIFF');
  vue.setUint32(4, 36 + samples.length * 2, true);
  texte(8, 'WAVE');
  texte(12, 'fmt ');
  vue.setUint32(16, 16, true); // taille du bloc « fmt »
  vue.setUint16(20, 1, true); // PCM
  vue.setUint16(22, 1, true); // mono
  vue.setUint32(24, frequence, true);
  vue.setUint32(28, frequence * 2, true); // octets par seconde
  vue.setUint16(32, 2, true); // octets par échantillon
  vue.setUint16(34, 16, true); // bits par échantillon
  texte(36, 'data');
  vue.setUint32(40, samples.length * 2, true);
  for (let i = 0; i < samples.length; i++) {
    const x = Math.max(-1, Math.min(1, samples[i]));
    vue.setInt16(44 + i * 2, x < 0 ? x * 0x8000 : x * 0x7fff, true);
  }
  return new Blob([tampon], { type: 'audio/wav' });
}

/** Limite à 60 s, rééchantillonne et encode en WAV, prêt à être envoyé. */
export async function preparerEnvoi(son: SonBrut): Promise<{ wav: Blob; duree: number }> {
  const max = DUREE_MAX * son.sampleRate;
  const coupe = son.samples.length > max ? son.samples.subarray(0, max) : son.samples;
  const samples = await reechantillonner({ samples: coupe, sampleRate: son.sampleRate });
  return { wav: encoderWav(samples, FREQUENCE_ENVOI), duree: son.samples.length / son.sampleRate };
}
