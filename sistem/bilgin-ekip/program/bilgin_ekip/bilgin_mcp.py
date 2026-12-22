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
    "medya": ["video_isle", "resim_uret", "cikti_oku", "resme_bak", "video_ozetle", "seslendir", "youtube_ozetle", "dosya_oku", "notlarda_ara", "beceri_ac", "denetle"],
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
    b = A.Baglam(is_id or "mcp", klasor, olay=lambda m, t="adim": False, depo=d)
    b.model = Model()
    return b


KAPALI = {"plan_yap": "planlayici", "sema_ciz": "sema", "seslendir": "ses", "studyo": "studyo"}      # 2.4: telefondaki düğme (Anayasa'nın dokuz kabiliyeti kapatılamaz)


def profil_araclari(profil):
    from . import ayar
    return [a for a in PROFILLER.get(profil) or PROFILLER["genis"] if a not in KAPALI or ayar.telefon(KAPALI[a])]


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
            "okuma) bunu çağır; bir sonraki deneme o araçlarla açılır.",
            "parametreler": {"type": "object", "properties": {"grup": {"type": "string", "enum": [k for k in PROFILLER if k != profil]},
                                                              "neden": {"type": "string"}}, "required": ["grup"]}, "islev": iste}


def calistir(is_id, klasor, profil="genis"):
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
    if profil != "genis":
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
        sonuc = await asyncio.to_thread(A.cagir, b, t, arg or {})
        return [types.TextContent(type="text", text=str(sonuc))]

    async def ana():
        async with stdio_server() as (oku, yaz):
            await srv.run(oku, yaz, srv.create_initialization_options())

    asyncio.run(ana())


def tarif(is_id, klasor, profil="genis", kart=None):
    """OpenCode yapılandırmasındaki «mcp» girdisi. 2.1: -u + UTF-8 ortamı (Windows'ta tamponlanan / bozulan Türkçe çıktıya karşı);
    günlük yalnız stderr'e (stdout MCP konuşmasına ayrılmış). Tek araç çağrısı en çok 10 dk."""
    return {"type": "local", "enabled": True, "timeout": 600000,
            "command": [sys.executable, "-u", "-m", "bilgin_ekip", "mcp-sunucu", "--is", str(is_id), "--klasor", str(klasor), "--profil", profil],
            "environment": {"PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1",
                            **({"BILGIN_KART": kart} if kart else {}),      # resim üretirken ana modeli karttan indirme kapısı
                            "PYTHONPATH": os.pathsep.join(p for p in sys.path if p),
                            **({"BILGIN_MCP_SAYAC": os.environ["BILGIN_MCP_SAYAC"]} if os.environ.get("BILGIN_MCP_SAYAC") else {})}}
