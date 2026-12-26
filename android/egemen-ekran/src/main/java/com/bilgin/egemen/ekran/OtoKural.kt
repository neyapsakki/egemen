package com.bilgin.egemen.ekran

/** 1.0.16 — Uygulama ne zaman kendiliğinden güncellenir (Android'siz; OtoKuralTest dener).
 *  1.0.23 (26.12.2026: «Wi-Fi olsun, Wi-Fi'siz olsun direktmen güncellesin»): mobil veride de; yalnız yurt dışı dolaşımında beklenir.
 *  İşletme sahibi 25.12.2026: «Kaç kez dedim, otomatik güncelle. Her zaman başında olamıyorum.» Kullanırken kesmez: ekran kapalıyken yapar. */
object OtoKural {
    data class Durum(val acik: Boolean, val izin: Boolean, val ekranKapali: Boolean, val ag: Boolean, val panelAcik: Boolean, val gorusmede: Boolean, val pil: Int, val sarjda: Boolean, val siradakiAlarm: Long?, val sonDeneme: Long)
    const val ARA = 30 * 60_000L
    const val ALARM_PAYI = 15 * 60_000L      // güncelleme hatırlatmanın üstüne gelmesin
    fun simdiMi(d: Durum, simdi: Long) = d.acik && d.izin && d.ekranKapali && d.ag && !d.panelAcik && !d.gorusmede && (d.sarjda || d.pil >= 30) &&
        (d.siradakiAlarm == null || d.siradakiAlarm - simdi > ALARM_PAYI) && simdi - d.sonDeneme > ARA
}
