"""Ayrı ortamda çalışır (ses/ortam). stdin: {"model": yol, "isler": [{"metin", "tarif", "ses", "ses_metni", "cikti"}]} → her iş için bir satır JSON."""
import json
import sys

import numpy as np
import soundfile as sf


def temizle(w, hz):
    """Baştaki / sondaki sessizlik kısalır, ses düzeyi eşitlenir."""
    a = np.abs(w)
    e = max(1e-4, a.max() * .02)
    i = np.flatnonzero(a > e)
    if not len(i):
        return w
    w = w[max(0, i[0] - int(.06 * hz)):i[-1] + int(.18 * hz)]
    r = np.sqrt((w ** 2).mean()) or 1
    w = w * min(.085 / r, .95 / max(1e-6, np.abs(w).max()))
    f = int(.012 * hz)
    w[:f] *= np.linspace(0, 1, f)
    w[-f:] *= np.linspace(1, 0, f)
    return w


def main():
    j = json.load(sys.stdin)
    from voxcpm import VoxCPM
    m = VoxCPM.from_pretrained(j["model"], load_denoiser=False, optimize=False)
    hz = m.tts_model.sample_rate
    for x in j["isler"]:
        try:
            k = {"cfg_value": float(x.get("cfg") or 2.0), "inference_timesteps": int(x.get("adim") or 12)}
            metin = str(x["metin"])
            if x.get("ses"):
                k["reference_wav_path"] = x["ses"]
            if x.get("tarif"):      # ses tasarımı ya da söyleyiş: «(orta yaşlı erkek, kalın ve sakin)…»
                metin = "(%s)%s" % (x["tarif"], metin)
            w = temizle(np.asarray(m.generate(text=metin, **k), dtype=np.float32).reshape(-1), hz)
            sf.write(x["cikti"], w, hz)
            print(json.dumps({"cikti": x["cikti"], "sn": round(len(w) / hz, 2)}), flush=True)
        except Exception as h:      # noqa: BLE001 — biri olmazsa ötekiler sürer
            print(json.dumps({"cikti": x.get("cikti"), "hata": str(h)[:300]}), flush=True)


if __name__ == "__main__":
    main()
