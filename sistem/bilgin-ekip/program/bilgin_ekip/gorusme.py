"""Telefon görüşmesi: köprü kartı (ESP32, USB) telefona «araç kiti» gibi Bluetooth'la bağlanır; bu dosya görüşmeyi yürütür.
    duy (sessizlikte böl) → yazıya çevir → yerel model → seslendir → telefona ver.

Değişmeyen kurallar (istemle değil kodla):
  · İlk cümle her görüşmede yapay zekâ olduğunu ve kimin adına aradığını söyler; «yapay zekâ mısın» sorusuna hep «evet» denir.
  · Acil numaralar ve listede / istekte olmayan numara aranmaz. Görüşme en çok `en_cok_dk` sürer.
  · Ses kaydı tutulmaz; yalnız konuşmanın yazısı ve özet kalır.
  · Kendi başına söz verilmez: istekte yazmayan para / tarih / onay için «Furkan Bey'e ileteyim» denir.
"""
import json
import queue
import re
import threading
import time

import numpy as np

BAS = b"\xA5\x5A"
ACIL = {"112", "110", "155", "156", "154", "158", "177", "911", "999"}


def cerceve(tur, govde=b""):
    b = tur.encode() + len(govde).to_bytes(2, "little") + govde
    return BAS + b + bytes([sum(b) & 0xFF])


class Cozucu:
    """Bayt akışından çerçeve çıkarır; bozuk olanı atar, eşzamanı kendisi bulur."""
    def __init__(self):
        self.t = bytearray()
        self.bozuk = 0

    def besle(self, v):
        self.t += v
        while True:
            i = self.t.find(BAS)
            if i < 0:
                del self.t[:max(0, len(self.t) - 1)]
                return
            del self.t[:i]
            if len(self.t) < 6:
                return
            n = self.t[3] | self.t[4] << 8
            if n > 1024:
                self.bozuk += 1
                del self.t[:2]
                continue
            if len(self.t) < 6 + n:
                return
            if sum(self.t[2:5 + n]) & 0xFF != self.t[5 + n]:
                self.bozuk += 1
                del self.t[:2]
                continue
            tur, g = chr(self.t[2]), bytes(self.t[5:5 + n])
            del self.t[:6 + n]
            yield tur, g


def yeniden_ornekle(x, a, b):
    """int16 → int16; indirgerken tiz sesler önce süzülür (yoksa telefonda cızırtı olur)."""
    if a == b or not len(x):
        return np.asarray(x, np.int16)
    f = np.asarray(x, np.float32)
    if b < a:
        n = 48
        k = np.arange(-n, n + 1)
        h = np.sinc(k * .92 * b / a) * np.hanning(2 * n + 1)
        f = np.convolve(f, h / h.sum(), "same")
    y = np.interp(np.arange(int(len(f) * b / a)) * (a / b), np.arange(len(f)), f)
    return np.clip(y, -32768, 32767).astype(np.int16)


class Kopru:
    """Kartla konuşur. `kapi`: read(n) / write(b) / close() olan her şey (pyserial ya da deneme için sahte)."""
    def __init__(self, kapi, olay=None):
        self.kapi, self.olay = kapi, olay or (lambda m: None)
        self.ses = queue.Queue()
        self.hz, self.bagli, self.gorusme, self.kurulum, self.son_durum = 0, False, False, 0, ""
        self.hata = ""
        self._kilit, self._acik = threading.Lock(), True
        self._is = threading.Thread(target=self._oku, daemon=True)
        self._is.start()

    def _oku(self):
        c = Cozucu()
        while self._acik:
            try:
                v = self.kapi.read(2048)
            except Exception as e:  # noqa: BLE001 — kablo çekildi
                self.hata, self.bagli, self.gorusme = "kart bağlantısı koptu: %s" % e, False, False
                return
            for tur, g in c.besle(v or b""):
                if tur == "S":
                    self.ses.put(np.frombuffer(g[:len(g) & ~1], np.int16))
                elif tur == "D":
                    self._durum(g.decode("utf-8", "replace"))

    def _durum(self, m):
        self.son_durum = m
        ad, _, d = m.partition(" ")
        if ad == "bagli":
            self.bagli = d == "1"
        elif ad == "hat":
            self.hz = int(d or 0)
        elif ad == "gorusme":
            self.gorusme = d == "1"
        elif ad == "kurulum":
            self.kurulum = int(d or 0)
        elif ad in ("hata", "reddedildi"):
            self.hata = m
        elif ad == "hazir":
            self.bagli = "bagli=1" in d
        self.olay(m)

    def yolla(self, tur, g=b""):
        with self._kilit:
            self.kapi.write(cerceve(tur, g))

    def komut(self, m):
        self.yolla("K", m.encode())

    def kapat(self):
        self._acik = False
        try:
            self.kapi.close()
        except Exception:  # noqa: BLE001
            pass


