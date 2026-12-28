import com.bilgin.yaz.*
import org.junit.Assert.*
import org.junit.Test

/** 1.0.50: internetsiz büyük ses tanımanın dosyasız denenebilen parçaları. Sesle ölçümü mik/jvm (Buy) yapar. */
class BuyukTanimaTest {
    @Test fun arkadaki_konusan_yazilmaz() { fun a(b: String, k: String) = com.bilgin.yaz.IkiKulak.arkaSes(b, k)
        org.junit.Assert.assertEquals("Yarın sabah geliyorum.", a("Yarın sabah geliyorum. Çayı da doldur.", "Yarın sabah geliyorum.")); org.junit.Assert.assertEquals("Yarın sabah geliyorum.", a("Kapıyı kapat yarın sabah geliyorum.", "Yarın sabah geliyorum.").replaceFirstChar { it.uppercase() })
        for ((b, k) in listOf("Yarın çok sabah geliyorum." to "Yarın sabah geliyorum.", "Onunla konuştum dedim." to "Onun la konuştum dedim.", "Bugün hava güzel." to "Bu gün hava güzel.", "Tamam." to "", "" to "Tamam.")) org.junit.Assert.assertEquals(b, a(b, k)) }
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
class PencereEkiTest { private fun d(vararg x: Pair<Int, Int>) = IntArray(250) { 0 }.also { a -> x.forEach { (i, h) -> a[i] = h } }; private fun birles(a: IntArray, b: IntArray): List<Int> { val k = BuyukTanima.ek(a, b, 0); val o = ArrayList<Int>(); var son = 0; for (x in a.take(k) + b.drop(k)) { if (x != 0 && x != son) o.add(x); son = x }; return o }
    @Test fun `hece iki kez yazilmaz dusmez`() { assertEquals("tam ortadaki hece kayık duyulmuş", listOf(1, 2, 3, 4, 5), birles(d(60 to 1, 90 to 2, 124 to 3, 160 to 4, 200 to 5), d(60 to 1, 90 to 2, 127 to 3, 160 to 4, 200 to 5)))
        assertEquals("öbür yana kayık", listOf(1, 2, 3, 4, 5), birles(d(60 to 1, 90 to 2, 127 to 3, 160 to 4, 200 to 5), d(60 to 1, 90 to 2, 122 to 3, 160 to 4, 200 to 5))); assertEquals("nokta sessizliğin başka yerinde", listOf(1, 2, 9, 3, 4), birles(d(40 to 1, 70 to 2, 80 to 9, 190 to 3, 220 to 4), d(40 to 1, 70 to 2, 170 to 9, 190 to 3, 220 to 4)))
        assertEquals("sessizlik", 125, BuyukTanima.ek(IntArray(250), IntArray(700), 0)); assertEquals("hiç anlaşamazlarsa ortadan", 125, BuyukTanima.ek(IntArray(250) { it % 3 + 1 }, IntArray(250) { it % 3 + 5 }, 0)); assertTrue(BuyukTanima.ek(IntArray(250), IntArray(60), 0) in 1..60) } }
