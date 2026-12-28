"""Basılı evrak: Word, PDF, PowerPoint, fiyat listesi, etiket sayfası, çizelge, grafik ve karekod — hepsi tek çağrı.

Neden: 2.5.7'ye kadar ajan her seferinde python-docx / reportlab / python-pptx betiğini sıfırdan yazıyor, yazı tipi (Türkçe harf), taşma ve görünüm
hatalarını deneye deneye buluyordu. Burada bir kez doğru yapılmış hâli var; dosya yazıldıktan sonra yeniden açılıp denetlenir.
    from bilgin_ekip.uzman import evrak
    evrak.belge("rapor.docx", "Üç aylık satış", ["Giriş yazısı.", "# Tablo", {"tablo": [["Ay", "Ekmek"], ["Ekim", 12400]]}, {"grafik": {"etiket": ["Ekim"], "deger": [12400]}}])
"""
import io
import os
import re
import sys
from pathlib import Path

KOYU, VURGU, GRI, CIZGI, ACIK = "1F2A37", "B45309", "6B7280", "C9CED6", "F3F4F6"
WIN = os.name == "nt"


def sayi(x):
    """12400 → 12.400 · 14.5 → 14,5 · yazıysa olduğu gibi"""
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return "" if x is None else str(x)
    s = ("{:,.2f}".format(x) if x % 1 else "{:,.0f}".format(x)).translate(str.maketrans(",.", ".,"))
    return re.sub(r"(,\d)0$", r"\1", s)


