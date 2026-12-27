package com.bilgin.defter

import android.content.Context

/** Kilitli notlar. Yalnız bu telefonda gizler: listede yazısı görünmez, aramada, sabah özetinde ve söylenen adla bulmada çıkmaz; açmak için telefonun kendi kilidi (parmak izi, desen) sorulur. */
object Kilit {
    private const val AD = "egemen_kilit"
    @Volatile private var l: Set<String>? = null
    /** Kilidi bu kullanımda açılmış notlar; uygulamadan çıkınca yeniden kilitlenir. */
    private val acilan = HashSet<String>()
    private fun hepsi(c: Context) = l ?: (c.getSharedPreferences(AD, Context.MODE_PRIVATE).getStringSet("l", emptySet())!!.toSet()).also { l = it }
    fun kilitli(c: Context, k: String) = k in hepsi(c)
    fun gizli(c: Context, k: String) = kilitli(c, k) && k !in acilan
    /** Kullanıcının koyduğu ad mı, yoksa ilk satırdan kendiliğinden mi oluşmuş: kendiliğinden oluşan da gizlenir. */
    fun adi(n: Not): String { val i = n.satirlar.firstOrNull { it.metin.isNotBlank() }?.metin?.trim() ?: ""; val b = n.baslik.trim(); return if (b.isEmpty() || i.isNotEmpty() && (i.startsWith(b.trimEnd('…', '.').trim()) || Metin.baslikCikar(i).trim() == b)) "" else b }
    fun koy(c: Context, k: String, v: Boolean) { val y = if (v) hepsi(c) + k else hepsi(c) - k; l = y; acilan.remove(k); c.getSharedPreferences(AD, Context.MODE_PRIVATE).edit().putStringSet("l", y).apply() }
    fun ac(k: String) { acilan.add(k) }
    fun kapat(): Boolean { val v = acilan.isNotEmpty(); acilan.clear(); return v }
    fun unut() { l = null; acilan.clear() }
}
