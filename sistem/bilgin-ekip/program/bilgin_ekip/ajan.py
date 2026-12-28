"""Ekip: YÖNETİCİ planlar → UZMAN araçlarla yapar → DENETÇİ kuşkuyla doğrular → (gerekirse) DANIŞMAN yol gösterir.

«Bitti» kararını model değil, denetçinin araç çıktıları verir (Depo da kanıtsız «doğrulandı»yı kabul etmez).
Zorlanırsa: danışma dosyası (Markdown) hazırlanır; kullanıcı başka bir yapay zekâdan talimat getirir; talimatla yeniden denenir,
başarılı olursa talimat «beceri» olarak saklanır (bir dahaki benzer işte kendiliğinden kullanılır)."""
import json
import logging
import re
import os
import platform
import shutil
import time
from pathlib import Path

from . import araclar as A, ayar, beceri, danisma, dis_akil, hafiza, istemler as I, kodcu, mcp_kopru
from .llm import ModelHata, json_cikar

log = logging.getLogger("ekip.ajan")

TUR_ARAC = {
    "kod": ["klasor_listele", "dosya_oku", "dosya_yaz", "dosya_duzenle", "dosya_ara", "komut", "web_ara", "web_oku", "onay_iste"],
    "bilgisayar": ["klasor_listele", "dosya_oku", "dosya_ara", "dosya_tasi", "dosya_yaz", "dosya_sil", "komut", "tarayici", "web_ara", "onay_iste"],
    "belge": ["klasor_listele", "dosya_oku", "dosya_ara", "dosya_yaz", "komut", "onay_iste"],
    "not": ["notlarda_ara", "not_oku", "nota_ekle", "web_ara", "web_oku", "dosya_oku", "metin_isle", "hafizada_ara", "hafizadan_sil"],
    "arastirma": ["web_ara", "web_oku", "tarayici", "notlarda_ara", "nota_ekle", "dosya_yaz", "metin_isle"],
    "medya": ["klasor_listele", "dosya_ara", "dosya_oku", "dosya_yaz", "resme_bak", "video_ozetle", "seslendir", "youtube_ozetle", "web_ara", "web_oku"],
    "soru": ["web_ara", "web_oku", "metin_isle", "hafizada_ara"],
}
GOZ_ISTEYEN = {"belge", "bilgisayar", "arastirma", "kod", "not"}      # bu türlere de resme_bak eklenir (göz varsa)
DENETCI_ARAC = ["klasor_listele", "dosya_oku", "dosya_ara", "komut", "web_oku", "not_oku", "notlarda_ara"]
DUSUNME = {"kod": "high", "arastirma": "high", "medya": "low", "bilgisayar": "low", "belge": "low", "not": "low", "soru": "low",
           "yonetici": "high", "denetci": "high", "danisman": "xhigh"}


def dusunme(kim):
    """Düşünme düzeyi (off / low / high / xhigh). ayar.json → "dusunme": {"kod": "low", …} ile değiştirilebilir (hız ↔ özen)."""
    d = ayar.oku().get("dusunme")
    if isinstance(d, str) and d in ("off", "low", "high", "xhigh"):      # «"dusunme": "off"} → herkes için aynı
        return d
    return (d if isinstance(d, dict) else {}).get(kim) or DUSUNME.get(kim, "low")
BITTI = {"ad": "bitti", "aciklama": "İş bitince (ya da yapılamayacağı anlaşılınca) çağır.",
         "parametreler": {"type": "object", "properties": {
             "ozet": {"type": "string", "description": "kullanıcıya gidecek sonuç"},
             "yapilanlar": {"type": "array", "items": {"type": "string"}, "description": "yaptığın önemli işlemler, sade Türkçe, her biri bir cümle"},
             "fayda": {"type": "string", "description": "bu işin kullanıcıya somut faydası (zaman, para, hata önleme…), 1-2 cümle, abartmadan"},
             "kontrol": {"type": "string", "description": "denetçi neyle doğrulasın"}},
             "required": ["ozet", "yapilanlar", "fayda"]}}
KARAR = {"ad": "karar", "aciklama": "Denetimi bitirince çağır.",
         "parametreler": {"type": "object", "properties": {"gecti": {"type": "boolean"}, "kanit": {"type": "string"},
                                                           "eksikler": {"type": "array", "items": {"type": "string"}}},
                          "required": ["gecti", "kanit"]}}


class Iptal(Exception):
    pass


_ARACLAR_ON = {}


