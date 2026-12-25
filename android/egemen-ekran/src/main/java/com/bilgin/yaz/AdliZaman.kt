package com.bilgin.yaz

/**
 * Adil zamanlayıcı — Android'e bağımlılık YOK.
 *
 * Şimdiki iptal hiçbir şeyi iptal etmiyor ([iptal] yalnızca etiketi
 * unutmuyor, kuyruktaki iş çalışmaya devam ediyordu). Burada her [sonra]
 * çağrısı [ertele] ile gerçek bir zamanlayıcıya verilir; [iptal] aynı
 * isimli işi [vazgec] ile GERÇEKTEN kuyruktan çıkarır. Aynı isimle ikinci
 * [sonra] çağrısı önceki işi değiştirir (tek süre).
 */
class AdliZaman(
    private val ertele: (Runnable, Long) -> Unit,
    private val vazgec: (Runnable) -> Unit,
) : Oturum.Zaman {

    private val isler = HashMap<String, Runnable>()

    override fun sonra(isim: String, ms: Long, calis: () -> Unit) {
        iptal(isim)
        val islem = Runnable {
            isler.remove(isim)
            calis()
        }
        isler[isim] = islem
        ertele(islem, ms)
    }

    override fun iptal(isim: String) {
        isler.remove(isim)?.let { vazgec(it) }
    }
}