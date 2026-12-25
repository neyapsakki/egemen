package com.bilgin.yaz

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** ParolaKarari denemeleri: sınıf maskesi 0x0F, tür maskesi 0xFF0, kaydırma yok. */
class ParolaKarariTest {

    private val T = ParolaKarari.TYPE_CLASS_TEXT
    private val N = ParolaKarari.TYPE_CLASS_NUMBER

    @Test fun metin_parola_turleri_parola_sayilir() {
        // Gerçek InputType değerleri: sınıf + tür doğrudan toplanır (kaydırma yok)
        assertTrue(ParolaKarari.parolaMi(T or ParolaKarari.TYPE_TEXT_VARIATION_PASSWORD))
        assertTrue(ParolaKarari.parolaMi(T or ParolaKarari.TYPE_TEXT_VARIATION_VISIBLE_PASSWORD))
        assertTrue(ParolaKarari.parolaMi(T or ParolaKarari.TYPE_TEXT_VARIATION_WEB_PASSWORD))
    }

    @Test fun sayi_parola_turu_parola_sayilir() {
        assertTrue(ParolaKarari.parolaMi(N or ParolaKarari.TYPE_NUMBER_VARIATION_PASSWORD))
    }

    @Test fun normal_metin_alanlari_parola_degildir() {
        // WhatsApp mesaj alanı, e-posta alanı: parola DEĞİLDİR
        assertFalse(ParolaKarari.parolaMi(T))
        assertFalse(ParolaKarari.parolaMi(T or 0x00010001))  // CAP_SENTENCES + URI varyantı
        assertFalse(ParolaKarari.parolaMi(T or 0x00020002))  // e-posta adresi varyantı
    }

    @Test fun sinif_ve_tur_ayri_maskelenir_birkacigibazil_olmaz() {
        // sınıf METİN ama tür password değilse parola değildir;
        // sınıf SAYI ama tür normalse parola değildir
        assertFalse(ParolaKarari.parolaMi(T or 0x00000000))
        assertFalse(ParolaKarari.parolaMi(N or 0))
        // sınıf ve tür karışımı: yalnızca türün kendisi değil, sınıf da tutmalı
        assertFalse(ParolaKarari.parolaMi(0x00000010))  // sınıf 0 (bilinmeyen)
    }

    @Test fun diger_siniflar_parola_degildir() {
        assertFalse(ParolaKarari.parolaMi(0x00000003))  // DATE
        assertFalse(ParolaKarari.parolaMi(0))
    }
}