// Processeur audio exécuté dans un fil séparé du navigateur (AudioWorklet).
// Il récupère les échantillons du micro et les envoie à l'application par blocs de 4096.
class CaptureMicro extends AudioWorkletProcessor {
  constructor() {
    super();
    this.tampon = new Float32Array(4096);
    this.n = 0;
  }

  process(entrees) {
    const canal = entrees[0] && entrees[0][0];   // premier canal du micro
    if (canal) {
      for (let i = 0; i < canal.length; i++) {
        this.tampon[this.n++] = canal[i];
        if (this.n === this.tampon.length) {
          this.port.postMessage(this.tampon);
          this.tampon = new Float32Array(4096);
          this.n = 0;
        }
      }
    }
    return true;   // continuer tant que le nœud existe
  }
}

registerProcessor('capture-micro', CaptureMicro);
