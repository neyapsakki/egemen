from types import SimpleNamespace as N
from . import oku
async def list_devices(usbmux_address=None):
    d = oku(); return [N(serial=d["udid"], connection_type=t) for t in ("USB", "Network")] if d.get("takili") else []
