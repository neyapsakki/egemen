package com.bilgin.egemen.ekran

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/** Ayarlar. Depo anahtarı telefonun kendi anahtar kasasıyla (AndroidKeyStore) şifrelenip saklanır. */
class Ayar(c: Context) {
    private val p = c.applicationContext.getSharedPreferences("egemen_ekran", Context.MODE_PRIVATE); private val deneme = c.packageName.endsWith(".deneme")

    private fun kasa(): SecretKey {
        val k = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        (k.getKey("egemen_ekran", null) as? SecretKey)?.let { return it }
        return KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore").apply {
            init(KeyGenParameterSpec.Builder("egemen_ekran", KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).build())
        }.generateKey()
    }

    val adres: String get() = p.getString("adres", "") ?: ""
    val anahtar: String get() = try {
        val b = Base64.decode(p.getString("anahtar", ""), Base64.NO_WRAP)
        val c = Cipher.getInstance("AES/GCM/NoPadding")
        c.init(Cipher.DECRYPT_MODE, kasa(), GCMParameterSpec(128, b, 0, 12))
        String(c.doFinal(b, 12, b.size - 12))
    } catch (e: Exception) { "" }
    val bagli: Boolean get() = adres.isNotEmpty() && anahtar.isNotEmpty()

    /** «https://…/v1#anahtar=egm_…» → kaydeder. Yalnız https (deneme ağında 10.0.2.2 hariç). */
    fun bagla(qr: String): Boolean {
        val m = Regex("^(https://[^\\s#]+|http://10\\.0\\.2\\.2:\\d+[^\\s#]*?)/v1/?#anahtar=(egm_[A-Za-z0-9]{20,80})$").find(qr.trim()) ?: return false
        val c = Cipher.getInstance("AES/GCM/NoPadding").apply { init(Cipher.ENCRYPT_MODE, kasa()) }
        val s = c.iv + c.doFinal(m.groupValues[2].toByteArray())
        p.edit().putString("adres", m.groupValues[1]).putString("anahtar", Base64.encodeToString(s, Base64.NO_WRAP)).apply()
        return true
    }

    private fun b(ad: String, v: Boolean) = p.getBoolean(ad, v)
    /** 1.0.36: ikinci yuvarlak düğme. Mikrofon hep ekrandaysa gerekmez (menüsü mikrofona üç kez basınca açılır); kullanıcı açarsa durur. */
    var dugme: Boolean get() = if (p.contains("dugme2")) b("dugme2", true) else b("dugme", true) && !(yazMik && mikHep); set(v) { p.edit().putBoolean("dugme2", v).apply() }
    /** Mikrofon henüz çalışamıyorsa (ses dosyası inmemişse) ekranda hiç düğme kalmasın diye. */
    val dugmeYedek: Boolean get() = !p.contains("dugme2") && b("dugme", true)
    /** 1.0.37: mikrofon kenarda ince çizgi olarak dursun: "" (düğme), "sag", "sol". */
    var kenar: String get() = p.getString("kenar", "")!!; set(v) { p.edit().putString("kenar", v).apply() }
    /** Çizginin yeri, ekran boyunun binde kaçı. */
    var kenarY: Int get() = p.getInt("kenar_y", 420); set(v) { p.edit().putInt("kenar_y", v.coerceIn(60, 860)).apply() }
    /** Ekranda duran hatırlatma kartının yeri (üstten piksel); -1 baştaki yer. */
    var uyariY: Int get() = p.getInt("uyari_y", -1); set(v) { p.edit().putInt("uyari_y", v).apply() }
    /** Az önce kopyalanan IBAN, kargo no, telefon, tarih için öneri. */
    /** Banka bildiriminden masraf önerisi: kullanıcı açmadıkça bildirimlere hiç bakılmaz. */
    var harcama: Boolean get() = b("harcama", false); set(v) { p.edit().putBoolean("harcama", v).apply() }
    /** 1.0.40: kargo bildirimlerinin son hâli saklanır; «kargom nerede» buradan cevaplanır. */
    var kargo: Boolean get() = b("kargo", false); set(v) { p.edit().putBoolean("kargo", v).apply() }
    var kargolar: List<com.bilgin.soz.Kargo.Olay> get() = (p.getString("kargolar", "") ?: "").split("\n").mapNotNull { s -> val x = s.split("\t"); try { com.bilgin.soz.Kargo.Olay(x[0], com.bilgin.soz.Kargo.Durum.valueOf(x[1]), x[2], x[3].toLong()) } catch (_: Exception) { null } }; set(v) { p.edit().putString("kargolar", v.joinToString("\n") { "${it.kim}\t${it.durum.name}\t${it.no}\t${it.an}" }).apply() }
    var harcamaYok: Set<String> get() = p.getStringSet("harcama_yok", emptySet())!!.toSet(); set(v) { p.edit().putStringSet("harcama_yok", v).apply() }
    var pano: Boolean get() = b("pano", true); set(v) { p.edit().putBoolean("pano", v).apply() }
    /** Ses tanıma ve söz anlama bellekte hazır beklesin. */
    var hazirBekle: Boolean get() = b("hazir_bekle", true); set(v) { p.edit().putBoolean("hazir_bekle", v).apply() }
    var hemen: Boolean get() = b("hemen", false); set(v) { p.edit().putBoolean("hemen", v).apply() }
    var secince: Boolean get() = b("secince", true); set(v) { p.edit().putBoolean("secince", v).apply() }
    var sesli: Boolean get() = b("sesli", true); set(v) { p.edit().putBoolean("sesli", v).apply() }
    fun adres(yer: String) = p.getString("adres_$yer", "")!!; fun adresYaz(yer: String, v: String) { p.edit().putString("adres_$yer", v).apply() }
    var kronometre: Long get() = p.getLong("kronometre", 0); set(v) { p.edit().putLong("kronometre", v).apply() }
    /** Ayarlar'da bütün bölümler açık dursun (deneme uygulamasında baştan açık). */
    var ayarHepsi: Boolean get() = b("ayar_hepsi", deneme); set(v) { p.edit().putBoolean("ayar_hepsi", v).apply() }
    var kulak: Boolean get() = b("kulak", false); set(v) { p.edit().putBoolean("kulak", v).apply() }
    var anlamAra: Boolean get() = b("anlam_ara", true); set(v) { p.edit().putBoolean("anlam_ara", v).apply() }
    var gurultu: Boolean get() = b("gurultu", true); set(v) { p.edit().putBoolean("gurultu", v).apply() }
    var ceviri: Boolean get() = b("ceviri", false); set(v) { p.edit().putBoolean("ceviri", v).apply() }
    var dicio: Boolean get() = b("dicio", false); set(v) { p.edit().putBoolean("dicio", v).apply() }
    var komutSatiri: Boolean get() = b("komut_satiri", false); set(v) { p.edit().putBoolean("komut_satiri", v).apply() }
    var dogalSes: Boolean get() = b("dogal_ses", true); set(v) { p.edit().putBoolean("dogal_ses", v).apply() }
    var dogalAd: String get() = p.getString("dogal_ad", "F1")!!; set(v) { p.edit().putString("dogal_ad", v).apply() }
    var dogalHiz: Float get() = p.getFloat("dogal_hiz", 1.05f); set(v) { p.edit().putFloat("dogal_hiz", v).apply() }
    var sohbet: Boolean get() = b("sohbet", false); set(v) { p.edit().putBoolean("sohbet", v).apply() }
    /** Egemen'de yazı yerine dokununca: 0 önce mikrofon (yeniden dokununca klavye), 1 klavye ve mikrofon birlikte. */
    var giris: Int get() = p.getInt("giris", 0); set(v) { p.edit().putInt("giris", v).apply() }
    /** 1.0.33: mikrofon klavye kapalıyken de ekranda durur. */
    var mikHep: Boolean get() = b("mik_hep", true); set(v) { p.edit().putBoolean("mik_hep", v).apply() }
    /** 1.0.45: mikrofon düğmesinin hareketleri. [n]: 1, 2, 3 dokunuş; 0 basılı tutma. */
    fun hareket(n: Int): String = p.getString("har$n", null) ?: when (n) { 0 -> "ayar"; 1 -> "yaz"; 2 -> "asistan"; else -> "menu" }
    fun hareketYaz(n: Int, v: String) { p.edit().putString("har$n", v).apply() }
    fun hareketDegisti(n: Int) = p.contains("har$n"); fun hareketSil() { val e = p.edit(); for (n in 0..3) e.remove("har$n"); e.apply() }
    var araTarayici: Boolean get() = b("ara_tarayici", true); set(v) { p.edit().putBoolean("ara_tarayici", v).apply() }
    var yazMik: Boolean get() = b("yaz_mik", true); set(v) { p.edit().putBoolean("yaz_mik", v).apply() }
    /** Klavye mikrofonu: yeri (dik ve yatay ekran ayrı), boyu (dp), gösterilmeyeceği uygulamalar, hep telefonda yazma. */
    fun mikYer(yatay: Boolean): String? = p.getString(if (yatay) "mik_yer_y" else "mik_yer", null)
    fun mikYerYaz(yatay: Boolean, v: String) { p.edit().putString(if (yatay) "mik_yer_y" else "mik_yer", v).apply() }
    fun mikYerSil() { p.edit().remove("mik_yer").remove("mik_yer_y").apply() }
    var mikBoy: Int get() = p.getInt("mik_boy", 46).coerceIn(36, 64); set(v) { p.edit().putInt("mik_boy", v).apply() }
    /** Kutuların kendiliğinden öğrenilen soluk yazıları. İki ayrı kez görülmeden sayılmaz: bir kez görülen, kullanıcının yazdığı kısa bir söz olabilir. */
    private fun soluklar() = try { org.json.JSONObject(p.getString("soluk", "{}")!!) } catch (_: Exception) { org.json.JSONObject() }
    val solukYazilar: Set<String> get() = soluklar().let { o -> o.keys().asSequence().filter { o.optInt(it) >= 2 }.toSet() }
    fun solukGor(k: String) { val o = soluklar(); if (o.length() > 80 && !o.has(k)) o.keys().asSequence().filter { o.optInt(it) < 2 }.toList().forEach { o.remove(it) }; o.put(k, o.optInt(k) + 1); p.edit().putString("soluk", o.toString()).apply() }
    var yedekYeri: String get() = p.getString("yedek_yeri", "")!!; set(v) { p.edit().putString("yedek_yeri", v).apply() }
    var yedekSon: Long get() = p.getLong("yedek_son", 0); set(v) { p.edit().putLong("yedek_son", v).apply() }
    var yedekOzet: String get() = p.getString("yedek_ozet", "")!!; set(v) { p.edit().putString("yedek_ozet", v).apply() }
    var yedekHata: String get() = p.getString("yedek_hata", "")!!; set(v) { p.edit().putString("yedek_hata", v).apply() }
    /** «Kardeşim» gibi yakınlar: söz → (rehberdeki ad, numara). Yalnız telefonda durur. */
    var yakinlar: Map<String, Pair<String, String>> get() = try { val o = org.json.JSONObject(p.getString("yakinlar", "{}")!!); o.keys().asSequence().associateWith { k -> o.getJSONArray(k).let { it.getString(0) to it.getString(1) } } } catch (_: Exception) { emptyMap() }
        set(v) { p.edit().putString("yakinlar", org.json.JSONObject().also { o -> v.forEach { (k, x) -> o.put(k, org.json.JSONArray().put(x.first).put(x.second)) } }.toString()).apply() }
    var mikGizli: Set<String> get() = p.getStringSet("mik_gizli", emptySet())!!.toSet(); set(v) { p.edit().putStringSet("mik_gizli", v).apply() }
    /** Söz bitince telefonun içindeki büyük ses tanıma düzeltsin (indirildiyse). */
    var buyukSes: Boolean get() = b("buyuk_ses", true); set(v) { p.edit().putBoolean("buyuk_ses", v).apply() }
    /** Telefonun yeni ses tanıması; beğenilmezse kapatılıp eskisine dönülür. */
    var yeniSes: Boolean get() = b("yeni_ses", true); set(v) { p.edit().putBoolean("yeni_ses", v).apply() }
    /** 1.0.52: konuşurken mikrofonun yanında «söylediğimi sil» çarpısı. */
    var mikCarpi: Boolean get() = b("mik_carpi", true); set(v) { p.edit().putBoolean("mik_carpi", v).apply() }
    var mikTelefonda: Boolean get() = b("mik_telefonda", false); set(v) { p.edit().putBoolean("mik_telefonda", v).apply() }
    /** Depo'nun «düşünecek beyin yok» dediği son an; 6 saat boyunca telefonun kendi yolu öne geçer. */
    var beyinYok: Long get() = p.getLong("beyin_yok", 0); set(v) { p.edit().putLong("beyin_yok", v).apply() }
    /** Bilgisayardaki yapay zekâya sorma (1.0.26'da kaldırıldı; yalnız deneme kabuğu açabilir). */
    /** Kullanıcının seçtiği tarayıcının paketi; boşsa telefonun varsayılanı. */
    /** Nerede aransın: google, yandex… Tarayıcı uygulamasından ayrıdır. */ var aramaYeri: String get() = p.getString("arama_yeri", "google")!!; set(v) { p.edit().putString("arama_yeri", v).apply() }
    var tarayici: String get() = p.getString("tarayici", "")!!; set(v) { p.edit().putString("tarayici", v).apply() }
    /** «Haberleri bul» denince haber sayfası kullanıcının tarayıcısında da açılır (27.12.2026'da istedi). */
    var haberTarayici: Boolean get() = b("haber_tarayici", true); set(v) { p.edit().putBoolean("haber_tarayici", v).apply() }
    /** Yapay zekâ uygulamasında «gönder» denince sormadan gönder (kullanıcı 27.12.2026'da istedi). */
    var yzSormadan: Boolean get() = b("yz_sormadan", true); set(v) { p.edit().putBoolean("yz_sormadan", v).apply() }
    var beyin: Boolean get() = b("beyin", false); set(v) { p.edit().putBoolean("beyin", v).apply() }
    fun beyinKapali() = !beyin || System.currentTimeMillis() - beyinYok in 0..6 * 3600000L
    /** Notlar: mobil veride de eşitlensin mi; son başarılı eşitleme; görünüm (1 açık, 2 koyu, 0 telefona uyar). */
    var mobilEsit: Boolean get() = b("mobil_esit", false); set(v) { p.edit().putBoolean("mobil_esit", v).apply() }
    var esitSon: Long get() = p.getLong("esit_son", 0); set(v) { p.edit().putLong("esit_son", v).apply() }
    var tema: Int get() = p.getInt("tema", 1); set(v) { p.edit().putInt("tema", v).apply() }
    var izinSoruldu: Boolean get() = b("izin_soruldu", false); set(v) { p.edit().putBoolean("izin_soruldu", v).apply() }
    /** Hava sorulunca bir kez söylenen şehir: «ad|enlem|boylam». */
    var sehir: String get() = p.getString("sehir", "")!!; set(v) { p.edit().putString("sehir", v).apply() }
    var yaziBoy: Int get() = p.getInt("yazi_boy", 1); set(v) { p.edit().putInt("yazi_boy", v).apply() }
    /** Sabah özetine kullanıcı isterse eklenenler: hava ve seçtiği haber konuları («*»: günün haberleri, boş: kapalı). */
    var sabahHava: Boolean get() = p.getBoolean("sabah_hava", false); set(v) { p.edit().putBoolean("sabah_hava", v).apply() }
    var sabahHaber: String get() = p.getString("sabah_haber", "")!!; set(v) { p.edit().putString("sabah_haber", v).apply() }
    /** Sabah özeti: gün içindeki dakikası; kapalıysa -1. */
    var sabah: Int get() = p.getInt("sabah", 480); set(v) { p.edit().putInt("sabah", v).apply() }
    var notId: Int get() = p.getInt("not_id", 0); set(v) { p.edit().putInt("not_id", v).apply() }
    var notAd: String get() = p.getString("not_ad", "") ?: ""; set(v) { p.edit().putString("not_ad", v).apply() }
    var y: Int get() = p.getInt("y", -1); set(v) { p.edit().putInt("y", v).apply() }
    var sagda: Boolean get() = b("sagda", true); set(v) { p.edit().putBoolean("sagda", v).apply() }
    fun izle(l: android.content.SharedPreferences.OnSharedPreferenceChangeListener) = p.registerOnSharedPreferenceChangeListener(l)
    fun birak(l: android.content.SharedPreferences.OnSharedPreferenceChangeListener) = p.unregisterOnSharedPreferenceChangeListener(l)
}
