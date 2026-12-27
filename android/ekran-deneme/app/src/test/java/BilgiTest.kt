import com.bilgin.egemen.ekran.Bilgi
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
@RunWith(RobolectricTestRunner::class) @Config(sdk = [35])
class BilgiTest {
    @Test fun haber() { fun i(b: String, k: String) = "<item><title>$b - $k</title><link>https://news.google.com/rss/articles/x</link><pubDate>Sat, 26 Dec 2026 20:00:00 GMT</pubDate><source url=\"https://x\">$k</source></item>"
        val l = Bilgi.haberCoz(("<?xml version=\"1.0\" encoding=\"UTF-8\"?><rss><channel><title>Google Haberler</title>" + i("Asgari ücret zammı açıklandı &amp; işte rakam", "Örnek Gazete") + i("Asgari ücret zammı açıklandı işte yeni rakam", "Başka Gazete") + i("Çankırı'da kar yağışı ulaşımı durdurdu", "Yerel") + "</channel></rss>").byteInputStream()); assertEquals(listOf("Asgari ücret zammı açıklandı & işte rakam", "Çankırı'da kar yağışı ulaşımı durdurdu"), l.map { it.baslik }); assertEquals("Örnek Gazete", l[0].kaynak); assertTrue(l[0].an > 0) }
    @Test fun yedek_kaynagin_bicimi() { val l = Bilgi.haberCoz("<rss><channel><title>x</title><item><title>Çankırı'da kar kalınlığı arttı</title><link>http://www.bing.com/news/apiclick.aspx?a=1</link><pubDate>Sat, 26 Dec 2026 20:00:00 GMT</pubDate><News:Source>Yerel Gazete</News:Source></item></channel></rss>".byteInputStream()); assertEquals(1, l.size); assertEquals("Yerel Gazete", l[0].kaynak) }
    @Test fun ozet() { val m = "{\"query\":{\"pages\":[{\"title\":\"Pil\",\"index\":2,\"extract\":\"Pil, kimyasal enerjiyi elektrik enerjisine çeviren aygıttır ve çok kullanılır.\",\"fullurl\":\"https://tr.wikipedia.org/wiki/Pil\"},{\"title\":\"Lityum iyon pil\",\"index\":1,\"extract\":\"Lityum iyon pil (İngilizce: lithium-ion battery), şarj edilebilir bir pil türüdür. Telefonlarda kullanılır.\",\"fullurl\":\"https://tr.wikipedia.org/wiki/L\"}]}}"
        assertEquals("Lityum iyon pil, şarj edilebilir bir pil türüdür. Telefonlarda kullanılır.", Bilgi.ozetCoz(m, "lityum pil")!!.yazi); assertEquals("Pil", Bilgi.ozetCoz(m, "pil")!!.ad.takeLast(3).replaceFirstChar { it.uppercase() }); assertNull("alakasız sayfa gösterilmez", Bilgi.ozetCoz(m, "hamur mayası")) }
}