def ortam_yazisi(b):
    if "arac" not in _ARACLAR_ON:
        bul = {ad: shutil.which(ad) for ad in ("python", "py", "dotnet", "g++", "cl", "cmake", "git", "node", "pwsh")}
        _ARACLAR_ON["arac"] = ", ".join(sorted(k for k, v in bul.items() if v)) or "(yok)"
    ev = os.environ.get("USERPROFILE") or os.path.expanduser("~")
    return "\n".join([
        "- Tarih: %s (Türkiye saati)" % A.simdi(),
        "- Bilgisayar: %s; Python %s" % (ayar.windows_surum(), platform.python_version()),
        "- Kullanıcı klasörü: %s (Masaüstü: %s, İndirilenler: %s, Belgeler: %s)" % (
            ev, os.path.join(ev, "Desktop"), os.path.join(ev, "Downloads"), os.path.join(ev, "Documents")),
        "- Bu işin çalışma klasörü: %s (göreli yollar buraya göredir)" % b.calisma,
        "- Onaysız yazılabilen klasörler: %s; başka yerler telefondan onay ister" % "; ".join(ayar.oku().get("izinli_klasorler") or []),
        "- Kurulu araçlar: %s" % _ARACLAR_ON["arac"],
    ])


def _kisa(arg):
    s = json.dumps(arg, ensure_ascii=False)
    return s if len(s) < 160 else s[:157] + "…"


_CIKTI_RX = re.compile(r"(?<![\\/\w.-])([\w-]+\.(?:txt|csv|json|md|py|cpp|cs|js|html|docx|xlsx|pptx|pdf|zip|mp3|wav|mp4|png|jpg))\b",
                       re.IGNORECASE)


def beklenen_ciktilar(metin, calisma):
    """İşte adı geçen ve iş başında HENÜZ OLMAYAN dosyalar = istenen çıktılar (var olanlar girdi sayılır)."""
    adlar = {m.group(1) for m in _CIKTI_RX.finditer(metin or "")}
    var = {p.name.lower() for p in Path(calisma).rglob("*") if p.is_file()} if Path(calisma).is_dir() else set()
    return sorted(a for a in adlar if a.lower() not in var)


def cikti_var_mi(ad, b, t0=0.0):
    if any(p.name.lower() == ad.lower() for p in Path(b.calisma).rglob("*") if p.is_file()):
        return True
    if any(ad.lower() in str(d).lower() and Path(str(d).split(": ", 1)[-1].strip()).exists() for d in b.degisiklik):
        return True
    for k in ayar.oku().get("izinli_klasorler", []):      # komutla başka izinli yere yazılmış olabilir (iş başladıktan sonra)
        try:
            for p in Path(k).glob("*"):
                if p.name.lower() == ad.lower() and p.stat().st_mtime >= t0 - 5:
                    return True
        except OSError:
            continue
    return False


def arac_ara_tanimi(etkin, gizli):
    """Gizli (listede olmayan) hazır araçlar arasında arar; bulunan en çok 3 aracı etkin listeye ekler (bir sonraki adımda kullanılır)."""
    def ara(b, ne):
        from .beceri import _bm25, kelimeler
        kalan = [x for x in gizli if x["ad"] not in {t["ad"] for t in etkin}]
        if not kalan:
            return "Eklenecek başka hazır araç yok."
        p = _bm25(kelimeler(ne), [kelimeler(x["ad"].replace("_", " ") + " " + x["aciklama"]) for x in kalan])
        sec = [kalan[i] for sk, i in p[:3] if sk > 0] or []
        if not sec:
            return "«%s» için uygun hazır araç bulunamadı. Var olanlar: %s" % (ne, ", ".join(x["ad"] for x in kalan)[:1500])
        etkin[-1:-1] = sec      # «arac_ara» sonda kalsın
        return "Eklendi (artık çağırabilirsin):\n" + "\n".join("- %s: %s" % (x["ad"], x["aciklama"][:200]) for x in sec)
    return {"ad": "arac_ara", "aciklama": "Listende olmayan bir hazır araca ihtiyacın varsa ne yapmak istediğini yaz; uygun araç bulunup "
            "listene eklenir (%d araç daha var)." % len(gizli),
            "parametreler": {"type": "object", "properties": {"ne": {"type": "string"}}, "required": ["ne"]}, "islev": ara}


