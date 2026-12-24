"""Yayın: sistem/surum.json'u yazar (Depo'nun «Güncelle» düğmesi bunu okur). Her dosyanın SHA256 özeti; yalnız testler geçince, gönderimden hemen önce çalıştırılır.
  python sistem/kurulum/surum_yap.py "yenilik 1" "yenilik 2" …"""
import hashlib
import json
import pathlib
import re
import sys

S = pathlib.Path(__file__).resolve().parents[1]
oz = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()      # noqa: E731
d = {"egemen-kur.ps1": oz(S / "kurulum/egemen-kur.ps1")}
for p in sorted((S / "depo").rglob("*")):
    if p.is_file() and "__pycache__" not in p.parts:
        y = p.relative_to(S).as_posix()
        assert re.fullmatch(r"depo/[A-Za-z0-9_./-]+", y), y
        d[y] = oz(p)
e = {}      # 2.5.9: Asıl bilgisayardaki Ekip'in telefondan güncellenmesi (bilgin_ekip/guncelle.py). Ayrı anahtar: eski Depo sürümleri «dosyalar»da tanımadığı yolu reddeder
for p in sorted((S / "bilgin-ekip").rglob("*")):
    if p.is_file() and "__pycache__" not in p.parts:
        y = "ekip/" + p.relative_to(S / "bilgin-ekip").as_posix()
        assert re.fullmatch(r"ekip/[A-Za-z0-9_./-]+", y), y
        e[y] = oz(p)
sur = lambda p: re.search(r'(?m)^SURUM = "(.+)"', p.read_text("utf-8"))[1]      # noqa: E731
j = {"depo": sur(S / "depo/ayar.py"), "ekip": sur(S / "bilgin-ekip/program/bilgin_ekip/__init__.py"), "yenilikler": sys.argv[1:], "dosyalar": d, "ekip_dosyalar": e}
(S / "surum.json").write_text(json.dumps(j, ensure_ascii=False, indent=0) + "\n", "utf-8")
print(j["depo"], j["ekip"], len(d), "+", len(e), "dosya")
