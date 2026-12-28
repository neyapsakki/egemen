# Servis, zamanlayıcı, günlük (systemd)

## Komutlar
`systemctl status X` · `start stop restart reload` · `enable --now X` (açılışta da) · `disable` · `mask` (hiç çalışmasın) · `systemctl --failed` · `systemctl cat X` (dosyayı göster) · `systemctl edit X` (üzerine ek: `/etc/systemd/system/X.service.d/override.conf`) · değişince `systemctl daemon-reload` · `systemctl list-timers` · kullanıcı servisi: `systemctl --user …` (oturum kapalıyken de: `loginctl enable-linger $USER`).

## Servis dosyası — `/etc/systemd/system/program.service`
```
[Unit]
Description=Benim programım
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=program
WorkingDirectory=/opt/program
ExecStart=/opt/program/venv/bin/python /opt/program/ana.py
Restart=on-failure
RestartSec=5
Environment=PYTHONUNBUFFERED=1
# sıkılaştırma
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
StateDirectory=program
MemoryMax=1G

[Install]
WantedBy=multi-user.target
```
`ExecStart` TAM YOL ister; kabuk değildir (`|`, `>`, `~` çalışmaz → `/bin/bash -c '…'`). `Type=notify/forking/oneshot`. Kullanıcı: `sudo useradd --system --home /opt/program --shell /usr/sbin/nologin program`. Denetle: `systemd-analyze verify program.service`, güvenlik puanı `systemd-analyze security program`.

## Zamanlayıcı — `yedek.timer` (aynı adlı `yedek.service`i, `Type=oneshot`, çalıştırır)
```
[Unit]
Description=Her gece yedek
[Timer]
OnCalendar=*-*-* 03:15:00
Persistent=true
RandomizedDelaySec=5m
[Install]
WantedBy=timers.target
```
`systemctl enable --now yedek.timer`. Sına: `systemd-analyze calendar "Mon..Fri 08:30"`. `Persistent`: kapalıyken kaçan işi açılınca yapar (cron yapmaz).
cron: `crontab -e` → `15 3 * * * /yol/yedek.sh >>/var/log/yedek.log 2>&1` (dakika saat gün ay haftagünü; PATH kısadır, tam yol yaz).

## Günlük
`journalctl -u X -e` (sonu) · `-f` (canlı) · `-b` (bu açılış) · `-b -1` (önceki) · `-p err` · `--since "1 hour ago"` · `-k` (çekirdek) · `-o cat`. Yer: `journalctl --disk-usage`, `--vacuum-size=200M`. Kalıcı olsun: `/etc/systemd/journald.conf` → `Storage=persistent`.

## Açılış yavaş / takılıyor
`systemd-analyze`, `… blame`, `… critical-chain`, `… plot > a.svg`.

## Öteki init'ler
OpenRC (Alpine, Gentoo): `rc-service X start`, `rc-update add X default`, `/etc/init.d/`. runit (Void): `ln -s /etc/sv/X /var/service/`, `sv status X`. SysV: `/etc/init.d/X`.
