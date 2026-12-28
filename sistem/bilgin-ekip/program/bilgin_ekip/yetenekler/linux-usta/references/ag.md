# Ağ

## Bak
`ip -br a` (adres) · `ip r` (yol; `default via` = yönlendirici) · `resolvectl status` ya da `cat /etc/resolv.conf` (DNS) · `ss -tulpn` (dinleyen kapı + program) · `ip neigh` · `nmcli dev status`.
Eskiler → yeniler: `ifconfig`→`ip a`, `route`→`ip r`, `netstat`→`ss`, `iptables`→`nft`.

## «İnternet yok» sırası (ilk kopan yer suçludur)
1. `ip -br link` kart UP mı 2. `ip -br a` adres var mı (169.254.x = DHCP yok) 3. `ping -c2 <yönlendirici>` 4. `ping -c2 1.1.1.1` (dışarı) 5. `getent hosts kernel.org` (DNS) 6. `curl -vI https://kernel.org` (TLS; saat yanlışsa sertifika hatası: `timedatectl`) 7. `tracepath`, `mtr`. Paket izleme: `sudo tcpdump -ni any port 53`.

## Sabit adres
NetworkManager: `nmcli con mod "Wired connection 1" ipv4.method manual ipv4.addresses 192.168.1.50/24 ipv4.gateway 192.168.1.1 ipv4.dns 1.1.1.1 && nmcli con up "Wired connection 1"`
Ubuntu Server (netplan) `/etc/netplan/50-*.yaml` → `sudo netplan try` (120 sn'de onaylanmazsa geri alır). systemd-networkd: `/etc/systemd/network/10-lan.network` → `[Match] Name=enp3s0` `[Network] Address=…/24 Gateway=… DNS=…`. Wi-Fi: `nmcli dev wifi connect AD password …` / `iwctl`.

## Güvenlik duvarı
Uzaktaki makinede ÖNCE SSH'a izin ver. ufw: `ufw allow OpenSSH && ufw allow 443/tcp && ufw enable && ufw status`. firewalld: `firewall-cmd --permanent --add-service=https && firewall-cmd --reload`. nftables `/etc/nftables.conf`:
```
flush ruleset
table inet suz {
  chain giris { type filter hook input priority 0; policy drop;
    ct state established,related accept; iif lo accept; icmp type echo-request accept; meta l4proto ipv6-icmp accept
    tcp dport { 22, 443 } accept }
}
```
`nft -c -f dosya` (denetle) → `systemctl enable --now nftables`. Docker kendi kurallarını ekler, ufw'yi ATLAR: kapıyı `127.0.0.1:8080:80` diye bağla.

## SSH
Anahtar: `ssh-keygen -t ed25519` → `ssh-copy-id kullanici@makine` → çalıştığını YENİ pencerede dene → sonra `/etc/ssh/sshd_config.d/10-guvenlik.conf`: `PasswordAuthentication no`, `PermitRootLogin no` → `sshd -t && systemctl reload ssh` (Fedora/Arch: `sshd`). Eski oturumu kapatma.
`~/.ssh/config`: `Host ev / HostName 1.2.3.4 / User ali / Port 22`. Tünel: `ssh -L 8080:localhost:80 ev`. Dosya: `scp`, `rsync -avP`, `sftp`. «Permission denied (publickey)»: `ssh -v`; `~/.ssh` 700, `authorized_keys` 600, ev klasörü grup yazılabilir olmasın.

## Paylaşım
Windows ile: Samba `/etc/samba/smb.conf` → `[ortak] path=/srv/ortak read only=no valid users=ali`; `smbpasswd -a ali`; `testparm`. Bağlan: `mount -t cifs //sunucu/ortak /mnt -o credentials=/root/.smb,uid=1000`. Linux'lar arası NFS: `/etc/exports` → `/srv 192.168.1.0/24(rw,sync,no_subtree_check)`; `exportfs -ra`.

## Uzaktan erişim
Kapı açmadan: WireGuard (`wg genkey | tee ozel | wg pubkey > acik`; `/etc/wireguard/wg0.conf`; `wg-quick up wg0`), Tailscale, Cloudflare Tunnel. Ev bağlantısında CGNAT varsa kapı yönlendirme çalışmaz.

## Web sunucusu
Caddy en kolayı (sertifikayı kendi alır): `site.com { reverse_proxy 127.0.0.1:8000 }`. nginx: `nginx -t && systemctl reload nginx`, sertifika `certbot --nginx`.

## Köprü / NAT (sanal bilgisayar, namespace)
`ip link add br0 type bridge; ip link set enp3s0 master br0` · yönlendirme `sysctl -w net.ipv4.ip_forward=1` + nft `masquerade`. Ayrı ağ: `ip netns add a; ip link add v0 type veth peer name v1; ip link set v1 netns a`.
