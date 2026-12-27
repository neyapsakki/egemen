package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/** 1.0.39 — İş yapılırken ekrandaki yazıya bakıp istenenin gelip gelmediğine karar verir; görülmeyen şeye «oldu» denmez. Android'e bağımlı değildir. */
object Goz {
    enum class Durum { GELDI, ENGEL, BOS, BASKA }
    /** [aranan] boşsa sayfanın dolması yeter. [yazi]: ekrandaki yazılar, adres çubuğu hariç. */
    fun bak(yazi: String, aranan: String): Durum { val y = Komut.duz(yazi); if (Fiyat.engelMi(yazi)) return Durum.ENGEL; if (y.count { it.isLetter() } < 12) return Durum.BOS
        val w = Komut.duz(aranan).split(Regex("[^a-z0-9]+")).filter { it.length > 1 }.map { if (it.length > 5) it.take(it.length - 2) else it.take(4) }
        if (w.isEmpty()) return if (y.length > 250 && yazi.lines().size >= 8) Durum.GELDI else Durum.BASKA
        return if (w.count { it in y } * 3 >= w.size * 2) Durum.GELDI else Durum.BASKA }
    /** Beklenen gelmediğinde söylenecek: ekranda duran ilk anlamlı yazı. */
    fun gorunen(yazi: String) = yazi.lines().map { it.trim() }.firstOrNull { l -> l.length in 4..90 && l.count { it.isLetter() } * 2 > l.length } ?: ""
    fun soz(acildi: String, d: Durum, yazi: String) = when (d) { Durum.GELDI -> acildi; Durum.ENGEL -> "$acildi Sayfa insan olduğunuzu soruyor; onu siz geçin."; Durum.BOS -> "Sayfayı açtım ama boş duruyor; internet yavaş olabilir."
        Durum.BASKA -> { val g = gorunen(yazi); "Açtım ama istediğiniz sayfa gelmedi." + if (g.isEmpty()) "" else " Ekranda «${g.take(60)}» yazıyor." } }
    /** Açılan adresin aradığı söz: «… «kılıf» arandı.» → kılıf */
    fun aranan(x: Zincir.Adim.Adres) = if ("yol tarifi" in x.soz) "" else Regex("«(.+?)»").find(x.soz)?.groupValues?.get(1) ?: ""
}
