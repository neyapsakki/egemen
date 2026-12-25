"""2.9.40 — Gerçek Linux masaüstü: ön bakış. Bu bilgisayarda hangi yol açık (WSL2, sanal makine), eksik olan ne? Yalnız bakar; hiçbir şey kurmaz, ayar değiştirmez, yönetici izni istemez.

  python -m bilgin_ekip.uzman.linux_masa durum"""
import json
import os
import re
import shutil
import subprocess
import sys


def _ps(k, sure=40):
    try:
        c = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", "[Console]::OutputEncoding=[Text.Encoding]::UTF8; $env:WSL_UTF8='1'; " + k], capture_output=True, timeout=sure, stdin=subprocess.DEVNULL,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return re.sub(r"\x00", "", (c.stdout + c.stderr).decode("utf-8", "replace")).strip()[:1200]
    except (OSError, subprocess.TimeoutExpired) as h:
        return "bakılamadı: " + type(h).__name__


BAK = {"altyapi": "(Get-CimInstance Win32_ComputerSystem).HypervisorPresent", "wsl_surum": "wsl.exe --version", "wsl_durum": "wsl.exe --status", "wsl_liste": "wsl.exe -l -v",
       "hizmet": "Get-Service vmcompute,LxssManager,WSLService,hns -ErrorAction SilentlyContinue | ForEach-Object { $_.Name + '=' + $_.Status }",
       "dosya": "'WinHvPlatform.dll','vmcompute.exe','wsl.exe' | ForEach-Object { $_ + '=' + (Test-Path (Join-Path $env:WINDIR ('System32\\' + $_))) }",
       "ozellik": "Get-CimInstance Win32_OptionalFeature | Where-Object { $_.Name -match 'VirtualMachinePlatform|HypervisorPlatform|Subsystem-Linux|Microsoft-Hyper-V$' } | ForEach-Object { $_.Name + '=' + $_.InstallState }",
       "sistem": "(Get-CimInstance Win32_OperatingSystem).BuildNumber", "yonetici": "([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole('Administrators')"}


def durum():
    d = {a: _ps(k) for a, k in BAK.items()}
    d["disk_bos_gb"] = {h: round(shutil.disk_usage(h).free / 1e9) for h in ("C:\\", "E:\\") if os.path.isdir(h)}
    return d


def bir_kez():
    """Boştayken bir kez bakar; sonuç iyilestirme/LINUX-MASA.json. Döner: baktı mı."""
    from .. import iyilestir
    y = iyilestir.kl("LINUX-MASA.json")
    if os.name != "nt" or y.exists():
        return False
    iyilestir._yaz(y, durum())
    return True


if __name__ == "__main__":
    print(json.dumps(durum(), ensure_ascii=False, indent=1) if sys.argv[1:] == ["durum"] else __doc__)
