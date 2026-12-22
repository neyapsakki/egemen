import asyncio, os, shutil
from .. import oku, yaz
from ..exceptions import ConnectionTerminatedError
class Mobilebackup2Service:
    def __init__(s, lockdown): s.l = lockdown
    async def __aenter__(s): return s
    async def __aexit__(s, *a): pass
    async def get_will_encrypt(s): return bool(oku().get("sifre"))
    async def change_password(s, backup_directory=".", old="", new=""): yaz(sifre=new)
    async def backup(s, full=True, backup_directory=".", progress_callback=lambda x: None, filter_callback=None, password="", unback=False, patch_manifest=False):
        d = oku(); import sys; sys.path.insert(0, d["kaynak"]); import sahte_yedek as Y
        assert full is False
        for i in range(0, 100, 4):
            progress_callback(i + .5); await asyncio.sleep(d.get("hiz", .15))
            if d.get("kop") and i > 40: os.makedirs(os.path.join(backup_directory, s.l.udid), exist_ok=True); yaz(kop=False); raise ConnectionTerminatedError()
        p = Y.yap(backup_directory, s.l.udid, d["sifre"])
        if d.get("eksik"):
            c = [os.path.join(r, f) for r, _, l in os.walk(p) for f in l if len(f) == 40][:2]
            [os.remove(x) for x in c]; yaz(eksik=False)
        progress_callback(100)
