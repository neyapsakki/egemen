package com.bilgin.yaz

import com.bilgin.yaz.OturumKabulTest.K
import org.junit.Assert.*
import org.junit.Test

/** İşletme sahibinin ikinci kabul denemesi. DEĞİŞTİRİLMEZ. */
class OturumKabul2Test {
    @Test fun bitirince_son_hic_gelmezse_on_bes_saniyede_kendiliginden_biter() {
        val k = K("a "); k.o.dugme(); k.o.hazir(); k.o.canli("bir", ""); k.o.dugme()
        k.o.dugme(); assertEquals("üçüncü basış ikinci kez bitir göndermez", 1, k.bag.bitirildi)
        k.zaman.gecsin(15_000)
        assertEquals("takılı kalmaz", Oturum.Durum.BOS, k.o.durum); assertTrue(k.bag.kapandi); assertEquals("a bir", k.alan.yazi)
        k.o.dugme(); assertEquals("yeniden başlayabilir", 2, k.bag.bag); assertEquals(Oturum.Durum.BAGLANIYOR, k.o.durum)
    }

    @Test fun son_gelince_eski_sure_iptal_edilir_yeni_on_bes_saniye_baslar() {
        val k = K(""); k.o.dugme(); k.o.hazir(); k.o.dugme(); k.o.son("bir"); assertEquals("tek sayaç", 1, k.zaman.l.size)
        k.o.iyi("Bir."); assertEquals(0, k.zaman.l.size); assertEquals("Bir.", k.alan.yazi)
    }

    @Test fun baglanti_kendiliginden_kapanirsa_kullaniciya_soylenir() {
        val k = K("x"); k.o.dugme(); k.o.kapandi(); assertEquals("sessizce bitmez", 1, k.geri.uyari.size); assertFalse(k.mik.acik); assertEquals(Oturum.Durum.BOS, k.o.durum)
        val m = K("x"); m.o.dugme(); m.o.hata("yok"); m.o.kapandi(); assertEquals("iki kez uyarmaz", 1, m.geri.uyari.size)
        val n = K("x"); n.o.dugme(); n.o.hazir(); n.o.dugme(); n.o.son("bir"); n.o.kapandi(); assertEquals("iş bittiyse uyarı yok", 0, n.geri.uyari.size)
    }
}
