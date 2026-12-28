"""Küçük internet uygulaması: tek dosya, yalnız Python'un kendi parçaları, kayıtlar SQLite dosyasında.
Çalıştır:  python app.py 8080      (telefondan da açılsın: python app.py 8080 --ag)
"""
import csv
import io
import json
import re
import sqlite3
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

# ---------------------------------------------------------------- AYAR: çoğu iş için yalnız burası değişir
BASLIK = "Siparişler"
YOL = "/api/siparisler"                 # GET: liste · POST: ekle · PUT YOL/5: düzelt · DELETE YOL/5: sil
ALANLAR = [                             # (ad, görünen ad, tür: text | number | date | tel | secim, zorunlu mu, seçenekler)
    ("musteri", "Müşteri", "text", True, None),
    ("adet", "Adet", "number", True, None),
    ("gun", "Teslim günü", "date", False, None),
]
DURUM = "Teslim edildi"                 # işaretlenecek durum; gerekmiyorsa ""
SIRALA = "gun"                          # listenin sırası (alan adı); "" → son eklenen üstte
TOPLA = "adet"                          # altta toplamı yazılacak sayı alanı; gerekmiyorsa ""
DOSYA = Path(__file__).with_suffix(".db")
# ----------------------------------------------------------------
KILIT = threading.Lock()
ADLAR = [a[0] for a in ALANLAR]


def bag():
    b = sqlite3.connect(DOSYA, timeout=15)
    b.row_factory = sqlite3.Row
    return b


def kur():
    with KILIT, bag() as b:
        b.execute("PRAGMA journal_mode=WAL")
        b.execute("CREATE TABLE IF NOT EXISTS kayit (id INTEGER PRIMARY KEY AUTOINCREMENT, %s, durum INTEGER NOT NULL DEFAULT 0, zaman REAL NOT NULL)" % ", ".join('"%s"' % a for a in ADLAR))
        var = {x["name"] for x in b.execute("PRAGMA table_info(kayit)")}
        for a in ADLAR:                 # sonradan alan eklenirse eski kayıtlar silinmesin
            if a not in var:
                b.execute('ALTER TABLE kayit ADD COLUMN "%s"' % a)


def suz(v, kismi=False):
    """Gelen kaydı denetler; hatalıysa ValueError (ekranda aynen görünür)."""
    if not isinstance(v, dict):
        raise ValueError("Kayıt okunamadı")
    t = {}
    for ad, gorunen, tur, zorunlu, secenek in ALANLAR:
        if ad not in v:
            if zorunlu and not kismi:
                raise ValueError("%s boş bırakılamaz" % gorunen)
            continue
        x = v[ad]
        x = "" if x is None else str(x).strip()
        if not x:
            if zorunlu:
                raise ValueError("%s boş bırakılamaz" % gorunen)
            t[ad] = None
        elif tur == "number":
            try:
                s = float(x.replace(",", "."))
            except ValueError:
                raise ValueError("%s sayı olmalı" % gorunen) from None
            if not 0 <= s < 1e12:
                raise ValueError("%s sıfırdan küçük olamaz" % gorunen)
            t[ad] = int(s) if s == int(s) else s
        elif tur == "date":
            try:
                time.strptime(x, "%Y-%m-%d")
            except ValueError:
                raise ValueError("%s tarih olmalı (2026-12-31 gibi)" % gorunen) from None
            t[ad] = x
        elif tur == "secim" and secenek and x not in secenek:
            raise ValueError("%s şunlardan biri olmalı: %s" % (gorunen, ", ".join(secenek)))
        else:
            t[ad] = x[:500]
    if "durum" in v:
        t["durum"] = 1 if v["durum"] in (1, True, "1", "true") else 0
    return t


def liste():
    s = 'durum, "%s" IS NULL, "%s", id' % (SIRALA, SIRALA) if SIRALA in ADLAR else "durum, id DESC"
    with bag() as b:
        return [dict(x) for x in b.execute("SELECT * FROM kayit ORDER BY " + s)]


def ekle(v):
    t = suz(v)
    with KILIT, bag() as b:
        k = b.execute("INSERT INTO kayit (%s, zaman) VALUES (%s)" % (", ".join('"%s"' % a for a in t), ",".join("?" * (len(t) + 1))), [*t.values(), time.time()]).lastrowid
        return dict(b.execute("SELECT * FROM kayit WHERE id=?", (k,)).fetchone())


def duzelt(no, v):
    t = suz(v, kismi=True)
    with KILIT, bag() as b:
        if t:
            b.execute("UPDATE kayit SET %s WHERE id=?" % ", ".join('"%s"=?' % a for a in t), [*t.values(), no])
        x = b.execute("SELECT * FROM kayit WHERE id=?", (no,)).fetchone()
        return dict(x) if x else None


def sil(no):
    with KILIT, bag() as b:
        return b.execute("DELETE FROM kayit WHERE id=?", (no,)).rowcount


