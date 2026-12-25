"""2.0 — Bilgin'in kendine özgü araçları OpenCode'a MCP sunucusu olarak verilir (kod tekrarı yok; araclar.py olduğu gibi kullanılır).

OpenCode'un kendi araçları (dosya okuma/yazma/düzenleme, komut, arama, web) zaten var; burada yalnız onda OLMAYANLAR:
belge yazısı çıkarma (PDF/Word/Excel + taranmış PDF'de OCR), resme bakma, video/ses özetleme, seslendirme, YouTube özeti,
internette çok kaynaklı arama, Depo notları (ara / oku / ekle), geçmiş işler hafızası, uzun metni bulutta işleme,
Claude / Gemini'ye danışma ve tarayıcı.

Çalıştırma (OpenCode kendisi başlatır): python -m bilgin_ekip mcp-sunucu --is <iş no> --klasor <işin klasörü>"""
import asyncio
import logging
import os
import sys

from . import araclar as A

log = logging.getLogger("ekip.mcp_sunucu")

# 2.1: claude_sor / gemini_sor ajanın listesinden çıktı — danışmayı (günlük sınırlı abonelik) yalnız motor Kademe 5'te yapar.
ARACLAR = ["dosya_oku", "resme_bak", "video_ozetle", "seslendir", "youtube_ozetle", "web_ara", "web_oku", "notlarda_ara", "not_oku",
           "nota_ekle", "hafizada_ara", "metin_isle", "tarayici", "belge_ara", "belge_oku", "beceri_ac", "denetle",
           "satir_oku", "satir_duzenle", "cikti_oku", "kod_haritasi", "tablo_hesapla", "celiski_bul", "video_isle", "resim_uret", "plan_yap", "sema_ciz", "studyo"]      # 2.4
# 2.1: işin türüne göre araç alt kümesi (az araç = daha az yanlış araç seçimi). Yanlış profilde ajan «arac_grubu_iste» der;
# motor bir sonraki denemeyi geniş profille açar.
PROFILLER = {
    "kod": ["studyo", "sema_ciz", "plan_yap", "satir_oku", "satir_duzenle", "kod_haritasi", "cikti_oku", "tablo_hesapla", "dosya_oku", "denetle", "beceri_ac", "belge_ara", "belge_oku", "web_ara", "web_oku", "resme_bak", "notlarda_ara", "not_oku", "hafizada_ara"],
    "belge": ["studyo", "tablo_hesapla", "plan_yap", "sema_ciz", "celiski_bul", "satir_oku", "satir_duzenle", "cikti_oku", "resim_uret", "dosya_oku", "metin_isle", "notlarda_ara", "not_oku", "nota_ekle", "hafizada_ara", "resme_bak", "beceri_ac", "denetle"],
    "arastirma": ["studyo", "cikti_oku", "celiski_bul", "tablo_hesapla", "web_ara", "web_oku", "youtube_ozetle", "notlarda_ara", "not_oku", "nota_ekle", "hafizada_ara", "dosya_oku", "tarayici", "belge_ara", "belge_oku", "beceri_ac", "denetle"],
    "medya": ["sema_ciz", "studyo", "plan_yap", "tablo_hesapla", "video_isle", "resim_uret", "cikti_oku", "resme_bak", "video_ozetle", "seslendir", "youtube_ozetle", "dosya_oku", "notlarda_ara", "beceri_ac", "denetle"],
    "genis": list(ARACLAR),
}
ACIKLAMA_EK = {"dosya_oku": " OpenCode'un kendi okuma aracı PDF / Word / Excel / taranmış belgeyi açamaz; bunlar için bunu kullan."}


def baglam(is_id, klasor):
    from .depo import Depo
    from .llm import Model
    try:
        d = Depo()      # Depo'ya bağlı değilse notlar araçları kendi hatasını yazar
    except Exception:      # noqa: BLE001
        d = None
    b = A.Baglam(int(is_id) if str(is_id or "").isdigit() else is_id or "mcp", klasor, olay=lambda m, t="adim": False, depo=d)
    b.model = Model()
    return b


KAPALI = {"plan_yap": "planlayici", "sema_ciz": "sema", "seslendir": "ses", "studyo": "studyo"}      # 2.4: telefondaki düğme (Anayasa'nın dokuz kabiliyeti kapatılamaz)


