package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut
import java.io.InputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.zip.InflaterInputStream
import kotlin.math.exp
import kotlin.math.sqrt

/**
 * Hazır kuralların tanımadığı söyleyişi tahmin eden küçük, telefonda çalışan model (143 KB, anında).
 * Eğitim: Amazon MASSIVE tr-TR (CC BY 4.0), sistem/testler/telefon/niyet/egit.py. Tahminle iş yapılmaz; anlaşılan geri okunup sorulur.
 */
class Niyet(g: InputStream) {
    private val sinif: Int; private val boy: Int; private val olcek: Float; private val b: FloatArray; private val w: ByteArray
    init { val h = InflaterInputStream(g).use { it.readBytes() }; val t = ByteBuffer.wrap(h).order(ByteOrder.LITTLE_ENDIAN); require(t.int == 0x3154594E) { "niyet dosyası bozuk" }; sinif = t.int; boy = t.int; olcek = t.float; b = FloatArray(sinif) { t.float }; w = ByteArray(sinif * boy).also { t.get(it) }; require(sinif == AD.size) }
    private fun duz(s: String) = Komut.duz(s.replace("'", "").replace("’", "")).map { when (it) { 'â' -> 'a'; 'î' -> 'i'; 'û' -> 'u'; in 'a'..'z', in '0'..'9' -> it; else -> ' ' } }.joinToString("").replace(Regex("\\d+"), "0").split(' ').filter { it.isNotEmpty() }
    private fun h(s: String): Int { var x = -0x7ee3623b; for (c in s) x = (x xor c.code) * 16777619; return ((x xor (x ushr 15)).toLong() and 0xffffffffL).rem(boy).toInt() }
    /** (sınıf, güven) */
    fun bak(m: String): Pair<String, Float> {
        val l = duz(m); if (l.isEmpty()) return "diger" to 1f; val f = HashSet<Int>()
        for ((i, x) in l.withIndex()) { f.add(h("w$x")); if (i + 1 < l.size) f.add(h("b$x ${l[i + 1]}")); val y = "<$x>"; for (n in 3..5) for (k in 0..y.length - n) f.add(h(y.substring(k, k + n))) }
        f.add(h("n" + minOf(l.size, 8))); f.add(h("i" + l.first())); f.add(h("s" + l.last()))
        val v = olcek / sqrt(f.size.toFloat()); val p = FloatArray(sinif) { b[it] }; for (k in f) for (s in 0 until sinif) p[s] += w[k * sinif + s] * v
        val en = p.max(); var top = 0f; for (s in p.indices) { p[s] = exp(p[s] - en); top += p[s] }; val i = p.indices.maxBy { p[it] }; return AD[i] to p[i] / top
    }
    companion object {
        val AD = listOf("diger", "kur", "listele", "sil", "ses_ac", "ses_kis", "sessiz", "saat", "hesap", "not", "hava", "muzik")
        private val KUR_FIIL = rx("\\b(?:ayarla|oluştur|ekle|planla|kur|koy|yap|yarat|düzenle|kaydet|işaretle|gir|programla)(?:r mısın|r misin|ar mısın|er misin|sana|ıver|iver)?\\b|\\b(?:takvim|ajanda|program)(?:ım|im|ıma|ime|a|e|da|de|ımda|imde)?\\b|\\b(?:etkinlik|hatırlatıcı|anımsatıcı)(?:yı|ı|sı|si|i)?\\b|\\b(?:benim|bana) için\\b|\\b(?:bir|yeni|lütfen|egemen)\\b", true)
        private val SIL_FIIL = Regex("\\b(?:sil|iptal|kaldir|temizle|cikar|et|benim|lutfen|takvim\\w*|ajanda\\w*|etkinli\\w*|hatirlat\\w*|alarm\\w*|bana|bir|egemen|icin|olan)\\w*\\b"); private val NOT_FIIL = rx("\\b(?:alışveriş |yapılacaklar |market )?liste(?:me|ye|sine|mize|min|nin)?\\b|\\b(?:ekle|yaz|kaydet|koy|oluştur|yap)(?:r mısın|r misin|ar mısın|sana)?\\b|\\blütfen\\b|\\begemen\\b", true); private val BOS = Regex("\\s+")
        private val YER = Regex("\\b(?!saat|su|bugun|bu|tarih|ayin|gun|yarin)\\w{3,}(?:d[ae]|t[ae])\\b(?!.*\\bbugun)")
        /** Tahmini işe çevirir; emin değilse null. Dönen [Is.Kur], [Is.Sil] zaten sorularak yapılır. */
        fun isle(n: Niyet, m: String, simdi: An): Is? {
            val (ad, g) = n.bak(m); if (g < (if (ad == "listele") .8f else .65f)) return null; val s = Isler.sade(m)
            return when (ad) {
                "kur" -> { val x = BOS.replace(KUR_FIIL.replace(m, " "), " ").trim(' ', '.', ',', '!', '?').let { Isler.yonelme("$it hatırlat") }; val h = ZamanSoz.coz(x, simdi)?.singleOrNull() ?: return null; if (h.metin == "Hatırlatma" && h.zaman == null) null else if (h.zaman == null) Is.NeZaman(x, h.metin) else Is.Kur(listOf(h), "tahmin") }
                "listele" -> Is.Listele(if ("yarin" in s) simdi.gun + 1 else if ("bugun" in s) simdi.gun else null)
                "sil" -> BOS.replace(SIL_FIIL.replace(s, " "), " ").trim().let { if (it.isEmpty()) null else Is.Sil(it) }
                "ses_ac" -> Is.Ses(1); "ses_kis" -> Is.Ses(-1); "sessiz" -> Is.Ses(0)
                "saat" -> if (YER.containsMatchIn(s.replace(Regex("['’]"), ""))) null else Is.Cevap(if (Regex("\\b(?:gun|tarih|ay|hafta|yil)").containsMatchIn(s)) (Isler.coz("bugün günlerden ne", simdi) as Is.Cevap).soz else "Saat ${simdi.saatYazi}.")
                "not" -> BOS.replace(NOT_FIIL.replace(m, " "), " ").trim(' ', '.', ',').let { if (it.length < 3) null else Is.Not(ZamanSoz.buyut(it)) }
                else -> null
            }
        }
    }
}