class Kulak:
    """Gelen sesi söz söz böler. Gürültü tabanını kendisi öğrenir (telefon hattı hep hafif hışırtılıdır)."""
    def __init__(self, hz, bitis=.65, en_az=.22):
        self.hz, self.n = hz, int(hz * .02)
        self.bitis, self.en_az = int(bitis / .02), int(en_az / .02)
        self.taban, self.artik = 120.0, np.zeros(0, np.int16)
        self.on, self.soz, self.sesli, self.sessiz = [], [], 0, 0

    @property
    def konusuyor(self):
        return self.sesli >= self.en_az and self.sessiz < 10

    def besle(self, x):
        """→ biten sözlerin listesi"""
        cik = []
        x = np.concatenate([self.artik, x])
        for i in range(0, len(x) - self.n + 1, self.n):
            k = x[i:i + self.n]
            g = float(np.sqrt(np.mean(k.astype(np.float32) ** 2)))
            var = g > max(260.0, self.taban * 3.2)
            if not var:
                self.taban = min(1500.0, self.taban * .97 + g * .03)
            if self.soz or var:
                if not self.soz:
                    self.soz = list(self.on)      # ilk hece kesilmesin
                self.soz.append(k)
                if var:
                    self.sesli += 1
                    self.sessiz = 0
                else:
                    self.sessiz += 1
                    if self.sesli < self.en_az and self.sessiz > 12:      # tıkırtı
                        self.sifirla()
                if self.sessiz >= self.bitis or len(self.soz) > 20 * 50:
                    cik.append(np.concatenate(self.soz))
                    self.sifirla()
            self.on = (self.on + [k])[-12:]
        self.artik = x[len(x) - len(x) % self.n:] if len(x) % self.n else np.zeros(0, np.int16)
        return cik

    def sifirla(self):
        self.soz, self.sesli, self.sessiz = [], 0, 0


SISTEM = """Sen {kim} adına telefonda konuşan yapay zekâ yardımcısısın. Karşındaki gerçek bir insan; şu an telefonda konuşuyorsunuz.
ARAMA NEDENİ: {istek}
BİLDİKLERİN: {bilgi}
Kurallar:
- Her yanıtın en çok iki kısa cümle; konuşma dili, kibar «siz». Liste, işaret, emoji yok.
- Bilmediğini uydurma. İstekte yazmayan bir tarih, para, onay ya da söz istenirse «{kim} ile görüşüp size dönelim» de ve not al.
- Yapay zekâ mısın diye sorarlarsa «Evet, yapay zekâyım» de. İnsan olduğunu asla söyleme.
- Kart, şifre, kimlik, kod gibi bilgiler ne istenir ne verilir.
- Rahatsız oldularsa ya da konuşmak istemiyorlarsa özür dile ve bitir.
- Arama nedenindeki iş bitince ve karşındaki bunu onaylayınca sonucu tek cümleyle tekrar edip teşekkür et, yanıtının sonuna [BİTTİ] yaz. Vedalaşırlarsa da [BİTTİ] yaz.
- Sade, düzgün Türkçe konuş; yabancı kelime kullanma. «Merhaba» ve kendini tanıtma söylendi, yineleme.
Yalnız söyleyeceğin sözü yaz."""
_INSANIM = re.compile(r"(?i)\b(yapay zek[âa] değil|robot değilim|ben (bir )?insanım|gerçek (bir )?(kişi|insan)(yim|ım))\b")
_SORU_YZ = re.compile(r"(?i)\b(robot|yapay zek|makine|bilgisayar|bant kayd|gerçek (kişi|insan)|insan mısın)")
_YABANCI = re.compile(r"(?i)\b(the|and|suitable|available|appointment|order|confirm\w*|please|sorry|okay|call|message|sure|you|your|is|are|not sure|time)\b|[\u0400-\u04ff\u4e00-\u9fff]")
_KAPANIS = re.compile(r"(?i)^\W*(tamam )?(hoşça ?kal(ın)?|iyi günler|iyi akşamlar|görüşürüz|kolay gelsin|allah'?a ısmarladık|güle güle)\W*$")


