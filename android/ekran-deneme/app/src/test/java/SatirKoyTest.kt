import com.bilgin.tablo.*
import org.junit.Assert.*
import org.junit.Test
class SatirKoyTest {
    private fun kur(vararg r: String): Kitap { val k = Kitap(); k.yaziYapistir(k.sayfalar[0], r.joinToString("\n") { it.replace(" | ", "\t") }, 0, 0); k.hepsiniHesapla(); return k }
    private fun satir(k: Kitap, r: Int): String { val s = k.sayfalar[0]; return (0 until s.sinir().second).joinToString("|") { k.goster(s, r, it) } }
    private fun ekle(k: Kitap, m: String) = SatirKoy.ekle(k, SatirKoy.coz(m)!!, 46383.0)
    @Test fun masraf() { val k = kur("Tarih | Açıklama | Tutar", "25.12.2026 | Mazot | 1.200 TL"); assertEquals("Benzin, 450 TL", ekle(k, "450 TL benzin")); val s = satir(k, 2); assertTrue(s, s.matches(Regex("\\d\\d\\.12\\.2026\\|Benzin\\|.*450.*"))) }
    @Test fun toplam_satirinin_ustune() { val k = kur("Ne | Tutar", "Un | 100", "Maya | 50", "Toplam | =TOPLA(B2:B3)"); ekle(k, "tuz 25 lira"); assertEquals("Tuz", k.goster(k.sayfalar[0], 3, 0)); assertEquals("Toplam", k.goster(k.sayfalar[0], 4, 0)); assertTrue(k.goster(k.sayfalar[0], 4, 1), k.goster(k.sayfalar[0], 4, 1).contains("175")); assertEquals("SUM(B2:B4)", k.sayfalar[0].al(4, 1)!!.formul) }
    @Test fun adet_fiyat_formul() { val k = kur("Ürün | Adet | Fiyat | Tutar", "Simit | 10 | 5 | =B2*C2"); ekle(k, "3 adet poğaça 7,5 lira"); assertEquals("Poğaça", k.goster(k.sayfalar[0], 2, 0)); assertEquals("B3*C3", k.sayfalar[0].al(2, 3)!!.formul); assertEquals(22.5, (k.deger(k.sayfalar[0], 2, 3) as Deger.Sayi).v, 1e-9) }
    @Test fun elle_yeni_kayit_toplamin_ustune() { val k = kur("Tarih | Açıklama | Tutar", "25.12.2026 | Mazot | 1.200 TL"); assertEquals(2, SatirKoy.bosSatir(k, k.sayfalar[0])); k.yaz(k.sayfalar[0], 2, 1, "Toplam"); k.yaz(k.sayfalar[0], 2, 2, "=TOPLA(C2:C2)"); val y = SatirKoy.bosSatir(k, k.sayfalar[0]); assertEquals(2, y); assertEquals(3, SatirKoy.yerler(k.sayfalar[0]).second); k.yaz(k.sayfalar[0], y, 2, "300"); k.hepsiniHesapla(); assertTrue(satir(k, 3), satir(k, 3).contains("1.500")) }
    @Test fun soylenen_tutar_okunur() { val k = kur("Tarih | Açıklama | Tutar", "25.12.2026 | Mazot | 1.200 TL"); assertEquals("Elektrik, 1.250,50 TL", ekle(k, "1.250,50 lira elektrik")) }
    @Test fun bos_tablo_ve_basliksiz() { val k = Kitap(); ekle(k, "dün 1.250,50 TL elektrik faturası"); assertEquals("Tarih|Açıklama|Tutar", satir(k, 0)); assertTrue(satir(k, 1), satir(k, 1).contains("Elektrik faturası") && satir(k, 1).contains("1.250,50")); assertEquals(46382.0, (k.sayfalar[0].al(1, 0)!!.deger as Deger.Sayi).v, 0.0)
        val b = kur("Un | 100", "Tuz | 20"); ekle(b, "maya 30"); assertEquals("Maya|30", satir(b, 2)) }
}
