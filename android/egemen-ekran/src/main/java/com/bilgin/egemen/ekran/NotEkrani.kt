package com.bilgin.egemen.ekran

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.graphics.BitmapFactory
import android.graphics.Color
import android.net.Uri
import android.text.Editable
import android.text.InputType
import android.text.TextUtils
import android.text.TextWatcher
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.inputmethod.EditorInfo
import android.widget.BaseAdapter
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ListView
import android.widget.ScrollView
import android.widget.TextView
import com.bilgin.defter.Defter
import com.bilgin.defter.Esitleme
import com.bilgin.defter.Metin
import com.bilgin.defter.Not
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Locale

/** Notlar: üstte arama, altında gün gün notlar; dokununca yazma sayfası. Kaydet düğmesi yoktur, yazdıkça kaydedilir. */
class NotEkrani(private val e: EvActivity) {
    private val t = e.t; private val d = Defter.al(e); private val a = Ayar(e); val kok = FrameLayout(e)
    private var ara = ""; private var satirlar: List<Any> = emptyList(); private lateinit var durum: TextView; private lateinit var bos: LinearLayout; private lateinit var liste: ListView; private lateinit var araKutu: EditText; private lateinit var yeniler: LinearLayout
    private val TR = Locale("tr"); private val YMD = SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.US)
    var acikNot: String? = null; private set

    // ================================================================ liste
    private fun listeKur() { val s = t.sutun()
        val u = t.satir().apply { setPadding(t.dp(22), t.dp(18), t.dp(10), 0); addView(t.metin("Notlar", 31f, tip = t.baslikYazi), LinearLayout.LayoutParams(0, -2, 1f)); addView(t.simge(R.drawable.eg_ayar, t.soluk, "Ayarlar") { e.startActivity(Intent(e, AyarActivity::class.java)) }) }
        durum = t.metin("", 13f, t.soluk).apply { setPadding(t.dp(22), t.dp(2), t.dp(22), 0); setOnClickListener { Esitleme.simdi(e) } }
        araKutu = EditText(e).apply { hint = "Her şeyde ara"; setHintTextColor(t.soluk); setTextColor(t.yazi); textSize = 16f; background = null; isSingleLine = true; imeOptions = EditorInfo.IME_ACTION_SEARCH; inputType = InputType.TYPE_CLASS_TEXT; setPadding(0, 0, 0, 0); contentDescription = "Her şeyde ara"; isHapticFeedbackEnabled = false }
        val sil = t.simge(R.drawable.eg_kapat, t.soluk, "Aramayı temizle", 44, 12) { araKutu.setText(""); e.klavyeKapat() }.apply { visibility = View.GONE }
        araKutu.addTextChangedListener(object : TextWatcher { override fun beforeTextChanged(s: CharSequence, b: Int, n: Int, x: Int) {}; override fun onTextChanged(s: CharSequence, b: Int, n: Int, x: Int) {}; override fun afterTextChanged(x: Editable) { ara = x.toString().trim(); sil.visibility = if (x.isEmpty()) View.GONE else View.VISIBLE; e.ana.removeCallbacks(araIs); if (ara.isEmpty()) ciz() else e.ana.postDelayed(araIs, 140); e.geriAyarla() } })
        val ak = t.satir().apply { background = t.kutu(t.girinti, 24); setPadding(t.dp(4), 0, t.dp(2), 0); addView(t.simge(R.drawable.eg_ara, t.soluk, boy = 44, ic = 12)); addView(araKutu, LinearLayout.LayoutParams(0, t.dp(46), 1f)); addView(sil) }
        liste = ListView(e).apply { divider = null; isVerticalScrollBarEnabled = false; clipToPadding = false; setPadding(0, t.dp(4), 0, t.dp(96)); selector = android.graphics.drawable.ColorDrawable(Color.TRANSPARENT); adapter = uyarla; isHapticFeedbackEnabled = false; cacheColorHint = 0 }
        bos = t.sutun().apply { gravity = Gravity.CENTER_HORIZONTAL; setPadding(t.dp(40), t.dp(70), t.dp(40), 0) }
        val f = FrameLayout(e).apply { addView(liste, FrameLayout.LayoutParams(-1, -1)); addView(bos, FrameLayout.LayoutParams(-1, -2)) }
        ustBar = u; secBar = t.satir().apply { visibility = View.GONE; setPadding(t.dp(8), t.dp(12), t.dp(6), 0); minimumHeight = t.dp(56) }; s.addView(u); s.addView(secBar); s.addView(durum); s.addView(ak, LinearLayout.LayoutParams(-1, -2).apply { setMargins(t.dp(18), t.dp(14), t.dp(18), t.dp(4)) }); s.addView(f, LinearLayout.LayoutParams(-1, 0, 1f)); kok.addView(s, FrameLayout.LayoutParams(-1, -1))
        // yeni not + konuşarak not
        yeniler = t.satir(); val y = yeniler.apply { addView(t.simge(R.drawable.eg_mik, t.vurgu, "Konuşarak not", 56, 16) { yeni(true) }.also { mikD = it }.apply { background = t.basilir(t.yuzey, 28, t.cizgi); elevation = t.dp(3).toFloat() }, LinearLayout.LayoutParams(t.dp(56), t.dp(56)).apply { rightMargin = t.dp(10) })
            addView(t.dugme("Yeni not", true, simge = R.drawable.eg_arti) { yeni(false) }.apply { minHeight = t.dp(56); textSize = 16f; background = t.basilir(t.vurgu, 28); elevation = t.dp(3).toFloat(); setPadding(t.dp(20), 0, t.dp(24), 0) }); clipToPadding = false; clipChildren = false; setPadding(t.dp(8), t.dp(8), 0, t.dp(6)) }
        kok.clipChildren = false; kok.addView(y, FrameLayout.LayoutParams(-2, -2, Gravity.BOTTOM or Gravity.END).apply { rightMargin = t.dp(18); bottomMargin = t.dp(10) }); durumCiz() }

    fun durumCiz() { val (n, b) = d.say(); val s = a.esitSon; durum.text = if (!a.bagli) "$n not · yalnız bu telefonda" else if (Esitleme.suruyor) "$n not · eşitleniyor…" else if (Esitleme.hata.isNotEmpty() && b > 0) "$n not · " + Esitleme.hata else if (b > 0) "$n not · " + (if (a.mobilEsit) "eşitlenmeyi bekliyor" else "Wi-Fi gelince eşitlenecek") else "$n not" + if (s > 0) " · eşitlendi " + saat(s) else "" }
    private fun saat(ms: Long): String { val g = Calendar.getInstance(); val z = Calendar.getInstance().apply { timeInMillis = ms }; val b = g.get(Calendar.DAY_OF_YEAR) == z.get(Calendar.DAY_OF_YEAR) && g.get(Calendar.YEAR) == z.get(Calendar.YEAR); return SimpleDateFormat(if (b) "HH:mm" else "d MMMM", TR).format(z.time) }
    private val araIs = Runnable { ciz() }
    /** Ekrana gelen notlar; değişmeyen yeniden okunmaz. */
    private val okunan = android.util.LruCache<Defter.Bas, Not>(60); private fun oku(b: Defter.Bas): Not? = okunan.get(b) ?: d.al(b.k)?.also { okunan.put(b, it) }
    private var mikD: View? = null      // ekran yardımcısı sonradan açılınca da görünür
    fun ciz() { mikD?.visibility = if (konusulur()) View.VISIBLE else View.GONE; if (acikNot != null) { acikTazele(); return }; val n = d.basliklar(ara); val l = ArrayList<Any>(); var g = ""; val gr = HashMap<String, String>(); for (x in n) { val b = if (ara.isNotEmpty()) "${n.size} not bulundu" else if (x.sabit) "Sabitlenenler" else gr.getOrPut(x.guncelleme.take(10)) { grup(x.guncelleme) }; if (b != g) { l.add(b); g = b }; l.add(x) }; if (ara.isNotEmpty()) baska(ara).forEach { l.add(it) }; satirlar = l; uyarla.notifyDataSetChanged(); durumCiz()
        bos.removeAllViews(); if (satirlar.isEmpty()) { bos.addView(t.simge(if (ara.isEmpty()) R.drawable.eg_not else R.drawable.eg_ara, t.soluk, boy = 64, ic = 14)); bos.addView(t.metin(if (ara.isEmpty()) "Aklınızdakini yazın" else "«$ara» hiçbir yerde yok", 19f, t.yazi, t.baslikYazi).apply { gravity = Gravity.CENTER; setPadding(0, t.dp(10), 0, t.dp(8)) }); if (ara.isEmpty()) bos.addView(t.metin("Notlarınız burada durur, internet olmadan da açılır.", 14.5f, t.soluk).apply { gravity = Gravity.CENTER; setLineSpacing(0f, 1.25f) }) } }
    /** Arama öbür bölümlere de bakar: tablolar, hatırlatmalar. */
    private class Baska(val simge: Int, val ad: String, val alt: String, val ac: () -> Unit)
    private fun baska(q: String): List<Any> { val l = ArrayList<Any>(); val tb = d.tablolar(q); if (tb.isNotEmpty()) { l.add("${tb.size} tablo bulundu"); tb.forEach { x -> l.add(Baska(R.drawable.eg_tablo, x.ad, x.ozet) { e.tabloAc(x.k) }) } }
        val s = Metin.sade(q).split(Regex("\\s+")).filter { it.isNotEmpty() }; val h = Hatirlat.gruplar(e).filter { x -> val m = Metin.sade(x.metin); s.all { it in m } }; if (h.isNotEmpty()) { l.add("${h.size} hatırlatma bulundu"); h.forEach { x -> l.add(Baska(R.drawable.eg_zil, x.metin, Hatirlat.saatYaz(x.ms) + if (x.tekrar.isNotEmpty()) "  ·  " + x.tekrar else "") { e.klavyeKapat(); ZamanSayfasi.ac(e, x.metin, x) }) } }; return l }
    private fun grup(g: String): String { val z = Calendar.getInstance().apply { time = try { YMD.parse(g) } catch (_: Exception) { null } ?: return "Daha eski" }; val b = Calendar.getInstance(); fun gun(c: Calendar): Long { val x = c.clone() as Calendar; x.set(Calendar.HOUR_OF_DAY, 12); x.set(Calendar.MINUTE, 0); x.set(Calendar.SECOND, 0); x.set(Calendar.MILLISECOND, 0); return Math.round(x.timeInMillis / 86400000.0) }
        val f = gun(b) - gun(z); return if (f <= 0) "Bugün" else if (f == 1L) "Dün" else if (f < 7) "Bu hafta" else SimpleDateFormat(if (z.get(Calendar.YEAR) == b.get(Calendar.YEAR)) "MMMM" else "MMMM yyyy", TR).format(z.time).replaceFirstChar { it.titlecase(TR) } }
    private fun kisaTarih(n: Not): String { val z = try { YMD.parse(n.guncelleme) } catch (x: Exception) { null } ?: return ""; return if (n.guncelleme.startsWith(Defter.simdi().substring(0, 10))) SimpleDateFormat("HH:mm", TR).format(z) else SimpleDateFormat("d MMM", TR).format(z) }

    // ---- basılı tutunca seçim: dokunulan sırayla numara alır
    private var secim: LinkedHashSet<String>? = null; private lateinit var ustBar: LinearLayout; private lateinit var secBar: LinearLayout
    private fun sec(k: String) { val s = secim ?: LinkedHashSet<String>().also { secim = it }; if (!s.remove(k)) s.add(k); if (s.isEmpty()) secBitir() else { secCiz(); uyarla.notifyDataSetChanged() }; e.geriAyarla() }
    private fun secBitir() { secim = null; secCiz(); uyarla.notifyDataSetChanged(); e.geriAyarla() }
    private fun secCiz() { val s = secim; ustBar.visibility = if (s == null) View.VISIBLE else View.GONE; secBar.visibility = if (s == null) View.GONE else View.VISIBLE; yeniler.visibility = if (s == null) View.VISIBLE else View.GONE; if (s == null) return; val l = { s.mapNotNull { d.al(it) } }
        secBar.removeAllViews(); secBar.addView(t.simge(R.drawable.eg_kapat, t.yazi, "Seçimi bırak") { secBitir() }); secBar.addView(t.metin("${s.size} seçili", 18f, tip = t.orta).apply { maxLines = 1 }, LinearLayout.LayoutParams(0, -2, 1f)); secBar.addView(t.simge(R.drawable.eg_yazici, t.yazi, "Çıktı al") { val x = l(); secBitir(); CiktiSayfasi.ac(e, x) }); secBar.addView(t.simge(R.drawable.eg_kopya, t.yazi, "Kopyala") { val x = l(); secBitir(); panoya(x.joinToString("\n\n\n") { metni(it) }) })
        secBar.addView(t.simge(R.drawable.eg_cop, t.tehlike, "Sil") { val x = l(); val y = t.sutun().apply { setPadding(t.dp(22), t.dp(22), t.dp(22), t.dp(22)) }; y.addView(t.metin(if (x.size == 1) "Bu not silinsin mi?" else "${x.size} not silinsin mi?", 20f, tip = t.baslikYazi).apply { setPadding(0, 0, 0, t.dp(18)) }); y.addView(t.satir().apply { addView(t.dugme("Vazgeç") { e.sayfaKapat() }, LinearLayout.LayoutParams(0, -2, 1f).apply { rightMargin = t.dp(10) }); addView(t.dugme("Sil", renk = t.tehlike) { e.sayfaKapat(); secBitir(); x.forEach { d.sil(it.k) }; Esitleme.sonra(e, 8000); ciz(); e.bilgi(if (x.size == 1) "Not silindi." else "${x.size} not silindi.", "Geri al", 7000) { x.forEach { d.silmeyiGeriAl(it.k) }; ciz() } }, LinearLayout.LayoutParams(0, -2, 1f)) }); e.sayfaAc(y) })
        if (s.size == 1) secBar.addView(t.simge(R.drawable.eg_uc, t.yazi, "Not menüsü") { val k = s.first(); secBitir(); menu(k) }) else secBar.addView(View(e), LinearLayout.LayoutParams(t.dp(10), 1)) }
    private fun panoya(m: String) { (e.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(ClipData.newPlainText("Not", m)); e.bilgi("Kopyalandı.", ms = 1800) }

    private inner class Tutar(val baslik: TextView, val ozet: TextView, val alt: TextView, val resim: ImageView, val kart: View, val no2: TextView) { var no = 0; var renk = -1 }
    private val uyarla = object : BaseAdapter() {
        override fun getCount() = satirlar.size; override fun getItem(i: Int) = satirlar[i]; override fun getItemId(i: Int) = i.toLong(); override fun getViewTypeCount() = 3; override fun getItemViewType(i: Int) = if (satirlar[i] is String) 0 else if (satirlar[i] is Baska) 2 else 1; override fun isEnabled(i: Int) = false
        override fun getView(i: Int, v0: View?, p: ViewGroup): View { val x = satirlar[i]
            if (x is String) return (v0 as? TextView ?: t.metin("", 13f, t.kehribar, t.orta).apply { setPadding(t.dp(22), t.dp(16), t.dp(22), t.dp(4)); letterSpacing = .02f }).apply { text = x }
            if (x is Baska) return FrameLayout(e).apply { addView(t.satir().apply { background = t.basilir(t.yuzey, 18, t.cizgi); isHapticFeedbackEnabled = false; setPadding(t.dp(12), t.dp(10), t.dp(16), t.dp(10)); contentDescription = x.ad; addView(t.simge(x.simge, t.vurgu, boy = 40, ic = 8)); addView(t.sutun().apply { setPadding(t.dp(8), 0, 0, 0); addView(t.metin(x.ad, 16.5f, tip = t.orta).apply { maxLines = 2; ellipsize = TextUtils.TruncateAt.END }); if (x.alt.isNotEmpty()) addView(t.metin(x.alt, 13f, t.soluk).apply { setPadding(0, t.dp(5), 0, 0) }) }, LinearLayout.LayoutParams(0, -2, 1f)); setOnClickListener { x.ac() } }, FrameLayout.LayoutParams(-1, -2).apply { setMargins(t.dp(16), t.dp(5), t.dp(16), t.dp(5)) }) }
            val v = v0 ?: satirYap(); val h = v.tag as Tutar; val n = oku(x as Defter.Bas) ?: return v; h.no++; val no = h.no
            h.baslik.text = n.baslik.ifBlank { Metin.baslikCikar(n.satirlar.firstOrNull { it.metin.isNotBlank() }?.metin ?: n.satirlar.firstOrNull()?.dosyaAd?.substringBeforeLast('.') ?: "Adsız not") }; h.ozet.text = n.ozet; h.ozet.visibility = if (n.ozet.isEmpty()) View.GONE else View.VISIBLE
            val top = n.satirlar.count { it.bicim == "todo" }; h.alt.text = listOfNotNull(kisaTarih(n), if (top > 0) "${top - n.acikIs}/$top yapıldı" else null, if (n.ek > 0) "${n.ek} ek" else null).joinToString("  ·  ")
            val r = n.satirlar.firstOrNull { it.mime.startsWith("image/") }; h.resim.visibility = View.GONE; if (r != null) Ekler.resim(e, r) { f -> if (f != null && h.no == no) { h.resim.setImageBitmap(kucuk(f.path, t.dp(58))); h.resim.visibility = View.VISIBLE } }
            if (h.renk != n.renk) { h.renk = n.renk; val r2 = n.renk.coerceIn(0, t.kagit.size - 1); h.kart.background = t.basilir(t.kagit[r2], 18, t.kagitKenar(r2)) }; val si = secim?.indexOf(n.k) ?: -1; h.no2.visibility = if (secim == null) View.GONE else View.VISIBLE; h.no2.text = if (si >= 0) "${si + 1}" else ""; h.no2.background = t.kutu(if (si >= 0) t.vurgu else Color.TRANSPARENT, 13, if (si >= 0) t.vurgu else t.soluk); h.kart.isSelected = si >= 0; h.kart.setOnClickListener { if (secim != null) sec(n.k) else ac(n.k, false) }; h.kart.setOnLongClickListener { sec(n.k); true }; h.kart.contentDescription = h.baslik.text; return v } }
    private fun satirYap(): View { val b = t.metin("", 18.5f, tip = t.baslikYazi).apply { maxLines = 2; ellipsize = TextUtils.TruncateAt.END; setLineSpacing(0f, 1.1f) }; val o = t.metin("", 14.5f, t.soluk).apply { maxLines = 2; ellipsize = TextUtils.TruncateAt.END; setLineSpacing(0f, 1.22f); setPadding(0, t.dp(5), 0, 0) }; val al = t.metin("", 12.5f, t.soluk).apply { setPadding(0, t.dp(8), 0, 0); maxLines = 1; ellipsize = TextUtils.TruncateAt.END }
        val r = ImageView(e).apply { scaleType = ImageView.ScaleType.CENTER_CROP; clipToOutline = true; outlineProvider = object : android.view.ViewOutlineProvider() { override fun getOutline(v: View, o: android.graphics.Outline) = o.setRoundRect(0, 0, v.width, v.height, t.dp(10).toFloat()) } }; val k = t.satir().apply { isHapticFeedbackEnabled = false; gravity = Gravity.TOP; setPadding(t.dp(18), t.dp(15), t.dp(16), t.dp(14)); addView(t.sutun().apply { addView(b); addView(o); addView(al) }, LinearLayout.LayoutParams(0, -2, 1f)); addView(r, LinearLayout.LayoutParams(t.dp(58), t.dp(58)).apply { leftMargin = t.dp(14) }) }
        val no2 = t.metin("", 13f, t.vurguUstu, t.orta).apply { gravity = Gravity.CENTER; visibility = View.GONE }; k.addView(no2, LinearLayout.LayoutParams(t.dp(26), t.dp(26)).apply { leftMargin = t.dp(10) })
        return FrameLayout(e).apply { setPadding(t.dp(16), t.dp(5), t.dp(16), t.dp(5)); addView(k, FrameLayout.LayoutParams(-1, -2)); tag = Tutar(b, o, al, r, k, no2) } }
    private fun kucuk(p: String, en: Int) = BitmapFactory.Options().let { o -> o.inJustDecodeBounds = true; BitmapFactory.decodeFile(p, o); var k = 1; while (minOf(o.outWidth, o.outHeight) / (k * 2) >= en) k *= 2; BitmapFactory.decodeFile(p, BitmapFactory.Options().apply { inSampleSize = k }) }
    fun araAc(q: String) { kapatNot(); araKutu.setText(q); if (q.isEmpty()) e.klavyeAc(araKutu) }
    fun basaDon() { if (acikNot != null) { kapatNot() } else liste.smoothScrollToPosition(0) }

    // ================================================================ yazma sayfası
    private var sayfa: View? = null; private var bas: EditText? = null; private var yazi: NotYazi? = null; private var ekler: LinearLayout? = null; private var tarih: TextView? = null; private var kaydir: ScrollView? = null; private var cubuk: LinearLayout? = null
    private var oneri: FrameLayout? = null; private val onerildi = HashSet<String>(); private var kirli = false; private var surum = 0; private var bicimD = emptyMap<String, ImageView>(); private var geriD: ImageView? = null; private var ileriD: ImageView? = null; private var sabitD: ImageView? = null
    private val kaydetIs = Runnable { kaydetHemen() }

    fun yeni(konus: Boolean) { kapatNot(); val n = d.yeni(""); ac(n.k, true); if (konus) konus() else { sablonCiz(); e.klavyeAc(if (e.giris.mikOnce) yazi!! else bas!!) } }
    private fun konusulur() = e.giris.hazir || EkranServisi.acik(e)
    /** Not sayfasında dinlemeyi başlatır; süren dinlemeyi bitirir. */
    private fun konus() { val y = yazi ?: return; if (e.giris.hazir) { e.giris.konus(y); return }; e.klavyeGoster(y); EkranServisi.BU?.konusBekle() }
    fun ac(k: String, yeniMi: Boolean) { val n = d.al(k)?.takeIf { !it.silindi } ?: run { if (!yeniMi) e.bilgi("Bu not artık yok."); return }; if (acikNot != null) kapatNot(); e.klavyeKapat(); acikNot = k; surum = n.surum; kirli = false
        val s = t.sutun().apply { setBackgroundColor(kagit(n.renk)); isClickable = true }
        sabitD = t.simge(R.drawable.eg_sabit, if (n.sabit) t.kehribar else t.soluk, "Üste sabitle") { val y = d.al(k)?.sabit != true; kaydetHemen(); d.sabitle(k, y); surum = d.al(k)?.surum ?: surum; sabitD?.imageTintList = android.content.res.ColorStateList.valueOf(if (y) t.kehribar else t.soluk); e.bilgi(if (y) "Üste sabitlendi." else "Sabitleme kalktı.", ms = 1800) }
        s.addView(t.satir().apply { setPadding(t.dp(6), t.dp(6), t.dp(6), 0); addView(t.simge(R.drawable.eg_geri, t.yazi, "Geri") { e.geri() }); addView(View(e), LinearLayout.LayoutParams(0, 1, 1f)); addView(t.simge(R.drawable.eg_zil, t.soluk, "Hatırlat") { hatirlat() }); addView(sabitD); addView(t.simge(R.drawable.eg_yazici, t.soluk, "Çıktı al") { kaydetHemen(); d.al(k)?.let { e.klavyeKapat(); CiktiSayfasi.ac(e, listOf(it)) } }); addView(t.simge(R.drawable.eg_uc, t.soluk, "Not menüsü") { menu(k) }) })
        val ic = t.sutun().apply { setPadding(t.dp(22), t.dp(6), t.dp(22), t.dp(80)) }
        bas = EditText(e).apply { background = null; setText(n.baslik); hint = "Başlık"; setHintTextColor(t.soluk and 0x00FFFFFF or 0x88000000.toInt()); setTextColor(t.yazi); textSize = 26f; typeface = t.baslikYazi; setPadding(0, 0, 0, 0); setLineSpacing(0f, .92f); inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_CAP_SENTENCES or InputType.TYPE_TEXT_FLAG_AUTO_CORRECT; setHorizontallyScrolling(false); maxLines = 6; imeOptions = EditorInfo.IME_ACTION_NEXT or EditorInfo.IME_FLAG_NO_EXTRACT_UI; contentDescription = "Not başlığı"; isHapticFeedbackEnabled = false
            setOnEditorActionListener { _, _, _ -> yazi?.let { it.requestFocus(); it.setSelection(0) }; true }; addTextChangedListener(object : TextWatcher { override fun beforeTextChanged(s: CharSequence, b: Int, n: Int, x: Int) {}; override fun onTextChanged(s: CharSequence, b: Int, n: Int, x: Int) {}; override fun afterTextChanged(x: Editable) { val i = x.indexOf("\n"); if (i >= 0) { x.replace(i, i + 1, " ") } else degisti() } }) }
        tarih = t.metin(uzunTarih(n), 13f, t.soluk).apply { setPadding(0, t.dp(10), 0, t.dp(16)) }
        yazi = NotYazi(e, t, listOf(15.5f, 17f, 19f)[a.yaziBoy.coerceIn(0, 2)]).apply { setPadding(0, 0, 0, t.dp(24)); minHeight = t.dp(220); koy(Metin.paragraflar(n.satirlar)); degisti = { this@NotEkrani.degisti(); cubukCiz() }; imlecDegisti = { cubukCiz() }
            yapisti = { ad, g -> if (g.tablolar.isNotEmpty()) e.ana.post { e.bilgi("Yapıştırdığınız yazıda tablo var.", "Tablo yap", 9000) { kaydetHemen(); e.tabloYeni(ad.ifEmpty { bas?.text?.toString()?.trim()?.ifEmpty { null } ?: "Tablo" }, com.bilgin.cikti.Oku.kitap(g.tablolar)) } }; if (ad.isNotEmpty() && bas?.text?.isBlank() == true) { bas?.setText(ad); true } else false } }
        ekler = t.sutun(); eklerCiz(n); ic.addView(bas, LinearLayout.LayoutParams(-1, -2)); ic.addView(tarih); ic.addView(yazi, LinearLayout.LayoutParams(-1, -2)); ic.addView(ekler)
        kaydir = ScrollView(e).apply { isFillViewport = true; isVerticalScrollBarEnabled = false; addView(ic) }; s.addView(kaydir, LinearLayout.LayoutParams(-1, 0, 1f)); oneri = FrameLayout(e).apply { visibility = View.GONE; setPadding(t.dp(14), 0, t.dp(14), t.dp(8)) }; s.addView(oneri, LinearLayout.LayoutParams(-1, -2)); s.addView(t.cizgiY(), LinearLayout.LayoutParams(-1, maxOf(1, t.dp(1) / 2))); s.addView(cubukYap(), LinearLayout.LayoutParams(-1, t.dp(52)))
        listeGor(false); sayfa = s; kok.addView(s, FrameLayout.LayoutParams(-1, -1)); if (!yeniMi) { s.alpha = 0f; s.animate().alpha(1f).setDuration(120).start() }; cubukCiz(); e.altGoster(); e.geriAyarla(); e.ana.postDelayed(sayfaIs, 300) }
    private fun kagit(r: Int) = if (r <= 0) t.zemin else t.kagit[r.coerceIn(0, t.kagit.size - 1)]
    private fun uzunTarih(n: Not) = try { SimpleDateFormat("d MMMM EEEE, HH:mm", TR).format(YMD.parse(n.guncelleme)!!) } catch (x: Exception) { "" }
    private fun cubukYap(): View { val y = { yazi } ; val m = LinkedHashMap<String, ImageView>(); val s = t.satir().apply { setPadding(t.dp(8), 0, t.dp(8), 0) }
        fun ek(r: Int, ne: String, f: () -> Unit) = t.simge(r, t.soluk, ne, 48, 12, f).also { s.addView(it, LinearLayout.LayoutParams(0, t.dp(48), 1f)) }
        m["todo"] = ek(R.drawable.eg_kutu, "Yapılacak") { odakla(); y()?.bicim("todo") }; m["li"] = ek(R.drawable.eg_liste, "Madde") { odakla(); y()?.bicim("li") }; m["h"] = ek(R.drawable.eg_baslik, "Ara başlık") { odakla(); y()?.bicim("h") }
        ek(R.drawable.eg_foto, "Fotoğraf ya da belge ekle") { val k = acikNot ?: return@ek; kaydetHemen(); e.klavyeKapat(); Ekler.ac(e, k) }
        geriD = ek(R.drawable.eg_geri_al, "Geri al") { y()?.geriAl() }; ileriD = ek(R.drawable.eg_yinele, "Yinele") { y()?.yinele() }
        if (konusulur()) mikC = ek(R.drawable.eg_mik, "Konuşarak yaz") { odakla(); konus() }
        bicimD = m; cubuk = s; return s }
    /** Alttaki büyük mikrofon görünürken satırdaki küçüğü gizlenir. */
    private var mikC: View? = null; fun mikCiz() { val y = if (e.giris.acik) View.GONE else View.VISIBLE; mikC?.visibility = y; if (secim == null) yeniler?.visibility = y }
    private fun odakla() { val y = yazi ?: return; if (!y.hasFocus()) { y.requestFocus(); y.setSelection(y.text!!.length) } }
    private fun cubukCiz() { val y = yazi ?: return; val b = if (y.hasFocus()) y.simdikiBicim() else ""; fun renk(v: ImageView?, r: Int) { v?.imageTintList = android.content.res.ColorStateList.valueOf(r) }
        for ((k, v) in bicimD) renk(v, if (k == b) t.vurgu else t.soluk); renk(geriD, if (y.geriVar) t.yazi else t.cizgi); renk(ileriD, if (y.ileriVar) t.yazi else t.cizgi) }
    private fun eklerCiz(n: Not) { val k = ekler ?: return; k.removeAllViews(); yazi?.minHeight = t.dp(if (n.satirlar.any { !it.yaziMi }) 60 else 220)
        for (x in n.satirlar.filter { !it.yaziMi }) { if (x.bicim == "kaynak") { k.addView(t.metin(x.metin, 13f, if (x.neden.startsWith("http")) t.vurgu else t.soluk).apply { setPadding(0, t.dp(8), 0, t.dp(8)); if (x.neden.startsWith("http")) setOnClickListener { try { e.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(x.neden))) } catch (_: Exception) {} } }); continue }
            if (x.metin.isNotBlank() && x.tur != "yazi") k.addView(t.metin(x.metin, 15f).apply { setPadding(0, t.dp(8), 0, t.dp(4)); setLineSpacing(0f, 1.25f) })
            val kart = t.satir().apply { background = t.basilir(t.girinti, 14); setPadding(t.dp(6), t.dp(4), t.dp(14), t.dp(4)); addView(t.simge(R.drawable.eg_ek, t.soluk, boy = 44, ic = 12)); addView(t.metin(x.dosyaAd.ifEmpty { if (x.tur == "ses") "Ses kaydı" else "Dosya" } + if (x.boyut > 0) "\n" + boyut(x.boyut) else "", 14f).apply { maxLines = 3; ellipsize = TextUtils.TruncateAt.END; setLineSpacing(0f, 1.2f) }, LinearLayout.LayoutParams(0, -2, 1f)); minimumHeight = t.dp(56); isHapticFeedbackEnabled = false; setOnClickListener { kaydetHemen(); val f = Ekler.dosya(e, x); if (x.mime == "application/pdf" && f.length() > 0) { e.klavyeKapat(); Paylasim.pdfAc(e, n.k, x, f) } else e.depodaAc("#not/" + (d.al(n.k)?.id ?: n.id)) } }
            val lp = LinearLayout.LayoutParams(-1, -2).apply { topMargin = t.dp(10) }; k.addView(kart, lp)
            if (x.mime.startsWith("image/")) Ekler.resim(e, x) { f -> val b = if (f != null && acikNot == n.k) try { BitmapFactory.decodeFile(f.path) } catch (_: Throwable) { null } else null; if (b != null) { val i = k.indexOfChild(kart); if (i >= 0) { k.removeViewAt(i); k.addView(ImageView(e).apply { setImageBitmap(b); adjustViewBounds = true; contentDescription = x.dosyaAd; clipToOutline = true; outlineProvider = object : android.view.ViewOutlineProvider() { override fun getOutline(v: View, o: android.graphics.Outline) = o.setRoundRect(0, 0, v.width, v.height, t.dp(14).toFloat()) }; isHapticFeedbackEnabled = false; setOnClickListener { kaydetHemen(); e.klavyeKapat(); Ekler.goster(e, n.k, x, f!!) } }, i, lp) } } } } }
    private fun boyut(b: Long) = if (b > 1 shl 20) "%.1f MB".format(TR, b / 1048576f) else "${maxOf(1, b / 1024)} KB"

    /** Yazılan satırda gün ve saat geçiyorsa altta «hatırlat» önerilir; kendiliğinden hiçbir şey kurulmaz. */
    private val GECMIS = Regex("(?iu)(?<!\\p{L})(?:dün|geçen|önceki|evvelsi)(?!\\p{L})")
    /** Boş notta hazır düzenler; yazmaya başlayınca kaybolur. */
    private fun sablonlar(): List<Triple<String, String, List<com.bilgin.defter.Paragraf>>> { val g = SimpleDateFormat("d MMMM EEEE", TR).format(java.util.Date()); fun p(m: String, b: String) = com.bilgin.defter.Paragraf(m, b)
        return listOf(Triple("Yapılacaklar", "Yapılacaklar", listOf(p("", "todo"))), Triple("Alışveriş", "Alışveriş", listOf(p("", "todo"))), Triple("Toplantı", "Toplantı, $g", listOf(p("Konuşulanlar", "h"), p("", "li"), p("Kararlar", "h"), p("", "li"), p("Yapılacaklar", "h"), p("", "todo"))), Triple("Günlük", g, listOf(p("", "p")))) }
    private fun sablonCiz() { val o = oneri ?: return; o.removeAllViews(); o.visibility = View.VISIBLE; o.addView(android.widget.HorizontalScrollView(e).apply { isHorizontalScrollBarEnabled = false; addView(t.satir().apply { for (x in sablonlar()) addView(t.cip(x.first, false) { sablon(x.second, x.third) }.apply { contentDescription = "Düzen: ${x.first}" }, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = t.dp(8) }) }) }) }
    private fun sablon(ad: String, p: List<com.bilgin.defter.Paragraf>) { val y = yazi ?: return; oneri?.let { it.removeAllViews(); it.visibility = View.GONE }; if (bas?.text?.isBlank() == true) bas?.setText(ad); y.koy(p); degisti(); y.requestFocus(); val m = y.text.toString(); val i = m.split('\n').runningFold(0) { a, z -> a + z.length + 1 }; val n = p.indexOfFirst { it.metin.isEmpty() }; y.setSelection(if (n < 0) m.length else (i[n + 1] - 1).coerceIn(0, m.length)); cubukCiz() }
    private val oneriIs = Runnable { val o = oneri ?: return@Runnable; val m = (if (yazi?.hasFocus() == true) yazi!!.simdikiYazi() else bas?.text?.toString() ?: "").trim(); val h = if (m.length in 6..200 && m !in onerildi) try { (com.bilgin.soz.Isler.coz(m.trimEnd('.', '!') + " hatırlat", com.bilgin.soz.An.simdi()) as? com.bilgin.soz.Is.Kur)?.takeIf { it.suphe.isEmpty() || !GECMIS.containsMatchIn(m) }?.l?.singleOrNull()?.takeIf { it.zaman != null && it.metin.isNotBlank() } } catch (_: Exception) { null } else null
        o.removeAllViews(); o.visibility = if (h == null) View.GONE else View.VISIBLE; if (h == null) return@Runnable; val z = h.zaman!!.ms()
        o.addView(t.satir().apply { background = t.basilir(t.yuzey, 22, t.vurgu); isHapticFeedbackEnabled = false; setPadding(t.dp(4), 0, 0, 0); addView(t.simge(R.drawable.eg_zil, t.vurgu, boy = 44, ic = 11)); addView(t.metin(Hatirlat.saatYaz(z).replaceFirstChar { if (it == 'i') "İ" else it.uppercase() } + " hatırlat", 15f, t.vurgu, t.orta).apply { maxLines = 1; ellipsize = TextUtils.TruncateAt.END }, LinearLayout.LayoutParams(0, -2, 1f)); addView(t.simge(R.drawable.eg_kapat, t.soluk, "Önerme", 44, 13) { onerildi.add(m); o.visibility = View.GONE })
            setOnClickListener { onerildi.add(m); o.visibility = View.GONE; Hatirlat.ekle(e, h.metin, z, h.tekrar); e.bilgi("Kuruldu: " + Hatirlat.saatYaz(z), "Geri al") { Hatirlat.gruplar(e).firstOrNull { it.metin == h.metin && it.ms == z }?.let { Hatirlat.sil(e, it) } } } }, FrameLayout.LayoutParams(-1, t.dp(46))) }
    /** Not bir A4'ten uzunsa sayfanın nerede biteceği yazarken görünür; ayrı işte hesaplanır. */
    private var sayfaSira = 0; private val sayfaHv by lazy { java.util.concurrent.Executors.newSingleThreadExecutor() }
    private val sayfaIs = Runnable { val y = yazi ?: return@Runnable; val p = y.paragraflar(); if (p.sumOf { it.metin.length / 80 + 1 } < 26) { y.sayfaBasi = emptyList(); return@Runnable }; val b = com.bilgin.cikti.Belge(bas?.text?.toString()?.ifBlank { "Not" } ?: "Not", "1 Ocak 2026, Perşembe", p.map { com.bilgin.cikti.Blok(if (it.bicim in listOf("h", "li", "todo")) it.bicim else "p", it.metin, it.tamam) }); val no = ++sayfaSira; val pn = listOf(10.5f, 11.5f, 13.5f)[e.getSharedPreferences("cikti", Context.MODE_PRIVATE).getInt("boy", 1).coerceIn(0, 2)]
        sayfaHv.execute { val l = try { com.bilgin.cikti.Kagit(b, t.baslikYazi, pn).sayfaBasi.toList() } catch (_: Throwable) { emptyList() }; e.ana.post { if (no == sayfaSira && yazi === y) y.sayfaBasi = l } } }
    private fun degisti() { e.ana.removeCallbacks(sayfaIs); e.ana.postDelayed(sayfaIs, 1000); e.ana.removeCallbacks(oneriIs); e.ana.postDelayed(oneriIs, 900); kirli = true; e.ana.removeCallbacks(kaydetIs); e.ana.postDelayed(kaydetIs, if ((yazi?.length() ?: 0) > 30000) 2500 else 500) }      // çok uzun notta yazı durulunca kaydedilir; ekrandan çıkarken hemen
    fun kaydetHemen() { e.ana.removeCallbacks(kaydetIs); val k = acikNot ?: return; if (!kirli) return; kirli = false; val n = d.kaydet(k, bas!!.text.toString().trim(), yazi!!.paragraflar()) ?: return; surum = n.surum; tarih?.text = uzunTarih(n) }
    /** Eşitlemeden yeni hâli geldiyse açık sayfa da tazelenir; siz yazarken dokunulmaz. */
    private fun acikTazele() { val k = acikNot ?: return; if (kirli) return; val n = d.al(k); if (n == null || n.silindi) { sayfa?.let { kok.removeView(it) }; birak(); ciz(); e.altGoster(); e.bilgi("Not silinmiş."); return }; if (n.surum == surum) return; surum = n.surum; if (bas!!.text.toString().trim() != n.baslik) { bas!!.setText(n.baslik); kirli = false; e.ana.removeCallbacks(kaydetIs) }
        val y = yazi!!; val p = Metin.paragraflar(n.satirlar); if (p != y.paragraflar().dropLastWhile { it.metin.isBlank() && it.bicim == "p" }) { val i = y.selectionStart; y.koy(p); y.setSelection(i.coerceIn(0, y.text!!.length)) }; eklerCiz(n) }
    /** Açık nota resim eklendi ya da çıkarıldı. */
    fun ekGeldi(k: String) { if (acikNot == k) { kaydetHemen(); val n = d.al(k) ?: return; surum = -1; acikTazele(); surum = n.surum; kaydir?.postDelayed({ if (acikNot == k && n.satirlar.any { it.tur == "dosya" }) kaydir?.smoothScrollTo(0, (ekler?.top ?: 0) - t.dp(120)) }, 250) } else ciz() }
    /** Not açıkken arkadaki liste ekran okuyucuda görünmesin. */
    private fun listeGor(v: Boolean) { for (i in 0 until kok.childCount) kok.getChildAt(i).importantForAccessibility = if (v) View.IMPORTANT_FOR_ACCESSIBILITY_AUTO else View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS }
    private fun birak() { listeGor(true); e.ana.removeCallbacks(sayfaIs); e.ana.removeCallbacks(oneriIs); oneri = null; acikNot = null; sayfa = null; bas = null; yazi = null; ekler = null; tarih = null; kaydir = null; kirli = false }
    fun kapatNot() { val k = acikNot ?: return; kaydetHemen(); e.klavyeKapat(); sayfa?.let { kok.removeView(it) }; birak(); val n = d.al(k); if (n != null && n.baslik.isBlank() && n.satirlar.none { it.metin.isNotBlank() || it.tur != "yazi" }) d.sil(k) else if (n != null && n.baslik.isBlank()) d.kaydet(k, Metin.baslikCikar(n.satirlar.firstOrNull { it.metin.isNotBlank() }?.metin ?: n.satirlar.firstOrNull { it.tur == "dosya" }?.dosyaAd?.substringBeforeLast('.')?.replace(Regex(" \\d+$"), "") ?: "Not"), Metin.paragraflar(n.satirlar)); ciz(); e.altGoster(); e.geriAyarla() }
    fun geriVar() = acikNot != null || secim != null || ara.isNotEmpty()
    fun geri(): Boolean { if (acikNot != null) { kapatNot(); return true }; if (secim != null) { secBitir(); return true }; if (ara.isNotEmpty()) { araKutu.setText(""); e.klavyeKapat(); return true }; return false }

    // ---- not menüsü
    private fun metni(n: Not) = (n.baslik + "\n\n" + Metin.paragraflar(n.satirlar).joinToString("\n") { Metin.paragrafYaz(it) }).trim()
    private fun menu(k: String) { kaydetHemen(); val n = d.al(k) ?: return; val s = t.sutun().apply { setPadding(t.dp(10), t.dp(16), t.dp(10), t.dp(18)) }; s.addView(t.metin(n.baslik.ifBlank { "Not" }, 18f, tip = t.baslikYazi).apply { setPadding(t.dp(14), 0, t.dp(14), t.dp(8)); maxLines = 2; ellipsize = TextUtils.TruncateAt.END })
        fun ek(r: Int, m: String, renk: Int = t.yazi, kapat: Boolean = true, f: (TextView) -> Unit) { val y = t.metin(m, 16f, renk); s.addView(t.satir().apply { background = t.basilir(Color.TRANSPARENT, 14); minimumHeight = t.dp(52); setPadding(t.dp(4), 0, t.dp(14), 0); addView(t.simge(r, renk, boy = 46, ic = 12)); addView(y, LinearLayout.LayoutParams(0, -2, 1f)); contentDescription = m; isHapticFeedbackEnabled = false; setOnClickListener { if (kapat) e.sayfaKapat(); f(y) } }) }
        s.addView(t.satir().apply { setPadding(t.dp(12), t.dp(4), t.dp(12), t.dp(10)); for ((i, r) in t.kagit.withIndex()) addView(FrameLayout(e).apply { contentDescription = t.kagitAdi[i]; isHapticFeedbackEnabled = false; addView(View(e).apply { background = t.kutu(r, 17, if (n.renk == i) t.vurgu else if (t.koyu) 0x55FFFFFF else 0x33000000) }, FrameLayout.LayoutParams(t.dp(34), t.dp(34), Gravity.CENTER)); if (n.renk == i) addView(t.simge(R.drawable.eg_tamam, t.vurgu, boy = 34, ic = 8), FrameLayout.LayoutParams(t.dp(34), t.dp(34), Gravity.CENTER)); setOnClickListener { e.sayfaKapat(); d.renkle(k, i); if (acikNot == k) sayfa?.setBackgroundColor(kagit(i)) else ciz() } }, LinearLayout.LayoutParams(0, t.dp(44), 1f)) })
        ek(R.drawable.eg_sabit, if (n.sabit) "Sabitlemeyi kaldır" else "Üste sabitle") { d.sabitle(k, !n.sabit); if (acikNot == k) { surum = d.al(k)?.surum ?: surum; sabitD?.imageTintList = android.content.res.ColorStateList.valueOf(if (!n.sabit) t.kehribar else t.soluk) } }
        ek(R.drawable.eg_zil, "Hatırlat") { ZamanSayfasi.ac(e, n.baslik, not = n.k) }
        ek(R.drawable.eg_yazici, "Çıktı al: A4, PDF, Word, sunum") { d.al(k)?.let { CiktiSayfasi.ac(e, listOf(it)) } }
        ek(R.drawable.eg_paylas, "Yazı olarak paylaş") { e.startActivity(Intent.createChooser(Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_SUBJECT, n.baslik).putExtra(Intent.EXTRA_TEXT, metni(n)), "Paylaş")) }
        ek(R.drawable.eg_kopya, "Yazıyı kopyala") { (e.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(ClipData.newPlainText("Not", metni(n))); e.bilgi("Kopyalandı.", ms = 1800) }
        val es = d.eskiler(k); if (es.isNotEmpty()) ek(R.drawable.eg_saat, "Eski hâlleri") { eskiler(k, es) }
        var sor = false; ek(R.drawable.eg_cop, "Sil", t.tehlike, false) { y -> if (!sor) { sor = true; y.text = "Emin misiniz? Silmek için yeniden dokunun" } else { e.sayfaKapat(); if (acikNot == k) { e.ana.removeCallbacks(kaydetIs); sayfa?.let { kok.removeView(it) }; birak(); e.klavyeKapat(); e.altGoster(); e.geriAyarla() }; d.sil(k); Esitleme.sonra(e, 8000); ciz(); e.bilgi("Not silindi.", "Geri al", 7000) { d.silmeyiGeriAl(k); ciz() } } }
        e.sayfaAc(s) }
    /** Notun önceki hâlleri: birine dokununca okunur, istenirse geri getirilir. */
    private fun eskiler(k: String, l: List<Defter.Eski>) { val s = t.sutun().apply { setPadding(t.dp(22), t.dp(20), t.dp(22), t.dp(20)) }; val alt = t.sutun(); s.addView(t.metin("Eski hâlleri", 21f, tip = t.baslikYazi).apply { setPadding(0, 0, 0, t.dp(8)) }); s.addView(alt)
        fun an(x: Defter.Eski) = Hatirlat.saatYaz(x.an).replaceFirstChar { if (it == 'i') "İ" else it.uppercase() }
        fun liste() { alt.removeAllViews(); for ((i, x) in l.withIndex()) { if (i > 0) alt.addView(t.cizgiY(), LinearLayout.LayoutParams(-1, maxOf(1, t.dp(1) / 2))); alt.addView(t.sutun().apply { background = t.basilir(Color.TRANSPARENT, 10); isHapticFeedbackEnabled = false; setPadding(0, t.dp(13), 0, t.dp(13)); addView(t.metin(an(x), 15.5f, tip = t.orta)); addView(t.metin((x.baslik + "  " + x.satirlar.joinToString("  ") { it.metin }).trim(), 13.5f, t.soluk).apply { maxLines = 2; ellipsize = TextUtils.TruncateAt.END; setPadding(0, t.dp(4), 0, 0) })
            setOnClickListener { alt.removeAllViews(); alt.addView(t.metin(an(x), 13f, t.soluk)); alt.addView(t.metin((x.baslik + "\n\n" + Metin.paragraflar(x.satirlar).joinToString("\n") { Metin.paragrafYaz(it) }).trim(), 16f).apply { setLineSpacing(0f, 1.3f); setPadding(0, t.dp(10), 0, t.dp(18)); setTextIsSelectable(true) })
                alt.addView(t.satir().apply { addView(t.dugme("Listeye dön") { liste() }, LinearLayout.LayoutParams(0, -2, 1f).apply { rightMargin = t.dp(10) }); addView(t.dugme("Geri getir", true) { e.sayfaKapat(); kaydetHemen(); d.eskiyeDon(k, x); ciz(); e.bilgi("Eski hâli geri geldi.") }, LinearLayout.LayoutParams(0, -2, 1f)) }) } }) } }
        liste(); e.sayfaAc(s) }
    /** Silinen notlar 30 gün telefonda da durur. */
    fun cop() { val s = t.sutun().apply { setPadding(t.dp(22), t.dp(20), t.dp(22), t.dp(20)) }; val l = ArrayList<Triple<String, String, () -> Unit>>(); for (x in d.cop()) l.add(Triple(x.baslik.ifBlank { "Adsız not" }, "Not, silindi: " + Hatirlat.saatYaz(x.an)) { val n = d.coptenAl(x.no); ciz(); e.bilgi("Geri geldi.", "Aç") { n?.let { ac(it.k, false) } } })
        for (x in d.tabloCop()) l.add(Triple(x.ad, "Tablo, silindi: " + (try { Hatirlat.saatYaz(YMD.parse(x.guncelleme)!!.time) } catch (_: Exception) { "" })) { d.tabloSil(x.k, false); e.bilgi("Geri geldi.", "Aç") { e.tabloAc(x.k) } })
        s.addView(t.metin("Silinenler", 21f, tip = t.baslikYazi)); s.addView(t.metin(if (l.isEmpty()) "Çöp kutusu boş" else "30 gün sonra kendiliğinden silinir", 13f, t.soluk).apply { setPadding(0, t.dp(5), 0, t.dp(10)) })
        for ((i, x) in l.withIndex()) { if (i > 0) s.addView(t.cizgiY(), LinearLayout.LayoutParams(-1, maxOf(1, t.dp(1) / 2))); s.addView(t.satir().apply { setPadding(0, t.dp(12), 0, t.dp(12)); addView(t.sutun().apply { addView(t.metin(x.first, 16f, tip = t.orta).apply { maxLines = 1; ellipsize = TextUtils.TruncateAt.END }); addView(t.metin(x.second, 13f, t.soluk).apply { setPadding(0, t.dp(4), 0, 0) }) }, LinearLayout.LayoutParams(0, -2, 1f)); addView(t.dugme("Geri getir") { e.sayfaKapat(); x.third() }) }) }
        if (l.isNotEmpty()) { var sor = false; s.addView(t.dugme("Çöp kutusunu boşalt", renk = t.tehlike) { y -> if (!sor) { sor = true; y.text = "Emin misiniz? ${l.size} öğe kalıcı silinir" } else { d.copBosalt(); d.tabloCopBosalt(); e.sayfaKapat(); e.bilgi("Boşaltıldı.", ms = 1800) } }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = t.dp(16) }) }
        e.sayfaAc(s) }
    private fun hatirlat() { kaydetHemen(); val n = d.al(acikNot ?: return) ?: return; ZamanSayfasi.ac(e, n.baslik.ifBlank { Metin.baslikCikar(n.satirlar.firstOrNull { it.metin.isNotBlank() }?.metin ?: "") }, not = n.k) }

    init { listeKur(); ciz() }      // en sonda: yukarıdaki alanların hepsi hazır olsun
}
