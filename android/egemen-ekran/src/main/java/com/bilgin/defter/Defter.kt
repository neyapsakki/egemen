package com.bilgin.defter

import android.content.ContentValues
import android.content.Context
import android.database.Cursor
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper
import android.os.Handler
import android.os.Looper
import org.json.JSONArray
import org.json.JSONObject
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.UUID

/** Bir not. [surum] her değişiklikte artar: eşitleme sürerken yazılan ezilmesin. */
data class Not(val k: String, val id: Int, val baslik: String, val sabit: Boolean, val degisti: Boolean, val olusturma: String, val guncelleme: String, val tabanBaslik: String, val iz: String, val surum: Int, val satirlar: List<Satir>, val silinen: List<Pair<Int, String>>, val silindi: Boolean, val renk: Int = 0) {
    val acikIs get() = satirlar.count { it.bicim == "todo" && !it.tamam }
    val ek get() = satirlar.count { it.tur == "dosya" }
    /** Listede başlığın altında görünen kısa yazı. */
    val ozet: String get() = satirlar.asSequence().filter { it.yaziMi && it.metin.isNotBlank() && it.metin.trim() != baslik.trim() }.take(4).joinToString("  ") { (if (it.bicim == "todo") (if (it.tamam) "☑ " else "☐ ") else if (it.bicim == "li") "• " else "") + it.metin.replace('\n', ' ').trim() }.take(220)
}

