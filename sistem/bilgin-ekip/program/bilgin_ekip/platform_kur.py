"""Platform kurulumu — «KUR» bunu bir kez çalıştırır (yeniden çalıştırmak zararsızdır; kurulu olanı atlar, kullanıcının ayarlarını korur).

Kurulanlar (hepsi sürümü SABİT, ömürlük; kendiliğinden güncellenmez):
  1. Kod ajanı OpenCode (MIT) — npm deposundaki hazır Windows dosyası; SHA-512 doğrulanır. Node.js GEREKMEZ.
  2. Hazır araçlar (MCP): git, web getir (+ kapalı: Windows masaüstü) — her biri kendi Python ortamında.
  3. Anthropic becerileri (Apache-2.0): Word, PDF, PowerPoint, Excel, beceri üretici, MCP üretici, web testi, ön yüz tasarımı —
     sabit commit, lisans + güvenlik taraması, beceriler.lock.
Komut: python -m bilgin_ekip platform-hazirla [--python314 <yol>]"""
import base64
import hashlib
import io
import json
import shutil
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

from . import ayar, mcp_kopru, pazar

OPENCODE_SURUM = "1.19.3"      # 2.1: 1.19.4+ Windows'ta stdio MCP çağrılarını kırıyor (OpenCode #59337, v1'de düzeltilmeyecek)
ANTHROPIC_COMMIT = "c82f95bc9d46711013adb11f692bcd915f559ce0"      # anthropics/skills, 04.12.2026 (docx/pdf/pptx/xlsx Apache-2.0)
# Anthropic'in resmî eklenti deposundan tek beceri: kurulumu tarayıp eksik otomasyonları ÖNERİR, hiçbir dosyayı değiştirmez (Apache-2.0)
EK_BECERILER = [("anthropics", "claude-plugins-official", "c9308d8f85c0dd11919e9c9620743e5246980241",
                 "plugins/claude-code-setup/skills/claude-automation-recommender", "claude-automation-recommender")]


def _getir(adres, sure=600):
    r = urllib.request.Request(adres, headers={"User-Agent": "BilginEkip"})
    with urllib.request.urlopen(r, timeout=sure) as c:
        return c.read()


