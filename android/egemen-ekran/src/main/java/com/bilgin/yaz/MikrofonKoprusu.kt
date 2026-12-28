package com.bilgin.yaz

/**
 * Mikrofon köprüsü — Android'e bağımlılık YOK.
 *
 * Şimdi mikrofonun sesi boş bir işleve gidiyor, Depo'ya hiç ses gönderilmiyor.
 * [ac] mikrofonu açar ve kapatan işlevi döndürür; her parça [sirala] ile
 * oturuma verilir (Oturum bunları «hazir»e kadar sıraya koyar); [kapat]
 * mikrofonu BİR KEZ kapatır.
 */
class MikrofonKoprusu(
    private val ac: ((ByteArray) -> Unit) -> (() -> Unit),
    private val sirala: (() -> Unit) -> Unit,
) : Oturum.Mikrofon {

    private var kapatan: (() -> Unit)? = null
    private var kapatildi = false

    override fun basla(parca: (ByteArray) -> Unit) {
        kapatildi = false
        // her parça oturumun beklediği işleve, oturum da sıraya koyar
        kapatan = ac { p -> sirala { parca(p) } }
    }

    override fun kapat() {
        if (kapatildi) return
        kapatildi = true
        kapatan?.invoke()
        kapatan = null
    }
}