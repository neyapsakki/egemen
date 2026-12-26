import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Canvas
import android.os.Looper
import android.view.View
import com.bilgin.defter.*
import com.bilgin.egemen.ekran.*
import com.bilgin.soz.An
import org.junit.*
import org.junit.runner.RunWith
import org.robolectric.*
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File
import java.time.Duration

/** Ekranların resmini çıkarır (GORUNTU=1 iken; göz denetimi için, sonuç vermez). */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [35], qualifiers = "w392dp-h860dp-xhdpi")
class GorunumTest {
    private val K = File("/tmp/gor").apply { mkdirs() }
    @Before fun once() = Assume.assumeTrue(System.getenv("GORUNTU") != null)
    private fun bekle(ms: Long = 700) = shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(ms))
    private fun cek(a: android.app.Activity, ad: String, boy: Int = 1720) { bekle(); val v = a.window.decorView; v.measure(View.MeasureSpec.makeMeasureSpec(784, View.MeasureSpec.EXACTLY), View.MeasureSpec.makeMeasureSpec(boy, View.MeasureSpec.EXACTLY)); v.layout(0, 0, 784, boy); val b = Bitmap.createBitmap(784, boy, Bitmap.Config.ARGB_8888); v.draw(Canvas(b)); File(K, "$ad.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG, 100, it) } }
    private fun doldur(c: Context) { val d = Defter.al(c); d.writableDatabase.delete("notlar", null, null)
        fun eski(k: String, z: String) { d.writableDatabase.execSQL("UPDATE notlar SET guncelleme = ? WHERE k = ?", arrayOf(z, k)) }
        val g = Defter.simdi().substring(0, 10)
        fun not(b: String, z: String, vararg p: String) = d.yeni(b, p.map { Metin.paragrafOku(it) }).also { eski(it.k, z) }
        not("Alışveriş listesi", "$g 19:42:00", "☑ Süt", "☑ Yumurta", "☐ Domates, biber", "☐ Zeytin", "☐ Peynir"); not("Mehmet Bey 30 ekmek istedi", "$g 16:05:00")
        val u = d.yeni("Fırın bakımı için aldığım notlar", listOf(Paragraf("Usta perşembe sabahı gelecek. Gelmeden önce yapılacaklar aşağıda; malzemeyi biz alıyoruz, işçilik ondan."), Paragraf("Hazırlık", "h"), Paragraf("Fırını akşamdan soğut", "todo", true), Paragraf("Kül çekmecesini boşalt ve arkadaki kapağın vidalarını gevşet", "todo"), Paragraf("Yeni contayı dolaptan çıkar", "todo"), Paragraf(""), Paragraf("Alınacaklar", "h"), Paragraf("Isıya dayanıklı silikon", "li"), Paragraf("İki metre conta", "li"), Paragraf("Geçen sefer taktığımız parça bir yıl dayandı. Aynısından iki tane alalım, biri yedek dursun."))); eski(u.k, "$g 11:20:00"); d.sabitle(u.k, true)
        val x = An.simdi(); not("Yeni ürün fikirleri", An(x.gun - 1, 900).toString() + ":00", "Cevizli çavdar, kepekli simit, pazar günleri küçük boy tava ekmeği."); not("Değirmenle konuşulanlar", An(x.gun - 3, 700).toString() + ":00", "Fiyat ay sonuna kadar sabit.", "Teslim salı ve cuma."); not("Kitaplar", An(x.gun - 40, 700).toString() + ":00", "• Tutunamayanlar", "• Saatleri Ayarlama Enstitüsü")
        for (n in d.liste()) when { n.baslik.startsWith("Alış") -> d.renkle(n.k, 1); n.baslik.startsWith("Yeni ür") -> d.renkle(n.k, 6); n.baslik.startsWith("Değir") -> d.renkle(n.k, 5) }
        d.tabloYaz(null, "Ekmek satışı", com.bilgin.tablo.Kitap().json(), "30 satır, 4 sütun", "somun tava"); Hatirlat.ekle(c, "Ekmek parasını topla", An(x.gun + 2, 600).ms()); Hatirlat.ekle(c, "Un siparişini ver", An(x.gun, 1439).ms()); Hatirlat.ekle(c, "İlacını al", An(x.gun + 1, 9 * 60).ms(), "0,1,2,3,4,5,6"); Hatirlat.ekle(c, "Usta gelecek, fırını akşamdan soğut", An(x.gun + 1, 8 * 60).ms()); Hatirlat.ekle(c, "Kira", An(x.gun + 6, 600).ms(), "ay:1"); Hatirlat.ekle(c, "Yıllık bakım sözleşmesi", An(x.gun + 25, 600).ms()) }
    private fun hepsi(ek: String) { val c = RuntimeEnvironment.getApplication() as Context; doldur(c); Ayar(c).tema = if (ek == "-koyu") 2 else 1; val k = Robolectric.buildActivity(EvActivity::class.java).setup(); val a = k.get(); cek(a, "1-liste$ek"); val d = Defter.al(c); val n = d.bul("fırın bakımı")[0]
        run { val f = Ekler.dosya(c, "res1"); val m = Bitmap.createBitmap(900, 600, Bitmap.Config.ARGB_8888); Canvas(m).drawColor(0xFFB7C9A8.toInt()); f.outputStream().use { m.compress(Bitmap.CompressFormat.JPEG, 80, it) }; val rn = d.yeni("Fiş", listOf(Paragraf("Değirmenden alınan un"))); d.ekKoy(rn.k, listOf(Satir("res1", 0, "dosya", dosyaAd = "Belge.jpg", mime = "image/jpeg"))); k.newIntent(Intent().putExtra("ac", "not").putExtra("k", rn.k)); cek(a, "e-resimli$ek"); Ekler.ac(a, rn.k); cek(a, "e-ekle$ek"); a.sayfaKapat(); d.sil(rn.k) }
        k.newIntent(Intent().putExtra("ac", "not").putExtra("k", n.k)); cek(a, "2-not$ek"); k.newIntent(Intent().putExtra("ac", "notlar")); k.newIntent(Intent().putExtra("ac", "yeni")); cek(a, "3-yeni$ek"); k.newIntent(Intent().putExtra("ac", "notlar")); k.newIntent(Intent().putExtra("ac", "ara").putExtra("k", "ekmek")); cek(a, "4-ara$ek"); k.newIntent(Intent().putExtra("ac", "hatirlat")); cek(a, "5-hatirlat$ek")
        ZamanSayfasi.ac(a, "Yarın sekizde un siparişi"); cek(a, "6-zaman$ek"); a.geri(); run { Hatirlat.bagla(c, "Usta gelecek, fırını akşamdan soğut", n.k); val i = Hatirlat.liste(c).first { it.metin.startsWith("Usta") }; k.newIntent(Intent().putExtra("ac", "hatirlat")); cek(a, "5-hatirlat$ek"); ZamanSayfasi.caldi(a, i); cek(a, "d-caldi$ek"); a.geri(); ZamanSayfasi.ac(a, i.metin, i); cek(a, "d-degis$ek"); a.geri(); val cal = Robolectric.buildActivity(CalActivity::class.java, Intent().putExtra("k", org.json.JSONArray(listOf(org.json.JSONObject().put("metin", i.metin).put("ms", i.ms).put("tekrar", ""))).toString())).setup().get(); cek(cal, "d-tam$ek") }; k.newIntent(Intent().putExtra("ac", "depo")); cek(a, "7-depo$ek")
        k.newIntent(Intent().putExtra("ac", "ara")); cek(a, "x"); (a.window.decorView as android.view.ViewGroup).let { v -> val l = ArrayList<View>(); v.findViewsWithText(l, "Alışveriş listesi", View.FIND_VIEWS_WITH_CONTENT_DESCRIPTION); l.firstOrNull()?.performLongClick() }; cek(a, "a-menu$ek"); a.sayfaKapat()
        (a.window.decorView as android.view.ViewGroup).let { v -> for (m in listOf("Mehmet Bey 30 ekmek istedi", "Alışveriş listesi")) { val l = ArrayList<View>(); v.findViewsWithText(l, m, View.FIND_VIEWS_WITH_CONTENT_DESCRIPTION); l.firstOrNull()?.performClick(); bekle(); v.measure(View.MeasureSpec.makeMeasureSpec(784, View.MeasureSpec.EXACTLY), View.MeasureSpec.makeMeasureSpec(1720, View.MeasureSpec.EXACTLY)); v.layout(0, 0, 784, 1720) } }; cek(a, "a-secim$ek"); a.geri()
        for ((pk, ad) in listOf("com.google.android.gm" to "Gmail", "com.whatsapp" to "WhatsApp", "com.anthropic.claude" to "Claude", "com.openai.chatgpt" to "ChatGPT", "com.google.android.apps.bard" to "Gemini")) shadowOf(c.packageManager).run { val ai = android.content.pm.ApplicationInfo().apply { packageName = pk; nonLocalizedLabel = ad; flags = android.content.pm.ApplicationInfo.FLAG_INSTALLED }; @Suppress("DEPRECATION") for (mi in listOf("application/pdf", "application/vnd.openxmlformats-officedocument.presentationml.presentation", "text/markdown")) addResolveInfoForIntent(Intent(Intent.ACTION_SEND).setType(mi), android.content.pm.ResolveInfo().apply { activityInfo = android.content.pm.ActivityInfo().apply { packageName = pk; name = "$pk.A"; exported = true; applicationInfo = ai } }) }
        for ((i, tr) in listOf(0, 2, 3).withIndex()) { c.getSharedPreferences("cikti", 0).edit().putInt("tur", tr).commit(); CiktiSayfasi.ac(a, listOf(n)); Thread.sleep(1500); cek(a, "c-cikti$i$ek"); a.sayfaKapat() }
        run { val rv = EvAraci.yap(c).apply(c, android.widget.FrameLayout(c)); rv.measure(View.MeasureSpec.makeMeasureSpec(720, View.MeasureSpec.EXACTLY), View.MeasureSpec.makeMeasureSpec(360, View.MeasureSpec.EXACTLY)); rv.layout(0, 0, 720, 360); val b = Bitmap.createBitmap(784, 420, Bitmap.Config.ARGB_8888); val q = Canvas(b); q.drawColor(0xFF7E95A8.toInt()); q.translate(32f, 30f); rv.draw(q); File(K, "b-arac$ek.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG, 100, it) } }
        val y = Robolectric.buildActivity(AyarActivity::class.java).setup().get(); cek(y, "8-ayar$ek", 5200) }
    @Test fun buyukYazi() { RuntimeEnvironment.setFontScale(1.3f); hepsi("-buyuk") }
    @Test fun dugmeler() { val c = RuntimeEnvironment.getApplication() as Context; val cz = Cizer(c); val b = Bitmap.createBitmap(700, 300, Bitmap.Config.ARGB_8888); val k = Canvas(b); k.drawColor(0xFFDDE3E8.toInt())
        listOf(R_.VURGU to 0f, R_.DINLE to .3f, R_.DINLE to .9f, 0xFFC77E12.toInt() to 0f).forEachIndexed { i, (r, s) -> val v = MikDugme(c, cz); v.zemin(r); v.seviye(s); v.layout(0, 0, 130, 130); k.save(); k.translate(20f + i * 160, 60f); v.draw(k); k.restore() }; File(K, "9-dugme.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG, 100, it) } }
    @Test fun acik() = hepsi("")
    @Test @Config(qualifiers = "+night") fun koyu() = hepsi("-koyu")
}