class Ekip:
    def __init__(self, model, danisman=None, mcp_ac=True):
        self.model = model
        self.danisman = danisman          # danisman.Danisman ya da None
        self.mcp_ac = mcp_ac              # hazır araçlar (MCP) — ayar.json'da açık sunucu yoksa zaten devre dışı

    # ---------------------------------------------------------------- yönetici
    def ek_bilgisi(self, is_, b):
        """Kullanıcının eklediği dosyalar: yazı açıklaması + (göz varsa) en çok 4 resim doğrudan modele gösterilir."""
        from . import medya
        yollar = [Path(p) for p in is_.get("ek_yollari") or []]
        if not yollar:
            return "", []
        satir = []
        for p in yollar:
            u = p.suffix.lower()
            tur = "resim" if u in medya.RESIM_UZ else "video" if u in medya.VIDEO_UZ else "ses" if u in medya.SES_UZ else "belge / dosya"
            satir.append("- %s (%s, %d KB)" % (os.path.relpath(p, b.calisma), tur, p.stat().st_size // 1024 if p.exists() else 0))
        resimler = []
        if medya.goz_var():
            for p in [p for p in yollar if p.suffix.lower() in medya.RESIM_UZ][:4]:
                try:
                    resimler.append(medya.resim_parcasi(p))
                except Exception as e:      # noqa: BLE001
                    satir.append("  (%s açılamadı: %s)" % (p.name, e))
        yazi = "\n\nKULLANICININ EKLEDİĞİ DOSYALAR (çalışma klasöründe):\n" + "\n".join(satir)
        if resimler:
            yazi += "\n(İlk %d resim bu mesajda sana gösteriliyor; ayrıntı için resme_bak kullanabilirsin.)" % len(resimler)
        if any(p.suffix.lower() in medya.VIDEO_UZ | medya.SES_UZ for p in yollar):
            yazi += ("\n(Video / ses için önce video_ozetle aracını kullan: konuşmayı yazıya döker, görüntülere bakar; döküm ve görüntü notları "
                     "dosyaya yazılır, ayrıntılı sorular için onları dosya_oku ile oku.)")
        return yazi, resimler

    @staticmethod
    def _icerik(yazi, resimler):
        return [{"type": "text", "text": yazi}] + resimler if resimler else yazi

    def planla(self, is_, b, ek, ek_yazi="", resimler=()):
        tur_ipucu = is_.get("tur") if is_.get("tur") and is_.get("tur") != "otomatik" else None
        m = [{"role": "system", "content": I.YONETICI.format(ortam=ortam_yazisi(b)) + ek},
             {"role": "user", "content": self._icerik("İstek:\n%s%s%s%s" % (is_["metin"], ("\n\nKullanıcının seçtiği tür: %s" % tur_ipucu) if tur_ipucu else "",
                                                           ("\n\nKullanıcının verdiği talimat:\n%s" % is_["talimat"]) if is_.get("talimat") else "", ek_yazi),
                                                       list(resimler))}]
        plan = None
        for _ in range(2):
            c = self.model.sohbet(m, dusunme=dusunme("yonetici"), en_cok=6000)
            plan = json_cikar(c.icerik)
            if isinstance(plan, dict) and plan.get("tur") in TUR_ARAC:
                break
            m.append({"role": "assistant", "content": c.icerik[:2000]})
            m.append({"role": "user", "content": "Yalnız istenen JSON'u yaz (tur alanı: kod|bilgisayar|belge|not|arastirma|medya|soru)."})
            plan = None
        if not plan:
            plan = {"tur": tur_ipucu or "bilgisayar", "ozet": is_["metin"][:200], "adimlar": [], "basari_olcutleri": [], "riskli": True,
                    "degisiklik_yapar": True}
        if tur_ipucu and tur_ipucu in TUR_ARAC:
            plan["tur"] = tur_ipucu
        if tur_ipucu == "ses":
            plan["tur"] = "medya"
        plan.setdefault("adimlar", [])
        plan.setdefault("basari_olcutleri", [])
        return plan

    # ---------------------------------------------------------------- araç döngüsü (uzman ve denetçi ortak)
    def _dongu(self, b, mesajlar, tanimlar, bitis, dusunme, sinir, olay_on, hata_sayaci=None):
        adlar = {t["ad"]: t for t in tanimlar}
        bos_tur = 0
        gorulen = {}      # aynı çağrı tekrar tekrar yapılıyor mu (döngüye girme)
        for _ in range(sinir):
            if b.iptal:
                raise Iptal()
            self._sikistir(mesajlar)
            adlar = {t["ad"]: t for t in tanimlar}      # «arac_ara» listeye araç ekleyebilir: her turda yenilenir
            c = self.model.sohbet(mesajlar, araclar=tanimlar + [bitis], dusunme=dusunme, en_cok=16000)
            if not c.araclar:
                bos_tur += 1
                mesajlar.append({"role": "assistant", "content": c.icerik or "(boş)"})
                if bos_tur >= 2 and c.icerik.strip():
                    return {"_yazi": c.icerik.strip()}
                mesajlar.append({"role": "user", "content": "Bir araç çağır. İş bittiyse «%s» aracını çağır." % bitis["ad"]})
                continue
            bos_tur = 0
            cagri = c.araclar[0]      # tek tek: her sonucu görüp sonra karar versin
            mesajlar.append({"role": "assistant", "content": c.icerik or "",
                             "tool_calls": [{"id": cagri["id"], "type": "function",
                                             "function": {"name": cagri["ad"], "arguments": json.dumps(cagri["arg"], ensure_ascii=False)}}]})
            if cagri["ad"] == bitis["ad"]:
                return cagri["arg"] if isinstance(cagri["arg"], dict) else {}
            imza = cagri["ad"] + json.dumps(cagri["arg"], sort_keys=True, ensure_ascii=False)
            gorulen[imza] = gorulen.get(imza, 0) + 1
            if gorulen[imza] >= 3:
                mesajlar.append({"role": "tool", "tool_call_id": cagri["id"], "name": cagri["ad"],
                                 "content": "DUR: Bu adımı aynen %d kez yaptın; sonuç değişmeyecek. Farklı bir yol dene ya da «%s» aracıyla "
                                            "durumu dürüstçe bildir." % (gorulen[imza], bitis["ad"])})
                if gorulen[imza] >= 5:
                    b.olay("⚠ Aynı adım tekrar tekrar denendi; döngü kesildi.")
                    return {"_sinir": True}
                continue
            t = adlar.get(cagri["ad"])
            if not t:
                sonuc = "Böyle bir araç yok: %s. Kullanılabilenler: %s" % (cagri["ad"], ", ".join(list(adlar) + [bitis["ad"]]))
            else:
                if b.olay("%s %s %s" % (olay_on, cagri["ad"], _kisa(cagri["arg"])), "arac"):
                    raise Iptal()
                sonuc = A.cagir(b, t, cagri["arg"])
            sl = sonuc.strip().splitlines()
            ilk = (sl[0][:220] if sl else "") + ((" → " + " ".join(x.strip() for x in sl[1:4] if x.strip())[:200]) if sl and sl[0].startswith("Çıkış kodu") else "")
            if b.olay("   ↳ %s" % ilk, "sonuc"):
                raise Iptal()
            mesajlar.append({"role": "tool", "tool_call_id": cagri["id"], "name": cagri["ad"], "content": sonuc})
            if hata_sayaci is not None:
                hatali = sonuc.startswith(("HATA", "ZAMAN AŞIMI")) or (sonuc.startswith("Çıkış kodu ") and not sonuc.startswith("Çıkış kodu 0 "))
                hata_sayaci["ard"] = hata_sayaci["ard"] + 1 if hatali else 0
                if hatali:
                    hata_sayaci["son"].append(sonuc[:3000])
                if hata_sayaci["ard"] >= 3 and hata_sayaci.get("danisildi", 0) < 2 and self.danisman:
                    hata_sayaci["danisildi"] = hata_sayaci.get("danisildi", 0) + 1
                    hata_sayaci["ard"] = 0
                    o = self.danisman.sor("tekrar_hata", "Uzman üst üste hata alıyor. Son hatalar:\n\n%s\n\nSon adımlar:\n%s" % (
                        "\n---\n".join(hata_sayaci["son"][-3:]), self._son_adimlar(mesajlar)), b)
                    if o:
                        mesajlar.append({"role": "user", "content": "Danışmanın önerisi (dikkate al):\n" + o})
        return {"_sinir": True}

    def _son_adimlar(self, mesajlar, n=12):
        l = []
        for x in mesajlar[-n * 2:]:
            if x.get("tool_calls"):
                f = x["tool_calls"][0]["function"]
                l.append("- çağrı: %s %s" % (f["name"], f["arguments"][:300]))
            elif x["role"] == "tool":
                l.append("  sonuç: %s" % x["content"][:400].replace("\n", " "))
        return "\n".join(l)

    def _sikistir(self, mesajlar):
        """Bağlam dolmasın: eski araç çıktılarını kısalt (son 8 araç çıktısı olduğu gibi kalır)."""
        sinir = int(ayar.oku()["model"].get("baglam", 131072) * 2.2)      # yaklaşık karakter

        def uzunluk(c):      # resimler (base64) bağlamı yazı gibi doldurmaz; yaklaşık 1500 karakter sayılır
            if isinstance(c, list):
                return sum(len(p.get("text", "")) if p.get("type") == "text" else 1500 for p in c)
            return len(str(c or ""))
        toplam = sum(uzunluk(x.get("content")) for x in mesajlar)
        if toplam < sinir * 0.6:
            return
        araclar = [x for x in mesajlar if x["role"] == "tool" and not str(x.get("content", "")).startswith("<skill_content")]      # beceri silinmez
        for x in araclar[:-8]:
            if len(x["content"]) > 700:
                x["content"] = x["content"][:350] + "\n…[eski çıktı kısaltıldı]…\n" + x["content"][-250:]

    # ---------------------------------------------------------------- ana akış
    def calistir(self, is_, b):
        t0 = time.time()
        self.model.toplam = {"girdi": 0, "cikti": 0, "istek": 0, "sure": 0.0}
        b.model = self.model
        olaylar, hatalar = [], []
        _ham_olay = b._olay

        def olay_kaydi(m, t="adim"):
            olaylar.append(m)
            return _ham_olay(m, t)
        b._olay = olay_kaydi
        plan, eksikler, ozet = None, [], ""
        beklenen = beklenen_ciktilar(is_["metin"], b.calisma)
        try:
            beceriler = beceri.bul(is_["metin"] + " " + (is_.get("talimat") or ""))
            ek = ""
            if beceriler:
                ek = "\n\nDaha önce öğrendiklerin (benzer işler için kullanıcının onayladığı yöntemler):\n" + "\n\n".join(
                    "### %s\n%s" % (ad, t[:3000]) for ad, t in beceriler)
                b.olay("📚 %d beceri hatırlandı: %s" % (len(beceriler), ", ".join(ad for ad, _ in beceriler)))
            gecmis = hafiza.bul(is_["metin"])
            if gecmis:      # yerel hafıza: benzer eski işlerin kısa notları (karar / sonuç / dosya adları)
                ek += "\n\nGeçmiş işlerden notlar (yalnız bağlam; doğruluğunu kontrol etmeden kesin bilgi sayma):\n" + "\n".join(
                    "- [%s] %s" % (t, m.replace("\n", " | ")[:500]) for t, m in gecmis)
                b.olay("🗂 Hafızadan %d ilgili not." % len(gecmis))
            ek_yazi, resimler = self.ek_bilgisi(is_, b)
            b.olay("🧠 Yönetici işi inceliyor…" + (" (%d ek)" % len(is_.get("ek_yollari") or []) if is_.get("ek_yollari") else ""))
            plan = self.planla(is_, b, ek, ek_yazi, resimler)
            tur = plan["tur"]
            b.olay("📋 Plan (%s): %s%s" % (tur, plan.get("ozet", ""), "".join("\n   %s" % a for a in plan["adimlar"][:12])))
            tavsiye = ""
            if self.danisman and (tur == "kod" or plan.get("riskli") or len(plan["adimlar"]) >= 5):
                tavsiye = self.danisman.sor("plan", "İş: %s\n\nPlan:\n%s" % (is_["metin"], json.dumps(plan, ensure_ascii=False, indent=1)), b) or ""
            # ------------------------------------------------ uzman
            uzman_sistem = I.ORTAK.format(ortam=ortam_yazisi(b)) + "\n\n" + I.UZMAN.get(tur, I.UZMAN["bilgisayar"]) + I.UZMAN_SON + ek
            if tur == "soru":
                uzman_sistem = I.SORU_CEVAP.format(ortam=ortam_yazisi(b))
            kullanici = "İstek:\n%s\n\nPlan:\n%s\n\nBaşarı ölçütleri:\n%s" % (
                is_["metin"], "\n".join(plan["adimlar"]) or "-", "\n".join("- " + x for x in plan["basari_olcutleri"]) or "-")
            if is_.get("talimat"):
                kullanici += "\n\nKULLANICININ GETİRDİĞİ TALİMAT (buna uy):\n%s" % is_["talimat"]
            if tavsiye:
                kullanici += "\n\nDanışmanın plan hakkındaki görüşü:\n%s" % tavsiye
            mesajlar = [{"role": "system", "content": uzman_sistem}, {"role": "user", "content": self._icerik(kullanici + ek_yazi, resimler)}]
            from . import medya
            adlar = list(TUR_ARAC[tur])
            if medya.goz_var() and tur in GOZ_ISTEYEN and "resme_bak" not in adlar:
                adlar.append("resme_bak")
            if not medya.goz_var() and "resme_bak" in adlar:
                adlar.remove("resme_bak")
            if is_.get("ek_yollari") and tur == "soru":      # ekli bir soru: dosyaya bakabilsin
                adlar += ["dosya_oku"] + (["resme_bak"] if medya.goz_var() else [])
            if any(Path(p).suffix.lower() in medya.VIDEO_UZ | medya.SES_UZ for p in is_.get("ek_yollari") or []) and "video_ozetle" not in adlar:
                adlar.append("video_ozetle")      # video / ses eklendiyse hangi tür olursa olsun izleyebilsin
            if tur == "kod" and "kod_ajani" not in adlar and kodcu.acik():
                adlar = adlar + ["kod_ajani"]
            kucuk = (is_["metin"] + " " + (is_.get("talimat") or "")).lower()
            for s_, kelime in (("claude", "claude"), ("gemini", "gemini")):      # «Claude'a sor», «Gemini'ye sor» → araç verilir
                if kelime in kucuk and dis_akil.hazir_mi(s_):
                    adlar = adlar + [s_ + "_sor"]
            tanim = A.tanimlar(adlar)
            k_ = mcp_kopru.kopru() if self.mcp_ac else None
            if k_ is not None:      # hazır araçlar (MCP): yalnız bu uzmana atanmış olanlar, işe en yakın ≤10
                ek_ = k_.tanimlar(tur, is_["metin"] + " " + plan.get("ozet", ""))
                if ek_:
                    tanim += ek_
                    b.olay("🧩 Hazır araçlar: %s" % ", ".join(x["ad"] for x in ek_)[:300])
                gizli_ = [x for x in k_.tanimlar(tur, en_cok=10_000) if x["ad"] not in {t["ad"] for t in tanim}]
                if gizli_:      # model 10-15'ten fazla aracı birden görünce şaşırıyor: kalanlar «arac_ara» ile istenince eklenir
                    tanim.append(arac_ara_tanimi(tanim, gizli_))
            katalog_yazi, beceri_adlari = beceri.katalog_istemi(is_["metin"] + " " + plan.get("ozet", ""))
            if beceri_adlari:      # açık standart beceriler: ad + açıklama istemde; gövde «beceri_ac» ile (ilerlemeli yükleme)
                mesajlar[0]["content"] += katalog_yazi
                tanim.append({"ad": "beceri_ac", "aciklama": "Bir beceriyi (uzman talimatını) açar ve tam talimatını verir.",
                              "parametreler": {"type": "object", "properties": {"ad": {"type": "string", "enum": beceri_adlari}}, "required": ["ad"]},
                              "islev": lambda b_, ad: beceri.ac(ad) or "Böyle bir beceri yok."})
            m_ = re.match(r"^/([a-z0-9][a-z0-9-]{0,63})\b", is_["metin"].strip())
            if m_ and beceri.ac(m_.group(1)):      # telefondan «/beceri-adı …» yazıldıysa beceri baştan açık
                mesajlar.append({"role": "user", "content": "Kullanıcı bu beceriyi seçti:\n" + beceri.ac(m_.group(1))})
                b.olay("📚 Beceri açıldı: %s" % m_.group(1))
            hs = {"ard": 0, "son": []}
            sinir = int(ayar.oku().get("adim_siniri") or 60)
            dogru, kanit = False, ""
            tur_sayisi = 1 + int(ayar.oku().get("denetim_turu") or 2)
            for tur_no in range(tur_sayisi):
                b.olay("🛠 %s uzmanı çalışıyor%s" % (tur.capitalize(), "" if tur_no == 0 else " (%d. düzeltme)" % tur_no))
                s = self._dongu(b, mesajlar, tanim, BITTI, dusunme(tur), sinir, "🔧", hs)
                if s.get("_sinir"):
                    hatalar.append("Uzman %d adımda bitiremedi." % sinir)
                    ozet = "İş %d adımda bitirilemedi." % sinir
                    break
                ozet = s.get("_yazi") or s.get("ozet") or ""
                kontrol = s.get("kontrol") or ""
                self._rapor = {"yapilanlar": [str(x) for x in (s.get("yapilanlar") or []) if str(x).strip()][:12],
                               "fayda": str(s.get("fayda") or "").strip()}
                if tur == "soru" and not b.degisiklik:
                    return self._son(b, is_, plan, "cevap", ozet, "", False, t0)
                if self.danisman and tur in ("kod", "arastirma") and tur_no == 0 and tur_sayisi > 1:
                    g = self.danisman.sor("bitirmeden", "İş: %s\n\nUzmanın sonucu:\n%s\n\nYapılan değişiklikler:\n%s\n\nKomut çıktıları:\n%s\n\n"
                                          "Ciddi bir sorun görüyorsan «SORUN:» ile başlayarak yaz; görmüyorsan yalnız «TAMAM» yaz." % (
                                              is_["metin"], ozet, "\n".join(b.degisiklik[-30:]), self._kanit_yazisi(b)), b)
                    if g and g.strip().upper().startswith("SORUN"):
                        b.olay("🧭 Danışman bitirmeden önce sorun buldu; uzman düzeltecek.")
                        mesajlar.append({"role": "user", "content": "Danışman şunu buldu, düzelt ve yeniden «bitti» de:\n" + g})
                        continue
                # ------------------------------------------------ denetçi
                b.olay("🔍 Denetçi doğruluyor…")
                k = self.denetle(is_, plan, ozet, kontrol, b)
                dogru, kanit, eksikler = bool(k.get("gecti")), k.get("kanit") or "", list(k.get("eksikler") or [])
                yok = [x for x in beklenen if not cikti_var_mi(x, b, t0)]
                if dogru and yok:      # 21.12 sınavı: denetçi boş klasörü görüp «doğruladı» dedi → dosya yoksa onay geçersiz
                    dogru = False
                    eksikler = ["İstenen dosya oluşmamış: %s" % ", ".join(yok)] + eksikler
                    b.olay("❗ Denetçi onayladı ama istenen dosya yok (%s); onay geçersiz." % ", ".join(yok))
                if dogru:
                    b.olay("✅ Denetçi doğruladı.")
                    break
                b.olay("❗ Denetçi doğrulayamadı: %s" % "; ".join(eksikler)[:600])
                mesajlar.append({"role": "user", "content": "Denetçi işi doğrulayamadı. Eksikler:\n%s\n\nDenetçinin kanıtı:\n%s\n\n"
                                                            "Bunları düzelt, sonra yeniden «bitti» de." % ("\n".join("- " + e for e in eksikler) or "-", kanit)})
            if dogru:
                if is_.get("talimat"):
                    p = beceri.kaydet(plan.get("ozet") or is_["metin"][:80], "## İş\n%s\n\n## Talimat\n%s\n\n## Sonuç\n%s" % (
                        is_["metin"], is_["talimat"], ozet), "iş #%s" % is_.get("id"))
                    b.olay("📚 Talimat beceri olarak saklandı: %s" % p.name)
                return self._son(b, is_, plan, "dogrulandi", ozet, kanit, True, t0)
            md = danisma.hazirla(is_, plan, olaylar, hatalar + hs["son"], eksikler, self._ilgili_dosyalar(b))
            if not is_.get("talimat"):      # takıldı: önce kendi aboneliğindeki dış akla danış (Gemini / Claude), talimatla bir kez daha dene
                d_ = dis_akil.otomatik_danis(b, md)
                if d_:
                    b.olay("🧭 %s talimat geldi; ekip talimatla yeniden deniyor." % dis_akil.KAYNAK[d_[0]])
                    return self.calistir(dict(is_, talimat="(%s gelen talimat)\n%s" % (dis_akil.KAYNAK[d_[0]], d_[1])), b)
            return self._son(b, is_, plan, "danisma", (ozet + "\n\n" if ozet else "") + "⚠ Denetçi doğrulayamadı. Danışma dosyası hazır.",
                             kanit, False, t0, md)
        except Iptal:
            return self._son(b, is_, plan, "iptal", "İş kullanıcı isteğiyle durduruldu.", "", False, t0)
        except ModelHata as e:
            hatalar.append(str(e))
            md = danisma.hazirla(is_, plan, olaylar, hatalar, eksikler, self._ilgili_dosyalar(b), "Yerel model hata verdi; iş nasıl yapılır?")
            return self._son(b, is_, plan, "basarisiz", "Yerel model hatası: %s" % e, "", False, t0, md)
        except Exception as e:      # noqa: BLE001
            log.exception("iş hatası")
            hatalar.append("%s: %s" % (type(e).__name__, e))
            md = danisma.hazirla(is_, plan, olaylar, hatalar, eksikler, self._ilgili_dosyalar(b))
            return self._son(b, is_, plan, "basarisiz", "Beklenmeyen hata: %s: %s" % (type(e).__name__, e), "", False, t0, md)
        finally:
            b._olay = _ham_olay
            try:
                from . import tarayici
                tarayici.kapat()
            except Exception:      # noqa: BLE001
                pass

    def denetle(self, is_, plan, ozet, kontrol, b):
        m = [{"role": "system", "content": I.DENETCI.format(ortam=ortam_yazisi(b))},
             {"role": "user", "content": "İstek:\n%s\n\nBaşarı ölçütleri:\n%s\n\nUzmanın «bitti» özeti:\n%s\n\nUzmanın önerdiği kontrol:\n%s\n\n"
                                         "Yapılan değişiklikler:\n%s" % (is_["metin"], "\n".join("- " + x for x in plan.get("basari_olcutleri") or []) or "- İstek yerine getirilmiş olmalı",
                                                                          ozet, kontrol or "-", "\n".join(b.degisiklik[-40:]) or "-")}]
        if is_.get("talimat"):      # talimattaki «## Doğrulama» bölümü denetçinin ölçütüdür
            t = is_["talimat"]
            i = t.lower().find("## doğrulama")
            m[1]["content"] += "\n\nKullanıcının getirdiği talimatın doğrulama bölümü (bunu da uygula):\n%s" % (t[i:i + 4000] if i >= 0 else t[-3000:])
        k = self._dongu(b, m, A.tanimlar(DENETCI_ARAC), KARAR, dusunme("denetci"), 25, "🔍")
        if k.get("_sinir") or k.get("_yazi"):
            return {"gecti": False, "kanit": k.get("_yazi", ""), "eksikler": ["Denetçi karar veremedi."]}
        return k

    def _kanit_yazisi(self, b):
        l = []
        for k in b.kanitlar[-12:]:
            if "komut" in k:
                l.append("$ %s\n(çıkış %s)\n%s" % (k["komut"][:300], k["kod"], k["cikti"][:1200]))
            else:
                l.append(json.dumps(k, ensure_ascii=False)[:300])
        return "\n\n".join(l)

    def _ilgili_dosyalar(self, b):
        l = []
        for d in b.degisiklik[-10:]:
            if d.startswith(("yazıldı: ", "değiştirildi: ")):
                p = d.split(": ", 1)[1]
                try:
                    l.append((os.path.basename(p), open(p, encoding="utf-8", errors="replace").read()))
                except OSError:
                    pass
        return l

    def _son(self, b, is_, plan, durum, ozet, kanit, gecti, t0, danisma_md=None):
        sure = time.time() - t0
        t = self.model.toplam
        dogrulama = ""
        if kanit or b.kanitlar:
            dogrulama = ("Denetçi: %s\n\n" % kanit if kanit else "") + self._kanit_yazisi(b)
        ozet = (ozet or "").strip() + self._ne_yaptim(b, durum)
        alt = "\n\n— ⏱ %d dk %02d sn · %d model çağrısı · %d+%d kelime-parçası · yerel model" % (sure // 60, sure % 60, t["istek"], t["girdi"], t["cikti"])
        try:
            with open(b.calisma / "kayit.json", "w", encoding="utf-8") as f:
                json.dump({"is": is_, "plan": plan, "durum": durum, "ozet": ozet, "kanit": kanit, "degisiklik": b.degisiklik,
                           "kanitlar": b.kanitlar, "sure_sn": round(sure, 1), "model": t}, f, ensure_ascii=False, indent=1)
            if danisma_md:
                (b.calisma / "DANISMA.md").write_text(danisma_md, encoding="utf-8")
        except OSError:
            pass
        dosyalar = self._uretilen_dosyalar(b)
        try:
            hafiza.kaydet(is_, (plan or {}).get("tur", ""), durum, ozet, [str(getattr(x, "name", x)) for x in dosyalar])
        except Exception:      # noqa: BLE001 — hafıza yazılamazsa iş sonucu yine gider
            log.warning("hafızaya yazılamadı", exc_info=True)
        return {"durum": durum, "sonuc": (ozet or "").strip() + alt, "dogrulama": dogrulama, "dogrulama_gecti": gecti, "danisma": danisma_md,
                "dosyalar": dosyalar}

    def _ne_yaptim(self, b, durum):
        """İşletme sahibi 21.12.2026: «ne yaptığını, yaptığı işlemlerin ne kadar faydalı olduğunu her defasında söylesin.»
        Uzmanın kendi anlatımı + programın gerçekten kaydettiği işlemler (dosya, komut, onaysız yapılan adımlar); uydurma olamaz."""
        r = getattr(self, "_rapor", None) or {}
        self._rapor = None
        satir = []
        for x in r.get("yapilanlar") or []:
            satir.append("- " + x[:300])
        gercek = []
        for d in b.degisiklik[-40:]:
            d = str(d)
            if d.startswith(("yazıldı: ", "değiştirildi: ", "taşındı", "çöpe", "komut: ", "kod ajanı: ", "nota yazıldı")):
                gercek.append(d.replace("yazıldı: ", "dosya yazıldı: ").replace("komut: ", "komut çalıştırıldı: ")[:220])
        for y in getattr(b, "yapilanlar", [])[-15:]:
            gercek.append("onay sorulmadan yapıldı: " + str(y)[:200])
        if not (satir or gercek or r.get("fayda")):
            return ""
        m = "\n\n**Ne yaptım:**\n" + ("\n".join(satir) if satir else "- (ayrıntı aşağıda)")
        if gercek:
            uniq = list(dict.fromkeys(gercek))
            m += "\n\n**Kayıtlı işlemler (%d):**\n" % len(uniq) + "\n".join("- " + g for g in uniq[-20:])
        if r.get("fayda") and durum in ("dogrulandi", "cevap"):
            m += "\n\n**Size faydası:** " + r["fayda"][:500]
        return m

    def _uretilen_dosyalar(self, b):
        """Telefona gönderilecekler: ekibin yazdığı / değiştirdiği dosyalar ve ekran görüntüleri (kullanıcının öteki dosyaları değil)."""
        l = []
        for d in b.degisiklik:
            if d.startswith(("yazıldı: ", "değiştirildi: ")):
                l.append(d.split(": ", 1)[1])
        l += [k["ekran"] for k in b.kanitlar if k.get("ekran")]
        gorulen, son = set(), []
        for p in l:
            if p not in gorulen and os.path.isfile(p) and os.path.getsize(p) <= 15 * 1024 * 1024:
                gorulen.add(p)
                son.append(p)
        return son[-20:]
