package com.bilgin.yaz

import com.bilgin.yaz.OturumKabulTest.K
import org.junit.Assert.*
import org.junit.Test

/** Konuşarak yazılan mesaj gönderilince (kutu boşalınca) aynı söz kutuya yeniden yazılmaz. */
class OturumGonderTest {
    private fun dinle(on: String = "") = K(on).also { it.o.dugme(); it.o.hazir(); it.o.canli("ekmekler hazır", ""); it.o.bak() }
    private fun bitti(k: K) { assertEquals("kutu boş kalır", "", k.alan.yazi); assertEquals("dinleme biter", Oturum.Durum.BOS, k.o.durum); assertFalse(k.mik.acik); assertTrue(k.bag.kapandi); assertEquals("uyarı çıkmaz", 0, k.geri.uyari.size) }
    @Test fun gonderince_dugmeye_basilsa_da_yeniden_yazilmaz() { val k = dinle(); k.alan.yazi = ""; k.o.dugme(); k.o.son("ekmekler hazır"); bitti(k); k.o.iyi("Ekmekler hazır."); bitti(k) }
    @Test fun gonderince_gelen_canli_yazi_yazilmaz() { val k = dinle("merhaba "); k.alan.yazi = ""; k.o.canli("ekmekler hazır", "yarın"); bitti(k) }
    @Test fun gonderince_iyi_yazi_yazilmaz() { val k = dinle(); k.o.dugme(); k.o.son("ekmekler hazır"); k.alan.yazi = ""; k.o.iyi("Ekmekler hazır."); repeat(5) { k.zaman.gecsin(300) }; assertEquals("", k.alan.yazi); assertEquals(Oturum.Durum.BOS, k.o.durum) }
    @Test fun soz_gelmeden_de_anlasilir() { val k = dinle(); k.alan.yazi = ""; k.o.bak(); bitti(k) }
    @Test fun gec_bildiren_kutu_gonderildi_sanilmaz() { val k = K(""); k.o.dugme(); k.o.hazir(); k.o.canli("bir", ""); k.alan.yazi = ""; k.o.canli("bir iki", ""); assertEquals("daha görülmeden boş bildirildi: yazmaya devam", "bir iki", k.alan.yazi); assertEquals(Oturum.Durum.DINLIYOR, k.o.durum) }
    @Test fun gonderdikten_sonra_yeniden_konusulur() { val k = dinle(); k.alan.yazi = ""; k.o.bak(); k.o.dugme(); k.o.hazir(); k.o.canli("yeni söz", ""); assertEquals("yeni söz", k.alan.yazi) }
}
