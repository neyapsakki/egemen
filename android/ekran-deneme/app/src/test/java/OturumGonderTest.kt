package com.bilgin.yaz

import com.bilgin.yaz.OturumKabulTest.K
import org.junit.Assert.*
import org.junit.Test

/** Konuşarak yazılan mesaj gönderilince (kutu boşalınca) aynı söz kutuya yeniden yazılmaz. */
class OturumGonderTest {
    private fun dinle(on: String = "") = K(on).also { it.o.dugme(); it.o.hazir(); it.o.canli("ekmekler hazır", ""); it.o.bak() }
    private fun bitti(k: K) { assertEquals("kutu boş kalır", "", k.alan.yazi); assertEquals("dinleme biter", Oturum.Durum.BOS, k.o.durum); assertFalse(k.mik.acik); assertTrue(k.bag.kapandi); assertEquals("uyarı çıkmaz", 0, k.geri.uyari.size) }
    @Test fun soz_baslanmis_cumleye_uyar() {
        fun b(o: String, s: String, son: String = "") = com.bilgin.yaz.Oturum.birlestir(o + son, o.length, s)
        org.junit.Assert.assertEquals("Merhaba dün geldim.", b("Merhaba", "Dün geldim.")); org.junit.Assert.assertEquals("Merhaba, bugün geldim.", b("Merhaba, ", "Bugün geldim."))
        org.junit.Assert.assertEquals("Geldim. Dün gördüm.", b("Geldim.", "Dün gördüm.")); org.junit.Assert.assertEquals("Merhaba Selim geldi.", b("Merhaba", "Selim geldi.")); org.junit.Assert.assertEquals("Not\nDün geldi.", b("Not\n", "Dün geldi."))
        org.junit.Assert.assertEquals("Ben yarın sabah geliyorum", b("Ben ", "Yarın sabah.", " geliyorum")); org.junit.Assert.assertEquals("Ben yarın sabah. Geliyorum", b("Ben ", "Yarın sabah.", " Geliyorum"))
        org.junit.Assert.assertEquals("Ben yarın sabah".length, com.bilgin.yaz.Oturum.yeniImlec("Ben  geliyorum", 4, "Yarın sabah."))
    }
    @Test fun gonderince_dugmeye_basilsa_da_yeniden_yazilmaz() { val k = dinle(); k.alan.yazi = ""; k.o.dugme(); k.o.son("ekmekler hazır"); bitti(k); k.o.iyi("Ekmekler hazır."); bitti(k) }
    @Test fun gonderince_gelen_canli_yazi_yazilmaz() { val k = dinle("merhaba "); k.alan.yazi = ""; k.o.canli("ekmekler hazır", "yarın"); bitti(k) }
    @Test fun gonderince_iyi_yazi_yazilmaz() { val k = dinle(); k.o.dugme(); k.o.son("ekmekler hazır"); k.alan.yazi = ""; k.o.iyi("Ekmekler hazır."); repeat(5) { k.zaman.gecsin(300) }; assertEquals("", k.alan.yazi); assertEquals(Oturum.Durum.BOS, k.o.durum) }
    @Test fun soz_gelmeden_de_anlasilir() { val k = dinle(); k.alan.yazi = ""; k.o.bak(); bitti(k) }
    @Test fun gec_bildiren_kutu_gonderildi_sanilmaz() { val k = K(""); k.o.dugme(); k.o.hazir(); k.o.canli("bir", ""); k.alan.yazi = ""; k.o.canli("bir iki", ""); assertEquals("daha görülmeden boş bildirildi: yazmaya devam", "bir iki", k.alan.yazi); assertEquals(Oturum.Durum.DINLIYOR, k.o.durum) }
    @Test fun gonderdikten_sonra_yeniden_konusulur() { val k = dinle(); k.alan.yazi = ""; k.o.bak(); k.o.dugme(); k.o.hazir(); k.o.canli("yeni söz", ""); assertEquals("yeni söz", k.alan.yazi) }