def _tip(kalin=False):
    k = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    l = [k / ("segoeuib.ttf" if kalin else "segoeui.ttf"), k / ("arialbd.ttf" if kalin else "arial.ttf")] if WIN else []
    for a in ("liberation/LiberationSans-%s.ttf" % ("Bold" if kalin else "Regular"), "dejavu/DejaVuSans%s.ttf" % ("-Bold" if kalin else "")):
        l.append(Path("/usr/share/fonts/truetype") / a)
    for p in l:
        if p.is_file():
            return str(p)
    raise RuntimeError("Türkçe harfli yazı tipi bulunamadı")


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ------------------------------------------------------------------ grafik (Pillow; ek paket istemez)
def grafik(yol, etiket, deger, baslik="", birim="", tur="cubuk", en=1600, boy=900):
    """Çubuk («cubuk») ya da çizgi («cizgi») grafiği; en yüksek değer renkli. PNG yazar."""
    from PIL import Image, ImageDraw, ImageFont
    etiket, deger = [str(e) for e in etiket], [float(d) for d in deger]
    if not deger or len(etiket) != len(deger):
        raise ValueError("etiket (%d) ve deger (%d) sayısı aynı olmalı" % (len(etiket), len(deger)))
    r = Image.new("RGB", (en, boy), "white")
    c = ImageDraw.Draw(r)
    f = lambda b, k=False: ImageFont.truetype(_tip(k), int(b * boy / 900))
    sol, sag, ust, alt = int(en * .05), int(en * .95), int(boy * (.19 if baslik else .1)), int(boy * .86)
    if baslik:
        b = 50
        while b > 24 and c.textlength(baslik, f(b, True)) > sag - sol:
            b -= 2
        c.text((sol, int(boy * .05)), baslik, font=f(b, True), fill="#" + KOYU)
    enb, enk = max(deger), min(0.0, min(deger))
    oran = (alt - ust) / ((enb - enk) or 1)
    y0 = alt + enk * oran
    adim = (sag - sol) / len(deger)
    for i in range(1, 5):
        y = alt - (alt - ust) * i / 4
        c.line((sol, y, sag, y), fill="#E5E7EB", width=2)
    nokta = []
    kucuk = 34
    while kucuk > 15 and max(c.textlength(e, f(kucuk)) for e in etiket) > adim * .94:
        kucuk -= 1
    for i, (e, d) in enumerate(zip(etiket, deger)):
        x, y = sol + adim * (i + .5), y0 - d * oran
        enc = d == enb and deger.count(enb) == 1 and len(deger) > 1
        renk = "#" + (VURGU if enc else "7C8BA1")
        if tur == "cubuk":
            g = min(adim * .32, en * .08)
            c.rounded_rectangle((x - g, min(y, y0), x + g, max(y, y0)), radius=int(min(10, abs(y0 - y) / 2)), fill=renk)
        nokta.append((x, y, renk))
        if len(deger) <= 16:
            c.text((x, y - 10), sayi(d) + (" " + birim if birim and len(deger) < 8 else ""), font=f(kucuk, enc), fill="#" + (VURGU if enc else KOYU), anchor="mb")
        if len(deger) <= 16 or i % (len(deger) // 12 + 1) == 0:
            c.text((x, alt + 16), e, font=f(kucuk, enc), fill="#" + KOYU, anchor="ma")
    if tur != "cubuk":
        c.line([(x, y) for x, y, _ in nokta], fill="#7C8BA1", width=6, joint="curve")
        for x, y, renk in nokta:
            c.ellipse((x - 11, y - 11, x + 11, y + 11), fill=renk)
    c.line((sol, y0, sag, y0), fill="#" + KOYU, width=3)
    if yol is None:
        t = io.BytesIO()
        r.save(t, "PNG", dpi=(200, 200))
        t.seek(0)
        return t
    r.save(yol, "PNG", dpi=(200, 200))
    return {"dosya": os.path.abspath(yol), "en_yuksek": etiket[deger.index(enb)], "deger": sayi(enb)}


# ------------------------------------------------------------------ blokları sadeleştir
def _blok(l):
    for b in l:
        if isinstance(b, (list, tuple)):
            yield "madde", [str(x) for x in b]
        elif isinstance(b, dict):
            t = next((a for a in ("tablo", "grafik", "resim", "sag", "orta", "imza", "bosluk", "yeni_sayfa", "baslik", "madde", "sira") if a in b), None)
            if not t:
                raise ValueError("Bilinmeyen parça: %s. Olanlar: tablo grafik resim sag orta imza bosluk yeni_sayfa madde sira" % list(b))
            yield t, (b if t in ("tablo", "resim") else b[t])
        else:
            m = []
            for p in str(b).split("\n"):
                p = p.strip()
                x = re.match(r"[-•*]\s+(.*)", p)
                if x:
                    m.append(x.group(1))
                    continue
                if m:
                    yield "madde", m
                    m = []
                if p:
                    yield ("baslik", p.lstrip("# ")) if p.startswith("#") else ("yazi", p)
            if m:
                yield "madde", m


def _sayisal(s):
    return bool(re.fullmatch(r"[%+\-−–—\s]*[\d.,]+\s*(%|TL|₺|kg|g|adet|lira)?", str(s).strip()))


def belge(yol, baslik, bloklar, alt="", yatay=False, tek_sayfa=False):
    """Uzantıya göre Word (.docx) ya da PDF. bloklar: "yazı" (** ** kalın) · "# ara başlık" · "- madde" · {"tablo": [[başlıklar], [satır]…], "toplam": True}
    · {"grafik": {"etiket": […], "deger": […], "baslik": "", "birim": "", "tur": "cubuk|cizgi"}} · {"resim": "a.png", "en": 12} · {"sag": "tarih"} · {"orta": "…"} · {"imza": "Ad Soyad\\nadres"} · {"bosluk": 1} · {"yeni_sayfa": 1}"""
    u, l = Path(yol).suffix.lower(), list(_blok([bloklar] if isinstance(bloklar, (str, dict)) else bloklar))
    if u == ".docx":
        return _word(yol, baslik, l, alt, yatay)
    if u == ".pdf":
        for o in ((1, .94, .88, .83) if tek_sayfa else (1,)):
            r = _pdf(yol, baslik, l, alt, yatay, o)
            if r["sayfa"] == 1 or not tek_sayfa:
                return r
        raise ValueError("Tek sayfaya okunur boyda sığmadı (%d sayfa); yazıyı kısalt ya da tek_sayfa=False yap." % r["sayfa"])
    raise ValueError("belge yalnız .docx ve .pdf yazar; sunum için evrak.sunum")


def _word(yol, baslik, l, alt, yatay):
    import docx
    from docx.enum.section import WD_ORIENT
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH as H
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
    d = docx.Document()
    s = d.sections[0]
    s.page_width, s.page_height = (Cm(29.7), Cm(21)) if yatay else (Cm(21), Cm(29.7))
    s.orientation = WD_ORIENT.LANDSCAPE if yatay else WD_ORIENT.PORTRAIT
    s.left_margin = s.right_margin = Cm(2.3)
    s.top_margin = s.bottom_margin = Cm(2)
    gen = (29.7 if yatay else 21) - 4.6
    for ad, b, r, k in (("Normal", 11, KOYU, False), ("Title", 22, KOYU, True), ("Heading 1", 14, VURGU, True), ("List Bullet", 11, KOYU, False), ("List Number", 11, KOYU, False)):
        x = d.styles[ad]
        x.font.name, x.font.size, x.font.bold, x.font.color.rgb = "Calibri", Pt(b), k, RGBColor(*_rgb(r))
        rf = x.element.get_or_add_rPr().get_or_add_rFonts()
        for a in list(rf.attrib):
            if "heme" in a:
                del rf.attrib[a]
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rf.set(qn(a), "Calibri")
        x.paragraph_format.space_after = Pt(6)
    d.styles["Heading 1"].paragraph_format.space_before = Pt(12)
    ppr = d.styles["Title"].element.pPr
    if ppr is not None and ppr.find(qn("w:pBdr")) is not None:
        ppr.remove(ppr.find(qn("w:pBdr")))
    dil = OxmlElement("w:lang")
    dil.set(qn("w:val"), "tr-TR")
    d.styles["Normal"].element.get_or_add_rPr().append(dil)
    d.core_properties.title, d.core_properties.author, d.core_properties.language = baslik or "", "", "tr-TR"

    def yaz(p, t):
        for i, x in enumerate(re.split(r"\*\*(.+?)\*\*", str(t))):
            if x:
                p.add_run(x).bold = True if i % 2 else None
        return p

    def zemin(h, renk):
        e = OxmlElement("w:shd")
        for a, v in (("val", "clear"), ("color", "auto"), ("fill", renk)):
            e.set(qn("w:" + a), v)
        h._tc.get_or_add_tcPr().append(e)
    if baslik:
        d.add_paragraph(baslik, style="Title")
    if alt:
        yaz(d.add_paragraph(), alt).runs[0].font.color.rgb = RGBColor(*_rgb(GRI))
    for t, v in l:
        if t == "yazi":
            yaz(d.add_paragraph(), v)
        elif t == "baslik":
            d.add_heading(v, 1)
        elif t in ("madde", "sira"):
            for x in v:
                yaz(d.add_paragraph(style="List Bullet" if t == "madde" else "List Number"), x).paragraph_format.space_after = Pt(3)
        elif t in ("sag", "orta"):
            for x in str(v).split("\n"):
                p = yaz(d.add_paragraph(), x)
                p.alignment = H.RIGHT if t == "sag" else H.CENTER
        elif t == "imza":
            for i, x in enumerate(str(v).split("\n")):
                p = yaz(d.add_paragraph(), x)
                p.paragraph_format.left_indent, p.alignment = Cm(gen - 6), H.CENTER
                p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(0 if i else 24), Pt(2)
        elif t == "bosluk":
            for _ in range(int(v)):
                d.add_paragraph()
        elif t == "yeni_sayfa":
            d.add_page_break()
        elif t == "grafik":
            g = {k: x for k, x in v.items() if k in ("etiket", "deger", "baslik", "birim", "tur")}
            d.add_picture(grafik(None, **g), width=Cm(min(gen, 15.5)))
            d.paragraphs[-1].alignment = H.CENTER
        elif t == "resim":
            d.add_picture(str(v["resim"]), width=Cm(min(gen, float(v.get("en") or 14))))
            d.paragraphs[-1].alignment = H.CENTER
        elif t == "tablo":
            r = [list(x) for x in v["tablo"]]
            n = max(len(x) for x in r)
            tb = d.add_table(rows=len(r), cols=n)
            tb.style, tb.alignment = "Table Grid", WD_TABLE_ALIGNMENT.CENTER
            b = tb._tbl.tblPr.find(qn("w:tblBorders"))
            b = b if b is not None else tb._tbl.tblPr.append(OxmlElement("w:tblBorders")) or tb._tbl.tblPr.find(qn("w:tblBorders"))
            for a in ("top", "left", "bottom", "right", "insideH", "insideV"):
                e = OxmlElement("w:" + a)
                for k, x in (("val", "single"), ("sz", "4"), ("space", "0"), ("color", CIZGI)):
                    e.set(qn("w:" + k), x)
                b.append(e)
            for i, st in enumerate(r):
                for j in range(n):
                    h = tb.cell(i, j)
                    deg = st[j] if j < len(st) else ""
                    p = h.paragraphs[0]
                    yaz(p, sayi(deg))
                    p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(3)
                    if j and any(_sayisal(sayi(x[j])) for x in r[1:] if j < len(x) and x[j] not in ("", None)):
                        p.alignment = H.RIGHT
                    if i == 0:
                        zemin(h, KOYU)
                        for x in p.runs:
                            x.bold, x.font.color.rgb = True, RGBColor(255, 255, 255)
                    elif v.get("toplam") and i == len(r) - 1:
                        zemin(h, ACIK)
                        for x in p.runs:
                            x.bold = True
            tr = tb.rows[0]._tr.get_or_add_trPr()
            tr.append(OxmlElement("w:tblHeader"))
            d.add_paragraph().paragraph_format.space_after = Pt(2)
    d.save(yol)
    x = docx.Document(yol)
    return {"dosya": os.path.abspath(yol), "tur": "Word", "tablo": len(x.tables), "resim": len(x.inline_shapes), "sayfa_tahmini": _sayfa_say(yol)}


def _sayfa_say(yol):
    """LibreOffice varsa gerçek sayfa sayısı; yoksa None."""
    import shutil
    import subprocess
    import tempfile
    e = shutil.which("soffice") or (r"C:\Program Files\LibreOffice\program\soffice.exe" if WIN and os.path.isfile(r"C:\Program Files\LibreOffice\program\soffice.exe") else None)
    if not e:
        return None
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        try:
            subprocess.run([e, "-env:UserInstallation=" + Path(t, "p").as_uri(), "--headless", "--convert-to", "pdf", "--outdir", t, os.path.abspath(yol)], capture_output=True, timeout=90,
                           stdin=subprocess.DEVNULL, creationflags=0x08000000 if WIN else 0)
            from pypdf import PdfReader
            return len(PdfReader(str(next(Path(t).glob("*.pdf")))).pages)
        except (OSError, StopIteration, subprocess.TimeoutExpired):
            return None


# ------------------------------------------------------------------ PDF
def _rl():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    if "E" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont("E", _tip()))
        pdfmetrics.registerFont(TTFont("EB", _tip(True)))
        pdfmetrics.registerFontFamily("E", normal="E", bold="EB", italic="E", boldItalic="EB")
    return pdfmetrics.stringWidth


