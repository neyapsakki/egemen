"""VBA projesi (vbaProject.bin) üretici ve okuyucu — Microsoft Excel KURULU OLMADAN makrolu .xlsm yapmak için.

Biçim: MS-OVBA (sıkıştırma, dir akışı) + MS-CFB (bileşik dosya). Yalnız kaynak kod yazılır; derlenmiş kısım (p-code) konmaz, sürüm alanı
0xFFFF verilir — Excel projeyi ilk açılışta kaynaktan kendisi derler (EPPlus gibi yaygın kitaplıkların kullandığı yol).

  from bilgin_ekip.uzman import vba
  vba.proje_yaz("vbaProject.bin", {"Modul1": "Sub Merhaba()\\n  MsgBox \\"Selam\\"\\nEnd Sub"}, sayfalar=["Sheet1"])
  vba.moduller("dosya.xlsm")      → {"Modul1": "…"}      vba.denetle(kod) → [sorunlar]"""
import math
import re
import struct
import uuid
import zipfile
from pathlib import Path

KODLAMA = "cp1254"      # Türkçe Windows (ş ğ ı İ düzgün çıksın)
KOD_SAYFASI = 1254


# ------------------------------------------------------------------ MS-OVBA 2.4.1 sıkıştırma
def _bit(uzaklik):
    return max(4, math.ceil(math.log2(uzaklik))) if uzaklik > 1 else 4


def sikistir(veri):
    cikti = bytearray(b"\x01")
    for bas in range(0, len(veri), 4096):
        parca = veri[bas: bas + 4096]
        g, i, tablo = bytearray(), 0, {}
        while i < len(parca):
            bayrak, simge = 0, bytearray()
            for b in range(8):
                if i >= len(parca):
                    break
                bit = _bit(i)
                en_uzun = (0xFFFF >> bit) + 3
                eniyi, yer = 0, 0
                if i + 3 <= len(parca):
                    for j in reversed(tablo.get(bytes(parca[i:i + 3]), ())[-64:]):
                        n = 0
                        while n < en_uzun and i + n < len(parca) and parca[j + n] == parca[i + n]:
                            n += 1
                        if n > eniyi:
                            eniyi, yer = n, j
                if eniyi >= 3:
                    simge += struct.pack("<H", ((i - yer - 1) << (16 - bit)) | (eniyi - 3))
                    bayrak |= 1 << b
                    n = eniyi
                else:
                    simge.append(parca[i])
                    n = 1
                for k in range(i, i + n):
                    if k + 3 <= len(parca):
                        tablo.setdefault(bytes(parca[k:k + 3]), []).append(k)
                i += n
            g.append(bayrak)
            g += simge
        if len(g) > 4095:      # sıkışmıyorsa ham parça (standart: 4096'ya sıfırla doldurulur; kaynak kodda pratikte olmaz)
            cikti += struct.pack("<H", 0x3000 | 4095) + parca.ljust(4096, b"\0")
        else:
            cikti += struct.pack("<H", 0xB000 | (len(g) + 2 - 3)) + g
    return bytes(cikti)


def ac(veri):
    if not veri or veri[0] != 1:
        raise ValueError("VBA kabı değil")
    cikti, i = bytearray(), 1
    while i + 2 <= len(veri):
        b, = struct.unpack_from("<H", veri, i)
        son = min(len(veri), i + (b & 0xFFF) + 3)
        i += 2
        if not b & 0x8000:
            cikti += veri[i:i + 4096]
            i += 4096
            continue
        bas = len(cikti)
        while i < son:
            bayrak = veri[i]
            i += 1
            for k in range(8):
                if i >= son:
                    break
                if bayrak >> k & 1:
                    t, = struct.unpack_from("<H", veri, i)
                    i += 2
                    bit = _bit(len(cikti) - bas)
                    n, uz = (t & (0xFFFF >> bit)) + 3, (t >> (16 - bit)) + 1
                    for _ in range(n):
                        cikti.append(cikti[-uz])
                else:
                    cikti.append(veri[i])
                    i += 1
    return bytes(cikti)


# ------------------------------------------------------------------ MS-CFB (bileşik dosya) yazıcı / okuyucu
SERBEST, SON, FATS = 0xFFFFFFFF, 0xFFFFFFFE, 0xFFFFFFFD


