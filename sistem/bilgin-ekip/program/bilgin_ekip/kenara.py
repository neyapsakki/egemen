"""2.9.43 — «Sil, baştan yap»: bir denemenin bütün izi Egemen'in bakmadığı yere alınır; öğretilen yöntem ve kullanıcının dosyaları kalır.

İşletme sahibi 25.12.2026: «Öğrendiyse silsin. Tekrar sohbetten sor. Gerçekten öğrenip öğrenmediğini teyit et.» Eski dosya, eski not ya da o denemeden çıkan beceri dururken yapılan iş öğrenme sayılmaz: kopyadır.
Hiçbir şey yok edilmez: cop\\kenar-<ad>\\ altına taşınır, hafıza satırları orada .json durur. İstek dosyası: <EgemenAI-kaynak>/ham-soz/kenara.json [{"ad": "linux-1", "isler": [275, 276], "beceriler": ["basari-…"]}]; her ad bir kez işlenir, iş sürerken bekler."""
import json
import logging
import re
import shutil
import sqlite3
from pathlib import Path

from . import ayar, basari, dersler, hafiza, iyilestir

log = logging.getLogger("ekip.kenara")


def al(ad, isler, beceriler=()):
    h = Path(str(ayar.COP)) / ("kenar-" + re.sub(r"[^\w-]", "", str(ad))[:40])
    h.mkdir(parents=True, exist_ok=True)
    r = {"isler": [], "hafiza": 0, "beceriler": [], "dersler": 0, "olmadi": []}
    nolar = [int(x) for x in isler]
    for i in nolar:
        for p in (Path(str(ayar.ISLER)) / str(i), Path(str(ayar.ISLER)) / ("%d.kilit" % i)):
            if p.is_dir():
                try:
                    shutil.move(str(p), str(h / p.name))
                    r["isler"].append(p.name)
                except OSError as e:
                    r["olmadi"].append("%s: %s" % (p.name, str(e)[:120]))
    s = [str(i) for i in nolar]
    q = ",".join("?" * len(s))
    with hafiza._kilit:
        v = hafiza._vt()
        try:
            l = v.execute("SELECT rowid, icerik, is_id, tarih, tur FROM notlar WHERE is_id IN (%s)" % q, s).fetchall()
            (h / "hafiza.json").write_text(json.dumps(l, ensure_ascii=False, indent=1), encoding="utf-8")
            v.executemany("DELETE FROM notlar WHERE rowid = ?", [(x[0],) for x in l])
            v.commit()
            r["hafiza"] = len(l)
        finally:
            v.close()
    with dersler._kilit:
        v = dersler._vt()
        try:
            r["dersler"] = v.execute("UPDATE ders SET emekli = 1 WHERE kanitli = 0 AND is_id IN (%s)" % q, s).rowcount
            v.commit()
        except sqlite3.Error as e:
            r["olmadi"].append("dersler: " + str(e)[:80])
        finally:
            v.close()
    for b in beceriler:
        if str(b).startswith(basari.ON):
            basari.emekli(str(b))
            r["beceriler"].append(b)
    return r


def adim():
    """Boştayken bir istek. Döner: yapıldı mı."""
    y = iyilestir.kl("KENARA.json")
    d = iyilestir._json(y, {})
    for x in iyilestir._json(Path(str(ayar.KOK)).parent / "EgemenAI-kaynak" / "ham-soz" / "kenara.json", []) or []:
        if isinstance(x, dict) and x.get("ad") and x["ad"] not in d:
            d[x["ad"]] = al(x["ad"], x.get("isler") or [], x.get("beceriler") or [])
            iyilestir._yaz(y, d)
            log.info("kenara alındı: %s", d[x["ad"]])
            return True
    return False
