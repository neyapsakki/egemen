import com.bilgin.egemen.ekran.Kuyruk
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.Config
@RunWith(RobolectricTestRunner::class) @Config(sdk = [35])
class KuyrukTest {
    @Test fun sirada_bekler() { val c = RuntimeEnvironment.getApplication(); Kuyruk.ekle(c, true, "çankırı"); Kuyruk.ekle(c, false, "asenkron motor"); Kuyruk.ekle(c, true, "çankırı"); val l = Kuyruk.liste(c); assertEquals("aynı soru iki kez durmaz", listOf("asenkron motor", "çankırı"), l.map { it.soz }); assertTrue(l[1].haber)
        val s = c.getSystemService(android.app.job.JobScheduler::class.java); val i = s.allPendingJobs.single { it.id == 4031 }; assertEquals(android.app.job.JobInfo.NETWORK_TYPE_ANY, i.networkType); assertTrue("yeniden başlayınca da durur", i.isPersisted)
        assertTrue("üç gün sonra düşer", Kuyruk.liste(c, System.currentTimeMillis() + 4 * 86400_000L).isEmpty()) }
}