def _ham_ayar():
    try:
        return json.loads(ayar.AYAR_DOSYA.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


# ------------------------------------------------------------------ 1. OpenCode
def opencode_kur(yaz=print, surum=None, ayara_yaz=True):
    """surum: yalnız ilk gün testi başka sürümü yan klasöre kurar (ayara yazılmaz)."""
    OPENCODE_SURUM = surum or globals()["OPENCODE_SURUM"]      # noqa: N806
    paket = "opencode-windows-x64" if ayar.WINDOWS else "opencode-linux-x64"
    hedef = ayar.KOK / "opencode" / OPENCODE_SURUM
    exe = hedef / ("opencode.exe" if ayar.WINDOWS else "opencode")
    if exe.is_file():
        yaz("  ✔ Kod ajanı zaten kurulu (OpenCode %s)" % OPENCODE_SURUM)
    else:
        bilgi = json.loads(_getir("https://registry.npmjs.org/%s/%s" % (paket, OPENCODE_SURUM), 60))
        tgz = _getir(bilgi["dist"]["tarball"])
        alg, beklenen = bilgi["dist"]["integrity"].split("-", 1)
        if alg != "sha512" or base64.b64encode(hashlib.sha512(tgz).digest()).decode() != beklenen:
            raise RuntimeError("OpenCode dosyası doğrulanamadı (SHA-512 tutmadı); kurulmadı.")
        hedef.mkdir(parents=True, exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(tgz), mode="r:gz") as t:
            for u in t.getmembers():
                if u.isfile() and u.name in ("package/bin/opencode.exe", "package/bin/opencode", "package/LICENSE"):
                    with t.extractfile(u) as kaynak:
                        (hedef / Path(u.name).name).write_bytes(kaynak.read())
        if not ayar.WINDOWS:
            exe.chmod(0o755)
        yaz("  ✔ Kod ajanı kuruldu (OpenCode %s, %.0f MB, imza doğrulandı)" % (OPENCODE_SURUM, exe.stat().st_size / 1e6))
    c = subprocess.run([str(exe), "--version"], capture_output=True, text=True, timeout=120, env=_sessiz_ortam())
    if c.returncode != 0 or OPENCODE_SURUM not in c.stdout:
        raise RuntimeError("OpenCode çalışmadı: %s" % (c.stderr or c.stdout)[-300:])
    if ayara_yaz:
        ayar.yaz({"kod": {"opencode": str(exe)}})
    return str(exe)


def _sessiz_ortam():
    import os
    e = dict(os.environ)
    e.update(OPENCODE_DISABLE_AUTOUPDATE="1", OPENCODE_DISABLE_MODELS_FETCH="1", NO_COLOR="1")
    return e


# ------------------------------------------------------------------ 2. MCP sunucuları
def _venv_python(kl):
    return kl / ("Scripts/python.exe" if ayar.WINDOWS else "bin/python")


def _npm():
    for a in (("npm.cmd",) if ayar.WINDOWS else ("npm",)):
        w = shutil.which(a)
        if w:
            return w
    p = Path(r"C:\Program Files\nodejs\npm.cmd")
    return str(p) if ayar.WINDOWS and p.exists() else ""


def mcp_kur_npm(ad, yaz=print):
    """Node ile çalışan hazır araç (ör. Context7): kendi klasörüne sabit sürümle kurulur; her açılışta internetten indirilmez (npx yok)."""
    t = mcp_kopru.HAZIR[ad]
    kl = ayar.KOK / "mcp" / ad
    giris = kl / t["giris"]
    isaret = kl / "kurulu.txt"
    if not (giris.is_file() and isaret.is_file() and isaret.read_text().strip() == t["npm"]):
        npm = _npm()
        if not npm:
            yaz("  – %s atlandı: Node.js yok (KUR'daki «belge araçları» sorusuna E deyince kurulur)" % ad)
            return None
        kl.mkdir(parents=True, exist_ok=True)
        c = subprocess.run([npm, "install", "--prefix", str(kl), t["npm"], "--no-audit", "--no-fund", "--omit=dev"], capture_output=True, text=True)
        if c.returncode != 0 or not giris.is_file():
            raise RuntimeError("%s kurulamadı: %s" % (ad, (c.stderr or c.stdout)[-400:]))
        isaret.write_text(t["npm"])
        yaz("  ✔ Hazır araç kuruldu: %s (%s)" % (ad, t["npm"]))
    else:
        yaz("  ✔ Hazır araç zaten kurulu: %s" % ad)
    node = shutil.which("node.exe" if ayar.WINDOWS else "node") or r"C:\Program Files\nodejs\node.exe"
    ham = (_ham_ayar().get("mcp") or {}).get("sunucular", {}).get(ad, {})
    yeni = {k: v for k, v in t.items() if k not in ("npm", "giris")}
    yeni["komut"] = [node, str(giris)]
    for k in ("etkin", "uzmanlar", "onay", "onaysiz"):
        if k in ham:
            yeni[k] = ham[k]
    ayar.yaz({"mcp": {"sunucular": {ad: yeni}}})
    return yeni["komut"]


def mcp_kur(ad, taban_python=None, yaz=print):
    t = mcp_kopru.HAZIR[ad]
    if t.get("npm"):
        return mcp_kur_npm(ad, yaz)
    kl = ayar.KOK / "mcp" / ad
    py = _venv_python(kl)
    taban = taban_python or sys.executable
    if t.get("python"):
        c = subprocess.run([taban, "-c", "import sys;print('%d.%d'%sys.version_info[:2])"], capture_output=True, text=True)
        surum = tuple(int(x) for x in c.stdout.strip().split("."))
        if surum < tuple(int(x) for x in t["python"].split(".")):
            yaz("  – %s atlandı: Python %s gerekiyor (bu bilgisayarda %s)" % (ad, t["python"], c.stdout.strip()))
            return None
    isaret = kl / "kurulu.txt"
    if not (py.is_file() and isaret.is_file() and isaret.read_text().strip() == t["paket"]):
        if kl.exists():
            shutil.rmtree(kl)
        subprocess.run([taban, "-m", "venv", str(kl)], check=True)
        c = subprocess.run([str(py), "-m", "pip", "install", "--disable-pip-version-check", "-q", t["paket"]], capture_output=True, text=True)
        if c.returncode != 0:
            raise RuntimeError("%s kurulamadı: %s" % (ad, c.stderr[-500:]))
        isaret.write_text(t["paket"])
        yaz("  ✔ Hazır araç kuruldu: %s (%s)" % (ad, t["paket"]))
    else:
        yaz("  ✔ Hazır araç zaten kurulu: %s" % ad)
    ham = (_ham_ayar().get("mcp") or {}).get("sunucular", {}).get(ad, {})
    yeni = {k: v for k, v in t.items() if k not in ("paket", "modul", "python", "arg")}
    yeni["komut"] = [str(py), "-m", t["modul"]] + list(t.get("arg") or [])      # 2.2.2: windows-mcp 0.9 «serve» istiyor
    if "etkin" in ham:
        yeni["etkin"] = ham["etkin"]      # kullanıcının açıp kapattığı korunur
    for k in ("uzmanlar", "onay", "onaysiz"):
        if k in ham:
            yeni[k] = ham[k]
    ayar.yaz({"mcp": {"sunucular": {ad: yeni}}})
    return yeni["komut"]


def mcp_dene(yaz=print, yalniz=None):
    """yalniz: sonuç bu araca göre verilir (başka bir araç açılmadı diye bu araç «kurulamadı» sayılmaz)."""
    k = mcp_kopru.Kopru()
    try:
        r = k.baslat()
    finally:
        k.kapat()
    for ad, (n, h) in r.items():
        yaz(("  ✔ %s açıldı: %d araç" % (ad, n)) if not h else ("  ✘ %s açılmadı: %s" % (ad, h)))
    return (yalniz in r and not r[yalniz][1]) if yalniz else all(not h for _, h in r.values())


# ------------------------------------------------------------------ 3. beceriler
def beceriler_kur(yaz=print):
    kilit = pazar.kilit_oku()["beceriler"]
    gerek = [a for a in pazar.ANTHROPIC_SECKIN if kilit.get(a, {}).get("commit") != ANTHROPIC_COMMIT]
    sorunlu = []
    for sahip, depo, commit, yol, ad in EK_BECERILER:
        if kilit.get(ad, {}).get("commit") == commit:
            continue
        def onay_ek(o, ad=ad):
            if o["bulgular"] or o["lisans"] not in ("Apache-2.0", "MIT"):
                sorunlu.append((ad, o["lisans"], [n for _, n, _ in o["bulgular"]]))
                return False
            return True
        r = pazar.kur("github:%s/%s/%s@%s" % (sahip, depo, yol, commit), onay=onay_ek, zip_=pazar.depo_zip(sahip, depo, commit), commit=commit)
        yaz("  %s beceri: %s" % ("✔" if r and r[0]["kuruldu"] else "– kurulmadı", ad))
    if not gerek:
        yaz("  ✔ Anthropic belge becerileri zaten kurulu (%d)" % len(pazar.ANTHROPIC_SECKIN))
        return sorunlu
    z = pazar.depo_zip("anthropics", "skills", ANTHROPIC_COMMIT)
    for ad in gerek:
        def onay(o, ad=ad):
            if o["bulgular"] or o["lisans"] not in ("Apache-2.0", "MIT"):
                sorunlu.append((ad, o["lisans"], [n for _, n, _ in o["bulgular"]]))
                return False
            return True
        r = pazar.kur("anthropic:" + ad, onay=onay, zip_=z, commit=ANTHROPIC_COMMIT)
        yaz("  %s beceri: %s" % ("✔" if r[0]["kuruldu"] else "– kurulmadı (taramada şüpheli / lisans)", ad))
    return sorunlu


def belgeler_kur(yaz=print):
    """2.2: çevrimdışı Linux / sanal bilgisayar belgeleri (Arch Wiki, tldr, VirtualBox kılavuzu; ~25 MB iner)."""
    from .uzman import belge
    if belge.var():
        yaz("  ✔ Linux belgeleri zaten kurulu")
        return "zaten"
    r = belge.kur()
    yaz("  ✔ Linux belgeleri: %s%s" % (", ".join("%s %d parça" % x for x in r["parca"].items()), (" (inmeyen: %s)" % "; ".join(r["olmayan"])) if r["olmayan"] else ""))
    return r


def hepsi(taban_python=None, py314=None, yaz=print):
    sonuc = {}
    for ad, f in (("kod_ajani", lambda: opencode_kur(yaz)),
                  ("mcp_git", lambda: mcp_kur("git", taban_python, yaz)),
                  ("mcp_getir", lambda: mcp_kur("getir", taban_python, yaz)),
                  ("mcp_context7", lambda: mcp_kur("context7", taban_python, yaz)),
                  ("mcp_masaustu", lambda: mcp_kur("masaustu", py314 or taban_python, yaz) if ayar.WINDOWS else None),
                  ("beceriler", lambda: beceriler_kur(yaz)),
                  ("belgeler", lambda: belgeler_kur(yaz)),
                  ("mcp_deneme", lambda: mcp_dene(yaz))):
        try:
            sonuc[ad] = ("tamam", f())
        except Exception as e:      # noqa: BLE001 — bir parça olmazsa ötekiler kurulur
            sonuc[ad] = ("hata", "%s: %s" % (type(e).__name__, str(e)[:300]))
            yaz("  ✘ %s: %s" % (ad, sonuc[ad][1]))
    return sonuc


# ------------------------------------------------------------------ 4. Claude Code ve Gemini CLI (abonelik / Google hesabı; API yok)
def dis_akil_kur(yaz=print):
    from . import dis_akil
    sonuc = {}
    if dis_akil._yol("claude"):
        yaz("  ✔ Claude Code zaten kurulu")
        sonuc["claude"] = True
    elif ayar.WINDOWS:      # Anthropic'in resmî Windows kurucusu (kullanıcının kendi klasörüne kurar)
        c = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", "irm https://claude.ai/install.ps1 | iex"],
                           capture_output=True, text=True, timeout=900)
        sonuc["claude"] = bool(dis_akil._yol("claude"))
        yaz(("  ✔ Claude Code kuruldu" if sonuc["claude"] else "  ✘ Claude Code kurulamadı: %s" % (c.stderr or c.stdout)[-300:]))
    if dis_akil._yol("gemini"):
        yaz("  ✔ Gemini (Antigravity CLI) zaten kurulu")
        sonuc["gemini"] = True
    elif ayar.WINDOWS:      # Google'ın resmî Windows kurucusu (%LOCALAPPDATA%\\agy\\bin); Gemini CLI ücretsiz hesaplara artık hizmet vermiyor
        c = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", "irm https://antigravity.google/cli/install.ps1 | iex"],
                           capture_output=True, text=True, timeout=900)
        sonuc["gemini"] = bool(dis_akil._yol("gemini"))
        yaz(("  ✔ Gemini (Antigravity CLI) kuruldu" if sonuc["gemini"] else "  ✘ Antigravity CLI kurulamadı: %s" % (c.stderr or c.stdout)[-300:]))
    yol = {k + "_yol": dis_akil._yol(k) for k in ("claude", "gemini") if dis_akil._yol(k)}
    if yol:
        ayar.yaz({"dis_akil": yol})
    return sonuc


