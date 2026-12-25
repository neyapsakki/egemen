import com.bilgin.egemen.ekran.OtoKural as K
import org.junit.Assert.*
import org.junit.Test

class OtoKuralTest {
    private val s = 1_800_000_000_000L; private val iyi = K.Durum(true, true, true, true, false, false, 60, false, null, 0)
    @Test fun uygunken_kurar() { assertTrue(K.simdiMi(iyi, s)); assertTrue("şarjda pil az olabilir", K.simdiMi(iyi.copy(pil = 10, sarjda = true), s)); assertTrue(K.simdiMi(iyi.copy(siradakiAlarm = s + 3600_000), s)) }
    @Test fun kullanirken_kesmez() { for (d in listOf(iyi.copy(acik = false), iyi.copy(izin = false), iyi.copy(ekranKapali = false), iyi.copy(sinirsizAg = false), iyi.copy(panelAcik = true), iyi.copy(gorusmede = true), iyi.copy(pil = 20), iyi.copy(siradakiAlarm = s + 600_000), iyi.copy(sonDeneme = s - 60_000))) assertFalse(d.toString(), K.simdiMi(d, s)) }
}
