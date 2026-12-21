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

ARACLAR = ["dosya_oku", "resme_bak", "video_ozetle", "seslendir", "youtube_ozetle", "web_ara", "web_oku", "notlarda_ara", "not_oku",
           "nota_ekle", "hafizada_ara", "metin_isle", "claude_sor", "gemini_sor", "tarayici"]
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


def calistir(is_id, klasor):
    from mcp import types
    from mcp.server.lowlevel import Server
    from mcp.server.stdio import stdio_server

    b = baglam(is_id, klasor)
    tanim = {}
    for ad in ARACLAR:
        try:
            t = A.tanimlar([ad])[0]
        except Exception as e:      # noqa: BLE001  (ör. tarayıcı kurulu değil)
            log.warning("araç atlandı %s: %s", ad, e)
            continue
        tanim[ad] = t
    srv = Server("bilgin")

    @srv.list_tools()
    async def liste():
        return [types.Tool(name=ad, description=t["aciklama"] + ACIKLAMA_EK.get(ad, ""), inputSchema=t["parametreler"]) for ad, t in tanim.items()]

    @srv.call_tool()
    async def cagir(ad, arg):
        t = tanim.get(ad)
        if not t:
            return [types.TextContent(type="text", text="Böyle bir araç yok: %s" % ad)]
        sonuc = await asyncio.to_thread(A.cagir, b, t, arg or {})
        return [types.TextContent(type="text", text=str(sonuc))]

    async def ana():
        async with stdio_server() as (oku, yaz):
            await srv.run(oku, yaz, srv.create_initialization_options())

    asyncio.run(ana())


def tarif(is_id, klasor):
    """OpenCode yapılandırmasındaki «mcp» girdisi."""
    return {"type": "local", "enabled": True, "timeout": 600000,
            "command": [sys.executable, "-m", "bilgin_ekip", "mcp-sunucu", "--is", str(is_id), "--klasor", str(klasor)],
            "environment": {"PYTHONUTF8": "1", "PYTHONPATH": os.pathsep.join(p for p in sys.path if p)}}