def _sigdir(yazi, tip, enb, gen):
    w = _rl()
    b = min(enb, gen / max(.01, w(str(yazi), tip, 1)))
    return b


def _kac(yol):
    from pypdf import PdfReader
    return len(PdfReader(str(yol)).pages)


def _pdf(yol, baslik, l, alt, yatay, o):
    from xml.sax.saxutils import escape
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import ParagraphStyle as S
    from reportlab.lib.units import cm
    from reportlab.platypus import Image, KeepTogether, ListFlowable, ListItem, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    _rl()
    k = lambda h: colors.HexColor("#" + h)
    z = lambda t: re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escape(sayi(t))).replace("\n", "<br/>")
    n = S("n", fontName="E", fontSize=11 * o, leading=15.5 * o, textColor=k(KOYU), spaceAfter=6 * o)
    sagda, orta = S("sg", parent=n, alignment=2), S("or", parent=n, alignment=1)
    sf = landscape(A4) if yatay else A4
    d = SimpleDocTemplate(str(yol), pagesize=sf, leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=1.9 * cm, bottomMargin=1.7 * cm, title=baslik or "", lang="tr")
    a, gen = [], sf[0] - 4.4 * cm
    if baslik:
        a.append(Paragraph(z(baslik), S("b", parent=n, fontName="EB", fontSize=21 * o, leading=26 * o, spaceAfter=4 * o)))
    if alt:
        a.append(Paragraph(z(alt), S("a", parent=n, textColor=k(GRI), spaceAfter=10 * o)))
    for t, v in l:
        if t == "yazi":
            a.append(Paragraph(z(v), n))
        elif t == "baslik":
            a.append(Paragraph(z(v), S("h", parent=n, fontName="EB", fontSize=14 * o, leading=18 * o, textColor=k(VURGU), spaceBefore=10 * o, keepWithNext=1)))
        elif t in ("madde", "sira"):
            a.append(ListFlowable([ListItem(Paragraph(z(x), S("m", parent=n, spaceAfter=3 * o)), leftIndent=14) for x in v], bulletType="bullet" if t == "madde" else "1", bulletFontName="E", bulletFontSize=(9 if t == "madde" else 11) * o, leftIndent=16))
            a.append(Spacer(1, 4 * o))
        elif t in ("sag", "orta"):
            a.append(Paragraph(z(v), sagda if t == "sag" else orta))
        elif t == "imza":
            a.append(Spacer(1, 24 * o))
            tb = Table([["", Paragraph(z(v), orta)]], colWidths=[gen - 6.5 * cm, 6.5 * cm])
            a.append(tb)
        elif t == "bosluk":
            a.append(Spacer(1, 14 * o * float(v)))
        elif t == "yeni_sayfa":
            a.append(PageBreak())
        elif t in ("grafik", "resim"):
            if t == "grafik":
                g = grafik(None, **{x: y for x, y in v.items() if x in ("etiket", "deger", "baslik", "birim", "tur")})
                en_, oran = min(gen, 15.5 * cm) * o, 900 / 1600
            else:
                from PIL import Image as P
                with P.open(v["resim"]) as r:
                    oran = r.height / r.width
                g, en_ = str(v["resim"]), min(gen, float(v.get("en") or 14) * cm)
            en_ = min(en_, (sf[1] - 5 * cm) / oran)
            a.append(KeepTogether([Image(g, en_, en_ * oran), Spacer(1, 8 * o)]))
        elif t == "tablo":
            r = [list(x) for x in v["tablo"]]
            m = max(len(x) for x in r)
            r = [x + [""] * (m - len(x)) for x in r]
            w = _rl()
            pay = [max(w(sayi(x[j]), "EB", 10.5 * o) for x in r) + 18 for j in range(m)]
            if sum(pay) > gen:
                enaz = [min(p, max([w(k_, "EB", 10.5 * o) for x in r for k_ in sayi(x[j]).split()] or [10]) + 16) for j, p in enumerate(pay)]
                fazla = sum(p - e for p, e in zip(pay, enaz)) or 1
                kal = max(0, gen - sum(enaz))
                pay = [e + (p - e) * kal / fazla for p, e in zip(pay, enaz)]
                if sum(pay) > gen * 1.001:
                    raise ValueError("Tablo sayfaya sığmıyor (%d sütun); yatay=True yap ya da sütun azalt." % m)
            else:
                pay = [p + (min(gen, max(gen * .75, sum(pay) * 1.6)) - sum(pay)) / m for p in pay]
            say = [j > 0 and any(_sayisal(sayi(x[j])) for x in r[1:] if x[j] not in ("", None)) for j in range(m)]
            hc = S("hc", parent=n, fontSize=10.5 * o, leading=13.5 * o, spaceAfter=0)
            g = [[Paragraph(z(x), S("c", parent=hc, alignment=2 if say[j] else 0, fontName="EB" if i == 0 or (v.get("toplam") and i == len(r) - 1) else "E", textColor=colors.white if i == 0 else k(KOYU))) for j, x in enumerate(st)] for i, st in enumerate(r)]
            tb = Table(g, colWidths=pay, repeatRows=1, hAlign="LEFT")
            tb.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), k(KOYU)), ("LINEBELOW", (0, 0), (-1, -1), .5, k(CIZGI)), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 5 * o), ("BOTTOMPADDING", (0, 0), (-1, -1), 6 * o)]
                                   + ([("BACKGROUND", (0, -1), (-1, -1), k(ACIK))] if v.get("toplam") else [])))
            a += [tb, Spacer(1, 10 * o)]

    def altlik(c, dd):
        if dd.page > 1:
            c.setFont("E", 8.5)
            c.setFillColor(k(GRI))
            c.drawCentredString(sf[0] / 2, 1 * cm, str(dd.page))
    d.build(a, onLaterPages=altlik)
    return {"dosya": os.path.abspath(yol), "tur": "PDF", "sayfa": _kac(yol)}