def profil_araclari(profil):
    from . import ayar
    return [a for a in PROFILLER.get(profil) or PROFILLER["genis"] if a not in KAPALI or ayar.telefon(KAPALI[a])]


# 2.5: araç kısa listesi. Çok araç gösterilince model yanlış aracı seçiyor (arXiv 2605.24660: ortalama 7 araçlık uyarlanır liste sabit listeden iyi). HİÇBİR ARAÇ KAPANMAZ: listede
# görünmeyenler «diger_arac» ile aynı anda çağrılabilir.
KISA_EN_COK = 9
TEMEL = {"kod": ["satir_oku", "satir_duzenle", "cikti_oku", "denetle", "beceri_ac", "web_ara", "web_oku"], "belge": ["dosya_oku", "cikti_oku", "denetle", "beceri_ac"], "arastirma": ["web_ara", "web_oku", "cikti_oku", "denetle", "beceri_ac"],
         "medya": ["dosya_oku", "resme_bak", "resim_uret", "video_isle", "cikti_oku", "denetle", "beceri_ac"], "genis": ["dosya_oku", "web_ara", "cikti_oku", "denetle", "beceri_ac"]}
TETIK = {"plan_yap": r"plan|çizelge|sırala|rota|vardiya|program[ıi]?\s+(çıkar|yap)|takvim|optimi", "sema_ciz": r"şema|diyagram|akış|çizim|kroki", "tablo_hesapla": r"tablo|csv|xlsx?|excel|topla|ciro|hesap|ortalama",
         "studyo": r"stüdyo|studyo|bilgin_studyo|devre|arduino|oyun|godot|android|apk|kicad|benzet|animasyon|\bstep\b|dayanım|\bc\+\+|c#|\.net|molek", "resim_uret": r"resim|resm|görsel|illüstr|afiş|poster|logo|tabela|kapak|çiz", "video_isle": r"video|klip|altyazı",
         "video_ozetle": r"video.{0,30}özet|özetle.{0,30}video", "youtube_ozetle": r"youtu", "seslendir": r"seslendir|sesli|oku(t|yarak)", "notlarda_ara": r"\bnot(\b|lar\w*|um\w*|a\b|u\b|unu\b)|depo", "not_oku": r"\bnot(lar\w*|um\w*|u\b)", "nota_ekle": r"\bnot(a|lara|uma)\b|kaydet",
         "hafizada_ara": r"geçen|daha önce|hatırla|önceki|hafıza", "belge_ara": r"linux|bash|systemd|virtualbox|sanal bilgisayar|vikipedi", "belge_oku": r"linux|bash|systemd|virtualbox|vikipedi", "tarayici": r"site|tıkla|giriş yap|form|tarayıcı", "kod_haritasi": r"proje|depo|kod taban|modül|refactor",
         "resme_bak": r"resim|resm|fotoğraf|ekran görüntü|png|jpe?g|html|sayfa|arayüz", "celiski_bul": r"çeliş|tutars", "dosya_oku": r"pdf|docx?|xlsx?|pptx?|belge|dosya", "web_ara": r"internet|araştır|güncel|fiyat|sürüm", "web_oku": r"https?://|internet|araştır|belgeleri"}


def kisa_liste(profil, metin):
    """İlk denemede modele tam tarifiyle gösterilecek araçlar (en çok 9). Yeterince azsa None (hepsi gösterilir)."""
    import re
    hepsi = profil_araclari(profil)
    if len(hepsi) <= KISA_EN_COK + 1:
        return None
    m = (metin or "").replace("İ", "i").replace("I", "ı").lower()
    adli = [a for a in hepsi if re.search(r"(?<![a-z])(bilgin_)?%s(?![a-z_])" % a, m)]      # uzmanlık talimatında adı geçen araç hep görünür
    ilk = m[:6000]
    puan = sorted(((len(re.findall(TETIK[a], ilk)), -i, a) for i, a in enumerate(hepsi) if a in TETIK), reverse=True)
    l = [a for a in TEMEL.get(profil, TEMEL["genis"]) if a in hepsi]
    for a in adli + [a for n, _, a in puan if n]:
        if a not in l and (len(l) < KISA_EN_COK or a in adli and len(l) < KISA_EN_COK + 3):
            l.append(a)
    return [a for a in hepsi if a in l]


