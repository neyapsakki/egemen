package com.bilgin.egemen.ekran

import android.Manifest
import android.annotation.SuppressLint
import android.app.Activity
import android.app.DownloadManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.Color
import android.net.Uri
import android.os.Environment
import android.view.Gravity
import android.view.View
import android.webkit.CookieManager
import android.webkit.PermissionRequest
import android.webkit.URLUtil
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import android.widget.LinearLayout

/** Depo'nun kendisi (dosyalar, video, blog, yedek, ayarlar) Egemen'in içinde. İlk açılışta bir kez giriş yapılır; şifreyi yalnız Depo'nun kendi sayfası görür. */
class DepoEkrani(private val e: EvActivity) {
    private val t = e.t; private val a = Ayar(e); val kok = FrameLayout(e).apply { setBackgroundColor(t.zemin) }; private var w: WebView? = null; private var hataV: View? = null; private var bekleyen: String? = null; private var tam: View? = null; private var tamKapat: WebChromeClient.CustomViewCallback? = null
    private var secilen: ValueCallback<Array<Uri>>? = null; private var izinIstek: PermissionRequest? = null
    private val adres get() = a.adres; private val ev get() = Uri.parse(a.adres).host ?: ""

    fun gorundu() { if (!a.bagli) { bosCiz("Depo bağlı değil", "Depo'yu telefonun tarayıcısında açın: Ayarlar → «Telefon bağla» → «Bu telefonu bağla».", "Ayarlar") { e.startActivity(Intent(e, AyarActivity::class.java)) }; return }; if (w == null) kur(); if (hataV != null && SesModeli.internetVar(e)) yenile() }
    fun git(yol: String) { if (w == null) { bekleyen = yol; gorundu() } else if (hataV != null) { bekleyen = yol; yenile() } else w!!.evaluateJavascript("location.hash=" + org.json.JSONObject.quote(yol), null) }
    @SuppressLint("SetJavaScriptEnabled")
    private fun kur() { if (bekleyen == null) bekleyen = "dosyalar"; val v = WebView(e); w = v; v.setBackgroundColor(t.zemin); v.isHapticFeedbackEnabled = false; kok.removeAllViews(); kok.addView(v, FrameLayout.LayoutParams(-1, -1))
        v.settings.apply { javaScriptEnabled = true; domStorageEnabled = true; mediaPlaybackRequiresUserGesture = false; allowFileAccess = false; allowContentAccess = false; mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW; builtInZoomControls = false; userAgentString = "$userAgentString EgemenTelefon" }
        CookieManager.getInstance().setAcceptCookie(true)
        v.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(x: WebView, r: WebResourceRequest): Boolean { val u = r.url; if (u.host == ev && (u.scheme == "https" || u.scheme == "http")) return false; try { e.startActivity(Intent(Intent.ACTION_VIEW, u).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) } catch (_: Exception) {}; return true }
            override fun onPageStarted(x: WebView, u: String?, b: Bitmap?) { hataKapat() }
            override fun onPageFinished(x: WebView, u: String?) { if (a.tema != 0) x.evaluateJavascript("document.documentElement.dataset.tema='" + (if (t.koyu) "koyu" else "acik") + "'", null); bekleyen?.takeIf { u?.contains("/giris") != true }?.let { bekleyen = null; x.evaluateJavascript("location.hash=" + org.json.JSONObject.quote(it), null) }; CookieManager.getInstance().flush() }
            override fun onReceivedError(x: WebView, r: WebResourceRequest, h: WebResourceError) { if (r.isForMainFrame) hata() }
            override fun onRenderProcessGone(x: WebView, d: android.webkit.RenderProcessGoneDetail): Boolean { kok.removeView(x); x.destroy(); w = null; hata(); return true }
        }
        v.webChromeClient = object : WebChromeClient() {
            override fun onShowFileChooser(x: WebView, c: ValueCallback<Array<Uri>>, p: FileChooserParams): Boolean { secilen?.onReceiveValue(null); secilen = c; return try { @Suppress("DEPRECATION") e.startActivityForResult(p.createIntent().apply { if (p.mode == FileChooserParams.MODE_OPEN_MULTIPLE) putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true) }, 41); true } catch (_: Exception) { secilen = null; false } }
            override fun onPermissionRequest(r: PermissionRequest) { if (r.origin.host != ev || PermissionRequest.RESOURCE_AUDIO_CAPTURE !in r.resources) { r.deny(); return }; if (e.checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) r.grant(arrayOf(PermissionRequest.RESOURCE_AUDIO_CAPTURE)) else { izinIstek = r; e.requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), 42) } }
            override fun onShowCustomView(x: View, c: CustomViewCallback) { tamKapat?.onCustomViewHidden(); tam = x; tamKapat = c; (e.window.decorView as FrameLayout).addView(x.apply { setBackgroundColor(Color.BLACK) }, FrameLayout.LayoutParams(-1, -1)); @Suppress("DEPRECATION") run { e.window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_FULLSCREEN or View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY }; e.requestedOrientation = android.content.pm.ActivityInfo.SCREEN_ORIENTATION_SENSOR; e.window.addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) }
            override fun onHideCustomView() { tam?.let { (e.window.decorView as FrameLayout).removeView(it) }; tam = null; tamKapat = null; @Suppress("DEPRECATION") run { e.window.decorView.systemUiVisibility = 0 }; e.requestedOrientation = android.content.pm.ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED; e.window.clearFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); e.cubukTazele() }
        }
        v.setDownloadListener { u, ua, cd, mime, _ -> try { val ad = URLUtil.guessFileName(u, cd, mime); val r = DownloadManager.Request(Uri.parse(u)).setMimeType(mime).setTitle(ad).addRequestHeader("User-Agent", ua).setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED).setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS, ad); CookieManager.getInstance().getCookie(u)?.let { r.addRequestHeader("Cookie", it) }; (e.getSystemService(Context.DOWNLOAD_SERVICE) as DownloadManager).enqueue(r); e.bilgi("İndiriliyor: $ad") } catch (x: Exception) { e.bilgi("İndirilemedi.") } }
        v.loadUrl("$adres/" + (bekleyen ?: "#dosyalar")); bekleyen = null }
    private fun yenile() { hataKapat(); val v = w; if (v == null) kur() else if (v.url.isNullOrEmpty() || v.url == "about:blank") v.loadUrl("$adres/#dosyalar") else v.reload() }
    private fun hata() = bosCiz(if (SesModeli.internetVar(e)) "Depo'ya ulaşılamadı" else "İnternet yok", if (SesModeli.internetVar(e)) "Sunucu kapalı olabilir. Notlarınız ve hatırlatmalarınız telefonda, onlar çalışır." else "Dosyalar ve videolar için internet gerekiyor. Notlarınız ve hatırlatmalarınız telefonda, onlar çalışır.", "Yeniden dene") { yenile() }
    private fun bosCiz(b: String, m: String, d: String, f: () -> Unit) { hataKapat(); val s = t.sutun().apply { gravity = Gravity.CENTER; setBackgroundColor(t.zemin); setPadding(t.dp(36), 0, t.dp(36), 0); isClickable = true; addView(t.simge(R.drawable.eg_depo, t.soluk, boy = 64, ic = 14)); addView(t.metin(b, 20f, tip = t.baslikYazi).apply { gravity = Gravity.CENTER; setPadding(0, t.dp(10), 0, t.dp(8)) }); addView(t.metin(m, 14.5f, t.soluk).apply { gravity = Gravity.CENTER; setLineSpacing(0f, 1.25f) }); addView(t.dugme(d, true) { f() }, LinearLayout.LayoutParams(-2, -2).apply { topMargin = t.dp(20) }) }; hataV = s; kok.addView(s, FrameLayout.LayoutParams(-1, -1)) }
    private fun hataKapat() { hataV?.let { kok.removeView(it) }; hataV = null }
    fun geri(): Boolean { if (tam != null) { tamKapat?.onCustomViewHidden(); return true }; val v = w ?: return false; if (hataV == null && v.canGoBack()) { v.goBack(); return true }; return false }
    @Suppress("DEPRECATION") fun dosyaGeldi(k: Int, s: Int, i: Intent?) { if (k != 41) return; val f = secilen ?: return; secilen = null; val c = i?.clipData; f.onReceiveValue(if (s != Activity.RESULT_OK) null else if (c != null && c.itemCount > 0) Array(c.itemCount) { c.getItemAt(it).uri } else WebChromeClient.FileChooserParams.parseResult(s, i)) }
    fun izinGeldi(k: Int, g: IntArray) { if (k != 42) return; val r = izinIstek ?: return; izinIstek = null; if (g.firstOrNull() == PackageManager.PERMISSION_GRANTED) r.grant(arrayOf(PermissionRequest.RESOURCE_AUDIO_CAPTURE)) else r.deny() }
    fun kapat() { w?.let { kok.removeView(it); it.destroy() }; w = null }
}
