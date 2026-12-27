package com.bilgin.soz

/** 1.0.45 — «Claude'a merhaba yaz gönder», «ChatGPT'ye bugün hava nasıl diye sor», «Claude'a de ki devam et»: uygulama açılır, söz yazılır, istenmişse gönderilir. «Aç» demek gerekmez. Android'e bağımlı değildir. */
object YapayaSoz {
    private const val AD = "claude|cloud|klod|clod|klaud|kloud|chat ?gpt|çet ?gpt|gpt|gemini|cemini|copilot|deep ?seek|perplexity|grok"
    private const val KIP = "(?:er misin|ar mısın|ır mısın|ir misin|sene|sana|iver|ıver|r misin|in|ın)?"
    private const val SONU = "(?:[\\s,.]*(?:ve\\s+|sonra\\s+|sonra da\\s+)?((?:gönder|yolla|ilet)$KIP(?:\\s+gitsin)?|(?:gönder|yolla)(?:e|a| tuşuna| düğmesine)? bas$KIP))?[\\s.!?]*$"
    private val BAS = rx("^(?:(?:hadi|şimdi|git|aç)\\s+)*($AD)(?:\\s+uygulamasın)?\\s*['’]?\\s*(?:y?[ea]|d[ea]|t[ea]|n[ea]|y?[ıiuü]|den|dan|ten|tan)\\s*[,:]?\\s+(.{2,1500})$", true)
    private val DE_KI = rx("^(?:şunu\\s+|bunu\\s+|bir\\s+)?(?:de ki|sor|söyle|şöyle de|(yaz)$KIP)(?:\\s*[:,.]\\s*|\\s+)(?:bakalım\\s+|ki\\s+)?(.{2,1500}?)$SONU", true)
    private val DIYE = rx("^(?:şunu\\s+|bunu\\s+)?(.{1,1500}?)\\s*[,:]?\\s+(?:diye\\s+)?(?:(sor|söyle|de|ilet)$KIP|(yaz|yazıp|yazarak)$KIP)$SONU", true)
    private val MESAJI = rx("^(.{2,1500}?)\\s+(?:diye\\s+)?(?:bir\\s+)?mesaj(?:ı|ını)?\\s+(?:gönder|yolla|at|yaz)$KIP[\\s.!?]*$|^(?:bir\\s+)?mesaj\\s+(?:gönder|yolla|at|yaz)$KIP[\\s,:]+(.{2,1500}?)(?:\\s+diye)?[\\s.!?]*$", true)
    private val DEGIL = rx("^(?:geç|gir|git|dön|bak)(?!\\p{L})|^(?:aç|açıp)(?!\\p{L})|(?:^|\\s)(?:hatırlat|not al)(?!\\p{L})|^(?:ne|bir şey|bir soru|soru)$", true)
    private fun ic(x: String) = ZamanSoz.buyut(x.trim().trim('"', '«', '»', '“', '”', ',', ':', ' '))
    /** Yüklü uygulama yoksa ya da söz bu biçimde değilse null. */
    fun coz(m0: String, uygulamaVar: (String) -> Boolean): List<Zincir.Adim>? { val m = Zincir.temizle(m0).trim(); val g = BAS.find(m) ?: return null; val ad = g[1]!!; val k = g[2]!!.trim(); if (DEGIL.containsMatchIn(k) || !uygulamaVar(ad)) return null
        fun son(x: String, gonder: Boolean): List<Zincir.Adim>? { val y = ic(x); return if (y.length < 2 || rx("^(?:şunu|bunu|bir şey|bir soru|soru|onu)$", true).matches(y)) null else listOf(Zincir.Adim.Ac(ad), Zincir.Adim.Yaz(y, gonder)) }
        DE_KI.find(k)?.let { q -> return son(q[2]!!, q[1] == null || q[3] != null) }
        MESAJI.find(k)?.let { q -> return son(q[1] ?: q[2]!!, true) }
        DIYE.find(k)?.let { q -> return son(q[1]!!, q[2] != null || q[4] != null) }
        return null }
}