SAYFA = """<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>__BASLIK__</title><style>
*{box-sizing:border-box}body{margin:0;font:17px/1.45 system-ui,"Segoe UI",sans-serif;background:#f3f4f6;color:#1f2a37}main{max-width:760px;margin:auto;padding:14px}h1{font-size:23px;margin:6px 0 14px}
form,.k{background:#fff;border:1px solid #d5d9e0;border-radius:10px;padding:14px;margin-bottom:12px}form{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;align-items:end}
label{display:block;font-size:14px;color:#4b5563}input,select{width:100%;font:inherit;padding:11px;border:1px solid #b9c0ca;border-radius:8px;background:#fff;color:inherit;min-height:46px}
button{font:inherit;min-height:46px;padding:9px 15px;border-radius:8px;border:1px solid #b9c0ca;background:#fff;color:inherit;cursor:pointer}button.a{background:#1f2a37;border-color:#1f2a37;color:#fff;font-weight:600}
.k{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center}.k .y{flex:1 1 210px;min-width:0;overflow-wrap:anywhere}.k b{display:block;font-size:18px}.k small{color:#4b5563}.k.t{opacity:.62}.k.t b{text-decoration:line-through}.d{display:flex;gap:8px}
.em{background:#b91c1c!important;border-color:#b91c1c!important;color:#fff}#h{color:#b91c1c;font-weight:600;min-height:24px;margin:0 2px 8px}#o{color:#4b5563;margin:2px}#ara{margin-bottom:12px}:focus-visible{outline:3px solid #b45309;outline-offset:1px}
</style><main><h1>__BASLIK__</h1><form id="f" autocomplete="off"></form><div id="h" role="alert"></div><input id="ara" type="search" placeholder="Listede ara" aria-label="Listede ara"><div id="l"></div><p id="o"></p></main><script>
const A=__ALANLAR__,YOL=__YOL__,DURUM=__DURUM__,TOPLA=__TOPLA__,q=s=>document.querySelector(s);let L=[],duz=null;
const el=(t,o={},...c)=>{const e=Object.assign(document.createElement(t),o);e.append(...c);return e};
const goster=(a,v)=>v==null||v===""?"":a[2]==="date"?v.split("-").reverse().join("."):a[2]==="number"?Number(v).toLocaleString("tr-TR"):v;
async function is(yol,m,v){const r=await fetch(yol,{method:m||"GET",headers:{"Content-Type":"application/json"},body:v?JSON.stringify(v):undefined});const j=await r.json().catch(()=>({}));if(!r.ok)throw Error(j.hata||"Olmadı, yeniden deneyin");return j}
const dene=f=>async e=>{e&&e.preventDefault&&e.preventDefault();q("#h").textContent="";try{await f(e)}catch(x){q("#h").textContent=x.message==="Failed to fetch"?"Bağlantı yok; yazdığınız duruyor, yeniden deneyin.":x.message}};
function form(k){duz=k?k.id:null;const f=q("#f");f.replaceChildren(...A.map(a=>{const g=a[2]==="secim"?el("select",{name:a[0]},...["",...a[4]].map(s=>el("option",{value:s,textContent:s||"Seçin"}))):el("input",{name:a[0],type:a[2]==="number"?"text":a[2],inputMode:a[2]==="number"?"decimal":""});g.required=a[3];if(k&&k[a[0]]!=null)g.value=k[a[0]];return el("label",{},a[1],g)}),el("button",{className:"a",textContent:k?"Kaydet":"Ekle"}));if(k)f.append(el("button",{type:"button",textContent:"Vazgeç",onclick:()=>form()}))}
function ciz(){const a=q("#ara").value.toLocaleLowerCase("tr"),g=L.filter(k=>!a||A.some(x=>String(goster(x,k[x[0]])).toLocaleLowerCase("tr").includes(a)));
q("#l").replaceChildren(...g.map(k=>{const s=el("button",{type:"button",textContent:"Sil"});s.onclick=dene(async()=>{if(!s.dataset.e){s.dataset.e=1;s.className="em";s.textContent="Emin misiniz?";setTimeout(()=>{delete s.dataset.e;s.className="";s.textContent="Sil"},4000);return}await is(YOL+"/"+k.id,"DELETE");await yukle()});
const d=el("div",{className:"d"});if(DURUM)d.append(el("button",{type:"button",className:k.durum?"":"a",textContent:k.durum?"Geri al":DURUM,onclick:dene(async()=>{await is(YOL+"/"+k.id,"PUT",{durum:k.durum?0:1});await yukle()})}));d.append(el("button",{type:"button",textContent:"Düzelt",onclick:()=>{form(k);scrollTo({top:0,behavior:"smooth"})}}),s);
return el("div",{className:"k"+(k.durum?" t":"")},el("div",{className:"y"},el("b",{textContent:goster(A[0],k[A[0][0]])}),el("small",{textContent:A.slice(1).map(x=>{const v=goster(x,k[x[0]]);return v&&x[1]+": "+v}).filter(Boolean).join(" · ")})),d)}));
const b=g.filter(k=>!k.durum);q("#o").textContent=!L.length?"Henüz kayıt yok.":!g.length?"Aramaya uyan kayıt yok.":(DURUM?b.length+" bekleyen, "+(g.length-b.length)+" tamam":g.length+" kayıt")+(TOPLA?" · bekleyen toplam: "+b.reduce((t,k)=>t+(+k[TOPLA]||0),0).toLocaleString("tr-TR"):"")}
async function yukle(){L=await is(YOL);ciz()}
q("#f").onsubmit=dene(async()=>{const v=Object.fromEntries(new FormData(q("#f")));await is(duz?YOL+"/"+duz:YOL,duz?"PUT":"POST",v);form();await yukle();q("#f input").focus()});q("#ara").oninput=ciz;
form();dene(yukle)();setInterval(()=>{if(!document.hidden)yukle().catch(()=>{})},15000);
</script></html>"""


