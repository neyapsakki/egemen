package com.bilgin.egemen.deneme

import com.bilgin.egemen.ekran.Komut
import com.bilgin.soz.*

/** Yalnız deneme kabuğunda: sözün nasıl anlaşıldığının dökümü. Aynı liste bilgisayarda ve telefonda koşar; ikisi ayrı çıkarsa düzenli ifade farkı vardır. */
object SozDok {
    private val U = listOf("WhatsApp", "Spotify", "YouTube", "Claude", "Ayarlar", "Kamera", "Haritalar").map { it to it }; private val S = An(An.gunNo(2026, 12, 27), 20 * 60 + 50)
    fun coz(m0: String): String = try { val v = { a: String -> Komut.varMi(a, U) }; val m = Duzelt.coz(m0, S); val p = Plan.coz(m, S, v); (if (p == null) listOf(m) else p.isler).joinToString(" || ") { tek(it, v) } + (if (p == null || p.atlanan.isEmpty()) "" else " ATLA " + p.atlanan) } catch (e: Throwable) { "HATA $e" }
    private fun tek(m: String, v: (String) -> Boolean): String { val t = Zincir.temizle(m); return (YapayaSoz.coz(m, v) ?: Gunluk.coz(m) ?: Isler.coz(t, S) ?: Onceden.adla(t)?.let { "ADLA $it" } ?: AramaYeri.coz(m)?.let { "YER ${it.aranan}" } ?: AramaYeri.haber(m)?.let { "HABER $it" } ?: Uygulamada.coz(m, v) ?: Zincir.coz(m, S, v) ?: AraSoz.coz(m)?.let { "ARA ${it.aranan} ${it.kisi}" } ?: BilgiSorusu.ayikla(t)?.let { "ARASTIR $it" } ?: Komut.coz(t)).toString().replace("com.bilgin.", "").replace(Regex("@[0-9a-f]+"), "").replace(Regex("soz=(?:Hoca|Komşusu|Adam|Timur).*"), "FIKRA") }
}
