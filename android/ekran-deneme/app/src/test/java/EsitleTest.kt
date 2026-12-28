import android.app.job.JobScheduler
import android.content.Context
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.os.Looper
import com.bilgin.defter.Esitleme
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.*
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config

/** Depo'ya ulaşılamayınca yeniden deneme aralığı büyür; ardı arkası kesilmeyen deneme olmaz. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35])
class EsitleTest {
    @Test fun ulasilamayinca_ara_acilir() { val c = RuntimeEnvironment.getApplication() as Context; val f = Esitleme::class.java.getDeclaredMethod("yeniden", Context::class.java).apply { isAccessible = true }; Esitleme::class.java.getDeclaredField("olmadi").apply { isAccessible = true }.setInt(Esitleme, 0); val s = c.getSystemService(Context.JOB_SCHEDULER_SERVICE) as JobScheduler
        val l = (1..8).map { f.invoke(Esitleme, c); s.allPendingJobs.single { it.id == 4026 }.minLatencyMillis / 1000 }; assertEquals(listOf(30L, 60L, 120L, 300L, 900L, 1800L, 1800L, 1800L), l) }
}
