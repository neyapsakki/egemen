"""2.3 — «Egemen özellikleri»: her özelliğin telefondan aç / kapat düğmesi (kapatılan özellik çalışmaz; veriler silinmez, açınca kaldığı yerden sürer).
Asıl bilgisayarı ilgilendirenler nabızla ona gider (Bilgin Ekip 2.4+).
Anayasa'nın dokuz kabiliyeti (kaynak/ANAYASA.md) burada YOKTUR: onlar hep açıktır."""
from . import vt

# ad: (başlık, açıklama, nerede)
LISTE = {
    "fis": ("Fiş hafızası", "Fiş fotoğrafını okur, «una bu ay ne verdim?» sorusunu cevaplar", "sunucu"),
    "soz": ("Söz takibi", "Notlarda ve toplantıda verilen sözleri bulur, «takip edeyim mi?» diye sorar", "sunucu"),
    "uygulama": ("Uygulamalarım", "Asistanın yaptığı küçük programlar telefonda açılır", "sunucu"),
    "kanun": ("Kanun arşivi", "Anayasa ve günlük hayatta gereken kanunların resmî metni; hak sorularını maddeden cevaplar, üç günde bir tazelenir", "sunucu"),
    "ogren": ("Kişisel Üniversite", "İstediğiniz konuyu öğretir; cevabı kesin hesapla notlar, unutmadan tekrar ettirir", "sunucu"),
    "ekran": ("Telefon ekranını görme", "Seçtiğiniz yazı nota gider; hangi uygulamadaysanız ekrana bakıp cevap verir", "sunucu"),
    "konusma": ("Konuşmaları nota yaz", "Egemen'le konuştuklarınız «Egemen konuşmaları» notuna kendiliğinden eklenir", "sunucu"),
    "telefon": ("Telefonu yedekle", "Kabloyla takılan iPhone ya da Android'i 10 TB diske yedekler", "sunucu"),
    "olcer": ("Sıcaklık kaydı", "Soğuk oda, mayalama dolabı, fırın için küçük ölçer (ESP32) bağlanınca kaydeder, sınır aşılınca haber verir", "sunucu"),
    "yedek_denetim": ("Yedek denemesi", "Haftada bir yedeği gerçekten açar, sayar; eksik varsa haber verir", "sunucu"),
    "oto_uyandir": ("İş gelince uyandır", "İş verince Asıl bilgisayarı kendisi uyandırır", "sunucu"),
    "oto_guncelle": ("Kendiliğinden güncellensin", "Yeni sürüm siz bir şeye basmadan kurulur. Önce denenir, bozuksa eskisi kalır; sonuç telefona bildirilir", "sunucu"),
    "uyku": ("Boşta uyku", "Asıl bilgisayar boş kalınca uyur; iş, indirme ya da Moonlight varken uyumaz", "asil"),
    "planlayici": ("Kesin planlayıcı", "Vardiya, dağıtım sırası, üretim ve sipariş planı", "asil"),
    "sema": ("Şema çizme", "Anlattığınız işi şemaya çevirir", "asil"),
    "studyo": ("Üretim stüdyosu", "Elektronik, makine, oyun, Android, bilim araçları ve denetimleri", "asil"),
    "ses": ("Seslendirme dosyası", "Yazıdan ses dosyası yapar", "asil"),
    "sesli_ozet": ("Sesli özet", "Biten işin sonucunu üç cümleyle okur", "asil"),
}
KAPALI_GELEN = {"olcer", "konusma", "oto_guncelle"}      # siz açana kadar kapalı: ek donanım isteyen ya da onayınızı gerektiren
UYKU_DK = (15, 30, 60, 120)


def _oku():
    v = vt.ayar_oku("egemen_dugme", {})
    return v if isinstance(v, dict) else {}


def acik(ad):
    """Düğmeler yöneticinindir; üyelerde de aynısı geçer."""
    with vt.ana():
        return bool(_oku().get(ad, ad not in KAPALI_GELEN))


def uyku_dk():
    with vt.ana():
        return int(_oku().get("uyku_dk") or 30)


def hepsi():
    with vt.ana():
        v = _oku()
    return {"liste": [{"ad": a, "baslik": b, "aciklama": c, "yer": y, "acik": bool(v.get(a, a not in KAPALI_GELEN))} for a, (b, c, y) in LISTE.items()], "uyku_dk": int(v.get("uyku_dk") or 30), "uyku_secenek": list(UYKU_DK)}


def yaz(ad, deger, kim):
    if ad == "uyku_dk":
        deger = int(deger or 0)
        if deger not in UYKU_DK:
            raise ValueError("Uyku süresi 15, 30, 60 ya da 120 dakika olabilir.")
    elif ad not in LISTE:
        raise ValueError("Bilinmeyen özellik.")
    else:
        deger = bool(deger)
    with vt.ana():
        v = dict(_oku(), **{ad: deger})
    with vt.ana(), vt.Islem() as c:
        vt.ayar_yaz(c, "egemen_dugme", v)
        vt.gecmis_yaz(c, kim, "egemen_dugme", ad, ayrinti={"deger": deger})


def isciye():
    with vt.ana():
        v = _oku()
    return dict({a: bool(v.get(a, True)) for a, x in LISTE.items() if x[2] == "asil"}, uyku_dk=int(v.get("uyku_dk") or 30))
