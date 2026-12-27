package com.bilgin.yaz

import org.junit.Assert.*
import org.junit.Test

/** İşletme sahibinin kabul denemesi. DEĞİŞTİRİLMEZ. Oturum sınıfını sahte alan, mikrofon, bağlantı ve saatle baştan sona yürütür. */
class OturumKabulTest {
    class SahteAlan(var yazi: String, var imlec: Int) : Oturum.Alan {
        var yazma = 0; val soluk = ArrayList<String>(); override fun soluk(yazi: String) { soluk.add(yazi) }
        override fun oku() = yazi to imlec
        override fun yaz(yazi: String, imlec: Int) { this.yazi = yazi; this.imlec = imlec; yazma++ }
    }
    class SahteMik : Oturum.Mikrofon {
        var acik = false; var ver: ((ByteArray) -> Unit)? = null
        override fun basla(parca: (ByteArray) -> Unit) { acik = true; ver = parca }
        override fun kapat() { acik = false }
    }
    class SahteBag : Oturum.Baglanti {
        val giden = mutableListOf<Int>(); var bag = 0; var bitirildi = 0; var kapandi = false
        override fun baglan() { bag++; kapandi = false }
        override fun ses(pcm: ByteArray) { giden.add(pcm[0].toInt()) }
        override fun bitir() { bitirildi++ }
        override fun kapat() { kapandi = true }
    }
    class SahteZaman : Oturum.Zaman {
        val l = linkedMapOf<String, Pair<Long, () -> Unit>>()
        override fun sonra(isim: String, ms: Long, calis: () -> Unit) { l[isim] = ms to calis }
        override fun iptal(isim: String) { l.remove(isim) }
        fun gecsin(ms: Long) { l.entries.filter { it.value.first <= ms }.map { it.key }.forEach { k -> l.remove(k)!!.second() } }
    }
    class Geri : Oturum.GeriBildirim {
        val uyari = mutableListOf<String>(); val durum = mutableListOf<Oturum.Durum>()
        override fun uyari(mesaj: String) { uyari.add(mesaj) }
        override fun durum(asama: Oturum.Durum) { durum.add(asama) }
    }
    class K(yazi: String, imlec: Int = yazi.length) {
        val alan = SahteAlan(yazi, imlec); val mik = SahteMik(); val bag = SahteBag(); val zaman = SahteZaman(); val geri = Geri()
        val o = Oturum(alan, mik, bag, zaman, geri)
    }

    @Test fun mikrofon_basar_basmaz_acilir_ilk_sozler_kaybolmaz() {
        val k = K(""); k.o.dugme()
        assertTrue(k.mik.acik); assertEquals(1, k.bag.bag); assertEquals(Oturum.Durum.BAGLANIYOR, k.o.durum)
        (1..3).forEach { k.mik.ver!!(byteArrayOf(it.toByte())) }
        assertEquals("hazir gelmeden gönderilmez", emptyList<Int>(), k.bag.giden)
        k.o.hazir(); k.mik.ver!!(byteArrayOf(4))
        assertEquals(listOf(1, 2, 3, 4), k.bag.giden); assertEquals(Oturum.Durum.DINLIYOR, k.o.durum)
    }

    @Test fun her_ileti_oncekinin_yerine_gecer_hicbir_soz_iki_kez_yazilmaz() {
        val k = K("merhaba dünya", 8); k.o.dugme(); k.o.hazir()
        k.o.canli("", "nasıl"); assertEquals("merhaba nasıl dünya", k.alan.yazi)
        k.o.canli("nasılsın", "bu"); assertEquals("merhaba nasılsın bu dünya", k.alan.yazi)
        k.o.canli("nasılsın bugün", ""); assertEquals("merhaba nasılsın bugün dünya", k.alan.yazi)
        assertEquals("imleç sözün sonunda", 22, k.alan.imlec)
        k.o.dugme(); k.o.son("Nasılsın bugün?"); assertEquals("merhaba Nasılsın bugün? dünya", k.alan.yazi)
        k.o.iyi("Nasılsın, bugün?"); assertEquals("merhaba Nasılsın, bugün? dünya", k.alan.yazi)
    }

