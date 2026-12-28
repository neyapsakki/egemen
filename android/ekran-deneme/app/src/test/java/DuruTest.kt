import com.bilgin.yaz.Duru
import org.junit.Assert.assertEquals
import org.junit.Test
class DuruTest {
    private fun d(m: String, b: String) = assertEquals(b, Duru.yaz(m)); private fun ayni(vararg m: String) = m.forEach { d(it, it) }
    @Test fun sesler_yazilmaz() { d("Iıı yarın geliyorum.", "Yarın geliyorum."); d("Yarın ııı sabah geliyorum.", "Yarın sabah geliyorum."); d("Yarın hmm, sabah.", "Yarın sabah."); d("Eee, ne diyordum?", "Ne diyordum?"); d("Geliyorum ııı.", "Geliyorum.") }
    @Test fun soylenmemis_soz_atilir() { fun h(s: String, t: String) = Duru.hayalet(s, t)
        assertEquals("Yarın geliyorum.", h("Yarın geliyorum. Altyazı M.K.", "Yarın geliyorum.")); assertEquals("Yarın geliyorum.", h("Yarın geliyorum. İzlediğiniz için teşekkür ederim.", "Yarın geliyorum.")); assertEquals("", h("Altyazı M.K.", "")); assertEquals("Beni dinlediğiniz için teşekkür ederim.", h("Beni dinlediğiniz için teşekkür ederim.", "Beni dinlediğiniz için teşekkür ederim.")); assertEquals("Altyazı ekle.", h("Altyazı ekle.", "Altyazı ekle.")); assertEquals("Teşekkür ederim.", h("Teşekkür ederim.", "Teşekkür ederim.")) }
    @Test fun takilma_yazilmaz() { d("Ben ben yarın geliyorum.", "Ben yarın geliyorum."); d("Bunu da bunu da ekle.", "Bunu da ekle."); d("Ama ama, ben bunu bunu istemedim.", "Ama, ben bunu istemedim."); d("Ve ve ve sonra gittik.", "Ve sonra gittik.") }
    @Test fun ikileme_ve_dogru_soz_durur() { ayni("Ben genelde İ kullanıyorum.", "i harfi", "Yavaş yavaş gel.", "Bir bir say.", "Çok çok teşekkür ederim.", "Koş koş yetişirsin.", "O gün bugün.", "Aa, sen misin?", "Noktasız ı harfi.", "Küçük ı yaz.", "Evet. Ben. Ben geldim.", "Ben de geldim, ben de gördüm.", "Ee ne oldu?", "", "Hmm", "3 e 5", "Güzel güzel konuş.", "Sen, sensin.", "Bu bunun aynısı.") }
}