def _tuval(yol, yatay, baslik):
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.pdfgen.canvas import Canvas
    _rl()
    sf = landscape(A4) if yatay else A4
    c = Canvas(str(yol), pagesize=sf)
    c.setTitle(baslik or "")
    return c, sf[0], sf[1]


def _para(x, birim):
    return sayi(x) + (" " + birim if birim and not re.search(r"[^\d.,\s]", sayi(x)) else "")


def fiyat_listesi(yol, baslik, urunler, birim="TL", alt="", yatay=False):
    """Duvara asılacak, uzaktan okunan tek sayfa. urunler: {"Ekmek": 15} ya da [("Ekmek", 15), …]"""
    from reportlab.lib.colors import HexColor as K
    u = list(urunler.items()) if isinstance(urunler, dict) else [tuple(x) for x in urunler]
    if not u or len(u) > 30:
        raise ValueError("1 ile 30 arasında ürün olmalı")
    c, W, Y = _tuval(yol, yatay, baslik)
    k, ust = 45, Y - 130
    b = _sigdir(baslik, "EB", 54, W - 2 * k)
    c.setFillColor(K("#" + KOYU))
    c.rect(0, Y - 110, W, 110, stroke=0, fill=1)
    c.setFillColor(K("#FFFFFF"))
    c.setFont("EB", b)
    c.drawCentredString(W / 2, Y - 55 - b * .35, baslik)
    h = min(95, (ust - (60 if alt else 40)) / len(u))
    tab = ust - max(0, (ust - 60 - h * len(u)) / 4)
    b = min([h * .56] + [_sigdir(_para(f, birim), "EB", 99, (W - 2 * k) * .34) for _, f in u])
    for i, (a, f) in enumerate(u):
        y = tab - h * (i + 1)
        c.setStrokeColor(K("#" + CIZGI))
        c.setLineWidth(1)
        c.line(k, y, W - k, y)
        c.setFillColor(K("#" + KOYU))
        ba = _sigdir(a, "EB", b, W - 2 * k - _rl()(_para(f, birim), "EB", b) - 20)      # uzun ad yalnız kendi satırını küçültür
        c.setFont("EB", ba)
        c.drawString(k, y + (h - ba * .72) / 2, str(a))
        c.setFillColor(K("#" + VURGU))
        c.setFont("EB", b)
        c.drawRightString(W - k, y + (h - b * .72) / 2, _para(f, birim))
    if alt:
        c.setFillColor(K("#" + GRI))
        c.setFont("E", _sigdir(alt, "E", 14, W - 2 * k))
        c.drawCentredString(W / 2, 28, alt)
    c.save()
    return {"dosya": os.path.abspath(yol), "tur": "PDF", "sayfa": _kac(yol), "urun": len(u), "yazi_boyu": round(b)}


