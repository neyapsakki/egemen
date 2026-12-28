"""Danışman (işletme sahibi 20.12.2026 23:41: «esnek bir yapı kurup bu yöntemi ileride aktif edebiliriz, bir seçenek»).

Videodaki yöntem: işi yapan model her adımda değil, yalnız üç anda daha güçlü bir «akla» danışır:
  plan (başlamadan), tekrar_hata (üst üste hata), bitirmeden (kod / araştırma bitmeden önce).
Kipler (ayar.json → danisman.kip):
  yerel   — VARSAYILAN, ücretsiz: aynı yerel model en yüksek düşünme ayarıyla, temiz bir bağlamda, «kıdemli mühendis» gözüyle bakar.
            ayar.json'da model.ikinci_dosya varsa ve danisman.model = "ikinci" ise ikinci model (ör. Qwen3.8-27B) bakar.
  el      — anında danışılmaz; iş zorlanırsa danışma dosyası hazırlanır (kullanıcı kendisi danışır, talimat getirir).
  api     — İLERİDE: dış bir model (ör. Claude). Kapalı gelir; açmak için api.etkin=true + anahtar dosyası + aylık bütçe gerekir.
            Bütçe dolunca kendiliğinden yerele döner; aylık harcama gizli\\api-harcama.json'da tutulur.
  kapali  — hiç danışılmaz."""
import json
import logging
import time
import urllib.request

from . import ayar, istemler as I
from .llm import ModelHata

log = logging.getLogger("ekip.danisman")
ANLAR_AD = {"plan": "planı inceliyor", "tekrar_hata": "tekrarlanan hatalara bakıyor", "bitirmeden": "bitirmeden önce kontrol ediyor"}


class Danisman:
    def __init__(self, model, sunucu=None):
        self.model, self.sunucu = model, sunucu

    def sor(self, an, metin, b=None):
        a = ayar.oku()["danisman"]
        kip = a.get("kip", "yerel")
        if kip in ("kapali", "el") or an not in (a.get("anlar") or []):
            return None
        if b:
            b.olay("🧭 Danışman %s…" % ANLAR_AD.get(an, an))
        try:
            if kip == "api" and (a.get("api") or {}).get("etkin"):
                c = self._api(metin, a["api"])
                if c:
                    return c
            return self._yerel(metin, a)
        except ModelHata as e:
            log.warning("danışman cevap veremedi: %s", e)
            return None

    def _yerel(self, metin, a):
        m = [{"role": "system", "content": I.DANISMAN.format(ortam="- (danışman)")}, {"role": "user", "content": metin[:60000]}]
        ikinci = a.get("model") == "ikinci" and ayar.oku()["model"].get("ikinci_dosya") and self.sunucu
        if ikinci:
            self.sunucu.baslat("ikinci")
        try:
            from .ajan import dusunme
            c = self.model.sohbet(m, dusunme=dusunme("danisman"), en_cok=12000)
        finally:
            if ikinci:
                self.sunucu.baslat("ana")
        return c.icerik.strip()[:6000] or None

    # ------------------------------------------------------------ dış model (kapalı gelir)
    def _harcama(self):
        try:
            return json.loads((ayar.GIZLI / "api-harcama.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def _api(self, metin, api):
        anahtar = ayar.gizli_oku("danisman-api.anahtar")
        if not anahtar or not api.get("adres") or not api.get("model"):
            return None
        if not float(api.get("fiyat_girdi_m_usd") or 0) or not float(api.get("fiyat_cikti_m_usd") or 0):
            log.warning("dış danışman: fiyatlar yazılmamış; bütçe denetlenemeyeceği için kullanılmıyor")
            return None
        ay = time.strftime("%Y-%m")
        h = self._harcama()
        if h.get("ay") != ay:
            h = {"ay": ay, "usd": 0.0, "istek": 0}
        if h["usd"] >= float(api.get("aylik_butce_usd") or 0):
            log.info("dış danışman bütçesi doldu (%.2f $); yerel danışman kullanılıyor", h["usd"])
            return None
        if api.get("bicim") == "anthropic":
            govde = {"model": api["model"], "max_tokens": 4000, "system": I.DANISMAN.format(ortam="-"),
                     "messages": [{"role": "user", "content": metin[:100000]}]}
            bas = {"x-api-key": anahtar, "anthropic-version": "2023-06-01", "content-type": "application/json"}
        else:
            govde = {"model": api["model"], "max_tokens": 4000, "messages": [{"role": "system", "content": I.DANISMAN.format(ortam="-")},
                                                                              {"role": "user", "content": metin[:100000]}]}
            bas = {"Authorization": "Bearer " + anahtar, "Content-Type": "application/json"}
        with urllib.request.urlopen(urllib.request.Request(api["adres"], data=json.dumps(govde).encode(), headers=bas), timeout=300) as r:
            j = json.loads(r.read())
        if api.get("bicim") == "anthropic":
            yazi = "".join(x.get("text", "") for x in j.get("content", []))
            u = j.get("usage") or {}
            gir, cik = u.get("input_tokens", 0), u.get("output_tokens", 0)
        else:
            yazi = j["choices"][0]["message"]["content"]
            u = j.get("usage") or {}
            gir, cik = u.get("prompt_tokens", 0), u.get("completion_tokens", 0)
        h["usd"] += gir / 1e6 * float(api.get("fiyat_girdi_m_usd") or 0) + cik / 1e6 * float(api.get("fiyat_cikti_m_usd") or 0)
        h["istek"] += 1
        ayar.GIZLI.mkdir(parents=True, exist_ok=True)
        (ayar.GIZLI / "api-harcama.json").write_text(json.dumps(h), encoding="utf-8")
        return (yazi or "").strip()[:6000] or None
