package com.bilgin.yaz

/**
 * Yazıyı yerleştirme: önceki yazı + imleç + yeni söz birleşimi.
 * Bu dosya saf mantık taşır; Android'e bağımlı değildir, testleri vardır.
 */
object Yerlestirme {

    /**
     * [eskiYazi] içindeki [imlec] konumuna [yeniSoz] ekler; önceden yazılanı SİLMEZ.
     * İmleç sınırların dışındaysa kenara kırpar.
     */
    fun ekle(eskiYazi: String, imlec: Int, yeniSoz: String): String {
        val i = imlec.coerceIn(0, eskiYazi.length)
        return eskiYazi.substring(0, i) + yeniSoz + eskiYazi.substring(i)
    }

    /**
     * Konuşurken gelen canlı yazı: her iletide öncekinin yerine geçer.
     * Görünen = kesin + boşluk + gecici (biri boşsa öteki görünür).
     */
    fun canliGorunum(kesin: String, gecici: String): String {
        return when {
            kesin.isBlank() && gecici.isBlank() -> ""
            kesin.isBlank() -> gecici
            gecici.isBlank() -> kesin
            else -> "$kesin $gecici"
        }
    }

    /**
     * Akışın hangi durumda olduğunu tutar.
     */
    enum class Asama { BOS, BAGLANIYOR, DINLIYOR, BITIRILDI }

    /**
     * Oturumun yazı state'i.
     */
    class Durum {
        var asama: Asama = Asama.BOS
            private set
        var alinanKesin: String = ""
            private set
        var alinanGecici: String = ""
            private set
        var sonMetin: String? = null
            private set

        fun baglaniyor() { asama = Asama.BAGLANIYOR }

        fun dinleniyor() { asama = Asama.DINLIYOR }

        /** {"t":"canli"...} geldiğinde: önceki canlı yazının yerine geçer. */
        fun canli(kesin: String, gecici: String) {
            alinanKesin = kesin
            alinanGecici = gecici
        }

        /** Ekranda gösterilecek canlı yazı. */
        fun gorunenCanli(): String = canliGorunum(alinanKesin, alinanGecici)

        /** {"t":"son","metin":"..."} geldiğinde. */
        fun son(metin: String) {
            sonMetin = metin
            asama = Asama.BITIRILDI
        }

        /** {"t":"iyi","metin":"..."} geldiğinde: daha doğru hâli, onu yerleştir. */
        fun iyi(metin: String) {
            sonMetin = metin
        }

        /** {"t":"hata","hata":"..."} geldiğinde: yazılanı SİLME, oturumu bitir. */
        fun hata() {
            asama = Asama.BITIRILDI
        }

        /** Sıfırla (yeni oturum). */
        fun sifirla() {
            asama = Asama.BOS
            alinanKesin = ""
            alinanGecici = ""
            sonMetin = null
        }

        /**
         * Yerleştirilecek net metin: son/iyi geldiyse o, değilse canlı görünen.
         */
        fun yerlestirilecek(): String? = sonMetin ?: gorunenCanli().ifBlank { null }
    }
}
