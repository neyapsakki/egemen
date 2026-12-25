package com.bilgin.yaz

/**
 * Parola alanı kararı — Android'e bağımlılık YOK (birim denemeleri burada).
 *
 * Karar InputType'ın SINIFI ve TÜRÜ ayrı ayrı maskelenerek yapılır:
 * sınıf maskesi 0x0F, tür maskesi 0xFF0, KAYDIRMA YOK.
 *
 * Parola sayılanlar:
 * - sınıf METİN (1) iken tür 0x80 / 0x90 / 0xE0
 *   (parola, görünür parola, web parolası)
 * - sınıf SAYI (2) iken tür 0x10 (sayı parolası)
 * WhatsApp mesaj alanı, e-posta adresi alanı gibi normal metin alanları
 * parola DEĞİLDİR.
 */
object ParolaKarari {

    // android.text.InputType değerleri (aynı sayılar burada sabittir)
    const val TYPE_MASK_CLASS = 0x0F
    const val TYPE_MASK_VARIATION = 0xFF0
    const val TYPE_CLASS_TEXT = 0x1
    const val TYPE_CLASS_NUMBER = 0x2
    const val TYPE_TEXT_VARIATION_PASSWORD = 0x80
    const val TYPE_TEXT_VARIATION_VISIBLE_PASSWORD = 0x90
    const val TYPE_TEXT_VARIATION_WEB_PASSWORD = 0xE0
    const val TYPE_NUMBER_VARIATION_PASSWORD = 0x10

    /** Verilen InputType bir parola alanı mı? */
    fun parolaMi(inputType: Int): Boolean {
        val sinif = inputType and TYPE_MASK_CLASS
        val tur = inputType and TYPE_MASK_VARIATION
        return when (sinif) {
            TYPE_CLASS_TEXT -> tur == TYPE_TEXT_VARIATION_PASSWORD ||
                tur == TYPE_TEXT_VARIATION_VISIBLE_PASSWORD ||
                tur == TYPE_TEXT_VARIATION_WEB_PASSWORD
            TYPE_CLASS_NUMBER -> tur == TYPE_NUMBER_VARIATION_PASSWORD
            else -> false
        }
    }
}