def _diger(gizli):
    """Kısa listede görünmeyen araçlar tek kapıdan: ad + parametre. Yanlış parametrede aracın tarifi döner."""
    import json

    def iste(b, ad="", parametreler=None):
        ad = str(ad or "").replace("bilgin_", "")
        t = gizli.get(ad)
        if not t:
            return "Böyle bir araç yok: %s. Kullanılabilir: %s" % (ad, ", ".join(gizli))
        p = parametreler
        if isinstance(p, str):
            try:
                p = json.loads(p)
            except ValueError:
                p = None
        ist = t["parametreler"].get("required") or []
        if not isinstance(p, dict) or any(x not in p for x in ist) or any(x not in t["parametreler"]["properties"] for x in p):
            return "«%s» parametreleri: %s" % (ad, json.dumps(t["parametreler"], ensure_ascii=False))
        return A.cagir(b, t, p)
    return {"ad": "diger_arac", "aciklama": "Listede ayrıca görünmeyen araçları çalıştırır. Parametreyi bilmiyorsan boş çağır, tarifi gelir. Araçlar: " + " · ".join(
        "%s (%s)" % (a, t["aciklama"].split(". ")[0].split(" (")[0][:70].rstrip(".")) for a, t in gizli.items()),
            "parametreler": {"type": "object", "properties": {"ad": {"type": "string"}, "parametreler": {"type": "object"}}, "required": ["ad"]}, "islev": iste}