def numara_duzelt(n):
    n = re.sub(r"[^\d+]", "", str(n or ""))
    return n if re.fullmatch(r"\+?\d{7,15}", n) and n not in ACIL else ""


def acilis(kim, konu):
    return "Merhaba, ben yapay zekâ yardımcısıyım. %s adına arıyorum. %s" % (kim, konu.strip())      # kısa cümleler: telefonda ad anlaşılsın


class Gorusme:
    def __init__(self, kopru, kulak_yazi, beyin, agiz, kim="Furkan Bilgin", olay=None, en_cok_dk=5, cal_sn=45):
        """kulak_yazi(int16, hz) → yazı · beyin(mesajlar) → yazı · agiz(yazı) → (int16, hz)"""
        self.k, self.yazi, self.beyin, self.agiz = kopru, kulak_yazi, beyin, agiz
        self.kim, self.olay, self.en_cok, self.cal = kim, olay or (lambda m: None), en_cok_dk * 60, cal_sn
        self.dokum, self.sureler = [], []

    def _soyle(self, metin, kulak=None):
        """Cümle cümle seslendirir; karşıdaki araya girerse susar. → söylenen kısım"""
        denen = []
        for c in [x for x in re.split(r"(?<=[.!?…])\s+", metin.strip()) if x]:
            x, hz = self.agiz(c)
            if self._ilk is not None:
                self.sureler.append(round(time.time() - self._ilk, 2))
                self._ilk = None
            hat = self.k.hz or 8000
            v = yeniden_ornekle(x, hz, hat).tobytes()
            t0, i, adim = time.time(), 0, 480
            while i < len(v):
                if not self.k.gorusme:
                    return " ".join(denen)
                self.k.yolla("S", v[i:i + adim])
                i += adim
                ileri = i / 2 / hat - (time.time() - t0)      # kartta en çok ~0,25 sn birikir
                if ileri > .25:
                    time.sleep(ileri - .25)
                if kulak and self._araya_girdi(kulak):
                    self.k.yolla("B")
                    self.olay("✋ Araya girildi; sustum")
                    return " ".join(denen + [c + " —"])
            kalan = len(v) / 2 / hat - (time.time() - t0)
            if kalan > 0:
                time.sleep(kalan)
            denen.append(c)
        return " ".join(denen)

    def _araya_girdi(self, kulak):
        while not self.k.ses.empty():
            for s in kulak.besle(self.k.ses.get()):
                self._bekleyen.append(s)
        return kulak.konusuyor

    def _bagla(self, numara, dur):
        self.k.hata = ""
        self.k.komut("ara " + numara)
        self.olay("📞 Aranıyor")
        son = time.time() + self.cal
        while time.time() < son and not dur():
            if self.k.gorusme and self.k.hz:
                return ""
            if self.k.hata:
                return self.k.hata
            if self.k.son_durum == "kurulum 0" and not self.k.gorusme and time.time() > son - self.cal + 4:
                time.sleep(.5)
                if not self.k.gorusme:
                    return "açmadı ya da meşgul"
            time.sleep(.05)
        return "" if self.k.gorusme and self.k.hz else "durduruldu" if dur() else "açmadı"

    def ara(self, numara, konu, istek, bilgi="", dur=lambda: False):
        """→ {"sonuc", "neden", "dokum", "sure_sn"}"""
        n = numara_duzelt(numara)
        if not n:
            return dict(sonuc="aranmadı", neden="numara uygun değil", dokum=[], sure_sn=0)
        if not self.k.bagli:
            return dict(sonuc="aranmadı", neden="köprü kartı telefona bağlı değil", dokum=[], sure_sn=0)
        self._bekleyen, self._ilk, t0 = [], None, time.time()
        neden = self._bagla(n, dur)
        if neden:
            self.k.komut("kapat")
            return dict(sonuc="görüşülemedi", neden=neden, dokum=[], sure_sn=0)
        t0 = time.time()
        kulak = Kulak(self.k.hz)
        mesaj = [{"role": "system", "content": SISTEM.format(kim=self.kim, istek=istek, bilgi=bilgi or "yok")}]
        ilk = acilis(self.kim, konu)
        bek = time.time() + 1.2      # «Alo» demesini bekle
        while time.time() < bek and not self._bekleyen:
            self._araya_girdi(kulak)
            time.sleep(.02)
        self._bekleyen.clear()
        self._yaz("Egemen", ilk, mesaj, self._soyle(ilk))      # açılış kesilmez: kim olduğu duyulmalı
        neden, sus, sorma, veda = "", time.time(), 0, 0
        while True:
            if dur():
                neden = "durduruldu"
            elif not self.k.gorusme:
                neden = "karşı taraf kapattı"
            elif time.time() - t0 > self.en_cok:
                self._soyle("Süremiz doldu, %s size dönecek. İyi günler." % self.kim)
                neden = "süre doldu"
            if neden:
                break
            if self._araya_girdi(kulak):
                sus = time.time()
            if veda and not self._bekleyen and not kulak.soz and time.time() - sus > 2.2:      # veda edildi, karşıdaki bir şey eklemedi
                neden = "görüşme tamamlandı"
                break
            if not self._bekleyen:
                if time.time() - sus > 8:
                    sorma += 1
                    if sorma > 2:
                        neden = "karşıdan ses gelmedi"
                        break
                    self._soyle("Beni duyabiliyor musunuz?", kulak)
                    sus = time.time()
                time.sleep(.02)
                continue
            s = np.concatenate(self._bekleyen)
            self._bekleyen.clear()
            self._ilk = time.time()
            soz = self.yazi(s, self.k.hz).strip()
            sus = time.time()
            if not soz:
                self._ilk = None
                continue
            sorma = 0
            self._yaz("Karşı taraf", soz, mesaj)
            y = self._yanit(mesaj, soz)
            kapandi = bool(_KAPANIS.match(soz)) or (veda and len(soz.split()) <= 3)      # «iyi günler» dedi; ya da vedadan sonra «sağ olun»
            bitti = "[BİTTİ]" in y or kapandi
            y = re.sub(r"\s*\[[^\]]*\]\s*", " ", y).strip() or "İyi günler."
            self._yaz("Egemen", y, mesaj, self._soyle(y, None if bitti else kulak))
            sus = time.time()
            veda = veda + 1 if bitti else 0
            if kapandi or veda > 2:
                neden = "görüşme tamamlandı"
                break
        self.k.komut("kapat")
        return dict(sonuc="görüşüldü", neden=neden, dokum=self.dokum, sure_sn=round(time.time() - t0), yanit_sn=self.sureler)

    def _yaz(self, kim, soz, mesaj, denen=None):
        self.dokum.append((kim, denen if denen is not None else soz))
        mesaj.append({"role": "assistant" if kim == "Egemen" else "user", "content": denen or soz})
        self.olay("%s: %s" % (kim, denen if denen is not None else soz))

    def _yanit(self, mesaj, soz):
        try:
            y = (self.beyin(mesaj) or "").strip()
            if _YABANCI.search(y):      # model arada İngilizce kelime kaçırıyor; telefonda düzeltme şansı yok
                y = (self.beyin(mesaj + [{"role": "assistant", "content": y}, {"role": "user", "content": "(Yönetici: aynı sözü yalnız Türkçe kelimelerle yeniden yaz.)"}]) or y).strip()
        except Exception as e:  # noqa: BLE001 — model düştü: karşıdaki sessizlikte kalmasın
            self.olay("⚠ Model yanıt vermedi: %s" % e)
            return "Kusura bakmayın, şu an yanıt veremiyorum; %s sizi arayacak. İyi günler. [BİTTİ]" % self.kim
        y = re.sub(r"[*_#`]+", "", y)
        if _INSANIM.search(y) or (_SORU_YZ.search(soz) and "yapay zek" not in y.lower()):
            y = "Evet, yapay zekâyım; %s adına arıyorum. " % self.kim + ("" if _INSANIM.search(y) else y)
        return y


