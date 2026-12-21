"""platform_kur: OpenCode (gerçek npm indirimi + SHA-512), MCP kurulum (gerçek PyPI), beceriler (yerel klon ZIP'i)."""
import json, os, sys, tempfile, zipfile, time
T = tempfile.mkdtemp(); os.environ["BILGIN_EKIP_KOK"] = T
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import ayar, platform_kur as P, pazar, beceri, kodcu
ayar.klasorleri_hazirla()
ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad)
    else: hata += 1; print("✘", ad, str(ek)[:300])
# kullanıcının önceki ayarı korunmalı
ayar.yaz({"mcp": {"sunucular": {"getir": {"etkin": False}}}, "izinli_klasorler": ["/kullanicinin"]})
t = time.time(); exe = P.opencode_kur(); d("OpenCode indirildi, doğrulandı, çalıştı (%.0f sn)" % (time.time() - t), os.path.isfile(exe))
d("kodcu.yol ayardan bulur", kodcu.yol() == exe)
t = time.time(); P.opencode_kur(); d("ikinci kurulum atlandı (%.1f sn)" % (time.time() - t), time.time() - t < 15)
t = time.time(); k = P.mcp_kur("git"); d("git aracı kendi ortamında kuruldu (%.0f sn)" % (time.time() - t), os.path.isfile(k[0]) and k[1:] == ["-m", "mcp_server_git"])
k2 = P.mcp_kur("getir")
a = ayar.oku()
d("kullanıcının kapattığı «getir» kapalı kaldı", a["mcp"]["sunucular"]["getir"]["etkin"] is False)
d("öteki ayar korundu", a["izinli_klasorler"] == ["/kullanicinin"])
d("git açık geldi", a["mcp"]["sunucular"]["git"]["etkin"] is True)
d("masaüstü: Python 3.14 yoksa atlanır", P.mcp_kur("masaustu") is None or sys.version_info >= (3, 14))
d("MCP deneme (açık olanlar)", P.mcp_dene())
pazar.depo_zip = lambda s, r, c: zipfile.ZipFile("/tmp/cpo.zip" if r == "claude-plugins-official" else "/tmp/ask.zip")
s = P.beceriler_kur(); d("8 Anthropic becerisi kuruldu, sorunlu yok", not s and set(pazar.ANTHROPIC_SECKIN) <= set(beceri.katalog()), s)
d("kilit sabit commit", all(x["commit"] == P.ANTHROPIC_COMMIT for x in pazar.kilit_oku()["beceriler"].values()))
d("ikinci kez: atlanır", P.beceriler_kur() == [])
d("denetle: hepsi sağlam", all(not x for _, x in pazar.denetle()))
yazi, adlar = beceri.katalog_istemi("bir excel tablosu hazırla ve formülleri hesapla")
d("excel işi → xlsx katalogda", "xlsx" in adlar)
print("\\nSONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok)
print("KOK", T)
