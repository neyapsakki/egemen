import android.app.AlarmManager
import android.app.NotificationManager
import android.content.Context
import android.content.Intent
import com.bilgin.egemen.ekran.*
import com.bilgin.egemen.ekran.HatirlatMantik.Is
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class) @Config(sdk = [35])
class HatirlatTest {
    private val c: Context get() = RuntimeEnvironment.getApplication(); private val nm get() = shadowOf(c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager); private val am get() = shadowOf(c.getSystemService(Context.ALARM_SERVICE) as AlarmManager)
    private fun koy(vararg l: Is) { c.getSharedPreferences("egemen_hatirlat", 0).edit().putString("liste", JSONArray(l.map { JSONObject().put("id", it.id).put("metin", it.metin).put("ms", it.ms).put("tekrar", it.tekrar) }).toString()).commit(); Hatirlat.kur(c) }
    /** Çalan hatırlatmanın bildirimindeki düğme (ses ve bildirim CalServisi'nindir). */
    private fun bas(d: Int) { shadowOf(Hatirlat.calanBildirim(c, Hatirlat.ekranda(c).last()).actions[d].actionIntent).savedIntent.let { HatirlatAlici().onReceive(c, it) } }
    private fun kaldir() = Hatirlat.basildi(c, Hatirlat.ekranda(c).last(), Hatirlat.TAMAM)
    /** Servis bu hatırlatma için başlatıldı mı. */
    private fun caldi(m: String): Boolean { val i = shadowOf(c as android.app.Application).nextStartedService ?: return false; return i.component?.className?.endsWith("CalServisi") == true && m in (i.getStringExtra("k") ?: "") }
    @Test fun internetsiz_calar_siradaki_kurulur() {
        val s = System.currentTimeMillis(); koy(Is(1, "Claude'u sıfırlamayı", s - 1000, "saat başı (08:00–22:00)"), Is(1, "Claude'u sıfırlamayı", s + 3600_000, "saat başı (08:00–22:00)"), Is(2, "Un al", s + 7200_000))
        Hatirlat.cal(c); assertTrue("ses servisi başladı", caldi("sıfırla")); assertEquals(1, Hatirlat.ekranda(c).size); val n = Hatirlat.calanBildirim(c, Hatirlat.ekranda(c)[0]); assertTrue(n.extras.getString("android.title")!!.contains("sıfırla")); assertEquals(listOf("Tamam", "10 dakika sonra", "Bugünlük yeter"), n.actions.map { it.title.toString() })
        val k = (c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager).getNotificationChannel(n.channelId); assertFalse("titreşim yok", k.shouldVibrate()); assertNull("bildirimin kendi sesi yok, ses servisten", k.sound)
        assertTrue("susturulmazsa bir dakikalık zilden 3 dk sonra yine", am.peekNextScheduledAlarm()!!.triggerAtMs - s in 230_000..250_000); kaldir(); assertEquals(0, Hatirlat.ekranda(c).size); assertTrue("sonraki saat başı", am.peekNextScheduledAlarm()!!.triggerAtMs - s in 3590_000..3610_000)
        assertTrue("Tamam sunucuya söylenmek için sırada", c.getSharedPreferences("egemen_hatirlat", 0).getString("kuyruk", "")!!.contains("tamam"))
    }
    @org.junit.Before fun sabahKapali() { Ayar(c).sabah = -1 }
    @Test fun ertele_ve_bugunluk_yeter() {
        val s = System.currentTimeMillis(); koy(Is(1, "su", s - 500, "saat başı (08:00–22:00)"), Is(1, "su", s + 1000_000, "saat başı (08:00–22:00)")); Hatirlat.cal(c); bas(1); assertEquals("ertelenince ekrandan gider", 0, Hatirlat.ekranda(c).size); assertTrue("10 dk ertele", am.peekNextScheduledAlarm()!!.triggerAtMs - s in 595_000..605_000)
        koy(Is(1, "su", s - 400, "saat başı (08:00–22:00)"), Is(1, "su", s + 60_000, "saat başı (08:00–22:00)"), Is(1, "su", s + 30L * 3600_000, "saat başı (08:00–22:00)")); Hatirlat.cal(c); bas(2); assertTrue("yarınki durur", am.peekNextScheduledAlarm()!!.triggerAtMs - s > 20L * 3600_000)
    }
    @Test fun telefon_kapaliyken_gecen_acilinca_soylenir_ayni_sey_iki_kez_calmaz() {
        val s = System.currentTimeMillis(); koy(Is(1, "ilaç", s - 3600_000), Is(2, "çok eski", s - 20L * 3600_000)); HatirlatAlici().onReceive(c, Intent(Intent.ACTION_BOOT_COMPLETED)); assertEquals(1, nm.allNotifications.size); assertTrue(nm.allNotifications[0].extras.getString("android.text")!!.contains("kapalıyken")); assertFalse("geç kalan sesle çalmaz", caldi("ilaç")); kaldir(); Hatirlat.cal(c); assertEquals(0, nm.allNotifications.size)
    }
    /** Gece yeniden başlayan telefon: kilit açılmadan çalar, ertelenir; açılınca kayıt eksiksiz sürer. */
    @Test fun kilit_acilmadan_da_calar() { val um = shadowOf(c.getSystemService(Context.USER_SERVICE) as android.os.UserManager); val yeniSurec = { Hatirlat::class.java.getDeclaredField("aynaBakildi").apply { isAccessible = true }.setBoolean(null, false) }; val s = System.currentTimeMillis(); val asil = c.getSharedPreferences("egemen_hatirlat", 0)
        koy(Is(0, "Fırını yak", s + 300), Is(0, "Un al", s + 7200_000)); um.setUserUnlocked(false); yeniSurec(); Thread.sleep(400); HatirlatAlici().onReceive(c, Intent(Intent.ACTION_LOCKED_BOOT_COMPLETED)); assertTrue("kilitliyken çaldı", caldi("Fırını yak")); assertTrue("asıl kayda dokunulmadı", asil.getString("liste", "")!!.contains("Fırını yak"))
        bas(1); assertEquals("ertelenince ekrandan gitti", 0, Hatirlat.ekranda(c).size); um.setUserUnlocked(true); HatirlatAlici().onReceive(c, Intent(Intent.ACTION_BOOT_COMPLETED)); val l = Hatirlat.liste(c); assertEquals(listOf("Fırını yak", "Un al"), l.map { it.metin }); assertTrue("10 dakika sonraya", l[0].ms - s in 590_000..620_000); assertFalse("açılınca bir daha çalmadı", caldi("Fırını yak"))
        yeniSurec(); assertEquals("ikinci kez aktarılmaz", 2, Hatirlat.liste(c).size) }
    @Test fun uc_kez_calar_susar() { val s = System.currentTimeMillis(); koy(Is(1, "a", s - 100)); Hatirlat.cal(c); assertTrue(caldi("a")); assertNotNull(am.peekNextScheduledAlarm()) }
    @Test fun susturunca_ekranda_kalir_carpiyla_gider() { val s = System.currentTimeMillis(); koy(Is(0, "Fırına git", s - 100)); Hatirlat.cal(c); assertTrue(caldi("Fırına git")); bas(0); assertEquals("susturulan ekranda durur", listOf("Fırına git"), Hatirlat.ekranda(c).map { it.metin }); assertTrue("ilk Tamam'dan 3 dk sonra bir daha", am.peekNextScheduledAlarm()!!.triggerAtMs - s in 175_000..190_000); Hatirlat.cal(c); assertFalse("vakti gelmeden çalmaz", caldi("Fırına git")); kaldir(); assertNull("çarpı tamamen kaldırır", am.peekNextScheduledAlarm()); assertTrue(Hatirlat.ekranda(c).isEmpty()) }
    private fun geriAl(dk: Int) { val q = c.getSharedPreferences("egemen_hatirlat", 0); val o = JSONObject(q.getString("bekleyen", "{}")!!); for (k in o.keys().asSequence().toList()) { val a = o.getJSONArray(k); o.put(k, JSONArray().put(a.getLong(0) - dk * 60_000L).put(a.getInt(1))) }; q.edit().putString("bekleyen", o.toString()).commit() }
    /** İlk «Tamam» susturur, 3 dakika sonra yine çalar; ikinci «Tamam» tamamen kapatır. */
    @Test fun ikinci_tamam_kapatir() { val s = System.currentTimeMillis(); koy(Is(0, "Kalk", s - 100)); Hatirlat.cal(c); assertTrue(caldi("Kalk")); assertEquals("Tamam", Hatirlat.calanBildirim(c, Hatirlat.ekranda(c)[0]).actions[0].title); bas(0); assertTrue(Hatirlat.birinci(c, "Kalk")); geriAl(3); Hatirlat.cal(c); assertTrue("bir daha çaldı", caldi("Kalk")); assertEquals("Tamam, kapat", Hatirlat.calanBildirim(c, Hatirlat.ekranda(c)[0]).actions[0].title); bas(0); assertTrue("kart gitti", Hatirlat.ekranda(c).isEmpty()); assertFalse(Hatirlat.birinci(c, "Kalk")); assertNull("bir daha çalmaz", am.peekNextScheduledAlarm())
        AlarmSes.ikiTamam(c, false); koy(Is(0, "Kalk2", s - 100)); Hatirlat.cal(c); assertTrue(caldi("Kalk2")); bas(0); assertNull("ayar kapalıysa ilk basış yeter", am.peekNextScheduledAlarm()); AlarmSes.ikiTamam(c, true); kaldir() }
    /** Sessiz hatırlatma: ilk «Tamam»da kart gider, 3 dakika sonra bir kez daha çıkar; ikincide biter. */
    @Test fun sessiz_de_bir_kez_daha_cikar() { val s = System.currentTimeMillis(); Hatirlat.sessiz(c, "su iç", true); koy(Is(0, "su iç", s - 100)); Hatirlat.cal(c); assertEquals(1, Hatirlat.ekranda(c).size); assertNull("basılmadıkça ses de tekrar da yok", am.peekNextScheduledAlarm()); assertEquals("Tamam", nm.allNotifications.last().actions[0].title); Hatirlat.sustur(c, Hatirlat.ekranda(c)[0]); assertEquals("ekrandan gitti", 0, Hatirlat.ekranda(c).size); assertTrue(am.peekNextScheduledAlarm()!!.triggerAtMs - s in 175_000..190_000); geriAl(3); Hatirlat.cal(c); assertFalse("ses yok", caldi("su iç")); assertEquals("bir daha çıktı", 1, Hatirlat.ekranda(c).size); assertNull("kendiliğinden yinelemez", am.peekNextScheduledAlarm()); assertEquals("Tamam, kapat", nm.allNotifications.last().actions[0].title); Hatirlat.sustur(c, Hatirlat.ekranda(c)[0]); assertTrue(Hatirlat.ekranda(c).isEmpty()); assertNull(am.peekNextScheduledAlarm()) }
    @Test fun on_kez_cevapsiz_susar_ve_yazar() { val s = System.currentTimeMillis(); val i = Is(0, "Uyan", s - 100); koy(i); Hatirlat.cal(c); assertTrue(caldi("Uyan")); for (n in 2..10) { Hatirlat.sesBitti(c, i.anahtar); assertFalse(Hatirlat.cevapsiz(c, "Uyan")); geriAl(4); Hatirlat.cal(c); assertTrue("$n. kez çaldı", caldi("Uyan")) }; Hatirlat.sesBitti(c, i.anahtar); assertTrue("cevap verilmedi yazar", Hatirlat.cevapsiz(c, "Uyan")); assertEquals("ekranda durur", 1, Hatirlat.ekranda(c).size); assertNull("artık çalmaz", am.peekNextScheduledAlarm()); geriAl(9); Hatirlat.cal(c); assertFalse(caldi("Uyan")); kaldir(); assertFalse(Hatirlat.cevapsiz(c, "Uyan")) }
    @Test fun sessiz_yalniz_yazi_alarm_hep_sesli() { val s = System.currentTimeMillis(); Hatirlat.sessiz(c, "su iç", true); Hatirlat.sessiz(c, "uyan", true); Hatirlat.alarm(c, "uyan", true); koy(Is(0, "su iç", s - 100)); Hatirlat.cal(c); assertFalse("sessiz hatırlatma ses çıkarmaz", caldi("su iç")); assertEquals("ekranda yine görünür", 1, Hatirlat.ekranda(c).size); assertFalse("alarm sessiz olmaz", Hatirlat.sessizMi(c, "uyan")); koy(Is(0, "uyan", s - 50)); Hatirlat.cal(c); assertTrue(caldi("uyan")) }
    @Test fun sik_saatler() { for (d in listOf(420, 420, 420, 545, 545, 600)) Hatirlat.saatSay(c, d); assertEquals(listOf(420, 545), Hatirlat.sikSaatler(c)) }
    @Test fun sabah_ozeti() { val s = com.bilgin.soz.An.simdi(); koy(Is(1, "ilaç", com.bilgin.soz.An(s.gun, 1439).ms()), Is(2, "yarınki", com.bilgin.soz.An(s.gun + 1, 600).ms())); val d = com.bilgin.defter.Defter.al(c); d.writableDatabase.delete("notlar", null, null); assertEquals("Bugün 1 hatırlatma" to "23:59  ilaç", Sabah.ozet(c)); d.yeni("Liste", listOf(com.bilgin.defter.Paragraf("un al", "todo"), com.bilgin.defter.Paragraf("bitti", "todo", true))); val o = Sabah.ozet(c)!!; assertEquals("Bugün 1 hatırlatma, 1 yapılacak", o.first); assertTrue(o.second.endsWith("☐  un al")); koy(); d.writableDatabase.delete("notlar", null, null); assertNull("söyleyecek şey yoksa susar", Sabah.ozet(c))
        Ayar(c).sabah = 480; Sabah.kur(c); val z = com.bilgin.soz.An.ms(am.peekNextScheduledAlarm()!!.triggerAtMs); assertEquals(480, z.dk) }
    @Test fun bos_ve_bozuk_kayit_cokertmez() { c.getSharedPreferences("egemen_hatirlat", 0).edit().putString("liste", "{bozuk").putString("bekleyen", "x").putString("kuyruk", "y").commit(); Hatirlat.cal(c); Hatirlat.dene(c); assertNotNull(am.peekNextScheduledAlarm()) }
}