OZET = """Aşağıda {kim} adına yapılan bir telefon görüşmesinin yazısı var. Arama nedeni: {istek}
Yalnız konuşmada geçenlere dayanarak JSON ver: {{"sonuc": "tek cümle", "kesinlesen": ["…"], "sizden_beklenen": ["…"]}}
{dokum}"""


def ozet(beyin, kim, istek, r):
    if not r["dokum"]:
        return {"sonuc": "%s: %s" % (r["sonuc"], r["neden"]), "kesinlesen": [], "sizden_beklenen": []}
    d = "\n".join("%s: %s" % x for x in r["dokum"])
    y = beyin([{"role": "user", "content": OZET.format(kim=kim, istek=istek, dokum=d)}])
    m = re.search(r"\{.*\}", y or "", re.S)
    try:
        j = json.loads(m.group(0))
        return {"sonuc": str(j.get("sonuc", "")), "kesinlesen": list(j.get("kesinlesen") or []), "sizden_beklenen": list(j.get("sizden_beklenen") or [])}
    except Exception:  # noqa: BLE001
        return {"sonuc": "Görüşüldü; özet çıkarılamadı, yazısı aşağıda.", "kesinlesen": [], "sizden_beklenen": []}


# ------------------------------------------------------------------ kart, ses ve iş bağlantısı
KART_KIMLIK = {(0x10C4, 0xEA60), (0x1A86, 0x7523), (0x1A86, 0x55D4), (0x1A86, 0x5523), (0x0403, 0x6001), (0x0403, 0x6015)}      # ESP32 kartlarının USB çevirgeçleri
KART_YOK = ("Telefonla konuşma için küçük bir köprü kartı (ESP32) gerekiyor; şu an bu bilgisayara takılı değil. "
            "Kart takılınca TELEFON-KOPRUSU.cmd dosyasına bir kez çift tıklamak yeterli.")
