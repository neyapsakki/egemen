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
    private fun bas(i: Int, d: Int) { shadowOf(nm.allNotifications[i].actions[d].actionIntent).savedIntent.let { HatirlatAlici().onReceive(c, it) } }
    @Test fun internetsiz_calar_siradaki_kurulur() {
        val s = System.currentTimeMillis(); koy(Is(1, "Claude'u sıfırlamayı", s - 1000, "saat başı (08:00–22:00)"), Is(1, "Claude'u sıfırlamayı", s + 3600_000, "saat başı (08:00–22:00)"), Is(2, "Un al", s + 7200_000))
        Hatirlat.cal(c); assertEquals(1, nm.allNotifications.size); val n = nm.allNotifications[0]; assertTrue(n.extras.getString("android.title")!!.contains("sıfırla")); assertEquals(3, n.actions.size)
        val k = (c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager).getNotificationChannel("egemen_hatirlatma"); assertFalse("titreşim yok", k.shouldVibrate()); assertNotNull(k.sound); assertEquals(4, k.audioAttributes.usage)
        assertTrue("basılmazsa 5 dk sonra yine", am.peekNextScheduledAlarm()!!.triggerAtMs - s in 290_000..310_000); bas(0, 0); assertEquals(0, nm.allNotifications.size); assertTrue("sonraki saat başı", am.peekNextScheduledAlarm()!!.triggerAtMs - s in 3590_000..3610_000)
        assertTrue("Tamam sunucuya söylenmek için sırada", c.getSharedPreferences("egemen_hatirlat", 0).getString("kuyruk", "")!!.contains("tamam"))
    }
    @org.junit.Before fun sabahKapali() { Ayar(c).sabah = -1 }
    @Test fun ertele_ve_bugunluk_yeter() {
        val s = System.currentTimeMillis(); koy(Is(1, "su", s - 500, "saat başı (08:00–22:00)"), Is(1, "su", s + 1000_000, "saat başı (08:00–22:00)")); Hatirlat.cal(c); bas(0, 1); assertTrue("10 dk ertele", am.peekNextScheduledAlarm()!!.triggerAtMs - s in 595_000..605_000)
        koy(Is(1, "su", s - 400, "saat başı (08:00–22:00)"), Is(1, "su", s + 60_000, "saat başı (08:00–22:00)"), Is(1, "su", s + 30L * 3600_000, "saat başı (08:00–22:00)")); Hatirlat.cal(c); bas(0, 2); assertTrue("yarınki durur", am.peekNextScheduledAlarm()!!.triggerAtMs - s > 20L * 3600_000)
    }
    @Test fun telefon_kapaliyken_gecen_acilinca_soylenir_ayni_sey_iki_kez_calmaz() {
        val s = System.currentTimeMillis(); koy(Is(1, "ilaç", s - 3600_000), Is(2, "çok eski", s - 20L * 3600_000)); HatirlatAlici().onReceive(c, Intent(Intent.ACTION_BOOT_COMPLETED)); assertEquals(1, nm.allNotifications.size); assertTrue(nm.allNotifications[0].extras.getString("android.text")!!.contains("kapalıyken")); bas(0, 0); Hatirlat.cal(c); assertEquals(0, nm.allNotifications.size)
    }
    /** Gece yeniden başlayan telefon: kilit açılmadan çalar, ertelenir; açılınca kayıt eksiksiz sürer. */
    @Test fun kilit_acilmadan_da_calar() { val um = shadowOf(c.getSystemService(Context.USER_SERVICE) as android.os.UserManager); val yeniSurec = { Hatirlat::class.java.getDeclaredField("aynaBakildi").apply { isAccessible = true }.setBoolean(null, false) }; val s = System.currentTimeMillis(); val asil = c.getSharedPreferences("egemen_hatirlat", 0)
        koy(Is(0, "Fırını yak", s + 300), Is(0, "Un al", s + 7200_000)); um.setUserUnlocked(false); yeniSurec(); Thread.sleep(400); HatirlatAlici().onReceive(c, Intent(Intent.ACTION_LOCKED_BOOT_COMPLETED)); assertEquals("kilitliyken çaldı", 1, nm.allNotifications.size); assertTrue("asıl kayda dokunulmadı", asil.getString("liste", "")!!.contains("Fırını yak"))
        bas(0, 1); assertEquals("ertelenince bildirim gitti", 0, nm.allNotifications.size); um.setUserUnlocked(true); HatirlatAlici().onReceive(c, Intent(Intent.ACTION_BOOT_COMPLETED)); val l = Hatirlat.liste(c); assertEquals(listOf("Fırını yak", "Un al"), l.map { it.metin }); assertTrue("10 dakika sonraya", l[0].ms - s in 590_000..620_000); assertEquals("açılınca bir daha çalmadı", 0, nm.allNotifications.size)
        yeniSurec(); assertEquals("ikinci kez aktarılmaz", 2, Hatirlat.liste(c).size) }
    @Test fun uc_kez_calar_susar() { val s = System.currentTimeMillis(); koy(Is(1, "a", s - 100)); Hatirlat.cal(c); assertEquals(1, nm.allNotifications.size); assertNotNull(am.peekNextScheduledAlarm()) }
    @Test fun sabah_ozeti() { val s = com.bilgin.soz.An.simdi(); koy(Is(1, "ilaç", com.bilgin.soz.An(s.gun, 1439).ms()), Is(2, "yarınki", com.bilgin.soz.An(s.gun + 1, 600).ms())); val d = com.bilgin.defter.Defter.al(c); d.writableDatabase.delete("notlar", null, null); assertEquals("Bugün 1 hatırlatma" to "23:59  ilaç", Sabah.ozet(c)); d.yeni("Liste", listOf(com.bilgin.defter.Paragraf("un al", "todo"), com.bilgin.defter.Paragraf("bitti", "todo", true))); val o = Sabah.ozet(c)!!; assertEquals("Bugün 1 hatırlatma, 1 yapılacak", o.first); assertTrue(o.second.endsWith("☐  un al")); koy(); d.writableDatabase.delete("notlar", null, null); assertNull("söyleyecek şey yoksa susar", Sabah.ozet(c))
        Ayar(c).sabah = 480; Sabah.kur(c); val z = com.bilgin.soz.An.ms(am.peekNextScheduledAlarm()!!.triggerAtMs); assertEquals(480, z.dk) }
    @Test fun bos_ve_bozuk_kayit_cokertmez() { c.getSharedPreferences("egemen_hatirlat", 0).edit().putString("liste", "{bozuk").putString("bekleyen", "x").putString("kuyruk", "y").commit(); Hatirlat.cal(c); Hatirlat.dene(c); assertNotNull(am.peekNextScheduledAlarm()) }
}
