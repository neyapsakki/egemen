package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/** 1.0.40 — Kapatmayı öğrenen: Egemen'in tanımadığı bir reklamı kullanıcı kapatınca hangi düğmeye bastığı saklanır, aynısı yine çıkınca aynı yere basılır. İzin veren, kabul eden, satın alan düğme hiç öğrenilmez. Android'e bağımlı değildir. */
class Kapatici(kayit: List<K> = emptyList()) {
    /** Yer, ekranın oranı olarak saklanır. [say]: ekrandaki dokunulabilen yer sayısı. */
    data class K(val paket: String, val kimlik: String, val yazi: String, val x: Float, val y: Float, val say: Int, val iyi: Int = 1, val kotu: Int = 0, val ms: Long = 0)
    private val l = ArrayList(kayit); val hepsi: List<K> get() = l.toList()
    fun ekle(k: K): Boolean { if (!ogrenilir(k)) return false; val i = l.indexOfFirst { ayni(it, k) }; if (i >= 0) l[i] = k.copy(iyi = l[i].iyi + 1) else l.add(k); while (l.size > 200) l.remove(l.minByOrNull { it.ms }!!); return true }
    /** Ekrandaki düğmelerden daha önce öğrenilmiş olan; yoksa -1. */
    fun bul(paket: String, o: List<Beceri.Oge>): Int { for (k in l.filter { it.paket == paket && it.kotu <= it.iyi }.sortedByDescending { it.iyi }) { val a = o.indices.filter { i -> uyar(k, o[i], o.size) }; if (a.size == 1) return a[0] }; return -1 }
    fun oldu(paket: String, o: Beceri.Oge, say: Int, iyi: Boolean) { val i = l.indexOfFirst { it.paket == paket && uyar(it, o, say) }; if (i < 0) return; l[i] = if (iyi) l[i].copy(iyi = l[i].iyi + 1) else l[i].copy(kotu = l[i].kotu + 1); if (l[i].kotu > l[i].iyi) l.removeAt(i) }
    fun sil(k: K) { l.remove(k) }

    companion object {
        private val ISTEMEZ = Regex("\\b(?:(?:izin|kabul|onay|satin|sepet|katil|kupon|kazan|kayit|uye|devam|basla|dene|indir|yukle|guncelle|gonder|odeme|begen|takip|allow|accept|agree|install|continue|login|subscribe)\\p{L}*|evet|tamam|al|alin|ac|acin|gir|giris(?: yap)?|sil|ode|ok|yes|buy|sign (?:in|up))\\b")
        /** Yazısı kapatmaya benzemeyen ya da ekranın ortasında kocaman duran şey öğrenilmez. */
        fun ogrenilir(k: K): Boolean { val y = Komut.duz(k.yazi).trim(); if (y.length > 40 || ISTEMEZ.containsMatchIn(y) || y.isNotEmpty() && Komut.riskli(k.yazi, k.paket)) return false; return k.kimlik.isNotEmpty() || y.isNotEmpty() || k.y < .3f && (k.x > .7f || k.x < .3f) }
        private fun yakin(k: K, x: Float, y: Float) = Math.abs(k.x - x) < .05f && Math.abs(k.y - y) < .05f
        private fun ayni(a: K, b: K) = a.paket == b.paket && a.kimlik == b.kimlik && Komut.duz(a.yazi) == Komut.duz(b.yazi) && (a.kimlik.isNotEmpty() || a.yazi.isNotBlank() || yakin(a, b.x, b.y))
        private fun uyar(k: K, o: Beceri.Oge, say: Int) = !o.yazilir && k.kimlik == o.kimlik && Komut.duz(k.yazi) == Komut.duz(o.yazi) && (if (k.kimlik.isEmpty() && k.yazi.isBlank()) yakin(k, o.x, o.y) && Math.abs(say - k.say) <= maxOf(2, k.say / 4) else Math.abs(k.x - o.x) < .25f && Math.abs(k.y - o.y) < .35f)
    }
}
