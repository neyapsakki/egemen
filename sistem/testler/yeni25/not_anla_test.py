"""KABUL SINAVI — Claude yazdı, DEĞİŞTİRİLMEZ. Yanlış görünen satır varsa dur, hangi satır ve neden olduğunu yaz.
coz(soz, onceki="") → {"ne": "yaz" | "sor" | "baska", "metin": "...", "soru": "..."}"""
import unittest
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from depo.not_anla import coz

YAZ = [      # (söz, nota aynen yazılacak)
    ("not al un siparişi 20 çuval", "un siparişi 20 çuval"),
    ("Nota yaz: maya bitmek üzere", "maya bitmek üzere"),
    ("Ahmet 300 lira verdi bunu not et", "Ahmet 300 lira verdi"),
    ("şunu bir yere yaz Hasan usta 500 lira borçlu", "Hasan usta 500 lira borçlu"),
    ("aklında tut kepenk ustasının adı Veli", "kepenk ustasının adı Veli"),
    ("not et yarın 8'de değil 9'da gelecekler", "yarın 8'de değil 9'da gelecekler"),
    ("ya şey not alsana dolabın kapağı kırık", "dolabın kapağı kırık"),
    ("bir de şunu ekle nota yumurta 3 koli", "yumurta 3 koli"),
    ("yaz bakalım un 20 çuval maya 5 paket", "un 20 çuval maya 5 paket"),
    ("deftere geç kasada 1200 eksik var", "kasada 1200 eksik var"),
    # tur 2: notun İÇİNDEKİ sözler karar değiştirmez
    ("not al bul karası boya alınacak", "bul karası boya alınacak"),
    ("not al dün akşam kur 34 liraydı", "dün akşam kur 34 liraydı"),
    ("Kerim dün 5 kasa domates getirdi not et", "Kerim dün 5 kasa domates getirdi"),
    ("not al eski tabelayı sil temizle", "eski tabelayı sil temizle"),
]
SOR = ["not al", "kaydet", "bunu not et", "not al dedim sana", "şunu yaz", "nota ekle", "not alsana işte"]      # neyin yazılacağı belli değil
BASKA = ["notlarımı oku", "son notu sil", "not alma", "not almanı istemiyorum", "not aldın mı", "dün aldığım notu bul",
         "Mehmet'e yaz gelsin", "word'e yaz bunu", "yarın hava nasıl", "yazdığın notu düzelt 20 değil 30 çuval", "bana not aldığın şeyleri göster",
         "yarın 8'de ilacı hatırlat", "10'da alarm kur", "not defterini kapat"]      # hatırlatma ayrı iştir


class NotAnla(unittest.TestCase):
    def test_yazilacaklar(self):
        for soz, metin in YAZ:
            with self.subTest(soz):
                r = coz(soz)
                self.assertEqual(r["ne"], "yaz")
                self.assertEqual(r["metin"].lower(), metin.lower())

    def test_ne_yazacagi_belli_degilse_sorar(self):
        for soz in SOR:
            with self.subTest(soz):
                r = coz(soz)
                self.assertEqual(r["ne"], "sor")
                self.assertTrue(r["soru"].strip().endswith("?"))

    def test_not_istegi_degilse_karismaz(self):
        for soz in BASKA:
            with self.subTest(soz):
                self.assertEqual(coz(soz)["ne"], "baska")

    def test_az_once_soyledigim(self):
        r = coz("az önce söylediğimi not et", onceki="Veli usta salı günü gelecek")
        self.assertEqual((r["ne"], r["metin"]), ("yaz", "Veli usta salı günü gelecek"))
        self.assertEqual(coz("az önce söylediğimi not et")["ne"], "sor")
        self.assertEqual(coz("bunu not et", onceki="Un bitti")["metin"], "Un bitti")

    def test_not_al_tek_basina_once_soylenen(self):
        self.assertEqual(coz("not al", onceki="un bitti")["metin"], "un bitti")

    def test_kisinin_sozu_bozulmaz(self):
        self.assertEqual(coz("not al Yazıcı kâğıdı ve not defteri alınacak")["metin"], "Yazıcı kâğıdı ve not defteri alınacak")
        self.assertEqual(coz("not al İstanbul'dan 3,5 kg maya")["metin"], "İstanbul'dan 3,5 kg maya")

    def test_bos_ve_uzun(self):
        self.assertEqual(coz("")["ne"], "baska")
        self.assertEqual(coz("not al " + "un " * 2000)["ne"], "yaz")


if __name__ == "__main__":
    unittest.main()
