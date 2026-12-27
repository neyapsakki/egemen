package com.bilgin.soz

import java.math.BigInteger

/** Kopyalanan yazıda tanınan tek şey: IBAN, kargo takip numarası, telefon, tarihli söz, tutar. Yazı telefondan çıkmaz. */
object Taninan {
    enum class Tur(val ad: String) { IBAN("IBAN"), KARGO("Kargo takip no"), TELEFON("Telefon numarası"), TARIH("Tarih"), ADRES("Bağlantı") }
    class Sey(val tur: Tur, val deger: String, val baslik: String)
    private val IBAN = Regex("(?i)(?<![A-Z0-9])TR\\s?\\d{2}(?:\\s?\\d{4}){5}\\s?\\d{2}(?!\\d)")
    private val TEL = Regex("(?<!\\d)(?:\\+?90[\\s-]?|0)?\\(?([2-5]\\d{2})\\)?[\\s-]?(\\d{3})[\\s-]?(\\d{2})[\\s-]?(\\d{2})(?!\\d)")
    private val KARGO = Regex("(?iu)(?:kargo|takip|gönderi|barkod|sevkiyat|yurtiçi|aras|mng|sürat|ptt|trendyol express|hepsijet|kolay gelsin|ups|dhl)[^\\d\\n]{0,60}?((?:[A-Z]{2})?\\d{9,20}(?:[A-Z]{2})?)(?![\\dA-Z])")
    private val ONAY = Regex("(?iu)(?:onay|doğrulama|şifre|parola|güvenlik|giriş|aktivasyon|sms)\\s*(?:kodu|kodunuz|şifreniz|:)|tek kullanımlık|kimseyle paylaş|verification code|\\bOTP\\b|(?:kart|cvv)\\s*(?:no|numara)")
    fun ibanMi(s: String): Boolean { val x = s.uppercase(java.util.Locale.ROOT).replace(" ", ""); if (!Regex("TR\\d{24}").matches(x)) return false; val y = (x.drop(4) + x.take(4)).map { if (it.isDigit()) it.toString() else (it - 'A' + 10).toString() }.joinToString(""); return BigInteger(y).mod(BigInteger.valueOf(97)) == BigInteger.ONE }
    /** Onay kodu, şifre, kart numarası içeren yazıya hiç bakılmaz. */
    fun gizliMi(m: String) = ONAY.containsMatchIn(m)
    fun bul(m0: String, simdi: An): Sey? { val m = m0.trim(); if (m.length !in 6..1500 || gizliMi(m)) return null
        IBAN.find(m)?.value?.takeIf { ibanMi(it) }?.let { return Sey(Tur.IBAN, it.uppercase(java.util.Locale.ROOT).replace(" ", "").chunked(4).joinToString(" "), "IBAN") }
        KARGO.find(m)?.groupValues?.get(1)?.let { return Sey(Tur.KARGO, it, "Kargo") }
        if (m.length <= 400) tarih(m, simdi)?.let { return it }
        TEL.find(m)?.takeIf { m.length <= 300 }?.let { val g = it.groupValues; return Sey(Tur.TELEFON, "0${g[1]} ${g[2]} ${g[3]} ${g[4]}", "Telefon") }
        return null }
    private fun tarih(m: String, simdi: An): Sey? { if (!Regex("(?iu)\\d{1,2}[./]\\d{1,2}[./]\\d{2,4}|\\d{1,2}\\s+(?:ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık)|(?<!\\p{L})(?:yarın|pazartesi|salı|çarşamba|perşembe|cuma|cumartesi|pazar)(?!\\p{L}).{0,30}\\d{1,2}[:.]\\d{2}").containsMatchIn(m)) return null
        val c = m.split(Regex("\\n+|(?<=[.!?])\\s+(?=\\p{Lu})")).firstOrNull { x -> kur(x, simdi) != null } ?: return null; return Sey(Tur.TARIH, c.trim(), "Tarih") }
    /** Tarihli sözün hatırlatması (geçmişse null). */
    fun kur(x: String, simdi: An): ZamanSoz.Hatirlatma? { if (Regex("(?<!\\d)(20\\d{2})(?!\\d)").findAll(x).any { it.value.toInt() < java.util.Calendar.getInstance().apply { timeInMillis = simdi.ms() }.get(java.util.Calendar.YEAR) }) return null; val h = try { (Isler.coz(x.trim().trimEnd('.', '!') + " hatırlat", simdi) as? Is.Kur)?.l?.singleOrNull() } catch (_: Exception) { null } ?: return null; val z = h.zaman ?: return null; return h.takeIf { z.gun > simdi.gun || z.gun == simdi.gun && z.dk > simdi.dk } }
}