    // ---- konuşmadan: elle yazılmış mesaj dururken mikrofona yanlışlıkla dokunulup mesaj gönderilirse
    private fun elle(m: String = "Yarın otuz ekmek lazım.") = K(m).also { it.o.dugme() }
    @Test fun yanlislikla_acilan_mikrofon_gonderilen_mesaji_geri_yazmaz() { val k = elle(); k.o.hazir(); k.o.bak(); k.alan.yazi = ""; k.o.canli("", ""); bitti(k); k.o.son(""); k.o.iyi(""); bitti(k) }
    @Test fun gurultuden_soz_ciksa_da_geri_yazmaz() { val k = elle(); k.o.hazir(); k.alan.yazi = ""; k.o.canli("", "hı hı"); bitti(k) }
    @Test fun baglanirken_gonderilse_de() { val k = elle(); k.alan.yazi = ""; k.o.bak(); bitti(k); k.o.hazir(); k.o.canli("", ""); bitti(k) }
    @Test fun soz_yokken_kutuya_dokunulmaz() { val k = elle(); k.o.hazir(); k.alan.yazi = "Yarın otuz ekmek lazım. Bir de"; k.o.canli("", ""); k.o.son(""); assertEquals("elle eklenen durur", "Yarın otuz ekmek lazım. Bir de", k.alan.yazi) }
    @Test fun gonderince_soluk_yazi_gorunse_de_geri_yazmaz() { for (soluk in listOf("Gemini'a sorun", "Mesaj yazın", "Ask anything")) { val k = dinle(); k.alan.yazi = soluk; k.o.canli("ekmekler hazır", ""); assertEquals(soluk, k.alan.yazi); assertEquals(Oturum.Durum.BOS, k.o.durum); val e = elle(); e.o.hazir(); e.alan.yazi = soluk; e.o.canli("", "tamam"); assertEquals(soluk, e.alan.yazi) } }
    @Test fun gonderip_yenisini_yazarsa_dokunulmaz() { val k = dinle(); k.alan.yazi = "Başka bir konu"; k.o.dugme(); k.o.son("ekmekler hazır"); assertEquals("Başka bir konu", k.alan.yazi) }
    @Test fun uygulama_yaziyi_bicimlerse_yazmaya_devam() { val k = dinle(); k.alan.yazi = "Ekmekler  hazır\u00a0"; k.o.canli("ekmekler hazır yarın", ""); assertEquals("ekmekler hazır yarın", k.alan.yazi) }
    /** 1.0.50: kutu yazıyı sonuna boşluk ya da görünmeyen harf ekleyerek bildirse de dikkatli okunmuş son hâl konur; kullanıcı araya yazdıysa konmaz. */
    @Test fun kutu_bosluk_eklese_de_son_hal_konur() { for (ek in listOf(" ", "\u00a0", "\n", "\u200b", "")) { val k = dinle(); k.o.dugme(); k.o.son("ben çok tek geldim"); k.alan.yazi = "ben çok tek geldim$ek"; k.o.ara("Ben çok denk geldim"); assertEquals("ara [$ek]", "Ben çok denk geldim", k.alan.yazi); k.alan.yazi += ek; k.o.iyi("Ben çok denk geldim."); repeat(5) { k.zaman.gecsin(300) }; assertEquals("iyi [$ek]", "Ben çok denk geldim.", k.alan.yazi); assertEquals(Oturum.Durum.BOS, k.o.durum) }
        val e = dinle(); e.o.dugme(); e.o.son("tek geldim"); e.alan.yazi = "tek geldim işte"; e.o.ara("denk geldim"); e.o.iyi("Denk geldim."); repeat(5) { e.zaman.gecsin(300) }; assertEquals("elle eklenen durur", "tek geldim işte", e.alan.yazi) }
    @Test fun eski_soz_gec_bildirilirse_yazmaya_devam() { val k = dinle(); k.o.canli("on beş tepsi", ""); k.alan.yazi = "ekmekler hazır"; k.o.canli("on beş tepsi baklava", ""); assertEquals("on beş tepsi baklava", k.alan.yazi) }
    @Test fun hic_konusulmazsa_mikrofon_kapanir() { val k = elle(); k.o.hazir(); k.o.canli("", ""); k.zaman.gecsin(19_000); assertEquals(Oturum.Durum.DINLIYOR, k.o.durum); k.zaman.gecsin(21_000); assertEquals(Oturum.Durum.BOS, k.o.durum); assertFalse(k.mik.acik); assertEquals("Yarın otuz ekmek lazım.", k.alan.yazi)
        val b = K(""); b.o.dugme(); b.o.hazir(); b.o.canli("", "un"); b.zaman.gecsin(60_000); assertEquals("konuşulduysa kapanmaz", Oturum.Durum.DINLIYOR, b.o.durum) }
    /** Soluk yazısını gerçek yazı gibi bildiren kutu: gönderince kutu «ilk hâline» döner; söz geri yazılmaz, o yazının soluk olduğu öğrenilir. */
    @Test fun kutu_ilk_haline_donerse_gonderilmistir() { val k = K("Buyurun efendim"); k.o.dugme(); k.o.hazir(); k.o.canli("un geldi", ""); assertEquals("Buyurun efendim un geldi", k.alan.yazi); k.o.bak(); k.alan.yazi = "Buyurun efendim"; k.o.canli("un geldi", ""); assertEquals("Buyurun efendim", k.alan.yazi); assertEquals(Oturum.Durum.BOS, k.o.durum); assertEquals(listOf("Buyurun efendim"), k.alan.soluk) }

    /** Gönder düğmesine basınca klavye kapanan sayfalar: dinleme gönderilmeden biter, kutu yeniden aynı kısa yazıyla başlarsa soluk olduğu öğrenilir. */
    @Test fun ayni_yaziyla_yeniden_baslarsa_ogrenilir() { fun bir(m: String): K { val k = K(m); k.o.dugme(); k.o.hazir(); k.o.canli("un geldi", ""); k.o.bak(); k.o.birak(); return k }
        bir("Başka söz burada"); assertEquals(emptyList<String>(), bir("Buyurun efendim nedir").alan.soluk); assertEquals(listOf("Buyurun efendim nedir"), bir("Buyurun efendim nedir").alan.soluk)
        bir("Merhaba"); assertEquals("tek sözcük öğrenilmez", emptyList<String>(), bir("Merhaba").alan.soluk); bir("Yarın gel."); assertEquals("cümle öğrenilmez", emptyList<String>(), bir("Yarın gel.").alan.soluk) }
    @Test fun kutu_yazisini_gec_bildirse_de_ogrenilir() { fun bir(): K { val k = K(""); k.o.dugme(); k.o.hazir(); k.alan.yazi = "Buyurun efendim nedir"; k.o.canli("un geldi", ""); k.o.bak(); k.o.birak(); return k }; bir(); assertEquals(listOf("Buyurun efendim nedir"), bir().alan.soluk) }
    @Test fun soluk_yazisini_kaldirmayan_sayfada_da_ogrenilir() { fun bir(): K { val k = K("Buyurun efendim nedir"); k.o.dugme(); k.o.hazir(); k.o.canli("un geldi", ""); k.alan.yazi = "Buyurun efendim nedir" + k.alan.yazi; k.o.bak(); assertEquals("dinleme sürer", Oturum.Durum.DINLIYOR, k.o.durum); k.o.birak(); return k }; bir(); assertEquals(listOf("Buyurun efendim nedir"), bir().alan.soluk) }
}
