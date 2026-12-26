"""İskeletin /*XLSX-MINI*/ yerine xlsx-mini.js'i gömer:  python birlestir.py program.html cikti.html"""
import sys
from pathlib import Path
s, k = Path(sys.argv[1]).read_text(encoding="utf-8"), Path(__file__).with_name("xlsx-mini.js").read_text(encoding="utf-8")
if "/*XLSX-MINI*/" not in s and "XLSXMini = (function" not in s:
    sys.exit("programda /*XLSX-MINI*/ işareti yok")
Path(sys.argv[2]).write_text(s.replace("/*XLSX-MINI*/", k), encoding="utf-8")
print("yazıldı:", sys.argv[2])
