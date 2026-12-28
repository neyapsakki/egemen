package com.bilgin.yaz

/** 1.0.51 — Konuşurken çıkan «ııı», «hmm» gibi sesleri ve takılıp iki kez söylenen küçük sözleri («ben ben», «bunu da bunu da») yazıya geçirmez. Anlamı değiştirebilecek ikilemelere («yavaş yavaş», «bir bir», «çok çok») dokunmaz. */
object Duru {
    private val SES = Regex("^(?:ı{1,}h*|e{3,}h*|hı+m+|h?mm+|ıhm+|öö+)$")
    private val TAKILMA = ("ben sen biz siz bu şu ve ile için ama fakat ki gibi yani şey çünkü eğer bana sana bize size beni seni bizi sizi onu bunu şunu ona buna şuna onun bunun şunun benim senin bizim sizin burada orada şurada bugün yarın hani işte mesela sonra").split(" ").toSet()
    private val EKLI = setOf("de", "da", "ki", "mi", "mı", "için", "gibi", "ile", "bir")
    private fun yalin(s: String) = s.trim { !it.isLetterOrDigit() }.replace('İ', 'i').replace('I', 'ı').lowercase(java.util.Locale.ROOT)
    private fun isaret(s: String) = s.takeLastWhile { !it.isLetterOrDigit() }
    private val HAYALET = com.bilgin.soz.trR("(?iu)(?:^|(?<=[.!?…])\\s*|\\s+)(?:altyazı(?: m\\.? ?k\\.?)?|(?:beni |bizi )?(?:izlediğiniz|dinlediğiniz) için teşekkür(?:ler| ederi[mz])|abone olmayı(?: ve beğenmeyi)? unutmayın)[.!… ]*$")
    /** Sunucu'nun ses tanıması sessizlikte «Altyazı M.K.», «İzlediğiniz için teşekkürler» gibi söylenmemiş söz uydurabiliyor. Telefon duymadıysa sondan atılır. */
    fun hayalet(s: String, telefon: String): String { var x = s; val t = telefon.lowercase(java.util.Locale("tr")); for (i in 0 until 3) { val m = HAYALET.find(x) ?: break; val w = m.value.lowercase(java.util.Locale("tr")); if (("altyaz" in w && "altyaz" in t) || ("için teşekkür" in w && "teşekkür" in t) || ("abone" in w && "abone" in t)) break; x = x.substring(0, m.range.first).trimEnd() }; return x }
    fun yaz(m: String): String {
        if (m.isBlank()) return m; val l = m.split(' ').filter { it.isNotEmpty() }; val o = ArrayList<String>(); var degisti = false; var i = 0
        while (i < l.size) { val w = l[i]; val y = yalin(w)
            if (y.isNotEmpty() && w != "I" && l.size > 1 && SES.matches(y) && w.none { it.isDigit() } && l.getOrNull(i - 1)?.let { yalin(it) !in HARF } != false && l.getOrNull(i + 1)?.let { !yalin(it).startsWith("harf") } != false) {
                val s = isaret(w).filter { it in ".?!" }; if (s.isNotEmpty() && o.isNotEmpty() && o.last().last().isLetterOrDigit()) o[o.size - 1] = o.last() + s
                if (w[0].isUpperCase() && i + 1 < l.size) l.let { (it as MutableList<String>)[i + 1] = Noktala.buyut(it[i + 1]) }; degisti = true; i++; continue }
            // «bunu da bunu da», «ben ben»: ikincisi kalır, baş harfi ilkinden gelir
            var atla = 0; for (n in 2 downTo 1) { if (i + 2 * n > l.size) continue; val a = l.subList(i, i + n); val b = l.subList(i + n, i + 2 * n); if (yalin(a[0]) !in TAKILMA || n == 2 && yalin(a[1]) !in EKLI) continue
                if ((0 until n).all { yalin(a[it]) == yalin(b[it]) } && a.all { x -> isaret(x).let { it.isEmpty() || it == "," } }) { atla = n; break } }
            if (atla > 0) { if (w[0].isUpperCase()) (l as MutableList<String>)[i + atla] = Noktala.buyut(l[i + atla]); degisti = true; i += atla; continue }
            o.add(w); i++ }
        return if (degisti && o.isNotEmpty()) o.joinToString(" ") else m }
    private val HARF = setOf("harf", "harfi", "harfini", "noktasız", "büyük", "küçük")
}
