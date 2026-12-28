"""2.0 — Depo'nun kendi PostgreSQL'inin kurulumuna yardımcı (GUNCELLE-2.0.0 betiği çağırır; parola hiçbir zaman ekrana yazılmaz).

    python -m depo.pg_kur parola <dosya>   → parola yoksa üretir, gizli kasaya ve (initdb için) geçici dosyaya yazar
    python -m depo.pg_kur veritabani       → «bilgindepo» veritabanını açar (varsa dokunmaz)
    python -m depo.pg_kur dene             → bağlanıp sürümü yazar"""
import secrets
import string
import sys

from . import ayar, pgvt

PORT = 5433


def parola_dosyasi(yol):
    g = ayar.gizli_oku()
    p = g.get("pg_parola")
    if not p:
        p = "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(40))
        ayar.gizli_yaz(pg_parola=p)
    with open(yol, "w", encoding="ascii", newline="\n") as f:
        f.write(p + "\n")
    print("PAROLA HAZIR")


def _bag(vt_adi):
    pg = pgvt.psycopg_()
    p = ayar.gizli_oku().get("pg_parola")
    if not p:
        raise SystemExit("PostgreSQL parolası gizli kasada yok.")
    return pg.connect("host=127.0.0.1 port=%d dbname=%s user=bilgindepo password=%s connect_timeout=10" % (PORT, vt_adi, p), autocommit=True)


def veritabani():
    with _bag("postgres") as c:
        if not c.execute("SELECT 1 FROM pg_database WHERE datname = 'bilgindepo'").fetchone():
            c.execute("CREATE DATABASE bilgindepo ENCODING 'UTF8' TEMPLATE template0")
    print("VERITABANI HAZIR")


def dene():
    with _bag("bilgindepo") as c:
        print("BAGLANTI TAMAM:", c.execute("SELECT version()").fetchone()[0][:60])


if __name__ == "__main__":
    k = sys.argv[1] if len(sys.argv) > 1 else ""
    if k == "parola":
        parola_dosyasi(sys.argv[2])
    elif k == "veritabani":
        veritabani()
    elif k == "dene":
        dene()
    else:
        print(__doc__)
