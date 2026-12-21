"""Gerçek MCP sunucuları (mcp-server-git, mcp-server-fetch; ayrı ortamda, SDK 2.x) ← bizim istemci (SDK 1.x)."""
import os, sys, tempfile, time
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp()
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import mcp_kopru, araclar as A
ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad)
    else: hata += 1; print("✘", ad, str(ek)[:400])
P = "/tmp/mcpgit/bin/python"
k = mcp_kopru.Kopru({"git": {"etkin": True, "komut": [P, "-m", "mcp_server_git"], "uzmanlar": ["kod"], "onay": "degistiren"},
                     "getir": {"etkin": True, "komut": [P, "-m", "mcp_server_fetch"], "uzmanlar": ["arastirma"], "onay": []}})
t = time.time(); r = k.baslat(); print(r, "%.1f sn" % (time.time() - t))
d("git sunucusu açıldı", r["git"][0] >= 5 and not r["git"][1], r)
d("fetch sunucusu açıldı", r["getir"][0] >= 1 and not r["getir"][1], r)
tz = {x["ad"]: x for x in k.tanimlar("kod", en_cok=50)}
print(sorted(tz))
class B:
    def onay(s, soru, ayrinti=""): print("   (onay soruldu:", soru, ")"); return None
st = A.cagir(B(), tz["git__git_status"], {"repo_path": "/tmp/gitdeneme"})
d("git_status gerçek depo", "a.txt" in st, st)
df = A.cagir(B(), tz["git__git_diff_unstaged"], {"repo_path": "/tmp/gitdeneme"})
d("git_diff değişikliği gösterdi", "-un 50" in df and "+un 60" in df, df)
cm = A.cagir(B(), tz["git__git_commit"], {"repo_path": "/tmp/gitdeneme", "message": "x"})
d("git_commit onaysız yapılmadı", cm.startswith("YAPILMADI"), cm)
k.kapat()
print("\nSONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok)