    @Test fun bos_alanda_basta_bosluk_olmaz_sonda_tek_bosluk() {
        val k = K(""); k.o.dugme(); k.o.hazir(); k.o.canli("selam", ""); assertEquals("selam", k.alan.yazi)
        val m = K("Ali"); m.o.dugme(); m.o.hazir(); m.o.canli("geldi", ""); assertEquals("Ali geldi", m.alan.yazi)
        val n = K("Ali "); n.o.dugme(); n.o.hazir(); n.o.canli("geldi", ""); assertEquals("Ali geldi", n.alan.yazi)
    }

    @Test fun ikinci_basis_dinlerken_bitirir_iyi_gelene_kadar_baglanti_acik() {
        val k = K(""); k.o.dugme(); k.o.hazir(); k.o.canli("ekmek", "")
        k.o.dugme()
        assertFalse("mikrofon kapanır", k.mik.acik); assertEquals("bitir bir kez gider", 1, k.bag.bitirildi); assertFalse("bağlantı hemen kapanmaz", k.bag.kapandi)
        k.o.son("Ekmek."); assertEquals("Ekmek.", k.alan.yazi); assertFalse("iyi beklenir", k.bag.kapandi)
        k.o.iyi("Ekmek al."); assertEquals("Ekmek al.", k.alan.yazi); assertTrue(k.bag.kapandi); assertEquals(Oturum.Durum.BOS, k.o.durum)
    }

    @Test fun iyi_gelmezse_on_bes_saniyede_kapanir_yazi_kalir() {
        val k = K("a "); k.o.dugme(); k.o.hazir(); k.o.dugme(); k.o.son("bir"); val n = k.alan.yazma
        k.zaman.gecsin(15_000); assertTrue(k.bag.kapandi); assertEquals("a bir", k.alan.yazi); assertEquals("boşuna yeniden yazılmaz", n, k.alan.yazma)
        k.o.iyi("geç kaldı"); assertEquals("a bir", k.alan.yazi)
    }

    @Test fun kullanici_araya_yazdiysa_iyi_yazilmaz() {
        val k = K(""); k.o.dugme(); k.o.hazir(); k.o.dugme(); k.o.son("bir"); k.alan.yazi = "bir ve ben yazdım"
        k.o.iyi("Bir."); assertEquals("bir ve ben yazdım", k.alan.yazi); assertTrue(k.bag.kapandi)
    }

    @Test fun baglanirken_ikinci_basis_vazgecirir() {
        val k = K("x"); k.o.dugme(); k.o.dugme(); assertEquals(Oturum.Durum.BOS, k.o.durum); assertFalse(k.mik.acik); assertTrue(k.bag.kapandi); assertEquals(1, k.bag.bag); assertEquals("x", k.alan.yazi)
        k.o.hazir(); k.o.canli("geç", ""); assertEquals("vazgeçilen oturumdan yazı gelmez", "x", k.alan.yazi)
        k.o.dugme(); assertEquals("yeniden başlar", 2, k.bag.bag); k.mik.ver!!(byteArrayOf(9)); k.o.hazir(); assertEquals("eski tampon karışmaz", listOf(9), k.bag.giden)
    }

    @Test fun hata_yazilani_silmez_uyarir_ve_biter() {
        val k = K("not: "); k.o.dugme(); k.o.hazir(); k.o.canli("süt", ""); k.o.hata("meşgul")
        assertEquals("not: süt", k.alan.yazi); assertEquals(1, k.geri.uyari.size); assertFalse(k.mik.acik); assertEquals(Oturum.Durum.BOS, k.o.durum)
        val n = k.alan.yazma; k.o.canli("geç", ""); assertEquals(n, k.alan.yazma)
    }
}
