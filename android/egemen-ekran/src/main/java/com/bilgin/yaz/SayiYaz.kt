package com.bilgin.yaz

/**
 * «yüz elli ekmek» → «150 ekmek». Yalnız İKİ ya da daha çok sözcükten oluşan, tek türlü okunabilen sayılar rakama çevrilir;
 * «bir», «beş altı kişi», «iki üç gün» gibi sözler ve belirsiz diziler olduğu gibi kalır. Saat («saat on dokuz otuz») ve cep telefonu da tanınır.
 */
object SayiYaz {
    private val BIR = mapOf("bir" to 1, "iki" to 2, "üç" to 3, "dört" to 4, "beş" to 5, "altı" to 6, "yedi" to 7, "sekiz" to 8, "dokuz" to 9)
    private val ON = mapOf("on" to 10, "yirmi" to 20, "otuz" to 30, "kırk" to 40, "elli" to 50, "altmış" to 60, "yetmiş" to 70, "seksen" to 80, "doksan" to 90)
    private val KAT = mapOf("bin" to 1000L, "milyon" to 1000000L, "milyar" to 1000000000L)
    private val HEP = BIR.keys + ON.keys + KAT.keys + "yüz" + "sıfır"
    private val EK = Regex("^(de|da|te|ta|den|dan|ten|tan|deki|daki|teki|taki|e|a|ye|ya|i|ı|u|ü|yi|yı|yu|yü|si|sı|in|ın|un|ün|nin|nın|nun|nün|lik|lık|luk|lük|inci|ıncı|uncu|üncü|nci|ncı|er|ar|şer|şar|le|la|yle|yla|dir|dır|dur|dür|tir|tır|tur|tür)$")

    private class Soz(val ham: String) { val son = ham.takeLastWhile { it in ".,?!;:" }; private val g = ham.dropLast(son.length).replace('I', 'ı').replace('İ', 'i').lowercase()
        val kok: String?; val ek: String
        init { if (g in HEP) { kok = g; ek = "" } else { val a = g.replace("dörd", "dört").replace("'", ""); val k = HEP.filter { a.startsWith(it) && EK.matches(a.substring(it.length)) }.maxByOrNull { it.length }; kok = k; ek = if (k == null) "" else g.replace("'", "").substring(k.length) } }
        val biter get() = ek.isNotEmpty() || son.isNotEmpty() }

    /** [b]den başlayıp tek sayı oluşturan en uzun dizi: (değer, bitiş). */
    private fun oku(l: List<Soz>, b: Int, e: Int): Pair<Long, Int>? {
        var i = b; var top = 0L; var grup = 0L; var kat = Long.MAX_VALUE; var bas = 3      // bas: grupta sıradaki en yüksek basamak
        var dolu = false
        while (i < e) {
            val k = l[i].kok!!
            if (k in BIR) { val yuz = i + 1 < e && l[i + 1].kok == "yüz" && k != "bir"; if (yuz && bas == 3) { grup += BIR[k]!! * 100; bas = 2; i += 2; dolu = true; continue }; if (yuz || bas < 1) break; grup += BIR[k]!!; bas = 0 }
            else if (k == "yüz") { if (bas != 3 || grup > 0) break; grup += 100; bas = 2 }
            else if (k in ON) { if (bas < 2) break; grup += ON[k]!!; bas = 1 }
            else if (k in KAT) { val c = KAT[k]!!; if (c >= kat || (grup == 0L && k != "bin")) break; top += maxOf(grup, 1L) * c; kat = c; grup = 0; bas = 3 }
            else break
            dolu = true; i++
        }
        return if (dolu) top + grup to i else null
    }
    private fun yaz(n: Long) = if (n % 1000000000L == 0L && n > 0) "${n / 1000000000L} milyar" else if (n % 1000000L == 0L && n > 0) "${n / 1000000L} milyon" else if (n < 10000) n.toString() else n.toString().reversed().chunked(3).joinToString(".").reversed()
    private fun ekli(s: String, x: Soz) = s + (if (x.ek.isEmpty()) "" else "'" + x.ek) + x.son

    /** «sıfır, beş yüz otuz iki, yüz yirmi üç…»: numaranın içine virgül girmiş olabilir. Döner: (yazılışı, bittiği yer). */
    private fun telefon(l: List<Soz>, b: Int): Pair<String, Int>? { var e = b; while (e < l.size && l[e].kok != null) { e++; if (l[e - 1].ek.isNotEmpty() || l[e - 1].son.any { it != ',' }) break }
        for (z in e downTo b + 5) { val s = StringBuilder(); var j = b; while (j < z) { if (l[j].kok == "sıfır") { s.append('0'); j++; continue }; var k = j + 1; while (k < z && l[k - 1].son.isEmpty()) k++; val o = oku(l, j, k) ?: return null; s.append(o.first); j = o.second }
            if (s.length == 11 && s.startsWith("05")) return s.substring(0, 4) + " " + s.substring(4, 7) + " " + s.substring(7, 9) + " " + s.substring(9) to z }
        return null }

    /** Yalnız telefon numarası ve saat (noktalama konmadan önce; araya virgül girmesin). */
    fun ozel(metin: String) = isle(metin, true)

    fun isle(metin: String, yalnizOzel: Boolean = false): String {
        val l = metin.split(' ').map { Soz(it) }; val c = ArrayList<String>(); var i = 0
        while (i < l.size) {
            if (l[i].kok == null) { c.add(l[i].ham); i++; continue }
            if (l[i].kok == "sıfır") { val t = telefon(l, i); if (t != null) { c.add(ekli(t.first, l[t.second - 1])); i = t.second; continue } }
            var e = i; while (e < l.size && l[e].kok != null) { e++; if (l[e - 1].biter) break }
            val grup = ArrayList<Pair<Long, Int>>(); var j = i; var olur = true
            while (j < e) { if (l[j].kok == "sıfır") { grup.add(0L to j + 1); j++; continue }; val o = oku(l, j, e); if (o == null) { olur = false; break }; grup.add(o); j = o.second }
            val x = l[e - 1]; val tel = grup.joinToString("") { it.first.toString() }; val once = c.lastOrNull()?.lowercase()?.trimEnd(',')
            when {
                !olur || e - i < 2 -> for (k in i until e) c.add(l[k].ham)
                grup.size == 1 && !yalnizOzel -> c.add(ekli(yaz(grup[0].first), x))
                tel.length == 11 && tel.startsWith("05") -> c.add(ekli(tel.substring(0, 4) + " " + tel.substring(4, 7) + " " + tel.substring(7, 9) + " " + tel.substring(9), x))
                grup.size == 2 && once == "saat" && grup[0].first in 0..23 && grup[1].first in 10..59 -> c.add(ekli("${grup[0].first}.${grup[1].first}", x))
                else -> for (k in i until e) c.add(l[k].ham)
            }
            i = e
        }
        return c.joinToString(" ")
    }
}
