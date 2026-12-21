/* Mikrofon sesi → 16 kHz tek kanal 16 bit parçalar (~100 ms). Tarayıcı 16 kHz açamazsa burada örnek oranı düşürülür. */
class SesIsleyici extends AudioWorkletProcessor {
  constructor(o) {
    super();
    this.hedef = (o.processorOptions && o.processorOptions.hedef) || 16000;
    this.oran = sampleRate / this.hedef;
    this.tampon = [];
    this.kalan = 0;
    this.parca = this.hedef / 10;
  }
  process(girdi) {
    var k = girdi[0] && girdi[0][0];
    if (!k) return true;
    var seviye = 0;
    for (var i = this.kalan; i < k.length; i += this.oran) {
      var v = k[Math.floor(i)];
      this.tampon.push(v);
      if (v * v > seviye) seviye = v * v;
    }
    this.kalan = i - k.length;
    if (this.tampon.length >= this.parca) {
      var p = new Int16Array(this.tampon.length);
      for (var j = 0; j < this.tampon.length; j++) { var x = Math.max(-1, Math.min(1, this.tampon[j])); p[j] = x < 0 ? x * 32768 : x * 32767; }
      this.port.postMessage({ pcm: p.buffer, seviye: Math.sqrt(seviye) }, [p.buffer]);
      this.tampon = [];
    }
    return true;
  }
}
registerProcessor('ses-isleyici', SesIsleyici);
