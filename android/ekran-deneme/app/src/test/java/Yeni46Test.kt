import com.bilgin.yaz.Adlar
import com.bilgin.yaz.IkiKulak
import org.junit.Assert.*
import org.junit.Test
import java.io.File

class Yeni46Test {
    private val v = File("../../egemen-ekran/src/main/assets"); private val x = Adlar(File(v, "egemen-adlar.txt").inputStream(), File(v, "egemen-sozluk.bin").inputStream())
    @Test fun `ikinci kulak yalniz yabanci adi duzeltir`() {
        for ((a, b, s) in listOf(Triple("Flop cod nedir diye bak.", "claude code nedir diye bak", "Claude Code nedir diye bak."), Triple("Bugün bu rusli için sipariş verdik.", "bugün bruce lee için sipariş verdik", "Bugün Bruce Lee için sipariş verdik."),
            Triple("Yarın un gelecek, 3 çuval al.", "yarın onun gelecek üç çuval al", "Yarın un gelecek, 3 çuval al."), Triple("Pilim ne kadar?", "film ne kadar", "Pilim ne kadar?"), Triple("Gemini'yi aç.", "gemini'yi aç", "Gemini'yi aç."), Triple("Cenini'ye sor", "gemini'ye sor", "Gemini'ye sor"),
            Triple("Saat 17.00'de gel", "saat on yedi de android gel", "Saat 17.00'de gel"), Triple("Ahmet'i aramayı onda hatırlat.", "ahmeti aramayı honda hatırlat", "Ahmet'i aramayı onda hatırlat."), Triple("Gingrih, Teksaz valisi geldi", "gingrrigh texas valisi geldi", "Gingrih, Texas valisi geldi"), Triple("Ekmek al", "", "Ekmek al"), Triple("", "gemini", ""))) assertEquals(s, IkiKulak.birles(a, b, x)) }
    @Test fun `ad var mi`() { assertTrue(x.adVar(listOf("Gemini'yi"))); assertTrue(x.adVar(listOf("Claude", "Code."))); assertFalse(x.adVar(listOf("ekmek", "al"))) }
}
