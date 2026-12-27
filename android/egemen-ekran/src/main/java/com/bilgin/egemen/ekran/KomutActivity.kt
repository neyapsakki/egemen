package com.bilgin.egemen.ekran

import android.app.Activity
import android.graphics.Typeface
import android.os.Build
import android.os.Bundle
import android.view.Gravity
import android.view.WindowInsets
import android.view.inputmethod.EditorInfo
import android.widget.EditText
import android.widget.HorizontalScrollView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import java.io.File

/**
 * 1.0.39 — Telefonun komut satırı. Yalnız Ayarlar'dan açılınca vardır. Kendi ayrı klasöründe çalışır;
 * Egemen'in notlarının durduğu yere dokunan komut çalıştırılmaz.
 */
class KomutActivity : Activity() {
    private lateinit var t: Tema; private lateinit var cikan: TextView; private lateinit var kay: ScrollView; private lateinit var kutu: EditText; private var is_: Process? = null; private val yazi = StringBuilder(); private var ciziliyor = false; private val eski = ArrayList<String>(); private var sira = 0
    private val yer by lazy { File(getExternalFilesDir(null) ?: cacheDir, "komut").apply { mkdirs() } }
    override fun onCreate(b: Bundle?) { super.onCreate(b); if (!Ayar(this).komutSatiri) { finish(); return }; t = Tema.sec(this); window.decorView.setBackgroundColor(t.zemin); if (Build.VERSION.SDK_INT >= 30) { val m = android.view.WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS or android.view.WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS; window.insetsController?.setSystemBarsAppearance(if (t.koyu) 0 else m, m) }
        val k = t.sutun().apply { setBackgroundColor(t.zemin) }; k.addView(t.satir().apply { setPadding(t.dp(6), t.dp(8), t.dp(10), t.dp(4)); addView(t.simge(R.drawable.eg_geri, t.yazi, "Geri") { finish() }); addView(t.metin("Komut satırı", 24f, tip = t.baslikYazi).apply { setPadding(t.dp(6), 0, 0, 0) }, LinearLayout.LayoutParams(0, -2, 1f)); addView(t.dugme("Temizle") { yazi.setLength(0); cikan.text = "" }) })
        val hazir = t.satir().apply { setPadding(t.dp(16), 0, t.dp(16), t.dp(8)) }; for ((ad, x) in listOf("Boş yer" to "df -h /data", "Bellek" to "free -h", "Çalışanlar" to "ps -A -o NAME,RSS | sort -k2 -rn | head -15", "İnternet var mı" to "ping -c 3 1.1.1.1", "Telefonun bilgisi" to "getprop ro.product.manufacturer; getprop ro.product.model; getprop ro.build.version.release", "Dosyalarım" to "ls -la", "Durdur" to "\u0003")) hazir.addView(t.dugme(ad) { if (x == "\u0003") { kapatIs(); ekle("\n[durduruldu]\n"); basla() } else calistir(x) }, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = t.dp(8) })
        k.addView(HorizontalScrollView(this).apply { isHorizontalScrollBarEnabled = false; addView(hazir) })
        cikan = t.metin("", 13f).apply { typeface = Typeface.MONOSPACE; setTextIsSelectable(true); setPadding(t.dp(16), t.dp(12), t.dp(16), t.dp(12)); setLineSpacing(0f, 1.15f) }; kay = ScrollView(this).apply { background = t.kutu(t.yuzey, 16, t.cizgi); addView(cikan) }; k.addView(kay, LinearLayout.LayoutParams(-1, 0, 1f).apply { setMargins(t.dp(12), 0, t.dp(12), t.dp(8)) })
        kutu = EditText(this).apply { hint = "Komut yazın"; typeface = Typeface.MONOSPACE; textSize = 15f; setTextColor(t.yazi); setHintTextColor(t.soluk); background = t.kutu(t.yuzey, 14, t.cizgi); setPadding(t.dp(14), t.dp(12), t.dp(14), t.dp(12)); setSingleLine(); inputType = android.text.InputType.TYPE_CLASS_TEXT or android.text.InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS or android.text.InputType.TYPE_TEXT_VARIATION_VISIBLE_PASSWORD; imeOptions = EditorInfo.IME_ACTION_SEND or EditorInfo.IME_FLAG_NO_EXTRACT_UI; setOnEditorActionListener { _, _, _ -> gonder(); true } }
        k.addView(t.satir().apply { gravity = Gravity.CENTER_VERTICAL; setPadding(t.dp(12), 0, t.dp(12), t.dp(12)); addView(t.dugme("▲") { if (eski.isNotEmpty()) { sira = (sira - 1).coerceAtLeast(0); kutu.setText(eski[sira]); kutu.setSelection(kutu.text.length) } }.apply { contentDescription = "Önceki komut" }); addView(kutu, LinearLayout.LayoutParams(0, -2, 1f).apply { leftMargin = t.dp(8); rightMargin = t.dp(8) }); addView(t.dugme("Çalıştır", true) { gonder() }) })
        k.setOnApplyWindowInsetsListener { v, i -> if (Build.VERSION.SDK_INT >= 30) { val z = i.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout() or WindowInsets.Type.ime()); v.setPadding(z.left, z.top, z.right, z.bottom) }; i }; setContentView(k); basla() }
    override fun onDestroy() { super.onDestroy(); kapatIs() }
    private fun kapatIs() { val p = is_; is_ = null; try { p?.destroy() } catch (_: Exception) {} }
    private fun basla() { try { val p = ProcessBuilder("/system/bin/sh").directory(yer).redirectErrorStream(true).apply { environment()["HOME"] = yer.path; environment()["TMPDIR"] = cacheDir.path; environment()["PS1"] = "" }.start(); is_ = p
            Thread { try { val r = p.inputStream.reader(); val b = CharArray(4096); while (true) { val n = r.read(b); if (n < 0) break; val m = String(b, 0, n); runOnUiThread { if (is_ === p) ekle(m) } } } catch (_: Exception) {}; runOnUiThread { if (is_ === p && !isFinishing) { ekle("\n[kapandı, yeniden açıldı]\n"); basla() } } }.start()
        } catch (e: Exception) { ekle("Komut satırı bu telefonda açılamadı: ${e.message}\n") } }
    private fun ekle(m: String) { yazi.append(m.replace(Regex("\u001B\\[[0-9;?]*[A-Za-z]"), "")); if (yazi.length > 60_000) yazi.delete(0, yazi.length - 50_000); if (!ciziliyor) { ciziliyor = true; cikan.postDelayed({ ciziliyor = false; cikan.text = yazi; kay.post { kay.smoothScrollTo(0, cikan.height) } }, 60) } }
    private fun gonder() { val m = kutu.text.toString().trim(); if (m.isEmpty()) return; kutu.setText(""); calistir(m) }
    private fun calistir(m: String) { eski.remove(m); eski.add(m); sira = eski.size; ekle("\n$ $m\n"); if (yasak(m)) { ekle("Bu komut Egemen'in kendi dosyalarına (notlarınıza) dokunabilir, çalıştırmadım.\n"); return }; if (m == "exit") { finish(); return }
        try { is_?.outputStream?.run { write((m + "\n").toByteArray()); flush() } } catch (_: Exception) { kapatIs(); basla(); ekle("Yeniden açıldı, komutu bir daha verin.\n") } }
    companion object { /** Notların durduğu klasörü anan ya da oraya tırmanan komut. */
        fun yasak(m: String) = Regex("/data/(?:data|user)|/proc/self/cwd|com\\.bilgin|\\bpm\\s+(?:clear|uninstall)|\\brun-as\\b").containsMatchIn(m) }
}
