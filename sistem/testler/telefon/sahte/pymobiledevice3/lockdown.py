from . import oku, yaz
from .exceptions import UserDeniedPairingError, PasswordRequiredError
class C:
    def __init__(s, d): s.udid = d["udid"]; s.paired = bool(d.get("guven")); s.all_values = {"DeviceName": "Kardeşimin iPhone'u", "ProductType": "iPhone15,3", "ProductVersion": "26.1"}
    async def get_value(s, domain=None, key=None): return {"TotalDataCapacity": oku().get("dolu", 50000) + 1000, "TotalDataAvailable": 1000}
    async def set_value(s, v, domain=None, key=None): pass
    async def close(s): pass
async def create_using_usbmux(serial=None, identifier=None, label="", autopair=True, connection_type=None, pair_timeout=None, **k):
    d = oku()
    if d.get("kilitli"): raise PasswordRequiredError()
    if autopair and not d.get("guven"):
        if d.get("reddet"): raise UserDeniedPairingError()
        yaz(guven=True); d = oku()
    return C(d)
