"""2.9.2: gizli bilgi örtülür; düz söz, yer tutucu ve kod bozulmaz (iş 199)."""
import os, sys, tempfile
from pathlib import Path
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp(); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip.guvenlik import gizli_temizle as g
hata = 0
for m in ("istek başlığı: Authorization: Bearer <anahtar>", "Şifre alanlarında düğme çıkmasın", "Anahtarı ekranda ve günlükte gösterme", "anahtar ekranda görünmesin", '.header("Authorization", "Bearer $anahtar")', "h = {'Authorization': 'Bearer ' + anahtar}", "val anahtar = ayarlar.anahtar", "token = ayar.gizli_oku('isci.anahtar')", "parola kutusuna dokununca", "cookie kabul etme", "anahtar: ${ANAHTAR}", "password=os.environ['X']", "token {deger} olsun", "Bearer egm_... biçiminde"):
    ok = g(m) == m; hata += not ok; print("SNC", "✔" if ok else "✘", "bozulmaz:", m, "" if ok else "→ " + g(m))
for m, x in (("parola: kedi1234", "kedi1234"), ("şifrem değil ama şifre Kedi1234!", "Kedi1234!"), ("Authorization: Bearer egm_Ab12Cd34Ef56Gh78", "egm_Ab12"), ("anahtar=abcdefgh", "abcdefgh"), ('password="gizli söz"', "gizli söz"), ("token ghKLmnOPqrST", "ghKLmn"), ("api_key: sk-abcdefghijklmnop1234", "abcdefghijkl"), ("parola 123456", "123456"), ("x-ekip-anahtar: Zx9Kq2Lm8Pw4", "Zx9K"), ("TR330006100519786457841326", "0006100")):
    ok = x not in g(m) and "gizlendi" in g(m); hata += not ok; print("SNC", "✔" if ok else "✘", "örtülür:", m[:12] + "…", "" if ok else "→ " + g(m))
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