/** Notlar telefonun içinde durur; internet gerekmez. Bütün yazmalar tek yerden, ana iplikten yapılır. */
class Defter private constructor(c: Context) : SQLiteOpenHelper(c.applicationContext, "defter.db", null, 2) {
    private val uyg: Context = c.applicationContext
    companion object {
        @Volatile private var BIR: Defter? = null
        fun al(c: Context): Defter = BIR ?: synchronized(this) { BIR ?: Defter(c).also { BIR = it } }
        fun simdi(): String = SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.US).format(Date())
        fun kimlik(): String = UUID.randomUUID().toString()
        /** «silinen» listesinde resim satırı olduğunu söyler. */
        const val DOSYA = "\u0001dosya"
        /** Bundan uzun yazı parça parça okunur; eski hâli saklanmaz. */
        const val KISA = 600_000
        private const val DAMGA = "guncelleme DESC, rowid DESC"
    }
    override fun onConfigure(d: SQLiteDatabase) { d.enableWriteAheadLogging() }
    override fun onCreate(d: SQLiteDatabase) { d.execSQL("CREATE TABLE notlar (k TEXT PRIMARY KEY, id INTEGER NOT NULL DEFAULT 0, baslik TEXT NOT NULL, sabit INTEGER NOT NULL DEFAULT 0, silindi INTEGER NOT NULL DEFAULT 0, degisti INTEGER NOT NULL DEFAULT 1, olusturma TEXT NOT NULL, guncelleme TEXT NOT NULL, taban_baslik TEXT NOT NULL DEFAULT '', iz TEXT NOT NULL DEFAULT '', surum INTEGER NOT NULL DEFAULT 1, satirlar TEXT NOT NULL, silinen TEXT NOT NULL DEFAULT '[]', ara TEXT NOT NULL DEFAULT '', renk INTEGER NOT NULL DEFAULT 0)"); d.execSQL("CREATE INDEX notlar_id ON notlar(id)"); d.execSQL("CREATE TABLE eskiler (no INTEGER PRIMARY KEY AUTOINCREMENT, k TEXT NOT NULL, an INTEGER NOT NULL, baslik TEXT NOT NULL, satirlar TEXT NOT NULL)"); d.execSQL("CREATE INDEX eskiler_k ON eskiler(k, an)"); d.execSQL("CREATE TABLE cop (no INTEGER PRIMARY KEY AUTOINCREMENT, k TEXT NOT NULL, an INTEGER NOT NULL, baslik TEXT NOT NULL, satirlar TEXT NOT NULL, renk INTEGER NOT NULL DEFAULT 0)"); tabloKur(d) }
    private fun tabloKur(d: SQLiteDatabase) { d.execSQL("CREATE TABLE tablolar (k TEXT PRIMARY KEY, ad TEXT NOT NULL, icerik TEXT NOT NULL, ozet TEXT NOT NULL DEFAULT '', ara TEXT NOT NULL DEFAULT '', sabit INTEGER NOT NULL DEFAULT 0, olusturma TEXT NOT NULL, guncelleme TEXT NOT NULL, silindi INTEGER NOT NULL DEFAULT 0, degisti INTEGER NOT NULL DEFAULT 1, iz TEXT NOT NULL DEFAULT '')"); d.execSQL("CREATE TABLE tablo_eski (no INTEGER PRIMARY KEY AUTOINCREMENT, k TEXT NOT NULL, an INTEGER NOT NULL, icerik TEXT NOT NULL)") }
    override fun onUpgrade(d: SQLiteDatabase, e: Int, y: Int) { if (e < 2) tabloKur(d) }

    // ---- dinleyenler (açık ekran tazelensin, açık not önce kaydedilsin)
    val dinleyen = LinkedHashSet<() -> Unit>(); var once: (() -> Unit)? = null
    private val ana = Handler(Looper.getMainLooper())
    private fun haber() { val f = { dinleyen.toList().forEach { it() } }; if (Looper.myLooper() == Looper.getMainLooper()) f() else ana.post(f) }
    /** Çöpten dönen notun telefondaki resimleri yeni kimlikle kopyalanır. */
    var ekTasi: ((List<Satir>) -> List<Satir>)? = null
    /** Telefonda bir şey değişince çağrılır (eşitleme kurulsun). */
    var degisince: (() -> Unit)? = null

    private fun oku(c: Cursor): Not { val s = { a: String -> c.getString(c.getColumnIndexOrThrow(a)) }; val i = { a: String -> c.getInt(c.getColumnIndexOrThrow(a)) }; val x = JSONArray(s("silinen"))
        return Not(s("k"), i("id"), s("baslik"), i("sabit") == 1, i("degisti") == 1, s("olusturma"), s("guncelleme"), s("taban_baslik"), s("iz"), i("surum"), Satir.liste(JSONArray(c.getString(c.getColumnIndexOrThrow("satirlar")) ?: uzun("notlar", "k = ?", s("k"), "satirlar") ?: "[]")), (0 until x.length()).map { x.getJSONObject(it).let { o -> o.getInt("id") to o.getString("taban") } }, i("silindi") == 1, i("renk")) }
    /** Çok uzun notun yazısı parça parça okunur: tek satırda 2 MB sınırı var. */
    private val SUTUN = "k, id, baslik, sabit, silindi, degisti, olusturma, guncelleme, taban_baslik, iz, surum, silinen, renk, CASE WHEN length(satirlar) < $KISA THEN satirlar END AS satirlar"
    private fun sec(kosul: String, vararg a: String, sira: String = DAMGA, en: Int = -1): List<Not> = readableDatabase.rawQuery("SELECT $SUTUN FROM notlar WHERE $kosul ORDER BY $sira LIMIT $en", a).use { c -> val l = ArrayList<Not>(); while (c.moveToNext()) l.add(oku(c)); l }
    private fun yaz(n: Not) { val v = ContentValues().apply { put("k", n.k); put("id", n.id); put("baslik", n.baslik); put("sabit", if (n.sabit) 1 else 0); put("silindi", if (n.silindi) 1 else 0); put("degisti", if (n.degisti) 1 else 0); put("olusturma", n.olusturma); put("guncelleme", n.guncelleme); put("taban_baslik", n.tabanBaslik); put("iz", n.iz); put("surum", n.surum); put("renk", n.renk)
        put("satirlar", JSONArray(n.satirlar.map { it.json() }).toString()); put("silinen", JSONArray(n.silinen.map { JSONObject().put("id", it.first).put("taban", it.second) }).toString()); put("ara", Metin.sade(n.baslik + "\n" + n.satirlar.joinToString("\n") { it.metin + " " + it.dosyaAd })) }
        writableDatabase.insertWithOnConflict("notlar", null, v, SQLiteDatabase.CONFLICT_REPLACE) }

    /** Boş açılıp hiçbir şey yazılmamış not listede çıkmaz. */
    @Synchronized fun liste(ara: String = "", en: Int = -1): List<Not> { val (k, a) = kosul(ara); return sec(k, *a, sira = "sabit DESC, $DAMGA", en = en).filter { !Kilit.kilitli(uyg, it.k) } }
    private fun kosul(ara: String): Pair<String, Array<String>> { val s = Metin.sade(ara).split(Regex("\\s+")).filter { it.isNotEmpty() }
        return (listOf("silindi = 0") + s.map { "ara LIKE ? ESCAPE '\\'" }).joinToString(" AND ") to s.map { "%" + it.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%" }.toTypedArray() }
    /** Listede yer ayırmaya yeten kadarı; notun kendisi ekrana gelince okunur. Binlerce notta da hızlıdır. */
    data class Bas(val k: String, val sabit: Boolean, val guncelleme: String, val surum: Int, val renk: Int)
    @Synchronized fun basliklar(ara: String = ""): List<Bas> { val (k, a) = kosul(ara); return readableDatabase.rawQuery("SELECT k, sabit, guncelleme, surum, renk FROM notlar WHERE $k AND (trim(baslik) <> '' OR satirlar <> '[]') ORDER BY sabit DESC, $DAMGA", a).use { c -> val l = ArrayList<Bas>(c.count); while (c.moveToNext()) l.add(Bas(c.getString(0), c.getInt(1) == 1, c.getString(2), c.getInt(3), c.getInt(4))); l }.let { l -> if (ara.isBlank()) l else { val s = Metin.sade(ara).split(Regex("\\s+")).filter { it.isNotEmpty() }; l.filter { b -> !Kilit.gizli(uyg, b.k) || Metin.sade(al(b.k)?.let { Kilit.adi(it) } ?: "").let { ad -> s.all { it in ad } } } } } }
    /** Notlarda geçen #etiketler, sık geçenden aza; kilitli notlara bakılmaz. */
    @Synchronized fun etiketler(): List<String> = readableDatabase.rawQuery("SELECT k, baslik, satirlar FROM notlar WHERE silindi = 0 AND (baslik LIKE '%#%' OR satirlar LIKE '%#%')", null).use { c -> val l = ArrayList<String>(); while (c.moveToNext()) if (!Kilit.gizli(uyg, c.getString(0))) l.add(c.getString(1) + "\n" + try { val a = org.json.JSONArray(c.getString(2)); (0 until a.length()).joinToString("\n") { a.getJSONObject(it).optString("metin") } } catch (_: Exception) { "" }); Bag.say(l.asSequence()) }
    /** Yedek için: silinmemiş notların hepsi (kilitliler dahil). */
    @Synchronized fun tumu(): List<Not> = sec("silindi = 0").filter { it.baslik.isNotBlank() || it.satirlar.isNotEmpty() }
    /** Yedekten gelen not yeni not gibi eklenir; kimliği boştaysa korunur (kilidi de öyle). */
    @Synchronized fun yedekten(k: String, baslik: String, l: List<Satir>, renk: Int, sabit: Boolean, guncelleme: String) { val z = guncelleme.ifBlank { simdi() }; val ky = if (al(k) == null) k else kimlik(); yaz(Not(ky, 0, baslik, sabit, true, z, z, "", "", 1, l.map { it.copy(k = if (it.tur == "dosya") it.k else kimlik(), id = 0, taban = null, d = true) }, emptyList(), false, renk)); if (ky != k && Kilit.kilitli(uyg, k)) Kilit.koy(uyg, ky, true); haber(); degisince?.invoke() }
    @Synchronized fun al(k: String): Not? = sec("k = ?", k).firstOrNull()
    /** Yeni not. Söylenmiş sözse [metin] satırı olur; kısa söz yalnız başlıktır. */
    @Synchronized fun yeni(baslik: String, paragraflar: List<Paragraf> = emptyList(), kaynak: String = "", adres: String = ""): Not { val z = simdi(); val l = paragraflar.map { Satir(kimlik(), 0, "yazi", it.metin, it.bicim, it.tamam, d = true) } + if (kaynak.isEmpty() && adres.isEmpty()) emptyList() else listOf(Satir(kimlik(), 0, "yazi", (kaynak + " " + adres).trim(), "p", d = true))
        val n = Not(kimlik(), 0, baslik, false, true, z, z, "", "", 1, l, emptyList(), false); yaz(n); haber(); if (baslik.isNotBlank() || l.isNotEmpty()) degisince?.invoke(); return n }
    /** Söylenen, seçilen ya da paylaşılan yazıdan not: kısa söz başlıktır, uzun yazı satır satır altına yazılır. */
    fun yazidan(m: String, kaynak: String = "", adres: String = ""): Not { val x = Metin.ilkBuyuk(m); val l = x.lines().map { it.trimEnd() }.dropWhile { it.isBlank() }.dropLastWhile { it.isBlank() }; val b = Metin.baslikCikar(l.firstOrNull() ?: "Not"); return yeni(b, if (l.size <= 1 && b.trimEnd('…').length >= x.trim().trimEnd('.', ',', ';', ':').length) emptyList() else (if (l.first().trim().trimEnd('.', ':') == b) l.drop(1).dropWhile { it.isBlank() } else l).map { Paragraf(it) }, kaynak, adres) }
    // ---- eski hâller: yazarken 10 dakikada bir, eşitlemeden başka hâli gelince her seferinde; not başına en çok 30, 90 gün
    data class Eski(val no: Long, val an: Long, val baslik: String, val satirlar: List<Satir>)
    private fun eskiKoy(n: Not, hemen: Boolean) { val metin = n.satirlar.filter { it.yaziMi }; if (metin.none { it.metin.isNotBlank() } && n.baslik.isBlank()) return; val z = System.currentTimeMillis(); val d = writableDatabase; val y = JSONArray(metin.map { it.json() }).toString(); if (y.length > KISA) return
        val son = d.rawQuery("SELECT an, satirlar, baslik FROM eskiler WHERE k = ? ORDER BY no DESC LIMIT 1", arrayOf(n.k)).use { if (it.moveToFirst()) Triple(it.getLong(0), it.getString(1), it.getString(2)) else null }
        if (son != null && (!hemen && z - son.first in 0 until 600_000 || son.second == y && son.third == n.baslik)) return
        d.insert("eskiler", null, ContentValues().apply { put("k", n.k); put("an", z); put("baslik", n.baslik); put("satirlar", y) }); d.execSQL("DELETE FROM eskiler WHERE an < ? OR (k = ? AND no NOT IN (SELECT no FROM eskiler WHERE k = ? ORDER BY no DESC LIMIT 30))", arrayOf<Any>(z - 90L * 86400_000, n.k, n.k)) }
    @Synchronized fun eskiler(k: String): List<Eski> = readableDatabase.rawQuery("SELECT no, an, baslik, satirlar FROM eskiler WHERE k = ? ORDER BY no DESC", arrayOf(k)).use { c -> val l = ArrayList<Eski>(); while (c.moveToNext()) l.add(Eski(c.getLong(0), c.getLong(1), c.getString(2), Satir.liste(JSONArray(c.getString(3))))); l }
    /** Eski hâline döner; şimdiki hâli de eskiler arasında kalır. */
    @Synchronized fun eskiyeDon(k: String, e: Eski): Not? { al(k)?.let { eskiKoy(it, true) }; return kaydet(k, e.baslik, Metin.paragraflar(e.satirlar)) }
    @Synchronized fun renkle(k: String, r: Int) { writableDatabase.execSQL("UPDATE notlar SET renk = ? WHERE k = ?", arrayOf<Any>(r, k)); haber() }
    /** Yazı alanından kaydeder. Döner: kaydedilen hâli (değişmediyse eskisi). */
    @Synchronized fun kaydet(k: String, baslik: String, p: List<Paragraf>): Not? { val n = al(k) ?: return null; if (n.silindi) return n; val s = Metin.kaydet(n.satirlar, p) { kimlik() }; if (!s.degisti && baslik == n.baslik) return n
        eskiKoy(n, false)
        val y = n.copy(baslik = baslik, satirlar = s.satirlar, silinen = n.silinen + s.silinen, degisti = true, guncelleme = simdi(), surum = n.surum + 1); yaz(y); haber(); degisince?.invoke(); return y }
    /** Notun sonuna ekler (kendi biçimiyle: yapılacaklar listesiyse kutucuklu). */
    @Synchronized fun ekle(k: String, metin: String): Not? { val n = al(k) ?: return null; val son = n.satirlar.lastOrNull { it.yaziMi && it.metin.isNotBlank() }?.bicim ?: "p"; val y = n.copy(satirlar = n.satirlar + Metin.ekParagraflar(n.baslik, metin, son).map { Satir(kimlik(), 0, "yazi", it.metin, it.bicim, false, d = true) }, degisti = true, guncelleme = simdi(), surum = n.surum + 1); yaz(y); haber(); degisince?.invoke(); return y }
    /** Bütün notlardaki yapılmamış işler, not not (kilitliler hariç): (not, [(paragraf sırası, yazı)]). */
    class Acik(val k: String, val ad: String, val isler: List<Pair<Int, String>>)
    @Synchronized fun acikIsler(): List<Acik> = sec("silindi = 0 AND satirlar LIKE '%\"bicim\":\"todo\"%'", sira = "sabit DESC, $DAMGA").filter { !Kilit.kilitli(uyg, it.k) }.mapNotNull { n -> val l = Metin.paragraflar(n.satirlar).mapIndexedNotNull { i, p -> if (p.bicim == "todo" && !p.tamam && p.metin.isNotBlank()) i to p.metin else null }
        if (l.isEmpty()) null else Acik(n.k, n.baslik.ifBlank { Metin.baslikCikar(n.satirlar.firstOrNull { it.metin.isNotBlank() }?.metin ?: "") }.ifBlank { "Adsız not" }, l) }
    /** Listeden işaretleme: not bu arada değiştiyse yazısı aynı olan satır bulunur; bulunamazsa dokunulmaz. */
    @Synchronized fun isaretle(k: String, sira: Int, metin: String, v: Boolean): Boolean { val n = al(k) ?: return false; val p = Metin.paragraflar(n.satirlar); val i = if (p.getOrNull(sira)?.let { it.bicim == "todo" && it.metin == metin } == true) sira else p.indexOfFirst { it.bicim == "todo" && it.metin == metin && it.tamam != v }; if (i < 0) return false; kaydet(k, n.baslik, p.mapIndexed { j, x -> if (j == i) Paragraf(x.metin, x.bicim, v) else x }); return true }
    @Synchronized fun sabitle(k: String, v: Boolean) { val n = al(k) ?: return; yaz(n.copy(sabit = v, degisti = true, surum = n.surum + 1)); haber(); degisince?.invoke() }
    // ---- çöp kutusu
    data class Cop(val no: Long, val k: String, val an: Long, val baslik: String)
    @Synchronized fun cop(): List<Cop> { writableDatabase.execSQL("DELETE FROM cop WHERE an < ?", arrayOf<Any>(System.currentTimeMillis() - 30L * 86400_000)); return readableDatabase.rawQuery("SELECT no, k, an, baslik FROM cop ORDER BY no DESC", null).use { c -> val l = ArrayList<Cop>(); while (c.moveToNext()) l.add(Cop(c.getLong(0), c.getString(1), c.getLong(2), c.getString(3))); l } }
    /** Çöpten alınan not yeni not olarak döner (Depo'dakine karışmaz); resim ve dosya ekleri Depo'nun çöpünde kalır. */
    @Synchronized fun coptenAl(no: Long): Not? { val (b, s, r) = readableDatabase.rawQuery("SELECT baslik, renk FROM cop WHERE no = ?", arrayOf(no.toString())).use { if (it.moveToFirst()) it.getString(0) to it.getInt(1) else null }?.let { (b, r) -> Triple(b, uzun("cop", "no = ?", no.toString(), "satirlar") ?: "[]", r) } ?: return null
        val n = yeni(b, Metin.paragraflar(Satir.liste(JSONArray(s)))); if (r > 0) renkle(n.k, r); cop().firstOrNull { it.no == no }?.let { if (Kilit.kilitli(uyg, it.k)) Kilit.koy(uyg, n.k, true) }; ekTasi?.invoke(Satir.liste(JSONArray(s)).filter { it.tur == "dosya" })?.takeIf { it.isNotEmpty() }?.let { ekKoy(n.k, it) }; writableDatabase.delete("cop", "no = ?", arrayOf(no.toString())); return n }
    @Synchronized fun copBosalt() { writableDatabase.delete("cop", null, null) }
    /** Siler; Depo'ya gitmiş not Depo'da çöp kutusuna gider. */
    @Synchronized fun sil(k: String) { val n = al(k) ?: return; if (n.id == 0 && n.baslik.isBlank() && n.satirlar.isEmpty()) writableDatabase.delete("notlar", "k = ?", arrayOf(k)) else { writableDatabase.insert("cop", null, ContentValues().apply { put("k", k); put("an", System.currentTimeMillis()); put("baslik", n.baslik); put("satirlar", JSONArray(n.satirlar.map { it.json() }).toString()); put("renk", n.renk) }); yaz(n.copy(silindi = true, degisti = true, surum = n.surum + 1)) }; haber(); degisince?.invoke() }
    @Synchronized fun silmeyiGeriAl(k: String) { val n = al(k) ?: run { cop().firstOrNull { it.k == k }?.let { coptenAl(it.no) }; return }; writableDatabase.delete("cop", "k = ?", arrayOf(k)); yaz(n.copy(silindi = false, degisti = true, surum = n.surum + 1, satirlar = n.satirlar)); haber(); degisince?.invoke() }
    /** Söylenen ada en uygun not: tam ad, sonra adında geçen (en yenisi). */
    @Synchronized fun bul(ad: String): List<Not> { val s = Metin.sade(ad).trim(); if (s.length < 2) return emptyList(); class A(val k: String, val baslik: String); val l = readableDatabase.rawQuery("SELECT k, baslik FROM notlar WHERE silindi = 0 AND trim(baslik) <> '' ORDER BY sabit DESC, $DAMGA", null).use { c -> val x = ArrayList<A>(); while (c.moveToNext()) x.add(A(c.getString(0), c.getString(1))); x }; return ( l.filter { Metin.sade(it.baslik).trim() == s }.ifEmpty { l.filter { Regex("(?:^|\\W)" + Regex.escape(s)).containsMatchIn(Metin.sade(it.baslik)) } }).filter { !Kilit.kilitli(uyg, it.k) }.take(12).mapNotNull { al(it.k) } }

    // ---- resimler (dosyası telefonda durur; bkz. Ekler)
    @Synchronized fun ekKoy(k: String, l: List<Satir>) { val n = al(k) ?: return; yaz(n.copy(satirlar = n.satirlar + l, degisti = true, guncelleme = simdi(), surum = n.surum + 1)); haber(); degisince?.invoke() }
    /** Depo'ya gitmişse oradaki çöpe gider (30 gün). */
    @Synchronized fun ekSil(k: String, s: String) { val n = al(k) ?: return; val x = n.satirlar.firstOrNull { it.k == s && it.tur == "dosya" } ?: return; yaz(n.copy(satirlar = n.satirlar - x, silinen = if (x.id > 0) n.silinen + (x.id to DOSYA) else n.silinen, degisti = true, guncelleme = simdi(), surum = n.surum + 1)); haber(); degisince?.invoke() }
    /** Depo'ya gidecek resimler: (Depo'daki not, telefondaki not, satır). */
    @Synchronized fun ekGidecek(): List<Triple<Int, String, Satir>> = sec("id > 0 AND silindi = 0 AND satirlar LIKE '%\"tur\":\"dosya\"%'").flatMap { n -> n.satirlar.filter { it.tur == "dosya" && it.id == 0 }.map { Triple(n.id, n.k, it) } }
    @Synchronized fun ekGitti(k: String, s: String, id: Int) { val n = al(k) ?: return; yaz(n.copy(satirlar = n.satirlar.map { if (it.k == s) it.copy(id = id) else it })) }
    /** Hiçbir notta, çöpte kalmamış resim kimlikleri dışındakiler. */
    @Synchronized fun ekKullanilan(): Set<String> { val r = Regex("\"k\":\"([^\"]+)\""); val l = HashSet<String>(); for (t in listOf("notlar", "cop")) readableDatabase.rawQuery("SELECT satirlar FROM $t WHERE satirlar LIKE '%\"tur\":\"dosya\"%'", null).use { c -> while (c.moveToNext()) r.findAll(c.getString(0)).forEach { l.add(it.groupValues[1]) } }; return l }

    // ---- tablolar
    data class Tablo(val k: String, val ad: String, val ozet: String, val sabit: Boolean, val guncelleme: String)
    @Synchronized fun tablolar(ara: String = ""): List<Tablo> { val s = Metin.sade(ara).split(Regex("\\s+")).filter { it.isNotEmpty() }; return readableDatabase.rawQuery("SELECT k, ad, ozet, sabit, guncelleme FROM tablolar WHERE silindi = 0" + s.joinToString("") { " AND ara LIKE ? ESCAPE '\\'" } + " ORDER BY sabit DESC, guncelleme DESC", s.map { "%" + it.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%" }.toTypedArray()).use { c -> val l = ArrayList<Tablo>(); while (c.moveToNext()) l.add(Tablo(c.getString(0), c.getString(1), c.getString(2), c.getInt(3) == 1, c.getString(4))); l } }
    /** Büyük içerik parça parça okunur (tek satırda 2 MB sınırı var). */
    private fun uzun(tablo: String, kosul: String, a: String, icerik: String = "icerik"): String? { val n = readableDatabase.rawQuery("SELECT length($icerik) FROM $tablo WHERE $kosul", arrayOf(a)).use { if (it.moveToFirst()) it.getInt(0) else return null }; val s = StringBuilder(n); var i = 1; while (i <= n) { s.append(readableDatabase.rawQuery("SELECT substr($icerik, $i, 300000) FROM $tablo WHERE $kosul", arrayOf(a)).use { it.moveToFirst(); it.getString(0) }); i += 300000 }; return s.toString() }
    @Synchronized fun tabloAl(k: String): Pair<String, String>? { val ad = readableDatabase.rawQuery("SELECT ad FROM tablolar WHERE k = ? AND silindi = 0", arrayOf(k)).use { if (it.moveToFirst()) it.getString(0) else null } ?: return null; return ad to (uzun("tablolar", "k = ?", k) ?: return null) }
    /** [ara]: içindeki yazılar, aramada bulunsun. */
    @Synchronized fun tabloYaz(k: String?, ad: String, icerik: String, ozet: String, ara: String): String { val z = simdi(); val ky = k ?: kimlik(); val v = ContentValues().apply { put("ad", ad); put("icerik", icerik); put("ozet", ozet); put("ara", Metin.sade("$ad\n$ara").take(100000)); put("guncelleme", z); put("degisti", 1) }
        if (k != null) { val son = readableDatabase.rawQuery("SELECT an FROM tablo_eski WHERE k = ? ORDER BY no DESC LIMIT 1", arrayOf(k)).use { if (it.moveToFirst()) it.getLong(0) else 0L }; val s = System.currentTimeMillis(); if (s - son !in 0 until 600_000) uzun("tablolar", "k = ?", k)?.takeIf { it != icerik }?.let { e -> writableDatabase.insert("tablo_eski", null, ContentValues().apply { put("k", k); put("an", s); put("icerik", e) }); writableDatabase.execSQL("DELETE FROM tablo_eski WHERE an < ? OR (k = ? AND no NOT IN (SELECT no FROM tablo_eski WHERE k = ? ORDER BY no DESC LIMIT 20))", arrayOf<Any>(s - 30L * 86400_000, k, k)) } }
        if (k == null || writableDatabase.update("tablolar", v, "k = ?", arrayOf(ky)) == 0) { v.put("k", ky); v.put("olusturma", z); writableDatabase.insertWithOnConflict("tablolar", null, v, SQLiteDatabase.CONFLICT_REPLACE) }; degisince?.invoke(); return ky }
    /** Excel kopyası Depo'ya gidecek olanlar: (kimlik, ad). Gönderirken yeniden yazılırsa «degisti» 1'e döner, sonra bir daha gider. Silinen gitmez, Depo'daki kopyası durur. */
    @Synchronized fun tabloGidecek(): List<Pair<String, String>> = readableDatabase.rawQuery("SELECT k, ad FROM tablolar WHERE degisti > 0 AND silindi = 0 AND ozet NOT IN ('', 'boş') ORDER BY guncelleme LIMIT 50", null).use { c -> val l = ArrayList<Pair<String, String>>(); while (c.moveToNext()) l.add(c.getString(0) to c.getString(1)); l }
    @Synchronized fun tabloGidiyor(k: String): String? { writableDatabase.execSQL("UPDATE tablolar SET degisti = 2 WHERE k = ?", arrayOf<Any>(k)); return tabloAl(k)?.second }
    @Synchronized fun tabloGitti(k: String) { writableDatabase.execSQL("UPDATE tablolar SET degisti = 0 WHERE k = ? AND degisti = 2", arrayOf<Any>(k)) }
    @Synchronized fun tabloSabit(k: String, v: Boolean) { writableDatabase.execSQL("UPDATE tablolar SET sabit = ? WHERE k = ?", arrayOf<Any>(if (v) 1 else 0, k)) }
    @Synchronized fun tabloSil(k: String, sil: Boolean = true) { writableDatabase.execSQL("UPDATE tablolar SET silindi = ?, degisti = 1, guncelleme = ? WHERE k = ?", arrayOf<Any>(if (sil) 1 else 0, simdi(), k)) }
    /** Silinen tablolar 30 gün durur. */
    @Synchronized fun tabloCop(): List<Tablo> { val sinir = SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.US).format(Date(System.currentTimeMillis() - 30L * 86400_000)); writableDatabase.delete("tablolar", "silindi = 1 AND guncelleme < ?", arrayOf(sinir)); return readableDatabase.rawQuery("SELECT k, ad, ozet, sabit, guncelleme FROM tablolar WHERE silindi = 1 ORDER BY guncelleme DESC", null).use { c -> val l = ArrayList<Tablo>(); while (c.moveToNext()) l.add(Tablo(c.getString(0), c.getString(1), c.getString(2), false, c.getString(4))); l } }
    @Synchronized fun tabloCopBosalt() { writableDatabase.delete("tablolar", "silindi = 1", null) }
    @Synchronized fun tabloEskiler(k: String): List<Pair<Long, Long>> = readableDatabase.rawQuery("SELECT no, an FROM tablo_eski WHERE k = ? ORDER BY no DESC", arrayOf(k)).use { c -> val l = ArrayList<Pair<Long, Long>>(); while (c.moveToNext()) l.add(c.getLong(0) to c.getLong(1)); l }
    @Synchronized fun tabloEski(no: Long): String? = uzun("tablo_eski", "no = ?", no.toString())

    // ---- eşitleme
    /** Depo'ya gidecekler; bir seferde en çok 200. */
    @Synchronized fun degisenler(): List<Not> = sec("degisti = 1 AND (silindi = 1 OR id > 0 OR trim(baslik) <> '' OR satirlar <> '[]')", en = 200).filter { it.silindi || it.id > 0 || it.baslik.isNotBlank() || it.satirlar.any { s -> s.metin.isNotBlank() || s.tur == "dosya" } }
    @Synchronized fun bilinen(): JSONObject { val o = JSONObject(); readableDatabase.rawQuery("SELECT id, iz FROM notlar WHERE id > 0 AND iz <> ''", null).use { c -> while (c.moveToNext()) o.put(c.getInt(0).toString(), c.getString(1)) }; return o }
    fun paket(l: List<Not>): JSONArray = JSONArray(l.map { n -> JSONObject().put("k", n.k).put("id", n.id).apply { if (n.silindi) put("silindi", true) else { put("baslik", n.baslik.ifBlank { Metin.baslikCikar(n.satirlar.firstOrNull { it.metin.isNotBlank() }?.metin ?: "Not") }); put("taban_baslik", n.tabanBaslik); put("sabit", n.sabit); put("satirlar", JSONArray(n.satirlar.filterNot { it.tur == "dosya" && it.id == 0 }.map { it.json() })); put("silinen", JSONArray(n.silinen.map { JSONObject().put("id", it.first).put("taban", it.second).apply { if (it.second == DOSYA) put("dosya", true) } })) } } })
    /** Depo'nun cevabı. [giden]: yollanan notların o anki hâli. */
    @Synchronized fun uygula(giden: List<Not>, c: JSONObject): Int { var n = 0; val es = c.optJSONObject("eslesme") ?: JSONObject(); val hatali = c.optJSONArray("hatalar")?.let { a -> (0 until a.length()).map { a.getJSONObject(it).optString("k") }.toSet() } ?: emptySet(); val d = writableDatabase; d.beginTransaction()
        try {
            for (g in giden) { if (g.k in hatali) continue; val s = al(g.k) ?: continue; val id = es.optInt(g.k, s.id)
                if (s.surum == g.surum) { if (g.silindi) { d.delete("notlar", "k = ?", arrayOf(g.k)); n++ } else yaz(s.copy(id = id, degisti = false, tabanBaslik = s.baslik, silinen = emptyList(), satirlar = s.satirlar.map { x -> x.copy(id = es.optInt(x.k, x.id), d = false, taban = null) })) }
                else { val gs = g.satirlar.associateBy { it.k }      // giderken yazılmaya devam edildi: yeni kimlikler işlenir, sonraki yazılanlar sonraki sefere
                    yaz(s.copy(id = id, tabanBaslik = g.baslik, silinen = s.silinen.filter { it !in g.silinen }, satirlar = s.satirlar.map { x -> val o = gs[x.k]; if (o == null || !o.d) x else if (x.metin == o.metin && x.bicim == o.bicim && x.tamam == o.tamam) x.copy(id = es.optInt(x.k, x.id), d = false, taban = null) else x.copy(id = es.optInt(x.k, x.id), d = true, taban = o.metin) })) } }
            val a = c.optJSONArray("notlar") ?: JSONArray()
            for (i in 0 until a.length()) { val o = a.getJSONObject(i); val id = o.getInt("id"); val e = sec("id = ?", id.toString()).firstOrNull(); if (e != null && e.degisti) continue; val ek = e?.satirlar?.filter { it.id > 0 }?.associateBy { it.id } ?: emptyMap()
                val l = Satir.liste(o.getJSONArray("satirlar")).map { it.copy(k = ek[it.id]?.k ?: "s${it.id}", d = false, taban = null) } + (e?.satirlar?.filter { it.tur == "dosya" && it.id == 0 } ?: emptyList())      // daha gitmemiş resimler
                if (e != null && (e.baslik != o.optString("baslik") || e.satirlar.filter { it.yaziMi }.map { it.metin } != l.filter { it.yaziMi }.map { it.metin })) eskiKoy(e, true)
                yaz(Not(e?.k ?: "d$id", id, o.optString("baslik"), o.optInt("sabit") == 1, false, o.optString("olusturma"), maxOf(o.optString("guncelleme"), if (e != null && e.baslik == o.optString("baslik") && e.satirlar.map { it.metin } == l.map { it.metin }) e.guncelleme else ""), o.optString("baslik"), o.optString("iz"), (e?.surum ?: 0) + 1, l, emptyList(), false, e?.renk ?: 0)); n++ }
            val idler = c.optJSONArray("idler"); if (idler != null) { val v = (0 until idler.length()).map { idler.getInt(it) }.toSet(); val yok = sec("id > 0 AND degisti = 0").filter { it.id !in v }
                // Depo'nun boş ya da yarım cevabı telefondaki notları silmesin
                if (v.isNotEmpty() || yok.size <= 1) for (x in yok) { d.delete("notlar", "k = ?", arrayOf(x.k)); n++ } }
            d.setTransactionSuccessful()
        } finally { d.endTransaction() }
        if (n > 0) haber(); return n }
    @Synchronized fun say() = readableDatabase.rawQuery("SELECT COUNT(*), SUM(degisti) FROM notlar WHERE silindi = 0 OR degisti = 1", null).use { it.moveToFirst(); it.getInt(0) to it.getInt(1) }
}