_NO = re.compile(r"(?<![\d.,])(?:\+?90|0)?[\s(]*[2-5]\d{2}[\s)-]*\d{3}[\s-]*\d{2}[\s-]*\d{2}(?![\d])")
_ARA = re.compile(r"\b(ara|arayip|arayarak|arar misin|arasin|arayiver|telefon et|telefon edip|konus)\b")
_KONUS = re.compile(r"\b(soyle\w*|sor\w*|konus\w*|iste|teyit\w*|ogren\w*|randevu\w*|siparis\w*|bildir\w*|haber ver\w*|ilet\w*|de\b|rica\w*|hatirlat\w*|davet\w*|iptal\w*|onayla\w*)")


def _duz(s):
    """Türkçe harfsiz yazılsa da anlaşılsın («soyle» = «söyle»)."""
    return s.replace("İ", "i").replace("I", "i").lower().translate(str.maketrans("çğıöşüâî", "cgiosuai"))


def is_mi(metin):
    """«0532 … numarasını ara, yarın gelemeyeceğimi söyle» → numara. Numara kullanıcının KENDİ sözünde geçmeli; başka yerden numara alınmaz."""
    m = metin or ""
    no = {numara_duzelt(x) for x in _NO.findall(m)} - {""}
    if len(no) != 1 or len(m) > 1500:
        return ""
    k = _duz(_NO.sub(" ", m))
    a = _ARA.search(k)
    return no.pop() if a and _KONUS.search(k[:a.start()] + " " + (a.group(0) if a.group(0) == "konus" else "") + " " + k[a.end():]) else ""


def kart_bul():
    from serial.tools import list_ports
    return [p.device for p in list_ports.comports() if (p.vid, p.pid) in KART_KIMLIK]