def etiket(yol, urunler, sutun=3, sira=8, birim="TL", adet=None):
    """A4'e fiyat etiketi; ürünler sırayla tekrar eder, kesme çizgileri noktalı. adet verilmezse bir sayfa dolar."""
    from reportlab.lib.colors import HexColor as K
    from reportlab.lib.units import mm
    u = list(urunler.items()) if isinstance(urunler, dict) else [tuple(x) for x in urunler]
    c, W, Y = _tuval(yol, False, "Etiketler")
    p = 8 * mm
    g, h, n = (W - 2 * p) / sutun, (Y - 2 * p) / sira, adet or sutun * sira
    bb = min([h * .26] + [_sigdir(a, "EB", 99, g * .86) for a, _ in u])
    bf = min([h * .40] + [_sigdir(_para(f, birim), "EB", 99, g * .82) for _, f in u])
    for i in range(n):
        s = i % (sutun * sira)
        if s == 0:
            if i:
                c.showPage()
            c.setStrokeColor(K("#9CA3AF"))
            c.setLineWidth(.6)
            c.setDash(3, 3)
            for x in range(sutun + 1):
                c.line(p + x * g, p - 4 * mm, p + x * g, Y - p + 4 * mm)
            for y in range(sira + 1):
                c.line(p - 4 * mm, p + y * h, W - p + 4 * mm, p + y * h)
            c.setDash()
        a, f = u[i % len(u)]
        x, y = p + (s % sutun + .5) * g, Y - p - (s // sutun + 1) * h
        c.setFillColor(K("#" + KOYU))
        c.setFont("EB", bb)
        c.drawCentredString(x, y + h * .66, str(a))
        c.setFillColor(K("#" + VURGU))
        c.setFont("EB", bf)
        c.drawCentredString(x, y + h * .20, _para(f, birim))
    c.save()
    return {"dosya": os.path.abspath(yol), "tur": "PDF", "sayfa": _kac(yol), "etiket": n, "olcu_mm": "%d x %d" % (g / mm, h / mm)}


def cizelge(yol, baslik, isler, gunler=31, alt="", yatay=True, imza=("Yapan", "Denetleyen")):
    """İşaretlenecek çizelge: işler solda, günler (sayı ya da liste) üstte, altta imza yerleri; tek sayfa."""
    from reportlab.lib.colors import HexColor as K
    gl = [str(i + 1) for i in range(gunler)] if isinstance(gunler, int) else [str(x) for x in gunler]
    c, W, Y = _tuval(yol, yatay, baslik)
    k, w = 28, _rl()
    c.setFillColor(K("#" + KOYU))
    c.setFont("EB", _sigdir(baslik, "EB", 20, W - 2 * k))
    c.drawString(k, Y - 44, baslik)
    c.setFillColor(K("#" + GRI))
    c.setFont("E", 10.5)
    c.drawString(k, Y - 62, alt or "Ay: ____________________     Yapılan işin kutusuna ✓ koyun." .replace("✓", "işaret"))
    ust, dip = Y - 74, 74 if imza else 28
    h = min(42, (ust - dip) / (len(isler) + 1))
    if h < 11:
        raise ValueError("%d iş tek sayfaya okunur sığmaz; en çok %d iş" % (len(isler), (ust - dip) / 11 - 1))
    sol = min((W - 2 * k) * .36, max(w(str(i), "E", min(11, h * .55)) for i in isler) + 14)
    g = (W - 2 * k - sol) / len(gl)
    b = min([11, h * .55] + [_sigdir(i, "E", 11, sol - 8) for i in isler])
    if b < 7:
        raise ValueError("İş adları çok uzun; kısalt")
    c.setFillColor(K("#" + KOYU))
    c.rect(k, ust - h, W - 2 * k, h, stroke=0, fill=1)
    c.setFillColor(K("#FFFFFF"))
    c.setFont("EB", b)
    c.drawString(k + 5, ust - h + (h - b * .72) / 2, "Yapılacak iş")
    bg = min([11] + [_sigdir(x, "EB", 11, g * .86) for x in gl])
    c.setFont("EB", bg)
    for j, x in enumerate(gl):
        c.drawCentredString(k + sol + (j + .5) * g, ust - h + (h - bg * .72) / 2, x)
    for i, a in enumerate(isler):
        y = ust - h * (i + 2)
        if i % 2:
            c.setFillColor(K("#" + ACIK))
            c.rect(k, y, W - 2 * k, h, stroke=0, fill=1)
        c.setFillColor(K("#" + KOYU))
        c.setFont("E", b)
        c.drawString(k + 5, y + (h - b * .72) / 2, str(a))
    c.setStrokeColor(K("#9CA3AF"))
    c.setLineWidth(.6)
    for i in range(len(isler) + 2):
        c.line(k, ust - h * i, W - k, ust - h * i)
    alty = ust - h * (len(isler) + 1)
    for x in [k] + [k + sol + j * g for j in range(len(gl) + 1)]:
        c.line(x, ust, x, alty)
    if imza:
        c.setFillColor(K("#" + KOYU))
        c.setFont("E", 11)
        for i, a in enumerate(imza):
            x = k + i * (W - 2 * k) / len(imza)
            c.drawString(x, 40, "%s:" % a)
            c.line(x + w(a, "E", 11) + 10, 38, x + (W - 2 * k) / len(imza) - 30, 38)
    c.save()
    return {"dosya": os.path.abspath(yol), "tur": "PDF", "sayfa": _kac(yol), "is": len(isler), "gun": len(gl)}


def bak(yol, sayfa=None):
    """PDF sayfalarını PNG yapar; sonra bilgin_resme_bak ile bak. Döner: resim yolları."""
    import pypdfium2 as P
    d, l = P.PdfDocument(str(yol)), []
    for i in range(len(d)) if sayfa is None else [sayfa - 1]:
        p = "%s-sayfa%d.png" % (os.path.splitext(str(yol))[0], i + 1)
        d[i].render(scale=1.6).to_pil().save(p)
        l.append(p)
    d.close()
    return l


# ------------------------------------------------------------------ karekod
def karekod(yol, adres, alt="", kenar=1200):
    """Karekod PNG'si (altında yazı); yazdıktan sonra OKUYUP aynı adresin çıktığını denetler."""
    from PIL import Image, ImageDraw, ImageFont
    from reportlab.graphics.barcode import qrencoder as Q
    q = Q.QRCode(None, Q.QRErrorCorrectLevel.M)
    adres = str(adres).strip()
    if re.match(r"https?://", adres):      # Türkçe harfli adres: her telefon aynı açsın
        from urllib.parse import quote
        adres = quote(adres, safe="%/:?#[]@!$&'()*+,;=~-._")
    q.addData(adres)
    q.make()
    n = q.getModuleCount()
    b = kenar // (n + 8)
    boy = b * (n + 8)
    r = Image.new("RGB", (boy, boy + (int(boy * .16) if alt else 0)), "white")
    c = ImageDraw.Draw(r)
    for y in range(n):
        for x in range(n):
            if q.isDark(y, x):
                c.rectangle(((x + 4) * b, (y + 4) * b, (x + 5) * b - 1, (y + 5) * b - 1), fill="black")
    if alt:
        p = int(boy * .085)
        while p > 14 and c.textlength(alt, ImageFont.truetype(_tip(True), p)) > boy * .9:
            p -= 2
        c.text((boy / 2, boy + boy * .035), alt, font=ImageFont.truetype(_tip(True), p), fill="#" + KOYU, anchor="mm")
    r.save(yol, dpi=(300, 300))
    try:
        import cv2
        import numpy as np
        g = cv2.imdecode(np.fromfile(str(yol), dtype=np.uint8), cv2.IMREAD_COLOR)
        o = next((x for x in (cv2.QRCodeDetector().detectAndDecode(cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_AREA))[0] for k in (1, .5, .33)) if x), "")
    except ImportError:
        o = None
    if o and o != adres:
        raise ValueError("Karekod okundu ama «%s» çıktı" % o)
    if o == "":
        raise ValueError("Karekod yazıldı ama okunamadı; daha kısa bir adres dene.")
    return {"dosya": os.path.abspath(yol), "okundu": o, "denetim": "okundu, adres doğru" if o else "okuyucu yok, okunmadı"}


