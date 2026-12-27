package com.bilgin.soz

/** 1.0.40 — Boşuna uğraştığını anlar: aynı yere basıp duruyorsa, ekran değişmiyorsa ya da iki ekran arasında gidip geliyorsa. Android'e bağımlı değildir. */
class Takilma(private val enCokAdim: Int = 25) {
    enum class Neden { YOK, AYNI_EYLEM, EKRAN_DEGISMIYOR, GIT_GEL, COK_ADIM }
    private val eylem = ArrayList<String>(); private val ekran = ArrayList<String>()
    /** Her adımdan sonra: yapılan eylem ve ekranın izi. */
    fun adim(e: String, iz: String): Neden { eylem.add(e); ekran.add(iz); val n = ekran.size
        if (n >= enCokAdim) return Neden.COK_ADIM
        if (n >= 3 && eylem.takeLast(3).toSet().size == 1 && ekran.takeLast(3).toSet().size == 1) return Neden.AYNI_EYLEM
        if (n >= 4 && ekran.takeLast(4).toSet().size == 1) return Neden.EKRAN_DEGISMIYOR
        if (n >= 6) { val s = ekran.takeLast(6); if (s.toSet().size == 2 && s[0] == s[2] && s[2] == s[4] && s[1] == s[3] && s[3] == s[5]) return Neden.GIT_GEL }
        return Neden.YOK }
    fun sifirla() { eylem.clear(); ekran.clear() }
    companion object { fun soz(n: Neden) = when (n) { Neden.YOK -> ""; Neden.AYNI_EYLEM -> "Aynı düğmeye bastım, bir şey değişmedi."; Neden.EKRAN_DEGISMIYOR -> "Ekran değişmiyor, takıldım."; Neden.GIT_GEL -> "Aynı iki sayfa arasında dönüp duruyorum."; Neden.COK_ADIM -> "Çok adım attım, bitiremedim." } }
}
