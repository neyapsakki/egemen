"""Tarayıcı eli (Playwright + Chromium): sayfa açar, okur, tıklar, yazar. Kullanıcının kendi tarayıcısından AYRI bir profil
kullanır (onun oturumlarına / parolalarına erişmez). Gönder / satın al / sil / giriş gibi düğmeler telefondan onay ister;
parola alanına asla yazmaz."""
import re
import time
import urllib.parse
from pathlib import Path

from . import ayar
from .araclar import Reddedildi, kisalt

ACIKLAMA = ("Gerçek bir tarayıcı kullanır (JavaScript isteyen sayfalar, formlar, tıklama). eylem: "
            "ac (adres ya da iş klasöründeki sayfa.html), oku (sayfanın yapısı ve yazısı), tikla (hedef: düğme / bağlantı yazısı), yaz (alan: kutunun etiketi ya da ipucu, metin; uçbirimde alan=terminal, Enter'a kendisi basar), "
            "tus (tus: Enter, Tab…), kaydir, geri, ekran (ekran görüntüsü kaydeder), bekle (sn), kapat.")
PARAMETRELER = {"type": "object", "properties": {
    "eylem": {"type": "string", "enum": ["ac", "oku", "tikla", "yaz", "tus", "kaydir", "geri", "ekran", "bekle", "kapat"]},
    "adres": {"type": "string"}, "hedef": {"type": "string"}, "alan": {"type": "string"}, "metin": {"type": "string"},
    "tus": {"type": "string"}, "sn": {"type": "integer"}}, "required": ["eylem"]}
KENDI = re.compile(r"(?i)^(file://|https?://(localhost|127\.0\.0\.1)(:\d+)?(/|$))")
RISKLI = re.compile(r"gönder|gonder|satın|satin|öde|ode\b|sipariş|siparis|sepete|sil\b|kaldır|onayla|kaydet|yayımla|yayınla|abone|giriş yap|"
                    r"oturum aç|kaydol|üye ol|submit|send|buy|pay|order|checkout|delete|remove|confirm|publish|subscribe|sign in|log ?in|sign up|register", re.I)

_D = {"pw": None, "tarayici": None, "baglam": None, "sayfa": None}


def _sayfa():
    if _D["sayfa"] and not _D["sayfa"].is_closed():
        return _D["sayfa"]
    from playwright.sync_api import sync_playwright
    if not _D["pw"]:
        _D["pw"] = sync_playwright().start()
    profil = ayar.KOK / "tarayici-profili"
    profil.mkdir(parents=True, exist_ok=True)
    _D["baglam"] = _D["pw"].chromium.launch_persistent_context(
        str(profil), headless=not ayar.oku().get("tarayici", {}).get("gorunur"), locale="tr-TR", timezone_id="Europe/Istanbul",
        viewport={"width": 1366, "height": 900}, accept_downloads=True, downloads_path=str(ayar.KOK / "isler"))
    _D["sayfa"] = _D["baglam"].pages[0] if _D["baglam"].pages else _D["baglam"].new_page()
    _D["sayfa"].set_default_timeout(20000)
    return _D["sayfa"]


def kapat():
    for k in ("baglam", "pw"):
        try:
            if _D[k]:
                _D[k].close() if k == "baglam" else _D[k].stop()
        except Exception:      # noqa: BLE001
            pass
    _D.update(pw=None, tarayici=None, baglam=None, sayfa=None)


def _ucbirim(s):
    """Sayfadaki uçbirimin (xterm) satırları: erişilebilirlik ağacında yok, ayrıca okunur."""
    try:
        return s.evaluate("() => [...document.querySelectorAll('.xterm-rows > div')].map(x => x.textContent.replace(/\\u00a0/g, ' ').trimEnd()).join('\\n').trim()")[-4000:]
    except Exception:      # noqa: BLE001
        return ""


def _ozet(s):
    try:
        agac = s.locator("body").aria_snapshot(timeout=15000)
    except Exception:      # noqa: BLE001
        agac = s.locator("body").inner_text(timeout=15000)
    u = _ucbirim(s)
    agac += "\n\n[uçbirimde görünen]\n" + u if u else ""
    return kisalt("Adres: %s\nBaşlık: %s\n\n%s" % (s.url, s.title(), agac), 20000)


def _bul(s, hedef):
    hedef = hedef.strip()
    for f in (lambda: s.get_by_role("button", name=hedef, exact=False), lambda: s.get_by_role("link", name=hedef, exact=False),
              lambda: s.get_by_role("textbox", name=hedef, exact=False), lambda: s.get_by_text(hedef, exact=True), lambda: s.get_by_text(hedef, exact=False), lambda: s.locator(hedef)):
        try:
            l = f()
            if l.count() > 0:
                for i in range(min(l.count(), 5)):
                    if l.nth(i).is_visible():
                        return l.nth(i)
        except Exception:      # noqa: BLE001
            continue
    return None