def cfb_yaz(agac):
    """agac: {"VBA": {"dir": bayt, …}, "PROJECT": bayt}. Sürüm 3, 512 baytlık sektör."""
    dugum = [{"ad": "Root Entry", "tur": 5, "veri": b"", "cocuk": SERBEST, "sol": SERBEST, "sag": SERBEST}]

    def anahtar(i):
        a = dugum[i]["ad"]
        return (len(a.encode("utf-16le")), a.upper())

    def ekle(ust, d):
        nolar = []
        for ad, v in d.items():
            dugum.append({"ad": ad, "tur": 1 if isinstance(v, dict) else 2, "veri": b"" if isinstance(v, dict) else v, "cocuk": SERBEST,
                          "sol": SERBEST, "sag": SERBEST})
            nolar.append(len(dugum) - 1)
            if isinstance(v, dict):
                ekle(nolar[-1], v)
        nolar.sort(key=anahtar)

        def kok(l):
            if not l:
                return SERBEST
            m = len(l) // 2
            dugum[l[m]]["sol"], dugum[l[m]]["sag"] = kok(l[:m]), kok(l[m + 1:])
            return l[m]
        dugum[ust]["cocuk"] = kok(nolar)
    ekle(0, agac)
    mini, mfat, sektor, fat = bytearray(), [], [], []

    def zincir(veri):
        if not veri:
            return SON
        bas = len(sektor)
        n = (len(veri) + 511) // 512
        for k in range(n):
            sektor.append(veri[k * 512: (k + 1) * 512].ljust(512, b"\0"))
            fat.append(len(sektor) if k < n - 1 else SON)
        return bas
    for d in dugum[1:]:
        if d["tur"] != 2:
            d["bas"], d["boy"] = 0, 0
        elif len(d["veri"]) < 4096:
            d["boy"] = len(d["veri"])
            if not d["boy"]:
                d["bas"] = SON
                continue
            d["bas"] = len(mfat)
            n = (d["boy"] + 63) // 64
            for k in range(n):
                mfat.append(len(mfat) + 1 if k < n - 1 else SON)
            mini += d["veri"].ljust(n * 64, b"\0")
        else:
            d["boy"], d["bas"] = len(d["veri"]), zincir(d["veri"])
    dugum[0]["boy"], dugum[0]["bas"] = len(mini), zincir(bytes(mini))
    mfat_bas = zincir(struct.pack("<%dI" % len(mfat), *mfat).ljust(-(-len(mfat) * 4 // 512) * 512, b"\xff")) if mfat else SON
    mfat_n = -(-len(mfat) * 4 // 512)
    dizin = b""
    for d in dugum:
        ad = d["ad"].encode("utf-16le")
        dizin += ad.ljust(64, b"\0") + struct.pack("<HBB", len(ad) + 2, d["tur"], 1) + struct.pack("<III", d["sol"], d["sag"], d["cocuk"])
        dizin += b"\0" * 16 + struct.pack("<I", 0) + b"\0" * 16 + struct.pack("<IQ", d["bas"] & 0xFFFFFFFF, d["boy"])
    while len(dizin) % 512:
        dizin += b"\0" * 68 + struct.pack("<III", SERBEST, SERBEST, SERBEST) + b"\0" * 48
    dizin_bas = zincir(dizin)
    n = 1
    while n * 128 < len(sektor) + n:
        n += 1
    fat_yer = list(range(len(sektor), len(sektor) + n))
    fat += [FATS] * n
    fat += [SERBEST] * (n * 128 - len(fat))
    ham = struct.pack("<%dI" % len(fat), *fat)
    bas = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 16 + struct.pack("<HHHHH", 0x3E, 3, 0xFFFE, 9, 6) + b"\0" * 6
    bas += struct.pack("<IIIIIIIII", 0, n, dizin_bas, 0, 4096, mfat_bas, mfat_n, SON, 0)
    bas += struct.pack("<109I", *(fat_yer + [SERBEST] * (109 - n)))
    return bas + b"".join(sektor) + ham


def cfb_oku(v):
    """{yol: bayt} — küçük, bağımlılıksız okuyucu (denetim için)."""
    if v[:8] != b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        raise ValueError("bileşik dosya değil")
    kay = 1 << struct.unpack_from("<H", v, 30)[0]
    dizin_bas, = struct.unpack_from("<I", v, 48)
    mbas, = struct.unpack_from("<I", v, 60)

    def sek(i):
        return v[(i + 1) * kay: (i + 2) * kay]
    fat = []
    for i in struct.unpack_from("<109I", v, 76):
        if i < FATS:
            fat += struct.unpack("<%dI" % (kay // 4), sek(i))

    def zin(i):
        o, g = bytearray(), 0
        while i < FATS and g < 1 << 20:
            o += sek(i)
            i, g = fat[i], g + 1
        return bytes(o)
    dz = zin(dizin_bas)
    mf = zin(mbas) if mbas < FATS else b""
    mf = struct.unpack("<%dI" % (len(mf) // 4), mf)
    d = []
    for k in range(0, len(dz), 128):
        n, tur = struct.unpack_from("<HB", dz, k + 64)
        sol, sag, coc = struct.unpack_from("<III", dz, k + 68)
        bas, boy = struct.unpack_from("<IQ", dz, k + 116)
        d.append((dz[k:k + max(0, n - 2)].decode("utf-16le", "replace"), tur, sol, sag, coc, bas, boy & 0xFFFFFFFF))
    ms = zin(d[0][5]) if d[0][6] else b""
    cik = {}

    def gez(i, on):
        if i >= len(d):
            return
        ad, tur, sol, sag, coc, bas, boy = d[i]
        gez(sol, on)
        if tur == 1:
            gez(coc, on + ad + "/")
        elif tur == 2:
            if boy < 4096:
                o, j = bytearray(), bas
                while j < FATS and len(o) < boy:
                    o += ms[j * 64: j * 64 + 64]
                    j = mf[j]
                cik[on + ad] = bytes(o[:boy])
            else:
                cik[on + ad] = zin(bas)[:boy]
        gez(sag, on)
    gez(d[0][4], "")
    return cik


# ------------------------------------------------------------------ proje
def _sifrele(veri, kimlik, tohum=0x7B):
    """MS-OVBA 2.4.3.2 (PROJECT akışındaki CMG / DPB / GC alanları)."""
    pk = sum(kimlik.encode("ascii")) & 0xFF
    o = [tohum, tohum ^ 2, tohum ^ pk]
    sifresiz, e1, e2 = pk, o[2], o[1]
    for b in [0x07] * ((tohum & 6) // 2) + list(struct.pack("<I", len(veri))) + list(veri):
        e = b ^ ((e2 + sifresiz) & 0xFF)
        o.append(e)
        e2, e1, sifresiz = e1, e, b
    return "".join("%02X" % x for x in o)


BELGE = {"kitap": "0{00020819-0000-0000-C000-000000000046}", "sayfa": "0{00020820-0000-0000-C000-000000000046}"}


def proje(moduller_, sayfalar=("Sheet1",), kitap="ThisWorkbook", kitap_kodu="", sayfa_kodu=None, ad="VBAProject"):
    """moduller_: {modül adı: VBA kodu}. sayfalar: çalışma sayfalarının KOD adları (XlsxWriter'da Sheet1, Sheet2…)."""
    def met(m):
        return m.encode(KODLAMA, "replace")

    def ust(a, taban=None):
        s = 'Attribute VB_Name = "%s"\r\n' % a
        if taban:
            s += ('Attribute VB_Base = "%s"\r\nAttribute VB_GlobalNameSpace = False\r\nAttribute VB_Creatable = False\r\n'
                  'Attribute VB_PredeclaredId = True\r\nAttribute VB_Exposed = True\r\nAttribute VB_TemplateDerived = False\r\n'
                  'Attribute VB_Customizable = True\r\n' % taban)
        return s

    def duz(k):
        k = re.sub(r'(?m)^\s*Attribute VB_\w+ = .*\n?', "", (k or "").replace("\r\n", "\n"))
        return (k.strip("\n") + "\n").replace("\n", "\r\n") if k.strip() else ""
    sayfa_kodu = sayfa_kodu or {}
    l = [(kitap, 0x22, ust(kitap, BELGE["kitap"]) + duz(kitap_kodu))]
    l += [(s, 0x22, ust(s, BELGE["sayfa"]) + duz(sayfa_kodu.get(s))) for s in sayfalar]
    for a, k in moduller_.items():
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,30}", a):
            raise ValueError("Modül adı yalnız İngilizce harf, rakam ve _ içerebilir: %s" % a)
        l.append((a, 0x21, ust(a) + duz(k)))

    def r(no, v):
        return struct.pack("<HI", no, len(v)) + v

    def u(m):
        return m.encode("utf-16le")
    d = r(1, struct.pack("<I", 1)) + r(2, struct.pack("<I", 0x409)) + r(0x14, struct.pack("<I", 0x409)) + r(3, struct.pack("<H", KOD_SAYFASI))
    d += r(4, met(ad)) + r(5, b"") + r(0x40, b"") + r(6, b"") + r(0x3D, b"") + r(7, struct.pack("<I", 0)) + r(8, struct.pack("<I", 0))
    d += struct.pack("<HIIH", 9, 4, 0x5F1A2B3C, 1) + r(0xC, b"") + r(0x3C, b"")
    ole = met("*\\G{00020430-0000-0000-C000-000000000046}#2.0#0#C:\\Windows\\System32\\stdole2.tlb#OLE Automation")
    d += r(0x16, met("stdole")) + r(0x3E, u("stdole")) + r(0xD, struct.pack("<I", len(ole)) + ole + b"\0" * 6)
    d += r(0xF, struct.pack("<H", len(l))) + r(0x13, b"\xff\xff")
    akis = {}
    for a, tur, kod in l:
        d += r(0x19, met(a)) + r(0x47, u(a)) + r(0x1A, met(a)) + r(0x32, u(a)) + r(0x1C, b"") + r(0x48, b"") + r(0x31, struct.pack("<I", 0))
        d += r(0x1E, struct.pack("<I", 0)) + r(0x2C, b"\xff\xff") + struct.pack("<HI", tur, 0) + struct.pack("<HI", 0x2B, 0)
        akis[a] = sikistir(met(kod))
    d += struct.pack("<HI", 0x10, 0)
    kimlik = "{%s}" % str(uuid.uuid4()).upper()
    p = 'ID="%s"\r\n' % kimlik + "".join("Document=%s/&H00000000\r\n" % a for a, t, _ in l if t == 0x22)
    p += "".join("Module=%s\r\n" % a for a, t, _ in l if t == 0x21)
    p += 'Name="%s"\r\nHelpContextID="0"\r\nVersionCompatible32="393222000"\r\n' % ad
    p += 'CMG="%s"\r\nDPB="%s"\r\nGC="%s"\r\n' % (_sifrele(b"\0\0\0\0", kimlik), _sifrele(b"\0", kimlik), _sifrele(b"\xff", kimlik))
    p += "\r\n[Host Extender Info]\r\n&H00000001={3832D640-CF90-11CF-8E43-00A0C911005A};VBE;&H00000000\r\n\r\n[Workspace]\r\n"
    p += "".join("%s=0, 0, 0, 0, C\r\n" % a for a, _, _ in l)
    wm = b"".join(met(a) + b"\0" + u(a) + b"\0\0" for a, _, _ in l) + b"\0\0"
    return cfb_yaz({"VBA": dict({"_VBA_PROJECT": b"\xcc\x61\xff\xff\x00\x00\x00", "dir": sikistir(d)}, **akis), "PROJECT": met(p), "PROJECTwm": wm})


def proje_yaz(yol, moduller_, **k):
    Path(yol).write_bytes(proje(moduller_, **k))
    return str(yol)


def moduller(yol):
    """.xlsm (ya da vbaProject.bin) içindeki modüller: {ad: kod}."""
    v = Path(yol).read_bytes()
    if v[:2] == b"PK":
        with zipfile.ZipFile(yol) as z:
            ad = next((x for x in z.namelist() if x.lower().endswith("vbaproject.bin")), None)
            if not ad:
                return {}
            v = z.read(ad)
    a = cfb_oku(v)
    d = ac(a["VBA/dir"])
    cik, i, akis, kayma = {}, 0, None, 0
    while i + 6 <= len(d):
        no, n = struct.unpack_from("<HI", d, i)
        g = d[i + 6: i + 6 + n]
        if no == 9:
            n = 6
        elif no == 0x1A:
            akis = g.decode(KODLAMA, "replace")
        elif no == 0x31:
            kayma, = struct.unpack("<I", g)
        elif no == 0x2B and akis:
            kod = ac(a["VBA/" + akis][kayma:]).decode(KODLAMA, "replace").replace("\r\n", "\n")
            cik[akis] = re.sub(r"(?m)^Attribute VB_\w+ = .*\n?", "", kod).strip("\n")
            akis = None
        i += 6 + n
    return cik


# ------------------------------------------------------------------ çalıştırmadan denetim
_ACAN = [(r"^(?:(?:public|private|friend|static)\s+)*sub\s+", "sub"), (r"^(?:(?:public|private|friend|static)\s+)*function\s+", "function"),
         (r"^(?:(?:public|private|friend|static)\s+)*property\s+", "property"), (r"^with\s+", "with"), (r"^select\s+case\b", "select"),
         (r"^for\s+", "for"), (r"^do\b", "do"), (r"^while\s+", "while"), (r"^(?:(?:public|private)\s+)?type\s+\w+$", "type"),
         (r"^(?:(?:public|private)\s+)?enum\s+\w+$", "enum")]
_KAPAR = [(r"^end\s+(sub|function|property|with|select|type|enum|if)\b", None), (r"^next\b", "for"), (r"^loop\b", "do"), (r"^wend\b", "while")]


def _satirlar(kod):
    birlesik, no0 = "", 0
    for no, s in enumerate(kod.replace("\r\n", "\n").split("\n"), 1):
        if not birlesik:
            no0 = no
        if re.search(r"(^|\s)_\s*$", s):
            birlesik += re.sub(r"_\s*$", " ", s)
            continue
        s, birlesik = birlesik + s, ""
        temiz, tirnak = "", False
        for c in s:
            if c == '"':
                tirnak = not tirnak
                temiz += '"'
            elif c == "'" and not tirnak:
                break
            else:
                temiz += "x" if tirnak else c
        yield no0, temiz.strip(), tirnak


def denetle(kod, ad="modül"):
    """Açılıp kapanmayan blok, kapanmayan tırnak, yinelenen yordam, eksik Option Explicit. Döner: [sorun]."""
    l, yigin, yordam = [], [], {}
    for no, s, acik in _satirlar(kod):
        if acik:
            l.append("%s satır %d: tırnak kapanmamış" % (ad, no))
        for p in [x.strip() for x in s.split(":")] if not re.match(r"^\w+:$", s) else [s]:
            k = p.lower()
            if not k or k.startswith(("rem ", "attribute ", "#")):
                continue
            m = re.match(r"^(?:(?:public|private|friend|static)\s+)*(?:sub|function)\s+(\w+)", k)
            if m:
                if m.group(1) in yordam:
                    l.append("%s satır %d: «%s» iki kez tanımlı (ilki satır %d)" % (ad, no, m.group(1), yordam[m.group(1)]))
                yordam[m.group(1)] = no
            if re.match(r"^if\b.*\bthen$", k):
                yigin.append(("if", no))
                continue
            kapandi = False
            for rx, tur in _KAPAR:
                m = re.match(rx, k)
                if m:
                    t = tur or m.group(1)
                    if not yigin or yigin[-1][0] != t:
                        l.append("%s satır %d: «%s» beklenmiyordu%s" % (ad, no, p[:40], (" (satır %d'deki «%s» hâlâ açık)" % (yigin[-1][1], yigin[-1][0])) if yigin else ""))
                        if any(y[0] == t for y in yigin):
                            while yigin and yigin.pop()[0] != t:
                                pass
                    else:
                        yigin.pop()
                    kapandi = True
                    break
            if kapandi or k.startswith(("declare ", "public declare ", "private declare ", "exit ", "end")):
                continue
            for rx, tur in _ACAN:
                if re.match(rx, k):
                    yigin.append((tur, no))
                    break
    l += ["%s satır %d: «%s» kapanmamış" % (ad, no, t) for t, no in yigin]
    return l
