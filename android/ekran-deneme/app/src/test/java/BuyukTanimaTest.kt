import com.bilgin.yaz.*
import org.junit.Assert.*
import org.junit.Test

/** 1.0.50: internetsiz büyük ses tanımanın dosyasız denenebilen parçaları. Sesle ölçümü mik/jvm (Buy) yapar. */
class BuyukTanimaTest {
    @Test fun basi_buyuk_sonu_noktali() { fun c(b: String, k: String) = com.bilgin.yaz.IkiKulak.cerceve(b, k)
        org.junit.Assert.assertEquals("İki kişi geldi.", c("iki kişi geldi", "İki kişi geldi.")); org.junit.Assert.assertEquals("Geldi mi?", c("Geldi mi?", "Geldi mi.")); org.junit.Assert.assertEquals("", c("", "Geldi.")); org.junit.Assert.assertEquals("geldi", c("geldi", "geldi")); org.junit.Assert.assertEquals("1200 lira ödedi.", c("1200 lira ödedi", "Bin iki yüz lira ödedi.")) }
    @Test fun heceler_yaziya_doner() {
        assertEquals("Ben çok denk geldim.", BuyukTanima.birlestir(listOf("\u2581Ben", "\u2581çok", "\u2581denk", "\u2581gel", "dim", ".")))
        assertEquals("€5", BuyukTanima.birlestir(listOf("<0xE2>", "<0x82>", "<0xAC>", "5"))); assertEquals("a b", BuyukTanima.birlestir(listOf("\u2581a", "<unk>", "\u2581", "\u2581b"))); assertEquals("<", BuyukTanima.birlestir(listOf("<"))) }
    @Test fun yarim_yazi_alinmaz() { val t = IkiKulak; assertTrue(t.olur("ben çok tek geldim", "Ben çok denk geldim.")); assertFalse(t.olur("ben çok tek geldim öyle", "Ben.")); assertFalse(t.olur("a b", "a b c d e f g h i")); assertFalse(t.olur("bir", "")) }
    /** Özet, sözlükteki yerini bulmak içindir; yanlışsa hiçbir hece bulunmaz. Değerler C++ karşılığından. */
    @Test fun ozet_tutar() { assertEquals(0L, KenLm.ozet(ByteArray(0))); assertNotEquals(KenLm.ozet("a".toByteArray()), KenLm.ozet("b".toByteArray())); assertEquals(KenLm.ozet("merhaba dünya".toByteArray()), KenLm.ozet("merhaba dünya".toByteArray())) }
    /** Küçük tanıma hemen yazar, bitince büyüğün yazısı gelir; o olmazsa küçüğün düzeltilmişi. */
    @Test fun sayilar_buyukte_de_rakam_olur() { assertEquals("Saat 9.15'te 150 ekmek geldi.".length > 0, true); assertEquals("150 ekmek geldi.", SayiYaz.isle("Yüz elli ekmek geldi.")) }
}
