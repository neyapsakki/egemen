import com.bilgin.defter.*
import org.junit.*
import org.junit.Assert.*
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.Config
@RunWith(RobolectricTestRunner::class) @Config(sdk = [35])
class KilitTest {
    private val c = RuntimeEnvironment.getApplication(); private val d get() = Defter.al(c)
    @After fun sil() { d.liste().forEach { d.sil(it.k) }; Kilit.unut() }
    @Test fun kilitli_not_her_yerde_gizli() { val n = d.yeni("Banka işleri", listOf(Paragraf("faiz oranı yüzde kırk"), Paragraf("dosyayı götür", "todo"))); d.yeni("Banka listesi", listOf(Paragraf("faiz sor"))); assertEquals(2, d.basliklar("faiz").size)
        Kilit.koy(c, n.k, true); assertTrue(Kilit.gizli(c, n.k)); assertEquals("içindeki söz aranınca çıkmaz", 1, d.basliklar("faiz").size); assertEquals("adıyla bulunur", 2, d.basliklar("banka").size); assertEquals("listede durur", 2, d.basliklar().size)
        assertFalse("sabah özetine girmez", d.liste().any { it.k == n.k }); assertFalse("söylenince bulunmaz", d.bul("banka işleri").any { it.k == n.k }); assertEquals("yazısı durur", "faiz oranı yüzde kırk", d.al(n.k)!!.satirlar[0].metin)
        Kilit.ac(n.k); assertEquals(2, d.basliklar("faiz").size); assertTrue(Kilit.kapat()); assertEquals(1, d.basliklar("faiz").size); Kilit.unut(); assertTrue("yeniden açılınca da kilitli", Kilit.gizli(c, n.k)) }
    @Test fun copten_gelince_yine_kilitli() { val n = d.yeni("Özel", listOf(Paragraf("içi"))); Kilit.koy(c, n.k, true); d.sil(n.k); val x = d.cop().first { it.k == n.k }; val y = d.coptenAl(x.no)!!; assertTrue(Kilit.gizli(c, y.k)); Kilit.koy(c, y.k, false); assertFalse(Kilit.kilitli(c, y.k)) }
    @Test fun kendiliginden_konan_ad_da_gizli() { val n = d.yeni("çok gizli sözler", listOf(Paragraf("çok gizli sözler ve devamı"))); Kilit.koy(c, n.k, true); assertEquals("", Kilit.adi(n)); assertEquals(0, d.basliklar("gizli").size); val m = d.yeni("Banka", listOf(Paragraf("faiz"))); assertEquals("Banka", Kilit.adi(m)) }
    @Test fun acik_isler_tek_yerde() { val n = d.yeni("Alışveriş", listOf(Paragraf("Süt", "todo"), Paragraf("Yumurta", "todo", true), Paragraf("Un", "todo"), Paragraf("düz yazı"))); val m = d.yeni("Gizli", listOf(Paragraf("saklı iş", "todo"))); d.yeni("Boş", listOf(Paragraf("iş yok"))); Kilit.koy(c, m.k, true)
        val a = d.acikIsler(); assertEquals(listOf("Alışveriş"), a.map { it.ad }); assertEquals(listOf(0 to "Süt", 2 to "Un"), a[0].isler); assertTrue(d.isaretle(n.k, 2, "Un", true)); assertEquals(listOf("Süt"), d.acikIsler()[0].isler.map { it.second }); assertTrue(d.isaretle(n.k, 2, "Un", false)); assertEquals(2, d.acikIsler()[0].isler.size)
        d.kaydet(n.k, "Alışveriş", listOf(Paragraf("Peynir", "todo"), Paragraf("Süt", "todo"))); assertTrue("yeri değişen satır yazısından bulunur", d.isaretle(n.k, 0, "Süt", true)); assertEquals(listOf("Peynir"), d.acikIsler()[0].isler.map { it.second }); assertFalse("silinmiş işe dokunulmaz", d.isaretle(n.k, 2, "Un", true)) }
}
