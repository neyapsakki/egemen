"""Bilim laboratuvarı kolaylıkları: hepsi KESİN hesap yapar, uydurmaz; bozuk girdide ValueError verir."""
import json
import re
import urllib.parse
import urllib.request


def kesin_ayni(a, b, degisken="x"):
    """İki formül aynı mı (belirsiz integralde sabit farkı sayılmaz)?"""
    import sympy as s
    x = s.Symbol(degisken)
    f = s.sympify(a).doit() - s.sympify(b).doit()
    return s.simplify(s.diff(f, x)) == 0 and (s.simplify(f) == 0 or not s.simplify(f).has(x))


def molekul(smiles):
    """SMILES → formül, kütle, kanonik yazım; geçersizse ValueError."""
    from rdkit import Chem, RDLogger
    from rdkit.Chem import Descriptors, rdMolDescriptors
    RDLogger.DisableLog("rdApp.*")
    m = Chem.MolFromSmiles(smiles)
    if m is None:
        raise ValueError("Geçersiz molekül: %s" % smiles)
    return {"formul": rdMolDescriptors.CalcMolFormula(m), "kutle": round(Descriptors.MolWt(m), 3), "smiles": Chem.MolToSmiles(m), "atom": m.GetNumAtoms(), "logP": round(Descriptors.MolLogP(m), 2)}


def molekul_ciz(smiles, dosya="molekul.svg", boy=420):
    from rdkit import Chem
    from rdkit.Chem.Draw import rdMolDraw2D
    molekul(smiles)
    d = rdMolDraw2D.MolDraw2DSVG(boy, boy)
    d.DrawMolecule(Chem.MolFromSmiles(smiles))
    d.FinishDrawing()
    open(dosya, "w", encoding="utf-8").write(d.GetDrawingText())
    return dosya


def tepkime_denk_mi(sol, sag):
    """[(katsayı, SMILES), …] iki yanda atom sayıları eşit mi? Döner: (bool, fark)"""
    from collections import Counter

    from rdkit import Chem

    def say(l):
        c = Counter()
        for k, s in l:
            m = Chem.MolFromSmiles(s)
            if m is None:
                raise ValueError("Geçersiz molekül: %s" % s)
            for a in Chem.AddHs(m).GetAtoms():
                c[a.GetSymbol()] += k
        return c
    a, b = say(sol), say(sag)
    f = {e: a[e] - b[e] for e in set(a) | set(b) if a[e] != b[e]}
    return not f, f


def protein(dna):
    from Bio.Seq import Seq
    dna = re.sub(r"\s", "", dna).upper()
    if not re.fullmatch(r"[ACGTU]+", dna) or len(dna) % 3:
        raise ValueError("DNA yalnız A C G T olmalı ve boyu 3'ün katı olmalı.")
    return str(Seq(dna).translate())


def birim(deger, hedef):
    import pint
    return round(pint.UnitRegistry()(deger).to(hedef).magnitude, 9)


def _al(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "BilginEkip/2.4 (kisisel ogrenme)"}), timeout=40) as c:
        return json.loads(c.read())


def makale_ara(soru, adet=8):
    """Europe PMC (PubMed dâhil): [{pmid, doi, baslik, dergi, yil, atif, acik, adres, ozet}]"""
    j = _al("https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode({"query": soru, "format": "json", "resultType": "core", "pageSize": adet, "sort": "CITED desc"}))
    return [{"pmid": r.get("pmid"), "doi": r.get("doi"), "baslik": r.get("title"), "dergi": ((r.get("journalInfo") or {}).get("journal") or {}).get("title"), "yil": r.get("pubYear"), "atif": r.get("citedByCount"), "acik": r.get("isOpenAccess") == "Y", "adres": "https://europepmc.org/article/%s/%s" % (r.get("source"), r.get("id")), "ozet": re.sub(r"<[^>]+>", " ", r.get("abstractText") or "")[:1500]} for r in j["resultList"]["result"]]


def kaynak_var_mi(*pmid):
    """KAPI: yazıda geçen PMID'ler gerçekten var mı? Döner: {pmid: başlık ya da None}"""
    y = {}
    for p in pmid:
        r = _al("https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode({"query": "EXT_ID:%s AND SRC:MED" % re.sub(r"\D", "", str(p)), "format": "json"}))["resultList"]["result"]
        y[str(p)] = r[0]["title"] if r else None
    return y


def _arxiv(u, ikili=False):
    """arXiv kuralı: istekler arasında en az 3 saniye (bilgisayardaki bütün işler ortak sıra)."""
    import os
    import tempfile
    import time
    k = os.path.join(tempfile.gettempdir(), "bilgin-arxiv.saat")
    try:
        b = os.path.getmtime(k) + 3.1 - time.time()
        if 0 < b <= 3.1:
            time.sleep(b)
    except OSError:
        pass
    open(k, "w").close()
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "BilginEkip/2.5 (kisisel ogrenme)"}), timeout=60) as c:
        v = c.read(60_000_000)
    return v if ikili else v.decode("utf-8", "replace")


def arxiv_ara(soru, adet=8):
    """[{id, baslik, yazar, yil, ozet, adres}] — henüz hakem denetiminden geçmemiş olabilir; öyle yazın."""
    import xml.etree.ElementTree as ET
    A = "{http://www.w3.org/2005/Atom}"
    d = lambda e, a: " ".join((e.findtext(A + a) or "").split())      # noqa: E731
    return [{"id": d(e, "id").split("/abs/")[-1], "baslik": d(e, "title"), "yazar": [d(y, "name") for y in e.findall(A + "author")][:6], "yil": d(e, "published")[:4], "ozet": d(e, "summary"), "adres": d(e, "id")}
            for e in ET.fromstring(_arxiv("https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": "all:" + soru, "max_results": adet, "sortBy": "relevance"}))).findall(A + "entry")]


def arxiv_tex(no):
    """Makalenin HAM LaTeX'i (formüller resim değil yazı olarak). Kaynağı yoksa ValueError."""
    import gzip
    import io
    import tarfile
    if not re.fullmatch(r"[\w.\-/]{5,30}", str(no)):
        raise ValueError("arXiv numarası yanlış.")
    v = _arxiv("https://export.arxiv.org/e-print/%s" % no, True)
    try:
        with tarfile.open(fileobj=io.BytesIO(v)) as t:
            p = sorted([(m.name, t.extractfile(m).read(3_000_000).decode("utf-8", "replace")) for m in t if m.isfile() and m.name.endswith(".tex")], key=lambda x: "\\documentclass" not in x[1])
    except tarfile.TarError:
        try:
            p = [("makale.tex", gzip.decompress(v).decode("utf-8", "replace"))]
        except OSError:
            p = []
    p = [(a, re.sub(r"(?m)(?<!\\)%.*$", "", b)) for a, b in p if "\\" in b]
    if not p:
        raise ValueError("Bu makalenin LaTeX kaynağı yok (yalnız PDF).")
    return "\n\n".join("%% ==== %s\n%s" % x for x in p)


def formuller(tex, en_cok=60):
    """LaTeX'teki numaralı / ayrı satır denklemler, sırayla."""
    return [" ".join(m[2].split()) for m in re.finditer(r"\\begin\{(equation|align|gather|multline|eqnarray)\*?\}(.*?)\\end\{\1\*?\}|()\\\[(.*?)\\\]", tex, re.S) if m[2]][:en_cok]