# ------------------------------------------------------------------ sunum
def sunum(yol, baslik, sayfalar, alt=""):
    """PowerPoint. İlk sayfa kapaktır (baslik, alt); sayfalar: [{"baslik": "", "madde": […], "grafik": {…}, "tablo": [[…]], "resim": "a.png", "buyuk": "%12", "not": "konuşma notu"}]
    En çok altı madde, madde en çok ~14 kelime; fazlası hata verir (sığmayan yazı yerine sayfayı böl)."""
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData
    from pptx.dml.color import RGBColor
    from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
    from pptx.enum.text import MSO_ANCHOR
    from pptx.util import Emu, Inches, Pt
    d = Presentation()
    d.slide_width, d.slide_height = Inches(13.333), Inches(7.5)
    R = lambda h: RGBColor(*_rgb(h))

    def kutu(s, x, y, g, h, t, b, renk=KOYU, kalin=False, ort=MSO_ANCHOR.TOP):
        k = s.shapes.add_textbox(Inches(x), Inches(y), Inches(g), Inches(h)).text_frame
        k.word_wrap, k.vertical_anchor = True, ort
        for i, z in enumerate(t if isinstance(t, list) else [t]):
            p = k.paragraphs[0] if not i else k.add_paragraph()
            for j, u in enumerate(re.split(r"\*\*(.+?)\*\*", str(z))):
                if u:
                    r = p.add_run()
                    r.text, r.font.size, r.font.bold, r.font.name = u, Pt(b), kalin or bool(j % 2), "Calibri"
                    r.font.color.rgb = R(renk)
            p.space_after = Pt(b * .55)
        return k

    def unvan(s, t, x, y, g, h, b, renk):
        u = s.shapes.title
        u.left, u.top, u.width, u.height = Inches(x), Inches(y), Inches(g), Inches(h)
        f = u.text_frame
        f.word_wrap, f.vertical_anchor, f.text = True, MSO_ANCHOR.MIDDLE, str(t)
        for p in f.paragraphs:
            p.alignment = 1
            for r in p.runs:
                r.font.size, r.font.bold, r.font.name = Pt(b), True, "Calibri"
                r.font.color.rgb = R(renk)

    def serit(s, x, y, g, h, renk):
        z = s.shapes.add_shape(1, Inches(x), Inches(y), Inches(g), Inches(h))
        z.fill.solid()
        z.fill.fore_color.rgb = R(renk)
        z.line.fill.background()
        s.shapes._spTree.remove(z._element)
        s.shapes._spTree.insert(2, z._element)
    s = d.slides.add_slide(d.slide_layouts[5])
    serit(s, 0, 0, 13.333, 7.5, KOYU)
    unvan(s, baslik, 1, 2.3, 11.3, 1.9, 48 if len(baslik) < 40 else 38, "FFFFFF")
    if alt:
        kutu(s, 1, 4.4, 11.3, 1, alt, 22, "D1D5DB")
    for no, v in enumerate(sayfalar, 2):
        v = {"baslik": v[0], "madde": v[1]} if isinstance(v, (list, tuple)) else v
        m = v.get("madde") or v.get("maddeler") or []
        m = [m] if isinstance(m, str) else list(m)
        if len(m) > 6 or any(len(str(x)) > 130 for x in m):
            raise ValueError("Sayfa %d («%s») çok dolu: en çok 6 madde, madde en çok 130 harf. Sayfayı böl ya da kısalt." % (no, v.get("baslik")))
        s = d.slides.add_slide(d.slide_layouts[5])
        serit(s, 0, 0, .22, 7.5, VURGU)
        unvan(s, v.get("baslik") or "", .8, .45, 11.7, 1, 34 if len(v.get("baslik") or "") < 45 else 28, KOYU)
        gor = [a for a in ("grafik", "tablo", "resim", "buyuk") if v.get(a)]
        g = 5.6 if gor and m else 11.7
        if m:
            uz = sum(-(-len(str(x)) // (34 if g < 6 else 72)) for x in m)
            b = 30 if uz <= 4 else 26 if uz <= 5 else 23 if uz <= 7 else 20 if uz <= 10 else 18
            k = kutu(s, .8, 1.75, g, 5, [str(x) for x in m], b)
            from pptx.oxml.ns import qn
            from lxml import etree
            for p in k.paragraphs:
                pp = p._p.get_or_add_pPr()
                pp.set("marL", str(int(Pt(b * .95))))
                pp.set("indent", str(-int(Pt(b * .95))))
                rk = etree.SubElement(etree.SubElement(pp, qn("a:buClr")), qn("a:srgbClr"))
                rk.set("val", VURGU)
                etree.SubElement(pp, qn("a:buChar")).set("char", "•")
        x, gg = (6.8, 5.9) if m else (.8, 11.7)
        if v.get("grafik"):
            q = v["grafik"]
            cd = CategoryChartData()
            cd.categories = [str(e) for e in q["etiket"]]
            cd.add_series(q.get("baslik") or q.get("birim") or "Değer", [float(e) for e in q["deger"]])
            cz = q.get("tur") == "cizgi"
            h = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS if cz else XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(1.7), Inches(gg), Inches(5.1), cd).chart
            h.has_legend = False
            h.has_title = bool(q.get("baslik"))
            if q.get("baslik"):
                h.chart_title.text_frame.text = q["baslik"]
                h.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(16)
            h.value_axis.visible = False
            h.value_axis.has_major_gridlines = False
            h.value_axis.minimum_scale = 0 if min(float(e) for e in q["deger"]) >= 0 else None
            h.category_axis.tick_labels.font.size = Pt(14)
            pl = h.plots[0]
            pl.has_data_labels = True
            pl.data_labels.font.size, pl.data_labels.number_format, pl.data_labels.number_format_is_linked = Pt(14), "#,##0.##" if any(float(e) % 1 for e in q["deger"]) else "#,##0", False
            if not cz:
                pl.gap_width = 60
                pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
                pl.series[0].format.fill.solid()
                pl.series[0].format.fill.fore_color.rgb = R("7C8BA1")
                en = max(range(len(q["deger"])), key=lambda i: float(q["deger"][i]))
                f = pl.series[0].points[en].format.fill
                f.solid()
                f.fore_color.rgb = R(VURGU)
        elif v.get("tablo"):
            r = v["tablo"]["tablo"] if isinstance(v["tablo"], dict) else v["tablo"]
            if len(r) > 10:
                raise ValueError("Sayfa %d: tablo en çok 10 satır" % no)
            t = s.shapes.add_table(len(r), max(len(z) for z in r), Inches(x), Inches(1.8), Inches(gg), Inches(.58 * len(r))).table
            for i, z in enumerate(r):
                for j, u in enumerate(z):
                    c = t.cell(i, j)
                    c.text = sayi(u)
                    c.fill.solid()
                    c.fill.fore_color.rgb = R(KOYU if not i else ACIK if i % 2 else "FFFFFF")
                    for w in c.text_frame.paragraphs[0].runs:
                        w.font.size, w.font.bold, w.font.name = Pt(20 if len(r) < 8 else 16), not i, "Calibri"
                        w.font.color.rgb = R("FFFFFF" if not i else KOYU)
        elif v.get("resim"):
            p = s.shapes.add_picture(str(v["resim"]), Inches(x), Inches(1.7), width=Inches(gg))
            if p.height > Inches(5.2):
                p.width, p.height = Emu(int(p.width * Inches(5.2) / p.height)), Inches(5.2)
        elif v.get("buyuk"):
            kutu(s, x, 2.4, gg, 3, str(v["buyuk"]), 80 if len(str(v["buyuk"])) < 8 else 48, VURGU, True, MSO_ANCHOR.MIDDLE)
        kutu(s, 12.3, 6.95, .7, .4, str(no), 12, GRI)
        if v.get("not"):
            s.notes_slide.notes_text_frame.text = str(v["not"])
    d.save(yol)
    return {"dosya": os.path.abspath(yol), "tur": "PowerPoint", "sayfa": len(Presentation(yol).slides)}


if __name__ == "__main__":
    print(__doc__)
    sys.exit(0)
