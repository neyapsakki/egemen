package com.bilgin.egemen.ekran

import android.content.Context
import com.google.mlkit.common.model.DownloadConditions
import com.google.mlkit.common.model.RemoteModelManager
import com.google.mlkit.nl.languageid.LanguageIdentification
import com.google.mlkit.nl.translate.TranslateRemoteModel
import com.google.mlkit.nl.translate.Translation
import com.google.mlkit.nl.translate.TranslatorOptions

/** 1.0.39 — İnternetsiz çeviri. Dil dosyaları bir kez iner (dil başına ~30 MB); sonra yazı telefondan çıkmadan çevrilir. Ayarlar'dan açılıp kapanır. */
object Ceviri {
    private val yon get() = RemoteModelManager.getInstance()
    fun inenler(son: (Set<String>) -> Unit) = try { yon.getDownloadedModels(TranslateRemoteModel::class.java).addOnSuccessListener { l -> son(l.map { it.language }.toSet()) }.addOnFailureListener { son(emptySet()) } } catch (_: Throwable) { son(emptySet()) }
    fun indir(dil: String, son: (Boolean) -> Unit) = try { yon.download(TranslateRemoteModel.Builder(dil).build(), DownloadConditions.Builder().build()).addOnCompleteListener { son(it.isSuccessful) } } catch (_: Throwable) { son(false) }
    fun sil(dil: String, son: () -> Unit) = try { yon.deleteDownloadedModel(TranslateRemoteModel.Builder(dil).build()).addOnCompleteListener { son() } } catch (_: Throwable) { son() }
    /** Yazının dilini bulur, [hedef] dile çevirir. Hedefle aynı dildeyse Türkçeye (ya da Türkçeyse İngilizceye) çevrilir. [son]: çeviri, çevrildiği dil, hata. */
    fun cevir(c: Context, metin: String, hedef: String, son: (String?, String, String) -> Unit) { val m = metin.trim().take(5000); if (m.isEmpty()) { son(null, hedef, "Çevrilecek yazı bulamadım."); return }
        LanguageIdentification.getClient().identifyLanguage(m).addOnCompleteListener { r -> val b = if (r.isSuccessful) r.result.substringBefore('-') else "und"; val k = if (b == "und" || b !in com.bilgin.soz.Cevir.DIL || m.length < 12 && hedef != "tr") (if (hedef == "tr") "en" else "tr") else b; val h = if (k != hedef) hedef else if (k == "tr") "en" else "tr"; yap(c, m, k, h, son) } }
    private fun yap(c: Context, m: String, k: String, h: String, son: (String?, String, String) -> Unit) { inenler { var eksik = listOf(k, h).filter { d -> d != "en" && d !in it }; if ("en" !in it) eksik = eksik + "en"
        if (eksik.isNotEmpty() && !SesModeli.internetVar(c)) { son(null, h, "${eksik.joinToString(" ve ") { d -> com.bilgin.soz.Cevir.DIL[d] ?: d }} dosyası telefonda yok. İnternet varken bir kez çevirin, sonra internetsiz de çevirir."); return@inenler }
        val t = Translation.getClient(TranslatorOptions.Builder().setSourceLanguage(k).setTargetLanguage(h).build()); val p = m.split('\n')
        t.downloadModelIfNeeded(DownloadConditions.Builder().build()).addOnFailureListener { t.close(); son(null, h, "Dil dosyası inemedi. Biraz sonra yeniden deneyin.") }.addOnSuccessListener { val r = arrayOfNulls<String>(p.size); fun git(i: Int) { if (i == p.size) { t.close(); son(r.joinToString("\n") { it ?: "" }.trim(), h, ""); return }; if (p[i].isBlank()) { r[i] = ""; git(i + 1); return }; t.translate(p[i].trim()).addOnCompleteListener { x -> r[i] = if (x.isSuccessful) x.result else p[i]; git(i + 1) } }; git(0) } } }
}