def _arac_istegi(klasor, profil):
    import json
    import time
    from pathlib import Path

    def iste(b, grup="genis", neden=""):
        try:
            kl = Path(str(Path(klasor).resolve()) + ".kilit")
            kl.mkdir(parents=True, exist_ok=True)
            (kl / "arac_istegi.json").write_text(json.dumps({"grup": grup, "neden": neden, "profil": profil, "zaman": time.time()},
                                                            ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass
        return ("Not edildi: bu işte «%s» araç grubu kapalı. Bu denemeyi elindeki araçlarla bitir; gerekiyorsa sonraki deneme geniş "
                "araçlarla açılacak." % grup)
    return {"ad": "arac_grubu_iste", "aciklama": "İşi yapmak için listende OLMAYAN bir araç grubu gerekiyorsa (ör. internet, video, belge "
            "okuma; «hepsi»: masaüstü denetimi, git, kitaplık belgeleri de) bunu çağır; bir sonraki deneme o araçlarla açılır.",
            "parametreler": {"type": "object", "properties": {"grup": {"type": "string", "enum": [k for k in PROFILLER if k != profil] + ["hepsi"]},
                                                              "neden": {"type": "string"}}, "required": ["grup"]}, "islev": iste}


SURE_SN = {"resme_bak": 240, "dosya_oku": 420}      # 2.5.5: araç donarsa iş 10 dk beklemesin (OpenCode'un sınırı 600 sn)


def _kanallari_ayir():
    """2.5.5: MCP konuşması kendi özel kanalına alınır; sürecin 0 / 1 numaralı kapıları boşa (NUL) ve stderr'e çevrilir.
    Neden: Windows'ta standart girişi okuyan bir iş parçacığı beklerken yüklenen bazı kitaplıklar (OCR'ın onnxruntime'ı gibi) aynı girişe bakıp
    YENİ MESAJ GELENE KADAR donuyordu: 24.12.2026'da iki iş «resme bak» adımında 10'ar dakika bekledi. Alt süreçler de konuşmaya karışamaz."""
    import io
    g, c = os.dup(0), os.dup(1)
    bos = os.open(os.devnull, os.O_RDONLY)
    os.dup2(bos, 0)
    os.close(bos)
    os.dup2(2, 1)
    return io.TextIOWrapper(os.fdopen(g, "rb"), encoding="utf-8", errors="replace"), io.TextIOWrapper(os.fdopen(c, "wb"), encoding="utf-8", newline="\n")


async def _sureli(ad, islev, *a):
    try:
        return await asyncio.wait_for(asyncio.to_thread(islev, *a), SURE_SN.get(ad, 570))
    except asyncio.TimeoutError:
        log.warning("araç %s zamanında bitmedi", ad)
        return "«%s» %d saniyede bitmedi; bırakıldı. Aynı çağrıyı YENİDEN DENEME, bu adım olmadan sürdür." % (ad, SURE_SN.get(ad, 570))


def calistir(is_id, klasor, profil="genis", kisa=None):
    import anyio
    from mcp import types
    from mcp.server.lowlevel import Server
    from mcp.server.stdio import stdio_server

    b = baglam(is_id, klasor)
    tanim = {}
    izinli = profil_araclari(profil)
    for ad in izinli:
        try:
            t = A.tanimlar([ad])[0]
        except Exception as e:      # noqa: BLE001  (ör. tarayıcı kurulu değil)
            log.warning("araç atlandı %s: %s", ad, e)
            continue
        tanim[ad] = t
    if kisa:
        gz = {a: t for a, t in tanim.items() if a not in kisa}
        if gz:
            tanim = {a: t for a, t in tanim.items() if a in kisa}
            t = _diger(gz)
            tanim[t["ad"]] = t
    if profil != "hepsi":
        t = _arac_istegi(klasor, profil)
        tanim[t["ad"]] = t
    srv = Server("bilgin")

    @srv.list_tools()
    async def liste():
        return [types.Tool(name=ad, description=t["aciklama"] + ACIKLAMA_EK.get(ad, ""), inputSchema=t["parametreler"]) for ad, t in tanim.items()]

    @srv.call_tool()
    async def cagir(ad, arg):
        if os.environ.get("BILGIN_MCP_SAYAC"):      # ilk gün testi: araç çağrısı sürece gerçekten ulaştı mı
            try:
                with open(os.environ["BILGIN_MCP_SAYAC"], "a", encoding="utf-8") as f:
                    f.write("%s\n" % ad)
            except OSError:
                pass
        t = tanim.get(ad)      # liste ile çağrı AYNI izin listesini uygular
        if not t:
            return [types.TextContent(type="text", text="Bu araç bu işte kapalı ya da yok: %s" % ad)]
        if ad == "arac_grubu_iste":
            sonuc = t["islev"](b, **{k: v for k, v in (arg or {}).items() if k in ("grup", "neden")})
            return [types.TextContent(type="text", text=str(sonuc))]
        if ad == "diger_arac":
            g = arg or {}
            return [types.TextContent(type="text", text=str(await _sureli(str(g.get("ad") or "").replace("bilgin_", ""), t["islev"], b, g.get("ad"), g.get("parametreler"))))]
        sonuc = await _sureli(ad, A.cagir, b, t, arg or {})
        return [types.TextContent(type="text", text=str(sonuc))]

    async def ana():
        g, c = _kanallari_ayir()
        async with stdio_server(anyio.wrap_file(g), anyio.wrap_file(c)) as (oku, yaz):
            await srv.run(oku, yaz, srv.create_initialization_options())

    asyncio.run(ana())
    os._exit(0)      # süresi dolmuş bir araç hâlâ sürüyorsa süreç arkada asılı kalmasın


def tarif(is_id, klasor, profil="genis", kart=None, kisa=None):
    """OpenCode yapılandırmasındaki «mcp» girdisi. 2.1: -u + UTF-8 ortamı (Windows'ta tamponlanan / bozulan Türkçe çıktıya karşı);
    günlük yalnız stderr'e (stdout MCP konuşmasına ayrılmış). Tek araç çağrısı en çok 10 dk."""
    return {"type": "local", "enabled": True, "timeout": 600000,
            "command": [sys.executable, "-u", "-m", "bilgin_ekip", "mcp-sunucu", "--is", str(is_id), "--klasor", str(klasor), "--profil", profil] + (["--kisa", ",".join(kisa)] if kisa else []),
            "environment": {"PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1",
                            **({"BILGIN_KART": kart} if kart else {}),      # resim üretirken ana modeli karttan indirme kapısı
                            "PYTHONPATH": os.pathsep.join(p for p in sys.path if p),
                            **({"BILGIN_MCP_SAYAC": os.environ["BILGIN_MCP_SAYAC"]} if os.environ.get("BILGIN_MCP_SAYAC") else {})}}
