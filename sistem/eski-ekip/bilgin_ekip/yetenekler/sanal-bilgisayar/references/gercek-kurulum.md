# Gerçek bilgisayara Linux (yanına ya da yerine)

**Veri kaybı riski gerçektir.** Sıra değişmez: 1) dosyaların yedeği BAŞKA diske 2) BitLocker kurtarma anahtarı yazılı (`manage-bde -protectors -get C:`; aka.ms/myrecoverykey) 3) hızlı başlatmayı kapat (Denetim Masası → Güç; yönetici: `powercfg /h off`) 4) Windows Disk Yönetimi'nden C'yi KÜÇÜLT, boş yer bırak (en az 60 GB; Linux kurucusuna küçülttürme) 5) USB hazırla 6) kur.
Bu işi kullanıcının başında olduğu zaman, adım adım yaptır; kendin bölüm silme / küçültme çalıştırma. En güvenlisi: Linux'u AYRI bir diske kurmak ve o sırada Windows diskinin kablosunu çıkarmak.

## USB
Ventoy (USB'ye bir kez kurulur, ISO'lar kopyalanır; çok ISO) ya da Rufus (GPT + UEFI; sorarsa «ISO kipi», açılmazsa «DD kipi»). USB SİLİNİR. ISO'yu önce doğrula.

## Açılış
USB'den açma: açılırken F12 / F11 / F8 / Esc (markaya göre). Güvenli Önyükleme: Ubuntu, Debian, Fedora, openSUSE, Mint açıkken çalışır; Arch, NixOS, Alpine için kapatılır. Önce **canlı** denemeyle Wi-Fi, ses, ekran çalışıyor mu bak.

## Bölümler (elle seçilirse)
EFI: var olan ~100–500 MB FAT32 bölüm `/boot/efi`, **BİÇİMLENDİRME** (Windows'un önyükleyicisi de orada). Kök `/` ext4 ya da btrfs, 40 GB+. Takas: dosya yeter. `/home` ayrı isteğe bağlı.

## Sonra
Windows menüde yoksa: `sudo apt install os-prober`, `/etc/default/grub` → `GRUB_DISABLE_OS_PROBER=false`, `sudo update-grub`. Saat kayıyorsa: `timedatectl set-local-rtc 1` (ya da Windows'u UTC yap). Doğrudan Windows açılıyorsa: BIOS açılış sırası; `efibootmgr -v`. NVIDIA sürücüsü: `linux-usta/references/sorun-cozme.md`.
Geri alma: Windows'tan Linux bölümlerini sil, C'yi genişlet; `bcdedit` / BIOS'ta «Windows Boot Manager»ı öne al.