def dis_akil_bagla(yaz=print):
    """Kullanıcı bir kez giriş yapar (tarayıcı açılır, «izin ver» der). Parola / kod bu programdan geçmez."""
    from . import dis_akil
    if dis_akil._yol("claude"):
        yaz("\n=== Claude: tarayıcı açılacak, Claude hesabınızla giriş yapıp «Authorize / İzin ver» deyin ===")
        subprocess.run([dis_akil._yol("claude"), "auth", "login"])
        c = subprocess.run([dis_akil._yol("claude"), "auth", "status"], capture_output=True, text=True)
        yaz("  Claude durumu: %s" % (c.stdout or c.stderr).strip()[:300])
    if dis_akil._yol("gemini"):
        yaz("\n=== Gemini (Antigravity): tarayıcı açılacak, Google hesabınızla giriş yapıp izin verin.")
        yaz("    Giriş bitince bu siyah pencereye /exit yazıp Enter'a basın (ya da pencereyi kapatın). ===")
        subprocess.run([dis_akil._yol("gemini")])
    for s_ in ("claude", "gemini"):
        if dis_akil._yol(s_):
            c = subprocess.run(dis_akil.komut(s_, dis_akil.GIRIS, "oku"), capture_output=True, timeout=300, input="Sadece TAMAM yaz.".encode())
            cev, hata = dis_akil.cevap_ayikla(s_, c.stdout.decode("utf-8", "replace"))
            dis_akil.giris_yaz(s_, hata is None and bool((cev or "").strip()))
            yaz("  %s %s: %s" % ("✔" if hata is None else "✘", dis_akil.AD[s_], (cev or hata or "")[:200]))


def masaustu_ac(py314, yaz=print):
    k = mcp_kur("masaustu", py314, yaz)
    if not k:
        return False
    ayar.yaz({"mcp": {"sunucular": {"masaustu": {"etkin": True}}}})
    if mcp_dene(yaz, "masaustu"):
        return True
    ayar.yaz({"mcp": {"sunucular": {"masaustu": {"etkin": False}}}})      # açılmayan araç açık görünmesin; sonraki kurulum yeniden dener
    return False
