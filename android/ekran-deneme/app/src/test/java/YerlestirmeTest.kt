package com.bilgin.yaz

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

/**
 * Yerleştirme mantığı testleri: önceki yazı + imleç + yeni söz birleşimi.
 */
class YerlestirmeTest {

    @Test
    fun bos_alana_yeni_soz_eklenir() {
        assertEquals("merhaba", Yerlestirme.ekle("", 0, "merhaba"))
    }

    @Test
    fun sona_eklenir() {
        assertEquals("merhaba dünya", Yerlestirme.ekle("merhaba ", 8, "dünya"))
    }

    @Test
    fun imlec_ortada_eklenir_onceki_yazi_silinmez() {
        assertEquals("bir iki üç", Yerlestirme.ekle("bir üç", 4, "iki "))
        // eski yazının tamamı korunur: imleç 1 = 'a' ile 'X' arası, "aYXb" olmalı
        val sonuc = Yerlestirme.ekle("aXb", 1, "Y")
        assertEquals("aYXb", sonuc)
    }

    @Test
    fun imlec_basa_eklenir() {
        assertEquals("Yabc", Yerlestirme.ekle("abc", 0, "Y"))
    }

    @Test
    fun imlec_sinir_disindaysa_kirpar() {
        assertEquals("abcY", Yerlestirme.ekle("abc", 99, "Y"))
        assertEquals("Yabc", Yerlestirme.ekle("abc", -5, "Y"))
    }

    @Test
    fun canli_gorunum_kesin_ve_gecici_birlesimi() {
        assertEquals("bu bir test", Yerlestirme.canliGorunum("bu bir", "test"))
    }

    @Test
    fun canli_gorunum_gecici_bossa_yalnız_kesin() {
        assertEquals("bu bir", Yerlestirme.canliGorunum("bu bir", ""))
    }

    @Test
    fun canli_gorunum_kesin_bossa_yalnız_gecici() {
        assertEquals("test", Yerlestirme.canliGorunum("", "test"))
    }

    @Test
    fun canli_gorunum_ikisi_de_bossa_bos() {
        assertEquals("", Yerlestirme.canliGorunum("", ""))
    }

    @Test
    fun durum_canli_iletisi_oncekini_yerine_gecirir() {
        val d = Yerlestirme.Durum()
        d.baglaniyor()
        d.dinleniyor()
        d.canli("merhaba", "dünya")
        assertEquals("merhaba dünya", d.gorunenCanli())
        // yeni ileti öncekinin yerine geçer
        d.canli("merhaba dünya", "nasılsın")
        assertEquals("merhaba dünya nasılsın", d.gorunenCanli())
    }

    @Test
    fun durum_son_sonra_yerlestirilecek_son_metindir() {
        val d = Yerlestirme.Durum()
        d.canli("kısmi", "yazı")
        d.son("tam ve doğru yazı")
        assertEquals("tam ve doğru yazı", d.yerlestirilecek())
    }

    @Test
    fun durum_iyi_gelirse_onu_yerlestirir() {
        val d = Yerlestirme.Durum()
        d.son("ilk hâli")
        d.iyi("daha doğru hâli")
        assertEquals("daha doğru hâli", d.yerlestirilecek())
    }

    @Test
    fun durum_hata_yazilani_silmez_sadece_bitirir() {
        val d = Yerlestirme.Durum()
        d.canli("yazılmış", "şey")
        d.hata()
        // hata sonrası da canlı yazı korunur; kullanıcı yazdığını kaybetmez
        assertEquals("yazılmış şey", d.gorunenCanli())
        assertNull(d.sonMetin)
    }

    @Test
    fun durum_sifirlaninca_temizlenir() {
        val d = Yerlestirme.Durum()
        d.canli("a", "b")
        d.son("c")
        d.sifirla()
        assertEquals("", d.gorunenCanli())
        assertNull(d.sonMetin)
        assertEquals(Yerlestirme.Asama.BOS, d.asama)
    }
}