def calistir(b, eylem, adres="", hedef="", alan="", metin="", tus="", sn=2):
    if eylem == "kapat":
        kapat()
        return "Tarayıcı kapatıldı."
    s = _sayfa()
    if eylem == "ac":
        y_ = re.sub(r"(?i)^file:/*(?=[a-z]:|/)", "", urllib.parse.unquote(adres or "")) if re.match(r"(?i)^(file:|[a-z]:[\\\\/]|/)", adres or "") else str(b.calisma / adres) if re.search(r"(?i)^[^:]+\.html?$", adres or "") and not re.match(r"(?i)www\.", adres or "") else ""
        if y_:      # 2.5.6: iş klasöründeki sayfa (dışındaki dosyalar açılmaz)
            p_ = Path(y_ if Path(y_).is_absolute() or not adres.lower().startswith("file:") else "/" + y_).resolve()
            if not p_.is_file() or Path(b.calisma).resolve() not in p_.parents:
                return "Bu dosya iş klasöründe yok: %s" % adres
            adres = p_.as_uri()
        elif not re.match(r"^https?://", adres or "", re.I):
            adres = "https://" + (adres or "").lstrip("/")
        s.goto(adres, wait_until="domcontentloaded", timeout=45000)
        try:
            s.wait_for_load_state("networkidle", timeout=8000)
        except Exception:      # noqa: BLE001
            pass
        b.kanitlar.append({"tarayici": s.url})
        return _ozet(s)
    if eylem == "oku":
        return _ozet(s)
    if eylem == "tikla":
        l = _bul(s, hedef or "")
        if not l:
            return "«%s» sayfada bulunamadı. Önce «oku» ile sayfadaki yazılara bakın." % hedef
        yazi = (l.inner_text(timeout=3000) if l else "") or hedef
        if (RISKLI.search(yazi) or RISKLI.search(hedef or "")) and not KENDI.match(s.url):      # kendi yaptığı sayfadaki «Kaydet» / «Sil» denemesi onay istemez
            if b.onay("Tarayıcıda «%s» düğmesine basılacak" % yazi.strip()[:80], "Sayfa: %s" % s.url) is None:
                raise Reddedildi("Kullanıcı bu tıklamayı onaylamadı.")
        l.click()
        try:
            s.wait_for_load_state("domcontentloaded", timeout=10000)
        except Exception:      # noqa: BLE001
            pass
        time.sleep(0.8)
        return "Tıklandı.\n" + _ozet(s)
    if eylem == "yaz":
        l = None
        for f in (lambda: s.get_by_label(alan, exact=False), lambda: s.get_by_placeholder(alan, exact=False),
                  lambda: s.get_by_role("textbox", name=alan, exact=False), lambda: s.get_by_role("searchbox", name=alan, exact=False), lambda: s.locator(alan)):
            try:
                x = f()
                if x.count():
                    l = x.first
                    break
            except Exception:      # noqa: BLE001
                continue
        u = s.locator(".xterm-helper-textarea")
        if u.count() and (not l or re.search(r"(?i)terminal|uçbirim|konsol|komut", alan or "")):      # uçbirim: kutu değil, tuş ister
            u.first.focus()
            s.keyboard.type(metin or "", delay=15)
            s.keyboard.press("Enter") if not (metin or "").endswith("\n") else None
            time.sleep(1.5)
            return "Uçbirime yazıldı ve Enter'a basıldı: %s\n[uçbirimde görünen]\n%s" % ((metin or "")[:80], _ucbirim(s)[-1500:])
        if not l:
            k_ = s.locator("input:visible:not([type=password]):not([type=checkbox]):not([type=radio]):not([type=button]):not([type=submit]), textarea:visible")
            if k_.count() != 1:
                return "«%s» kutusu bulunamadı. Sayfada %d yazı kutusu var; «oku» ile adlarına bakın ya da CSS seçici verin." % (alan, k_.count())
            l = k_.first      # tek yazı kutusu varsa o
        if (l.get_attribute("type") or "").lower() == "password":
            raise Reddedildi("Parola kutusuna asistan yazmaz; giriş gerekiyorsa kullanıcı kendisi yapmalı.")
        l.fill(metin or "")
        return "Yazıldı: «%s» → %s" % (alan, (metin or "")[:80])
    if eylem == "tus":
        s.keyboard.press(tus or "Enter")
        time.sleep(1.0)
        return "Basıldı: %s\n%s" % (tus, _ozet(s))
    if eylem == "kaydir":
        s.mouse.wheel(0, 900)
        time.sleep(0.6)
        return _ozet(s)
    if eylem == "geri":
        s.go_back()
        return _ozet(s)
    if eylem == "ekran":
        p = b.calisma / ("ekran-%s.png" % time.strftime("%H%M%S"))
        s.screenshot(path=str(p), full_page=False)
        b.kanitlar.append({"ekran": str(p)})
        return "Ekran görüntüsü kaydedildi: %s" % p
    if eylem == "bekle":
        time.sleep(max(1, min(30, int(sn or 2))))
        return _ozet(s)
    return "Bilinmeyen eylem: %s" % eylem
