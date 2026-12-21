"""Deneme MCP sunucusu (resmî SDK FastMCP): gerçek bir stdio sunucusu gibi davranır."""
import os, sys
from mcp.server.fastmcp import FastMCP
s = FastMCP("ornek")
@s.tool()
def topla(a: int, b: int) -> str:
    """İki sayıyı toplar."""
    return str(a + b)
@s.tool()
def write_note(metin: str) -> str:
    """Bir not dosyasına yazar (dış dünyayı değiştirir)."""
    open(os.environ.get("NOT_DOSYA", "/tmp/mcp_not.txt"), "a").write(metin + "\n"); return "yazıldı"
@s.tool()
def coktur() -> str:
    """Sunucuyu düşürür (yeniden bağlanma denemesi için)."""
    os._exit(3)
@s.tool()
def hata_ver() -> str:
    """Hep hata verir."""
    raise ValueError("bilerek hata")
for i in range(14):
    exec(f'''
@s.tool(name="bos_{i}")
def bos_{i}() -> str:
    """Konu{i} ile ilgili boş araç."""
    return "bos{i}"
''')
if __name__ == "__main__":
    s.run("stdio")