def kart_ac(olay=None, port=None, bekle=4):
    """→ Kopru ya da None. Yalnız bizim yazılımımızın yüklü olduğu kart kabul edilir («hazir» cevabı)."""
    try:
        import serial
        for p in [port] if port else kart_bul():
            try:
                s = serial.Serial()
                s.port, s.baudrate, s.timeout, s.write_timeout = p, 921600, .02, 2
                s.dtr = s.rts = False      # kart yeniden başlamasın
                s.open()
            except (OSError, serial.SerialException):
                continue
            k = Kopru(s, olay)
            son = time.time() + bekle
            while time.time() < son:
                k.komut("durum")
                time.sleep(.25)
                if k.son_durum.startswith("hazir"):
                    return k
            k.kapat()
    except ImportError:
        pass
    return None


def ses_ac():
    """→ (kulak_yazi, agiz). Modeller görüşmeden ÖNCE belleğe alınır; ilk söz beklemez."""
    import os

    from faster_whisper import WhisperModel

    from . import ayar, medya, okunus
    try:
        from piper_tts import PiperVoice, SynthesisConfig
    except ImportError:
        from piper import PiperVoice
        from piper.config import SynthesisConfig
    agir = SynthesisConfig(length_scale=1.12)      # telefon hattında biraz ağır konuşmak daha iyi anlaşılıyor
    ad = (ayar.oku().get("medya") or {}).get("whisper_gorusme", "small")
    w = WhisperModel(ad, device="cpu", compute_type="int8", cpu_threads=max(2, (os.cpu_count() or 8) // 2), download_root=str(ayar.KOK / "modeller" / "whisper"))
    v = PiperVoice.load(str(medya._piper_model()))

    def yazi(s, hz):
        x = yeniden_ornekle(s, hz, 16000).astype(np.float32) / 32768
        p, _ = w.transcribe(x, language="tr", beam_size=1, vad_filter=False, condition_on_previous_text=False, without_timestamps=True)
        return " ".join(q.text.strip() for q in p if q.no_speech_prob < .8)

    def agiz(m):
        return np.concatenate([np.frombuffer(c.audio_int16_bytes, np.int16) for c in v.synthesize(okunus.cevir(m), syn_config=agir)]), v.config.sample_rate
    agiz("Merhaba.")
    yazi(np.zeros(8000, np.int16), 8000)
    return yazi, agiz


KONU = """{kim}, yapay zekâ yardımcısından onun adına telefon etmesini istiyor. İsteği:
«{istek}»
Yardımcı kendini tanıttı; şimdi arama nedenini söyleyecek. İstekteki «ben» {kim}'dir: «gelemeyeceğimi söyle» → «{kim} yarın gelemeyecek, bunu iletmek istedim.» · «50 ekmeği teyit et» → «Elli ekmeklik siparişinizi teyit etmek istiyordum.» · «randevu al» → «{kim} için cumartesi saat ikiye randevu almak istiyordum.»
Yalnız JSON ver: {{"konu": "karşıdakine söylenecek TEK kısa, kibar cümle; «Merhaba» yok, istekte olmayan bir şey yok", "kime": "aranan kişinin adı ya da boş"}}"""


def is_calistir(is_, b, model, kart=None, ses=None, kim="Furkan Bilgin"):
    """Telefondan verilen görüşme işi → iş sonucu (motorla aynı biçim)."""
    istek = is_["metin"].strip()
    no = is_mi(istek)
    ek = (is_.get("talimat") or "").strip()

    def son(durum, metin, gecti=False, dogrulama=""):
        return {"durum": durum, "sonuc": metin, "dogrulama": dogrulama, "dogrulama_gecti": gecti, "danisma": None, "dosyalar": []}

    def beyin(m, en_cok=160):
        return model.sohbet(m, dusunme="off", en_cok=en_cok, sure=25).icerik
    k = kart or kart_ac(lambda m: None)
    if not k:
        return son("basarisiz", KART_YOK)
    try:
        if not k.bagli:
            b.olay("📶 Kart telefonun Bluetooth'una bağlanıyor")
            t = time.time()
            while not k.bagli and time.time() - t < 25 and not getattr(b, "iptal", False):
                time.sleep(.2)
            if not k.bagli:
                return son("basarisiz", "Köprü kartı takılı ama telefon bağlı değil. Telefonun Bluetooth'u açık ve bilgisayara yakın olmalı; sonra yeniden isteyin. Kimse aranmadı.")
        b.olay("🎙 Ses hazırlanıyor")
        yazi, agiz = ses or ses_ac()
        y = beyin([{"role": "user", "content": KONU.format(istek=istek, kim=kim)}])
        try:
            j = json.loads(re.search(r"\{.*\}", y, re.S).group(0))
            konu, kime = re.sub(r"(?i)^\s*(merhaba(lar)?|iyi günler|selam)[\s,.!]+", "", str(j.get("konu") or "")).strip(), str(j.get("kime") or "").strip()
        except Exception:  # noqa: BLE001
            konu, kime = "", ""
        konu = konu[:1].replace("i", "İ").upper() + konu[1:]
        g = Gorusme(k, yazi, beyin, agiz, kim=kim, olay=b.olay)
        r = g.ara(no, konu or "Size bir şey soracaktım.", istek, ek, dur=lambda: bool(getattr(b, "iptal", False)))
        kime = kime or no
        if r["sonuc"] != "görüşüldü":
            return son("basarisiz", "%s ile görüşülemedi: %s." % (kime, r["neden"]))
        o = ozet(lambda m: beyin(m, 600), kim, istek, r)
        d = ["**%s ile görüştüm** (%d dk %02d sn). %s" % (kime, r["sure_sn"] // 60, r["sure_sn"] % 60, o["sonuc"])]
        for ad, a in (("Kesinleşenler", "kesinlesen"), ("Sizden beklenen", "sizden_beklenen")):
            if o[a]:
                d += ["", "**%s**" % ad, ""] + ["- %s" % x for x in o[a]]
        d += ["", "**Konuşmanın yazısı**", ""] + ["- %s: %s" % ("Ben" if x == "Egemen" else "Karşı taraf", m) for x, m in r["dokum"]]
        karsilik = any(x != "Egemen" for x, _ in r["dokum"])
        return son("bitti" if karsilik else "basarisiz", "\n".join(d), karsilik, "Görüşme yapıldı; %s." % r["neden"])
    finally:
        if not kart:
            k.kapat()


def kur(yaz=print, sor=input):
    """TELEFON-KOPRUSU.cmd: karta yazılımı yükler, telefonla eşleştirir. Bir kez yapılır."""
    import subprocess
    import sys
    from pathlib import Path
    pl = kart_bul()
    if not pl:
        yaz("Kart görünmüyor. Kartı USB kablosuyla takın (yalnız şarj eden kablo olmaz) ve bu dosyayı yeniden açın.")
        return 1
    if len(pl) > 1:
        yaz("Birden çok kart takılı (%s). Yalnız telefon köprüsü olacak kartı takılı bırakın." % ", ".join(pl))
        return 1
    k = kart_ac(port=pl[0])
    if not k:
        yaz("1) Karta yazılım yükleniyor (yaklaşık 1 dakika). Kartın içindeki eski program silinir.")
        c = subprocess.run([sys.executable, "-m", "esptool", "--chip", "esp32", "--port", pl[0], "--baud", "460800", "write_flash", "0x0",
                            str(Path(__file__).parent / "veri" / "kopru.bin")])
        if c.returncode:
            yaz("Yüklenemedi. Kartın üstündeki BOOT düğmesini basılı tutup dosyayı yeniden açın.")
            return 1
        time.sleep(2)
        k = kart_ac(port=pl[0], bekle=8)
        if not k:
            yaz("Yazılım yüklendi ama kart cevap vermedi. Kabloyu çıkarıp takın, yeniden açın.")
            return 1
    yaz("2) Kart hazır.")
    if not k.bagli:
        k.komut("eslestir")
        yaz("3) Telefonda Ayarlar > Bluetooth'u açın, listede «Egemen Kopru» yazısına dokunun. 2 dakika bekliyorum…")
        t = time.time()
        while not k.bagli and time.time() - t < 125:
            time.sleep(.3)
    ok = k.bagli
    k.kapat()
    yaz("✔ Telefon bağlandı. Artık «0532… numarasını ara, şunu sor» diyebilirsiniz." if ok else "Telefon bağlanmadı; dosyayı yeniden açıp tekrar deneyin.")
    return 0 if ok else 1
