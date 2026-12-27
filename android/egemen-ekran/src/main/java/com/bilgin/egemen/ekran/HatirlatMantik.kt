package com.bilgin.egemen.ekran

/**
 * Hatırlatmaların Android'siz mantığı (HatirlatMantikTest dener).
 * Liste telefonda durur; telefon kendi alarmıyla çalar.
 */
object HatirlatMantik {
    /** [id] sunucudaki kayıt; [yerel] telefonda ertelenmiş (sunucu bilmez). */
    data class Is(val id: Int, val metin: String, val ms: Long, val tekrar: String = "", val yerel: Boolean = false) {
        val anahtar: String get() = "$ms|$metin"
        val sikMi: Boolean get() = tekrar.contains("–")      // «saat başı (08:00–22:00)»: «Bugünlük yeter» düğmesi çıkar
    }

    const val ERTELE_MS = 10 * 60_000L
    const val YINE_MS = 3 * 60_000L          // ses bittikten (ya da ilk «Tamam»dan) 3 dakika sonra bir daha çalar
    const val EN_COK_CALMA = 10              // hiç basılmazsa bu kadar çalar, sonra susar ve cevap verilmediğini yazar
    const val SES_MS = 60_000L               // sesin bittiği duyulmazsa (uygulama kapandı) sayılacak süre
    const val ESKI_MS = 12 * 3600_000L       // telefon kapalıyken geçen: en çok 12 saat öncesi söylenir

    /** Sunucudan gelen liste + telefondaki ertelemeler. Çalınmış olanlar geri gelmez, aynısı iki kez olmaz. */
    fun birlestir(gelen: List<Is>, eski: List<Is>, calinan: Set<String>, simdi: Long, hepsi: Boolean = false): List<Is> =
        (gelen + eski.filter { hepsi || it.yerel }).filter { it.anahtar !in calinan && it.ms > simdi - ESKI_MS }.distinctBy { it.anahtar }.sortedBy { it.ms }

    /** Telefonda kurulan tekrarlı hatırlatmanın önümüzdeki çalma anları: iki gün içindekiler (en çok 60), hiç yoksa sıradaki ilk. */
    fun ac(ilk: Long, tekrar: String, simdi: Long): List<Long> {
        val s = com.bilgin.soz.An.ms(simdi); val l = ArrayList<Long>(); var z: com.bilgin.soz.An? = com.bilgin.soz.An.ms(ilk).arti(-1)
        if (tekrar.startsWith("dk:").not()) { val b = com.bilgin.soz.An.ms(ilk); if (b > s) l.add(ilk); z = b }
        while (l.size < 60) { z = com.bilgin.soz.Tekrar.sonraki(z!!, tekrar, maxOf(z, s)) ?: break; if (l.isNotEmpty() && z.t - s.t > 2880) break; l.add(z.ms()) }
        return l
    }

    fun zamaniGelen(l: List<Is>, calinan: Set<String>, simdi: Long) = l.filter { it.ms <= simdi + 1500 && it.ms > simdi - ESKI_MS && it.anahtar !in calinan }

    /** 1.0.26: zamanı gelmek üzere olan (ya da geçip çalmamış) da sayılır. Önceden çalmasına 1,5 saniye kala liste tazelenirse o hatırlatma atlanıyordu. */
    /** Sıradaki çalma anı: listedeki ilk gelecek hatırlatma ya da basılmamış birinin yeniden çalması. */
    fun siradaki(l: List<Is>, calinan: Set<String>, bekleyen: Map<String, Pair<Long, Int>>, simdi: Long): Long? =
        (l.filter { it.ms > simdi - ESKI_MS && it.anahtar !in calinan }.map { maxOf(it.ms, simdi + 300) } + bekleyen.values.filter { it.second < EN_COK_CALMA }.map { maxOf(it.first + YINE_MS, simdi + 2000) }).minOrNull()

    /** «Bugünlük yeter»: aynı metnin o gün kalanları çıkar. [gunSonu] o günün son anı. */
    fun bugunYeter(l: List<Is>, metin: String, simdi: Long, gunSonu: Long) = l.filterNot { it.metin == metin && it.ms in simdi - ESKI_MS..gunSonu }
}