class Istek(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def yolla(self, kod, veri, tur="application/json; charset=utf-8", ek=()):
        v = veri.encode("utf-8") if isinstance(veri, str) else json.dumps(veri, ensure_ascii=False).encode("utf-8")
        self.send_response(kod)
        for a, b in (("Content-Type", tur), ("Content-Length", str(len(v))), ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"), *ek):
            self.send_header(a, b)
        self.end_headers()
        self.wfile.write(v)

    def govde(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 100_000:
            self.close_connection = True
            raise ValueError("Gönderilen çok büyük")
        h = self.rfile.read(n)
        if "json" not in (self.headers.get("Content-Type") or "json"):      # başka sitedeki form buraya kayıt atamasın
            raise ValueError("JSON gönderilmeli")
        try:
            return json.loads(h.decode("utf-8-sig") or "{}")
        except ValueError:
            raise ValueError("Gönderilen okunamadı (JSON olmalı)") from None

    def isle(self, m):
        yol = urlparse(self.path).path.rstrip("/") or "/"
        no = re.fullmatch(re.escape(YOL) + r"/(\d{1,15})", yol)
        try:
            v = self.govde() if m in ("POST", "PUT") else None
            if m == "GET" and yol == "/":
                s = SAYFA
                for a, d in (("BASLIK", BASLIK), ("ALANLAR", ALANLAR), ("YOL", YOL), ("DURUM", DURUM), ("TOPLA", TOPLA)):
                    s = s.replace("__%s__" % a, d if a == "BASLIK" else json.dumps(d, ensure_ascii=False).replace("<", "\\u003c"))
                return self.yolla(200, s, "text/html; charset=utf-8")
            if m == "GET" and yol == YOL:
                return self.yolla(200, liste())
            if m == "GET" and yol == "/liste.csv":      # Excel'de açılır
                o = io.StringIO()
                w = csv.writer(o, delimiter=";")
                w.writerow([a[1] for a in ALANLAR] + ([DURUM] if DURUM else []))
                w.writerows([[("'" + str(x) if str(x)[:1] in ("=", "+", "-", "@") and not isinstance(x, (int, float)) else x) for x in (k[a] for a in ADLAR)] + (["evet" if k["durum"] else ""] if DURUM else []) for k in liste()])
                return self.yolla(200, "\ufeff" + o.getvalue(), "text/csv; charset=utf-8", [("Content-Disposition", "attachment; filename=liste.csv")])
            if m == "POST" and yol == YOL:
                return self.yolla(201, ekle(v))
            if no and m == "PUT":
                k = duzelt(int(no[1]), v)
                return self.yolla(200, k) if k else self.yolla(404, {"hata": "Bu kayıt silinmiş"})
            if no and m == "DELETE":
                return self.yolla(200, {"silindi": sil(int(no[1]))})
            self.yolla(404, {"hata": "Böyle bir sayfa yok"})
        except ValueError as h:
            self.yolla(400, {"hata": str(h)})
        except sqlite3.Error as h:
            self.yolla(500, {"hata": "Kayıt dosyasına yazılamadı: %s" % h})

    def do_GET(self):
        self.isle("GET")

    def do_POST(self):
        self.isle("POST")

    def do_PUT(self):
        self.isle("PUT")

    def do_DELETE(self):
        self.isle("DELETE")

    def log_message(self, *a):
        pass


class Sunucu(ThreadingHTTPServer):
    daemon_threads, request_queue_size = True, 128


if __name__ == "__main__":
    kapi = next((int(a) for a in sys.argv[1:] if a.isdigit()), 8080)
    kur()
    s = Sunucu(("0.0.0.0" if "--ag" in sys.argv else "127.0.0.1", kapi), Istek)
    print("Hazır: http://localhost:%d" % kapi, flush=True)
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        pass
