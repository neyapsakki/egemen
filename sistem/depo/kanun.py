"""2.5.0 — Kanun arşivi: Anayasa ve günlük hayatta gereken kanunların YÜRÜRLÜKTEKİ metni (Cumhurbaşkanlığı Mevzuat Bilgi Sistemi, mevzuat.gov.tr; anahtarsız).
İşletme sahibi 24.12.2026: «kanun arşivini de yap, anayasada da yap; anayasal hakkımızı da bilelim, güncel verilerden çek».

* Metin yapay zekâdan değil resmî PDF'ten gelir; üç günde bir yeniden bakılır, değişen madde eskisiyle birlikte saklanır ve haber verilir.
* «İş kanunu madde 17», «anayasa 20. madde» → maddenin kendisi, yapay zekâsız, hemen.
* «Kiracıyım, ev sahibi çıkarabilir mi» → ilgili maddeler bulunup yapay zekâya verilir; cevapta geçen madde ve süreler metinle karşılaştırılır (`denetle`).
* Bozuk / yarım / başka belge gelirse eldeki metin KORUNUR. Kendi küçük veritabanı vardır; notlara ve onların yedeğine karışmaz.
* PDF okuma ayrı süreçte yapılır (Depo donmaz). Okuyucu: pypdf (BSD-3), `ucuncu/` içinde; kurulum gerekmez."""
import asyncio
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

SITE = os.environ.get("DEPO_KANUN_SITE") or "https://www.mevzuat.gov.tr"      # ortam değişkeni yalnız denemede
ARALIK = 3 * 86400
ARA_SN = 3.0      # iki indirme arası: resmî siteyi yormayalım
EN_COK_BAYT = 25_000_000
# no: (tertip, ad, konuşma dilindeki adları (harfsiz), en az kaç madde olmalı)
LISTE = {
    2709: (5, "Türkiye Cumhuriyeti Anayasası", r"anayasa\w*|teskilat[ıi] esas\w*", 150),
    4857: (5, "İş Kanunu", r"(?<!eski )is kanunu\w*|is yasas\w*", 100),
    1475: (5, "İş Kanunu (eski; yalnız kıdem tazminatı maddesi yürürlükte)", r"eski is kanunu\w*|kidem tazminati kanunu\w*", 1),
    6098: (5, "Türk Borçlar Kanunu", r"(?:turk )?borclar (?:kanunu|yasas)\w*|tbk", 600),
    4721: (5, "Türk Medeni Kanunu", r"(?:turk )?medeni (?:kanun|yasa)\w*|tmk", 950),
    6502: (5, "Tüketicinin Korunması Hakkında Kanun", r"tuketici(?:nin korunmasi)?(?: hakkinda)? (?:kanun|yasa)\w*|tkhk", 75),
    6102: (5, "Türk Ticaret Kanunu", r"(?:turk )?ticaret (?:kanunu|yasas)\w*|ttk", 1400),
    5510: (5, "Sosyal Sigortalar ve Genel Sağlık Sigortası Kanunu", r"(?:sgk|ssk|sosyal sigortalar\w*(?: ve genel saglik sigortasi)?|sosyal guvenlik) (?:kanun|yasa)\w*", 90),
    6331: (5, "İş Sağlığı ve Güvenliği Kanunu", r"is (?:sagligi(?: ve guvenligi)?|guvenligi) (?:kanun|yasa)\w*|isg kanunu\w*", 30),
    5996: (5, "Veteriner Hizmetleri, Bitki Sağlığı, Gıda ve Yem Kanunu", r"gida (?:ve yem )?(?:kanun|yasa)\w*", 40),
    213: (4, "Vergi Usul Kanunu", r"vergi usul (?:kanun|yasa)\w*|vuk", 300),
    193: (4, "Gelir Vergisi Kanunu", r"gelir vergisi (?:kanun|yasa)\w*|gvk", 90),
    3065: (5, "Katma Değer Vergisi Kanunu", r"(?:kdv|katma deger vergisi) (?:kanun|yasa)\w*|kdvk", 50),
    5362: (5, "Esnaf ve Sanatkârlar Meslek Kuruluşları Kanunu", r"esnaf\w*(?: ve sanatkar\w*)?(?: meslek kuruluslari)? (?:kanun|yasa)\w*", 50),
    6585: (5, "Perakende Ticaretin Düzenlenmesi Hakkında Kanun", r"perakende(?: ticaret\w*)?(?: duzenlenmesi)?(?: hakkinda)? (?:kanun|yasa)\w*", 20),
    5957: (5, "Sebze ve Meyveler ile Arz ve Talep Derinliği Bulunan Diğer Malların Ticaretinin Düzenlenmesi Hakkında Kanun", r"hal (?:kanun|yasa)\w*", 10),
    2918: (5, "Karayolları Trafik Kanunu", r"(?:karayollari )?trafik (?:kanun|yasa)\w*|ktk", 110),
    634: (5, "Kat Mülkiyeti Kanunu", r"kat mulkiyeti (?:kanun|yasa)\w*|apartman (?:kanun|yasa)\w*", 40),
    5237: (5, "Türk Ceza Kanunu", r"(?:turk )?ceza (?:kanunu|yasas)\w*|tck", 300),
    5271: (5, "Ceza Muhakemesi Kanunu", r"ceza muhakeme\w* (?:kanun|usul)\w*|cmk", 280),
    5326: (5, "Kabahatler Kanunu", r"kabahatler (?:kanun|yasa)\w*", 30),
    2004: (3, "İcra ve İflas Kanunu", r"icra(?: ve)?(?: iflas)? (?:kanun|yasa)\w*|iik", 300),
    6100: (5, "Hukuk Muhakemeleri Kanunu", r"hukuk muhakeme\w* (?:kanun|usul)\w*|hmk", 400),
    7036: (5, "İş Mahkemeleri Kanunu", r"is mahkemeleri (?:kanun|yasa)\w*", 10),
    6325: (5, "Hukuk Uyuşmazlıklarında Arabuluculuk Kanunu", r"arabuluculuk (?:kanun|yasa)\w*", 25),
    2577: (5, "İdari Yargılama Usulü Kanunu", r"idari yargilama\w*(?: usulu)? (?:kanun|yasa)\w*|iyuk", 50),
    6183: (3, "Amme Alacaklarının Tahsil Usulü Hakkında Kanun", r"amme alacak\w*(?: tahsil\w*)?(?: usulu)?(?: hakkinda)? (?:kanun|yasa)\w*", 90),
    6698: (5, "Kişisel Verilerin Korunması Kanunu", r"kisisel veri\w*(?: korunmasi)?(?: hakkinda)? (?:kanun|yasa)\w*|kvkk", 28),
    5651: (5, "İnternet Ortamında Yapılan Yayınların Düzenlenmesi Hakkında Kanun", r"internet (?:kanun|yasa)\w*", 9),
    4982: (5, "Bilgi Edinme Hakkı Kanunu", r"bilgi edinme(?: hakki)? (?:kanun|yasa)\w*", 25),
    3071: (5, "Dilekçe Hakkının Kullanılmasına Dair Kanun", r"dilekce(?: hakki\w*)?(?: kullanilmasina dair)? (?:kanun|yasa)\w*", 7),
    6284: (5, "Ailenin Korunması ve Kadına Karşı Şiddetin Önlenmesine Dair Kanun", r"ailenin korunmasi (?:kanun|yasa)\w*", 20),
    5846: (3, "Fikir ve Sanat Eserleri Kanunu", r"(?:fikir ve sanat eserleri|telif) (?:kanun|yasa)\w*|fsek", 70),
}
KISA = {2709: "Anayasa", 1475: "Eski İş Kanunu", 5510: "SGK Kanunu (5510)", 5996: "Gıda Kanunu (5996)", 5957: "Hal Kanunu (5957)", 5362: "Esnaf Kanunu (5362)", 6585: "Perakende Kanunu (6585)", 5651: "İnternet Kanunu (5651)",
        6284: "Ailenin Korunması Kanunu (6284)", 6325: "Arabuluculuk Kanunu", 6183: "Amme Alacakları Kanunu (6183)", 6502: "Tüketici Kanunu", 3071: "Dilekçe Hakkı Kanunu"}

# Sık sorulanlar: (küme, başlık, sorudaki sözler (harfsiz), [(kanun, madde)…], maddede geçmesi gereken söz (harfsiz)).
# Son sütun emniyettir: madde numarası değişmişse ya da yanlışsa o eşleşme KULLANILMAZ, `konu_denetle` söyler.
KONULAR = [
    ("Kira", "Kira artışı en çok ne kadar olur?", r"kira\w*.{0,40}(?:zam|art[iı]\w*|yuzde|sinir)|(?:zam|artis)\w*.{0,30}\bkira", [(6098, "344"), (6098, "343"), (6098, "345")], r"kira bedel"),
    ("Kira", "Ev sahibi beni çıkarabilir mi?", r"ev sahib\w*.{0,60}(?:cik\w*|tahliye|bosalt\w*|at\w*)|kiraci\w*.{0,60}(?:cikar\w*|tahliye|bosalt\w*)|tahliye|evden cikar\w*|dukkan\w*.{0,30}(?:cikar\w*|tahliye)", [(6098, "347"), (6098, "350"), (6098, "351"), (6098, "352"), (6098, "315")], r"kira"),
    ("Kira", "Depozitoyu geri alma", r"depozito\w*|guvence bedel\w*", [(6098, "342"), (6098, "334")], r"guvence|kiralanan"),
    ("Kira", "Kiracı erken çıkarsa", r"kira\w*.{0,50}(?:erken|once|sure\w* dolma\w*).{0,20}(?:cik\w*|bitir\w*|fesh?\w*|bosalt\w*)|erken tahliye|(?:erken|sozlesme bitmeden).{0,30}(?:tasin\w*|cik\w*)", [(6098, "325"), (6098, "347")], r"kira"),
    ("Kira", "Evdeki bozukluğu kim yaptırır?", r"kira\w*.{0,60}(?:tamir|onar\w*|bozu\w*|ariza\w*|kombi|masraf\w*)|(?:tamir|kombi|ariza)\w*.{0,50}(?:ev sahib|kiraci)\w*", [(6098, "301"), (6098, "304"), (6098, "305"), (6098, "306"), (6098, "317")], r"kira"),
    ("İş", "İşten çıkarıldım, neler alırım?", r"isten (?:cikar\w*|at\w*|cik\w*)|isine son|tazminat\w*.{0,30}(?:isci|calisan|alir|alabil|hak)|kovul\w*", [(4857, "17"), (1475, "14"), (4857, "18"), (4857, "20"), (4857, "21"), (4857, "25")], r"is sozlesme|hizmet ak|isveren"),
    ("İş", "Kıdem tazminatı", r"kidem\w*", [(1475, "14"), (4857, "24"), (4857, "25"), (4857, "120")], r"kidem|is sozlesme|1475"),
    ("İş", "İhbar süresi", r"\bihbar(?: sure\w*| tazminat\w*| oneli)?\b|haber vermeden.{0,20}(?:isten|cik|birak)\w*", [(4857, "17"), (4857, "27")], r"bildirim|is arama|yeni is"),
    ("İş", "Yıllık izin", r"yillik (?:ucretli )?izin\w*|yillik izn\w*|izin hakk\w*|kac gun izin|izin(?:ler)?\w* (?:kullan|yan|devr)\w*", [(4857, "53"), (4857, "54"), (4857, "56"), (4857, "57"), (4857, "59")], r"izin|izni"),
    ("İş", "Fazla mesai ve çalışma saatleri", r"fazla (?:mesai|calis)\w*|mesai (?:ucret|para)\w*|haftada kac saat|gunde kac saat|calisma (?:sure|saat)\w*|ara dinlen\w*|mola\w*", [(4857, "41"), (4857, "63"), (4857, "68"), (4857, "69")], r"calisma"),
    ("İş", "Hafta tatili ve bayramda çalışma", r"hafta tatil\w*|bayram\w*.{0,25}calis\w*|resmi tatil\w*.{0,30}(?:calis|ucret|mesai)\w*|pazar\w*.{0,15}calis\w*", [(4857, "46"), (4857, "44"), (4857, "47")], r"tatil"),
    ("İş", "Maaşım ödenmiyor", r"maas\w*.{0,40}(?:oden\w*|vermi\w*|yatma\w*|gec\w*|alam\w*|kes\w*)|ucret\w*.{0,40}(?:odenm\w*|gec\w*|kesinti|kesil\w*)", [(4857, "32"), (4857, "34"), (4857, "24"), (4857, "38")], r"ucret"),
    ("İş", "Gece çalışma (fırın, vardiya)", r"gece (?:calis\w*|vardiya\w*|mesai\w*)|vardiya\w*.{0,30}(?:kanun|yasal|hak|sure)\w*", [(4857, "69"), (4857, "76")], r"gece|posta"),
    ("İş", "Doğum, evlilik, ölüm izni", r"dogum izn\w*|analik izn\w*|babalik izn\w*|evlilik izn\w*|olum izn\w*|mazeret izn\w*|sut izn\w*", [(4857, "74"), (4857, "Ek 2")], r"izin|izni"),
    ("İş", "Deneme süresi", r"deneme sure\w*", [(4857, "15")], r"deneme"),
    ("İş", "İşçi kendisi ayrılırsa", r"istifa\w*|isten ayril\w*|isci\w* (?:kendi\w* )?(?:ayril|cik)\w*|hakli (?:neden|sebep|fesih)\w*|isi birak\w*", [(4857, "24"), (4857, "17"), (1475, "14")], r"is sozlesme|hizmet ak"),
    ("İş", "İş kazası", r"is kaza\w*|meslek hastalig\w*", [(5510, "13"), (6331, "14"), (6331, "4"), (6098, "417")], r"is kazas|is sagligi|isveren"),
    ("Alışveriş", "Bozuk (ayıplı) mal aldım", r"(?:bozuk|ayipli|defolu|arizali|kusurlu) (?:mal|urun|cik\w*|geld\w*)|ayipli\w*|(?:urun|aldigim)\w*.{0,30}(?:bozuk|arizali|calismi\w*)|degisim hakk\w*|garanti\w*", [(6502, "8"), (6502, "9"), (6502, "11"), (6502, "12"), (6502, "56")], r"ayip|garanti"),
    ("Alışveriş", "İnternetten aldım, iade edebilir miyim?", r"cayma\w*|internet\w*.{0,40}(?:iade|vazgec)\w*|iade (?:hakk|sure|edebil)\w*|para iade\w*|mesafeli satis\w*|kargo\w*.{0,30}iade", [(6502, "48"), (6502, "47")], r"cayma"),
    ("Alışveriş", "Tüketici hakem heyeti", r"hakem heyet\w*|tuketici (?:mahkeme|sikayet|hak)\w*", [(6502, "66"), (6502, "68"), (6502, "70"), (6502, "73")], r"tuketici"),
    ("Alışveriş", "Abonelikten çıkma", r"abonelik\w*|taahhut\w*.{0,30}(?:boz|iptal|cay|ceza)\w*", [(6502, "52")], r"abonelik"),
    ("Alışveriş", "Fiyat etiketi ve kasada farklı fiyat", r"fiyat etiket\w*|etiket\w*.{0,30}(?:farkli|kasa)\w*|etiket fiyat\w*", [(6502, "54")], r"etiket|fiyat"),
    ("Anayasa hakları", "Eşitlik", r"\besit(?:lik|siz)\w*|ayrimcilik\w*", [(2709, "10")], r"esit"),
    ("Anayasa hakları", "Gözaltı, yakalama: kişi özgürlüğü", r"gozalti\w*|yakala(?:n|ma)\w*.{0,30}(?:hak|sure|polis)\w*|kisi (?:hurriyet|ozgurlu)\w*|tutuklan\w*", [(2709, "19"), (2709, "38"), (5271, "90"), (5271, "91"), (5271, "147")], r"yakala|gozalt|tutuk|suc|ifade"),
    ("Anayasa hakları", "Özel hayat, kişisel bilgiler", r"ozel hayat\w*|kisisel (?:veri|bilgi)\w*|mahremiyet\w*|(?:kamera|gizli\w*).{0,30}(?:cek|kaydet|kayd|izle)\w*", [(2709, "20"), (6698, "5"), (6698, "11"), (5237, "134")], r"ozel hayat|kisisel veri|gizlilig"),
    ("Anayasa hakları", "Evime girilebilir mi, üstüm aranabilir mi?", r"konut dokunulmaz\w*|ev(?:im|ime|ini|e)\w*.{0,30}(?:arama|girebil|girer)\w*|ust(?:um|u)\w*.{0,15}ara\w*|arama (?:emri|karari|izni)\w*", [(2709, "20"), (2709, "21"), (5271, "116"), (5271, "119")], r"konut|arama|aran"),
    ("Anayasa hakları", "Haberleşmenin gizliliği", r"haberlesme\w*|telefon\w*.{0,25}dinle\w*", [(2709, "22"), (5237, "132")], r"haberlesme"),
    ("Anayasa hakları", "Düşünce, ifade ve basın özgürlüğü", r"(?:dusunce|ifade|basin) (?:ozgurlu|hurriyet)\w*|dusunceyi (?:aciklama|yayma)\w*", [(2709, "25"), (2709, "26"), (2709, "28")], r"dusunce|basin"),
    ("Anayasa hakları", "Din ve vicdan özgürlüğü", r"din (?:ve vicdan|ozgurlu|hurriyet)\w*|ibadet\w*.{0,20}(?:hak|ozgurlu|engel)\w*|vicdan (?:ozgurlu|hurriyet)\w*", [(2709, "24")], r"vicdan"),
    ("Anayasa hakları", "Toplantı ve yürüyüş", r"(?:toplanti|gosteri|yuruyus)\w*.{0,25}(?:hak|izin|yasak)\w*", [(2709, "34"), (2709, "33")], r"toplanti|dernek"),
    ("Anayasa hakları", "Mülkiyet ve kamulaştırma", r"mulkiyet hakk\w*|kamulastir\w*|istimlak\w*", [(2709, "35"), (2709, "46")], r"mulkiyet|kamulastir"),
    ("Anayasa hakları", "Dava açma, dilekçe verme, başvurma", r"hak arama\w*|dilekce hakk\w*|bilgi edinme\w*|cimer\w*|kamu denetcisi|bireysel basvuru\w*|anayasa mahkemesi\w*.{0,20}basvur\w*", [(2709, "36"), (2709, "40"), (2709, "74"), (2709, "148"), (4982, "4"), (4982, "11"), (3071, "7")], r"hak arama|basvur|dilekce|bilgi|yargi merci"),
    ("Anayasa hakları", "Temel haklar ne zaman sınırlanabilir?", r"hak\w*.{0,30}(?:sinirla|kisitla|durdur)\w*|temel hak\w*", [(2709, "12"), (2709, "13"), (2709, "14"), (2709, "15")], r"temel hak"),
    ("Anayasa hakları", "Eğitim, sağlık, çalışma, sosyal güvenlik", r"egitim hakk\w*|egitim saglik calisma|saglik hakk\w*|calisma hakk\w*|sosyal guvenlik hakk\w*|anayasal hak\w*|anayasa\w*.{0,20}haklar\w*", [(2709, "42"), (2709, "49"), (2709, "50"), (2709, "55"), (2709, "56"), (2709, "60")], r"egitim|calisma|ucret|saglik|cevre|sosyal guvenlik"),
    ("Aile ve miras", "Miras nasıl paylaşılır?", r"miras\w*.{0,40}(?:pay\w*|kime|nasil|hak|kac)\w*|mirasci\w*|sakli pay\w*", [(4721, "495"), (4721, "499"), (4721, "505"), (4721, "506"), (4721, "640")], r"miras"),
    ("Aile ve miras", "Borçlu mirası reddetme", r"miras\w*.{0,25}(?:red\w*|borc\w*|istemi\w*)|redd?i? ?miras", [(4721, "605"), (4721, "606"), (4721, "609")], r"miras"),
    ("Aile ve miras", "Boşanma, nafaka", r"bosan\w*|nafaka\w*", [(4721, "166"), (4721, "174"), (4721, "175"), (4721, "176"), (4721, "182")], r"bosan|nafaka|es"),
    ("Komşu ve apartman", "Komşu gürültüsü", r"komsu\w*.{0,50}(?:gurultu|rahatsiz|ses|koku|sikayet)\w*|gurultu\w*", [(4721, "737"), (634, "18"), (5326, "36")], r"komsu|rahatsiz|gurultu"),
    ("Komşu ve apartman", "Aidat ve apartman yönetimi", r"aidat\w*|apartman (?:yonetic|yonetim|gider|toplant)\w*|kat malik\w*", [(634, "20"), (634, "22"), (634, "34"), (634, "29")], r"kat malik|gider|yonetic"),
    ("Suç ve ceza", "Hakaret, tehdit, şantaj", r"\bhakaret\w*|\btehdit\w*|\bsantaj\w*|kufret\w*", [(5237, "125"), (5237, "106"), (5237, "107"), (5237, "131")], r"hakaret|tehdit|santaj|sikayet"),
    ("Suç ve ceza", "Dolandırıldım", r"dolandir\w*", [(5237, "157"), (5237, "158")], r"dolandir"),
    ("Esnaf", "Alacağımı nasıl alırım? (icra)", r"alacag\w*.{0,50}(?:alam\w*|odemi\w*|nasil al|tahsil|icra)\w*|borc\w*.{0,30}odemi\w*|icra (?:takip|baslat)\w*|odeme emri\w*", [(2004, "58"), (2004, "60"), (2004, "62"), (6098, "117"), (6098, "146"), (6098, "147")], r"takip|odeme emri|borclu|alacak"),
    ("Esnaf", "Fatura ve fiş kesme zorunluluğu", r"(?:fatura|fis)\w*.{0,40}(?:zorunlu|kesme\w*|ceza|sure|kac gun)\w*", [(213, "229"), (213, "231"), (213, "232"), (213, "233"), (213, "353")], r"fatura|fis"),
    ("Esnaf", "Vergi cezasına itiraz", r"vergi ceza\w*|vergi\w*.{0,30}(?:itiraz|uzlas|dava)\w*|uzlasma\w*", [(213, "377"), (213, "376"), (2577, "7")], r"vergi|dava|ceza"),
    ("Esnaf", "Gıda denetimi ve cezası", r"gida\w*.{0,40}(?:deneti|ceza|izlen|sorumlu)\w*|gida kontrol\w*", [(5996, "22"), (5996, "31"), (5996, "40"), (5996, "41")], r"gida|resmi kontrol"),
    ("Esnaf", "İş yerinde güvenlik yükümlülüğü", r"is (?:sagligi|guvenligi)\w*|is ?yeri\w* .{0,12}guvenlik\w*|risk degerlendirme\w*", [(6331, "4"), (6331, "10"), (6331, "17"), (6331, "26")], r"isveren|risk|egitim|idari para"),
    ("Devlet dairesi", "İdari cezaya itiraz", r"(?:idari|trafik|zabita|belediye)\w*.{0,25}(?:ceza\w*|itiraz\w*)|ceza\w* itiraz\w*", [(5326, "27"), (5326, "17"), (5326, "28"), (2918, "116")], r"idari|itiraz|tescil"),
    ("Devlet dairesi", "Devlete dava açma süresi", r"(?:idare|devlet|belediye)\w*.{0,30}dava\w*|dava acma sure\w*", [(2577, "7"), (2577, "10"), (2577, "11"), (2709, "125")], r"dava|yargi yolu"),
]
_GENEL = re.compile(r"\b(?:kanun\w*|yasa(?:l|lar|lari|si|sina|sinda|da|ya|dan|en)?|yasal\w*|anayasa\w*|mevzuat\w*|hukuk\w*|haklarim\w*|hakkim(?:i|iz|izi)?|hakki var\w*|tazminat\w*|dava\w*|mahkeme\w*|suc mu|sucu ne|cezasi ne\w*|zamanasimi\w*|sikayet hakk\w*)\b")
_HAK = re.compile(r"\b(?:hak\w*|yasal\w*|kanun\w*|yasa\w*|kac\b|yuzde|ne kadar|nasil|ne yap\w*|(?:\w+)?bil(?:ir|iyor|irler) m[iu]\w*|mecbur\w*|zorunlu\w*|zorunda\w*|suc|ceza\w*|sure\w*|sart\w*|kim oder|kim yap\w*|nedir|neler|ne olur|m[iu](?:yim|yiz|dir)?|gerekir|kime|nere\w*|itiraz\w*|ne)\b")
_SADE = re.compile(r"\b(?:sade\w*|acikla\w*|anlat\w*|ne demek|ne anlama|ozet\w*|yorumla\w*|ornek\w*|neden|nasil|basitce|anlamadim)\b")
_KILIT = threading.RLock()
_YENI = threading.Lock()
DURUM = {"suruyor": False, "satir": "", "hata": ""}


class Hata(ValueError):
    pass


def duz(t):
    return str(t or "").replace("İ", "i").replace("I", "ı").lower().replace("i̇", "i").translate(str.maketrans("çğıöşüâîû’", "cgiosuaiu'"))


# ------------------------------------------------------------------ PDF → maddeler
def _harf(t):
    """Eski Türkçe yazı tipi hatası (DeğiĢik, ĠĢ) ve görünmez harfler."""
    if "Ģ" in t or "Ġ" in t or "ġ" in t:
        t = t.translate(str.maketrans("ĢĠġ", "şİŞ"))
    return re.sub(r"[\u200b-\u200f\u2060\ufeff\u00ad]", "", t).replace("\u00a0", " ").replace("\t", " ")


_ON = r"(?:(?P<on>EK|GEÇİCİ|MÜKERRER)\s+)?"
_BAS = re.compile(r"^\s*" + _ON + r"MADDE\s+(?P<no>\d{1,4})(?:\s*/\s*(?P<harf>[A-ZÇĞİÖŞÜ]))?\s*(?:\((?P<no2>\d+)\)\s*)?(?P<ay>[-–—‒:.]|(?=\())\s*(?P<kal>.*)$")
_DIPNOT = re.compile(r"^\s*\(?\d{1,3}\)?\s*(?:\d{1,2}[/.]\d{1,2}[/.]\d{4}\s+(?:tarihli|günlü|tarih)|(?:Bu|Söz konusu)\s+(?:madde|fıkra|bent|hüküm|Kanun|ibare|Anayasa)|Anayasa(?:nın| Mahkemesi)|\d{3,4}\s+sayılı)", re.I)
_DIPNOT2 = re.compile(r"ibare|eklenmiş|değiştirilmiş|değişiklik|iptal|kaldırılmış|teselsül|işlenmiş|yayımlan|yürürlü", re.I)
_SON = re.compile(r"İŞLENEMEYEN\s+HÜKÜM|YÜRÜRLÜĞE\s+GİRİŞ\s+TARİH|DEĞİŞİKLİK\s+GETİREN\s+MEVZUAT|YÜRÜRLÜKTEN\s+KALDIRILAN\s+HÜKÜM")
_BOLUM = re.compile(r"^(?:[A-ZÇĞİÖŞÜ]+\s+(?:KİTAP|KISIM|BÖLÜM|AYIRIM|AYRIM)|(?:Birinci|İkinci|Üçüncü|Dördüncü|Beşinci|Altıncı|Yedinci|Sekizinci|Dokuzuncu|Onuncu|On \w+)\s+(?:Kitap|Kısım|Bölüm|Ayırım|Ayrım))\b")
_PARAGRAF = re.compile(r"^\s*(?:\(\d{1,2}\)|[a-zçğıöşü]{1,2}\)|\d{1,2}[.)]\s|\((?:Ek|Değişik|Mülga|İptal|Yeniden)|[IVX]+\s*[-–.])")


def _buyuk(t):
    return t.replace("i", "İ").replace("ı", "I").upper()


def _bas_mi(s):
    m = _BAS.match(_harf(s[:60]) + s[60:])
    if not m:      # «Madde 17 -», «Ek Madde 2 –», «GEÇİCİ MADDE 1 –»
        b = re.match(r"^\s*((?:Ek|Geçici|Mükerrer|EK|GEÇİCİ|MÜKERRER)\s+)?(Madde|MADDE)\s", s)
        if not b:
            return None
        k = b.end()
        m = _BAS.match(_buyuk(s[:k]) + s[k:])
    return m


def ayir(sayfalar):
    """Sayfa metinleri → {"ust": baştaki kimlik, "maddeler": [{tur, no, baslik, bolum, metin, dipnot}]}"""
    satir, dip = [], {}
    for i, s in enumerate(sayfalar):
        l = [re.sub(r"\s+", " ", x).strip() for x in _harf(s or "").split("\n")]
        l = [x for x in l if x and not re.fullmatch(r"[-–—\s]*\d{1,5}(?:[-–/]\d+)?[-–—\s]*", x)]      # sayfa numarası
        k = next((j for j, x in enumerate(l) if j > 1 and _DIPNOT.match(x) and j > len(l) * .3 and _DIPNOT2.search(" ".join(l[j:j + 4])) and not any(_bas_mi(y) for y in l[j:])), None)
        if k is not None:
            dip[i] = " ".join(l[k:])
            l = l[:k]
        satir += [(i, x) for x in l]
    son = None
    basla = [j for j, (_, x) in enumerate(satir) if _bas_mi(x)]
    kim = ""
    if basla:
        son = next((j for j, (_, x) in enumerate(satir) if j > basla[0] and x == _buyuk(x) and _SON.search(" ".join(y for _, y in satir[j:j + 2]))), None)
        # son bölümün başlığı birkaç satıra yayılır («4857 SAYILI KANUNA İŞLENEMEYEN / HÜKÜMLER»): yukarıdaki büyük harfli satırlar da ona aittir
        while son and son > 1 and satir[son - 1][1] == _buyuk(satir[son - 1][1]) and re.search(r"[A-ZÇĞİÖŞÜ]{3}", satir[son - 1][1]) and not _bas_mi(satir[son - 1][1]) and not satir[son - 1][1].endswith("."):
            son -= 1
    if son:
        dip = {i: d for i, d in dip.items() if i < satir[son][0] or i == satir[son][0] and not _SON.search(d) and i == satir[son - 1][0]}
        satir = satir[:son]
    ust, md, bolum = [], [], ""
    ana = _sirali([(j, int(m["no"]) * 100 + ord(m["harf"] or "\0") % 97) for j, (_, x) in enumerate(satir) for m in [_bas_mi(x)] if m and not m["on"]])
    for j, (i, x) in enumerate(satir):
        m = _bas_mi(x)
        if m:
            tur, no = {"EK": "Ek", "GEÇİCİ": "Geçici", "MÜKERRER": "Mükerrer"}.get(m["on"] or "", ""), int(m["no"])
            # sıra emniyeti: metnin içinde satır başına düşen «Madde 5 –» gibi alıntılar yeni madde sayılmaz
            if not tur and j not in ana:
                m = None
            else:
                onceki = md[-1]["l"] if md else ust
                if not md:
                    kim = " ".join(ust)
                bas, bl = _kenar(onceki, bool(md))
                bolum = bl or bolum
                k = (tur + " " if tur else "") + str(no) + ("/" + m["harf"] if m["harf"] else "")
                md.append({"no": k, "baslik": bas, "bolum": bolum, "l": [m["kal"]] if m["kal"] else [], "s": i, "dipnot": ""})
        if not m:
            (md[-1]["l"] if md else ust).append(x)
    for x in md:
        x["metin"] = _birlestir(x.pop("l"))
    for i, d in dip.items():      # dipnot, o sayfada başlayan (yoksa süren) son maddeye yazılır: hiçbir söz kaybolmaz
        a = [x for x in md if x["s"] <= i]
        if a:
            a[-1]["dipnot"] = (a[-1]["dipnot"] + " " + d).strip()
    tek = {}
    for x in md:      # aynı numara iki kez (iptal edilip yeniden düzenlenmiş): metinler birleştirilir
        x.pop("s")
        if x["no"] in tek:
            tek[x["no"]]["metin"] += "\n" + x["metin"]
        else:
            tek[x["no"]] = x
    return {"ust": kim[:3000] if md else " ".join(ust)[:3000], "maddeler": list(tek.values())}


def _sirali(l):
    """[(satır, numara)] içinden numarası hiç geri gitmeyen en uzun dizi: araya giren alıntı («Madde 45 –» diye başlayan satır) elenir."""
    from bisect import bisect_right
    uc, yer, once = [], [], {}
    for j, n in l:
        k = bisect_right(uc, n)
        once[j] = yer[k - 1] if k else None
        if k == len(uc):
            uc.append(n)
            yer.append(j)
        else:
            uc[k], yer[k] = n, j
    s, j = set(), yer[-1] if yer else None
    while j is not None:
        s.add(j)
        j = once[j]
    return s


def _kenar(onceki, md_var):
    """Maddenin üstündeki kenar başlığını önceki maddenin sonundan ayırır. Emin değilse metinde bırakır (kaybolmaz)."""
    al = []
    while onceki and len(al) < 9:
        x = onceki[-1]
        if not al and md_var and x.endswith(":") and len(x) < 75 and x[:1].isupper() and len(onceki) > 1 and re.search(r"[.;)]$", onceki[-2]):      # eski kanunlarda başlık iki noktayla biter («Ödeme emri:»)
            al.insert(0, onceki.pop())
            continue
        if len(x) > 110 or not md_var and re.search(r"\s:|Kanun Numaras|Tarihi|Gazete|Düstur", x) or re.search(r"[.;:,)]$", x) and not _BOLUM.match(x) or re.match(r"^\s*(?:\(\d+\)|[a-zçğıöşü]\))", x) or x[:1].islower() and al and not re.match(r"^[a-zçğıöşü]", al[0]) and len(onceki) > 1 and re.search(r"[.;:)]$", onceki[-2]):
            break
        al.insert(0, onceki.pop())
    if md_var and onceki == [] and al:      # maddenin bütün metni başlık sanıldıysa geri konur
        onceki.append(al.pop(0))
    while al and al[0][:1].islower():      # küçük harfle başlayan satır öncekinin devamıdır
        onceki.append(al.pop(0))
    bolum = ""
    k = max((j for j, x in enumerate(al) if _BOLUM.match(x)), default=None)
    if k is not None:
        b = al[k:k + 2]
        bolum, al = " · ".join(b), al[k + 2:]
        if not al and len(b) == 2:      # bölüm adı ile madde başlığı aynı satırdaysa ikisine de yazılır
            al = []
    s = []
    for x in al:
        x = re.sub(r"(?<=[a-zçğıöşü)])(?:\d{1,3}|\s?\(\d{1,3}\))$", "", x).strip(" :")
        if s and (x[:1].islower() or not re.match(r"^(?:[IVX]+|[A-ZÇĞİÖŞÜ]|\d+|[a-z]+)\s?[.\-–)]", x) and re.search(r"(?:\bve|\bile|\bveya|,)$", s[-1])):
            s[-1] += " " + x
        else:
            s.append(x)
    return " › ".join(s[-3:])[:240], bolum[:200]


def _birlestir(l):
    p = []
    for x in l:
        x = re.sub(r"(?<=[a-zçğıöşü]{4})\d{1,3}(?=\s+[a-zçğıöşü])|(?<=\(…\))\s?\d{1,3}(?=\s?[a-zçğıöşü])|(?<=\(\.\.\.\))\s?\d{1,3}(?=\s?[a-zçğıöşü])", "", x)      # metne yapışan dipnot numarası
        x = re.sub(r"(?<=[a-zçğıöşü)]\.)\d{1,3}$", "", x)
        if p and not _PARAGRAF.match(x) and not (p[-1].endswith(",") and x.startswith("ifade eder")) and (not re.search(r"[.:;]$", p[-1]) or x[:1].islower()):
            p[-1] += " " + x
        else:
            p.append(x)
    return "\n".join(p).strip()


def kimlik(ust):
    """Belgenin başındaki «Kanun Numarası : 4857», kabul tarihi, Resmî Gazete."""
    t = re.sub(r"\s+", " ", ust)
    f = lambda rx: (re.search(rx, t, re.I) or [None, None])[1]      # noqa: E731
    n = f(r"Kanun\s+Numaras[ıi]\s*:?\s*(\d+)")
    return {"no": int(n) if n else None, "kabul": f(r"Kabul\s+Tarihi\s*:?\s*(\d{1,2}\s?/\s?\d{1,2}\s?/\s?\d{4})"), "rg": f(r"Gazete\s*:?\s*Tarih\s*:?\s*(\d{1,2}\s?/\s?\d{1,2}\s?/\s?\d{4})")}


def _pypdf():
    k = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ucuncu")
    for a in sorted(os.listdir(k)) if os.path.isdir(k) else []:
        if a.startswith("pypdf-") and os.path.join(k, a) not in sys.path:
            sys.path.insert(0, os.path.join(k, a))
    import pypdf
    return pypdf


def pdf_oku(yol):
    import logging
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    r = _pypdf().PdfReader(yol)
    return [s.extract_text() or "" for s in r.pages]


def pdf_coz(yol, sn=600):
    """PDF ayrı süreçte okunur: uzun kanun (300 sayfa) Depo'yu yavaşlatmaz, bozuk dosya Depo'yu düşürmez."""
    b = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
    r = subprocess.run([sys.executable, "-W", "ignore", os.path.abspath(__file__), "coz", yol], capture_output=True, timeout=sn, creationflags=b, env=dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1"))
    if r.returncode:
        raise Hata("Belge okunamadı: " + (r.stderr.decode("utf-8", "replace").strip().split("\n") or ["?"])[-1][:200])
    return json.loads(r.stdout.decode("utf-8"))


# ------------------------------------------------------------------ depo
SEMA = """
CREATE TABLE IF NOT EXISTS kanun (no INTEGER PRIMARY KEY, ad TEXT NOT NULL, tertip INTEGER NOT NULL, kabul TEXT, rg TEXT, son_bakis REAL NOT NULL DEFAULT 0, son_degisim REAL, ilk REAL, damga TEXT, etiket TEXT, sayi INTEGER NOT NULL DEFAULT 0, hata TEXT, deneme REAL NOT NULL DEFAULT 0, sira INTEGER NOT NULL DEFAULT 999);
CREATE TABLE IF NOT EXISTS madde (id INTEGER PRIMARY KEY, kanun INTEGER NOT NULL, sira INTEGER NOT NULL, no TEXT NOT NULL, baslik TEXT NOT NULL, bolum TEXT NOT NULL, metin TEXT NOT NULL, dipnot TEXT NOT NULL, UNIQUE (kanun, no));
CREATE TABLE IF NOT EXISTS degisim (id INTEGER PRIMARY KEY, zaman REAL NOT NULL, kanun INTEGER NOT NULL, no TEXT NOT NULL, tur TEXT NOT NULL, eski TEXT, yeni TEXT);
CREATE VIRTUAL TABLE IF NOT EXISTS madde_ara USING fts5(baslik, metin, tokenize='ascii');
"""


def yol():
    from . import ayar
    return os.environ.get("DEPO_KANUN") or os.path.join(ayar.PROGRAM, "kanun-arsivi.db")


class _Bag:
    def __enter__(self):
        _KILIT.acquire()
        try:
            p = yol()
            yeni = not os.path.isfile(p)
            self.c = sqlite3.connect(p, timeout=20)
            self.c.row_factory = sqlite3.Row
            if yeni or not self.c.execute("SELECT 1 FROM sqlite_master WHERE name = 'madde_ara'").fetchone():
                self.c.executescript("PRAGMA journal_mode = WAL;" + SEMA)
            return self.c
        except BaseException:
            _KILIT.release()
            raise

    def __exit__(self, t, v, tb):
        try:
            self.c.commit() if t is None else self.c.rollback()
            self.c.close()
        finally:
            _KILIT.release()


_DUR = set("ve veya ile bir bu su o da de mi mu ki icin gibi ne nedir nasil kac kadar var yok olur olan ben beni bana benim sen biz bize bizim siz her hem ya ise ama cok daha en cunku diye gore uzere madde maddesi maddenin kanun kanunu kanunun kanunda yasa yasal hak hakkim hakki haklarim hakkimiz hakkinda hangi zaman eder etti ediyor yapar yapabilir istiyorum soyle anlat acikla".split())
_ES = {"kovul": "fesih bildirim", "cikar": "fesih", "patron": "isveren", "eleman": "isci", "calisan": "isci", "personel": "isci", "maas": "ucret", "aylik": "ucret", "mesai": "fazla calisma", "depozito": "guvence", "ev sahib": "kiraya veren", "evsahib": "kiraya veren", "zam": "artis bedel", "iade": "cayma bedel iade",
       "bozuk": "ayipli", "defolu": "ayipli", "arizali": "ayipli", "polis": "kolluk", "hirsiz": "hirsizlik", "dovdu": "yaralama", "kavga": "yaralama", "borc": "borclu alacakli", "senet": "bono", "bosan": "bosanma", "cocuk": "cocuk velayet", "izin": "izin", "sgk": "sigortali kurum", "ssk": "sigortali kurum", "sigorta": "sigortali", "emekli": "yaslilik ayligi",
       "is yeri": "isyeri", "dukkan": "isyeri catili", "tapu": "tasinmaz tescil", "arsa": "tasinmaz", "imza": "imza yazili sekil", "kaza": "kaza zarar", "ehliyet": "surucu belgesi", "alkol": "alkol", "internet": "elektronik mesafeli", "bagir": "gurultu"}


def _kok(w):
    return w[:6] if len(w) > 6 else w


def _kokler(t):
    return [_kok(w) for w in re.findall(r"[a-z0-9]+", duz(t))]


def _sorgu(t):
    d = duz(t)
    w = [x for x in re.findall(r"[a-z]+", d) if x not in _DUR and len(x) > 2]
    for k, v in _ES.items():
        if re.search(r"\b" + k, d):
            w += v.split()
    l, gor = [], set()
    for x in w:
        k = _kok(x)
        k = k[:5] if len(k) >= 6 else k
        if k not in gor:
            gor.add(k)
            l.append('"%s"%s' % (k, "*" if len(k) >= 3 else ""))
    return " OR ".join(l[:24])


def _sira(no):
    m = re.match(r"(?:(\S+) )?(\d+)(?:/(\S))?", no)
    return ({None: 0, "Mükerrer": 0, "Ek": 1, "Geçici": 2}.get(m[1], 3), int(m[2]), 1 if m[1] == "Mükerrer" else 0, m[3] or "")


def kaydet(no, d, ozet="", etiket=None, simdi=None):
    """Çözülmüş kanunu yazar. Denetimden geçmeyen belge reddedilir, eldeki metin kalır. Döner: değişen maddeler."""
    simdi, no = simdi or time.time(), int(no)
    k, md = kimlik(d["ust"]), d["maddeler"]
    ad = LISTE.get(no, (5, "", "", 1))
    if k["no"] != no and not (k["no"] is None and ad[1] and duz(ad[1].split(" (")[0]) in re.sub(r"\s+", " ", duz(d["ust"]))):
        raise Hata("Gelen belge %d sayılı kanun değil%s." % (no, " (%d sayılı kanun geldi)" % k["no"] if k["no"] else ""))
    if len(md) < ad[3] or not md:
        raise Hata("Belge eksik okundu (%d madde; en az %d olmalı). Eldeki metin korundu." % (len(md), ad[3]))
    with _Bag() as c:
        eski = {r["no"]: r["metin"] for r in c.execute("SELECT no, metin FROM madde WHERE kanun = ?", (no,))}
        if eski and len(md) < len(eski) * .8:
            raise Hata("Yeni belgede madde sayısı çok azaldı (%d → %d); yarım inmiş olabilir. Eldeki metin korundu." % (len(eski), len(md)))
        deg = []
        if eski:
            yeni = {x["no"]: x["metin"] for x in md}
            sade = lambda s: re.sub(r"\W+", "", duz(s or ""))      # noqa: E731 — boşluk / satır farkı değişiklik değildir
            deg = [(n, "eklendi" if n not in eski else "kalktı" if n not in yeni else "değişti", eski.get(n), yeni.get(n)) for n in sorted(set(eski) | set(yeni), key=_sira) if sade(eski.get(n)) != sade(yeni.get(n))]
            c.executemany("INSERT INTO degisim (zaman, kanun, no, tur, eski, yeni) VALUES (?, ?, ?, ?, ?, ?)", [(simdi, no, n, t, e, y) for n, t, e, y in deg])
        c.execute("DELETE FROM madde_ara WHERE rowid IN (SELECT id FROM madde WHERE kanun = ?)", (no,))
        c.execute("DELETE FROM madde WHERE kanun = ?", (no,))
        for i, x in enumerate(md):
            r = c.execute("INSERT INTO madde (kanun, sira, no, baslik, bolum, metin, dipnot) VALUES (?, ?, ?, ?, ?, ?, ?)", (no, i, x["no"], x["baslik"], x["bolum"], x["metin"], x["dipnot"]))
            c.execute("INSERT INTO madde_ara (rowid, baslik, metin) VALUES (?, ?, ?)", (r.lastrowid, " ".join(_kokler(x["baslik"] + " " + x["bolum"])), " ".join(_kokler(x["metin"]))))
        _satir(c, no)
        c.execute("UPDATE kanun SET kabul = ?, rg = ?, son_bakis = ?, deneme = ?, son_degisim = CASE WHEN ? THEN ? ELSE son_degisim END, ilk = COALESCE(ilk, ?), damga = ?, etiket = ?, sayi = ?, hata = NULL WHERE no = ?",
                  (k["kabul"], k["rg"], simdi, simdi, 1 if deg else 0, simdi, simdi, ozet, etiket, len(md), no))
        if no not in LISTE:
            m = re.match(r"\s*(.{5,200}?)\s*(?:\(\d+\)\s*)?(?:Kanun\s+Numaras)", d["ust"])
            if m:
                c.execute("UPDATE kanun SET ad = ? WHERE no = ?", (_baslik_yaz(m[1]), no))
    return deg


def _baslik_yaz(s):
    kucuk = {"ve", "ile", "veya", "dair", "ilişkin", "için"}
    f = lambda w: w.replace("İ", "i").replace("I", "ı").lower()      # noqa: E731
    return " ".join(f(w) if i and f(w) in kucuk else w[:1] + f(w[1:]) for i, w in enumerate(re.sub(r"\(\d+\)|\d+$", "", s).split()))


def _satir(c, no, ad=None, tertip=None):
    v = LISTE.get(no)
    c.execute("INSERT OR IGNORE INTO kanun (no, ad, tertip, sira) VALUES (?, ?, ?, ?)", (no, v[1] if v else ad or "%d sayılı Kanun" % no, v[0] if v else tertip or 5, list(LISTE).index(no) if v else 900))


# ------------------------------------------------------------------ indirme
def adres(no, tertip=5):
    return "%s/MevzuatMetin/1.%d.%d.pdf" % (SITE, tertip, no)


def sayfa_adresi(no, tertip=5):
    return "%s/mevzuat?MevzuatNo=%d&MevzuatTur=1&MevzuatTertip=%d" % (SITE, no, tertip)


def _indir(url, etiket=None):
    """Döner: (veri ya da None (değişmemiş), etiket). Sertifika denetimi açıktır; site izin vermezse dolanılmaz, söylenir."""
    h = {"User-Agent": "Mozilla/5.0 (compatible; BilginDepo/2.5; kisisel arsiv)", "Accept": "application/pdf"}
    if etiket:
        h["If-None-Match" if etiket[:1] in "\"W" else "If-Modified-Since"] = etiket
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60) as y:
            v = y.read(EN_COK_BAYT + 1)
            e = y.headers.get("ETag") or y.headers.get("Last-Modified")
    except urllib.error.HTTPError as x:
        if x.code == 304:
            return None, etiket
        raise Hata({404: "Resmî sitede bu adreste belge yok.", 403: "Resmî site şu an indirmeye izin vermedi.", 429: "Resmî site «yavaşlayın» dedi; sonra yeniden denenecek."}.get(x.code, "Resmî site cevap vermedi (%d)." % x.code))
    except (urllib.error.URLError, OSError) as x:
        raise Hata("Resmî siteye ulaşılamadı (%s)." % str(getattr(x, "reason", x))[:120])
    if len(v) > EN_COK_BAYT or v[:5] != b"%PDF-":
        raise Hata("Resmî siteden belge yerine başka bir sayfa geldi.")
    return v, e


def bir_guncelle(no, simdi=None):
    """Bir kanuna bakar; değiştiyse yazar. Döner: değişen maddeler ya da None (aynı)."""
    simdi, no = simdi or time.time(), int(no)
    with _Bag() as c:
        _satir(c, no)
        r = dict(c.execute("SELECT * FROM kanun WHERE no = ?", (no,)).fetchone())
    try:
        v = None
        for t in [r["tertip"]] + ([] if r["sayi"] else [x for x in (5, 3, 4) if x != r["tertip"]]):
            try:
                v, e = _indir(adres(no, t), r["etiket"])
                break
            except Hata as h:
                if "belge yok" not in str(h) or t == (3 if r["tertip"] == 4 else 4):
                    raise
                time.sleep(min(ARA_SN, 1))
        oz = hashlib.sha256(v).hexdigest() if v else r["damga"]
        if v is None or oz == r["damga"] and r["sayi"]:
            with _Bag() as c:
                c.execute("UPDATE kanun SET son_bakis = ?, deneme = ?, hata = NULL WHERE no = ?", (simdi, simdi, no))
            return None
        with _Bag() as c:
            c.execute("UPDATE kanun SET tertip = ? WHERE no = ?", (t, no))
        return pdf_ekle(no, v, oz, e, simdi)
    except Exception as h:      # noqa: BLE001 — eldeki metin kalır; neden listede yazar
        with _Bag() as c:
            c.execute("UPDATE kanun SET hata = ?, deneme = ? WHERE no = ?", (str(h)[:300], simdi, no))
        raise h if isinstance(h, Hata) else Hata(str(h)[:200])


def pdf_ekle(no, veri, oz=None, etiket=None, simdi=None):
    """Resmî PDF (indirilen ya da elle verilen) → arşiv."""
    import tempfile
    if veri[:5] != b"%PDF-":
        raise Hata("Bu dosya PDF değil.")
    f, p = tempfile.mkstemp(suffix=".pdf")
    try:
        with os.fdopen(f, "wb") as d:
            d.write(veri)
        return kaydet(no, pdf_coz(p), oz or hashlib.sha256(veri).hexdigest(), etiket, simdi)
    finally:
        try:
            os.remove(p)
        except OSError:
            pass


def guncelle(hepsi=False, simdi=None, bekle=ARA_SN, bildir=True):
    """Sırası gelen kanunlara bakar. Üç üst üste hata (site kapalı) → tur biter, altı saat sonra yeniden denenir."""
    if not _YENI.acquire(blocking=False):
        return 0
    n, ust, deg = 0, 0, []
    try:
        an = simdi or time.time()
        with _Bag() as c:
            for no in LISTE:
                _satir(c, no)
            l = [dict(r) for r in c.execute("SELECT no, ad, sayi, son_bakis, deneme, hata FROM kanun ORDER BY sira, no")]
        l = [r for r in l if hepsi or (an - r["deneme"] > 6 * 3600 if r["hata"] else an - r["son_bakis"] > ARALIK)]
        DURUM.update(suruyor=bool(l), hata="", satir="")
        for i, r in enumerate(l):
            DURUM["satir"] = "%d / %d · %s" % (i + 1, len(l), KISA.get(r["no"], r["ad"]))
            try:
                d = bir_guncelle(r["no"], simdi)
                n, ust = n + 1, 0
                deg += [(r["no"], x[0], x[1]) for x in d or []]
            except Hata as h:
                ust += 1
                DURUM["hata"] = str(h)
                if ust >= 3 and not hepsi or ust >= 5:
                    break
            time.sleep(bekle)
        if deg and bildir:
            _haber(deg)
        return n
    finally:
        DURUM.update(suruyor=False, satir="")
        _YENI.release()


def degisim_yazi(deg):
    """[(kanun, madde, tür)] → «İş Kanunu m. 41, 63 değişti»"""
    g = {}
    for k, no, t in deg:
        g.setdefault(k, []).append(no)
    return "; ".join("%s: %s" % (ad_kisa(k), ("m. " + ", ".join(v[:5]) + (" ve %d madde daha" % (len(v) - 5) if len(v) > 5 else ""))) for k, v in g.items())


def _haber(deg):
    try:
        from . import bildirim as BL
        BL.herkese({"baslik": "Kanun değişti", "metin": degisim_yazi(deg)[:300], "adres": "/#kanun/degisen"})
    except Exception:      # noqa: BLE001 — bildirim gitmese de kayıt durur
        pass


async def zamanlayici():
    from . import ayar, dugme
    await asyncio.sleep(90)
    while True:
        try:
            if ayar.kok_hazir() and await asyncio.to_thread(dugme.acik, "kanun"):
                await asyncio.to_thread(guncelle)
        except Exception as h:      # noqa: BLE001 — sonraki turda yeniden denenir
            DURUM["hata"] = str(h)[:200]
        await asyncio.sleep(1800)


# ------------------------------------------------------------------ okuma ve arama
def ad_kisa(no):
    if no in KISA:
        return KISA[no]
    if no in LISTE:
        return LISTE[no][1]
    with _Bag() as c:
        r = c.execute("SELECT ad FROM kanun WHERE no = ?", (no,)).fetchone()
    return r["ad"] if r else "%d sayılı Kanun" % no


def hazir(no=None):
    if not os.path.isfile(yol()):
        return False
    with _Bag() as c:
        return bool(c.execute("SELECT 1 FROM kanun WHERE sayi > 0" + (" AND no = ?" if no else "") + " LIMIT 1", (no,) if no else ()).fetchone())


def liste():
    with _Bag() as c:
        for no in LISTE:
            _satir(c, no)
        l = [dict(r) for r in c.execute("SELECT no, ad, tertip, kabul, rg, son_bakis, son_degisim, sayi, hata FROM kanun ORDER BY sira, no")]
    for r in l:
        r["kisa"], r["adres"] = KISA.get(r["no"], r["ad"]), sayfa_adresi(r["no"], r["tertip"])
    return l


def maddeler(no):
    with _Bag() as c:
        k = c.execute("SELECT * FROM kanun WHERE no = ?", (int(no),)).fetchone()
        if not k:
            raise Hata("Bu kanun arşivde yok.")
        l = [dict(r) for r in c.execute("SELECT no, baslik, bolum, substr(metin, 1, 90) AS bas FROM madde WHERE kanun = ? ORDER BY sira", (int(no),))]
    return dict(k, kisa=KISA.get(k["no"], k["ad"]), adres=sayfa_adresi(k["no"], k["tertip"])), l


def _no_yaz(no):
    """«17», «ek 2», «gecici madde 3», «49/a» → arşivdeki yazılışı."""
    m = re.fullmatch(r"(?:(ek|gecici|mukerrer)\s*(?:madde\s*)?)?(\d{1,4})\s*(?:/\s*([a-z]))?", duz(no).strip())
    if not m:
        return None
    return ({"ek": "Ek ", "gecici": "Geçici ", "mukerrer": "Mükerrer "}.get(m[1], "")) + str(int(m[2])) + ("/" + m[3].upper() if m[3] else "")


def madde(kanun, no):
    n = _no_yaz(no)
    with _Bag() as c:
        r = c.execute("SELECT m.*, k.ad, k.tertip, k.son_bakis FROM madde m JOIN kanun k ON k.no = m.kanun WHERE m.kanun = ? AND m.no = ?", (int(kanun), n)).fetchone() if n else None
        if not r:
            return None
        r = dict(r)
        r["once"], r["sonra"] = [(c.execute("SELECT no FROM madde WHERE kanun = ? AND sira = ?", (r["kanun"], r["sira"] + d)).fetchone() or [None])[0] for d in (-1, 1)]
    r["kisa"], r["adres"] = KISA.get(r["kanun"], r["ad"]), sayfa_adresi(r["kanun"], r["tertip"])
    return r


def ara(q, n=12, kanun=None):
    """Konu eşleşmesi + kelime araması. Döner: maddeler (en ilgilisi önce)."""
    s, l, gor = _sorgu(q), [], set()
    for k in _konular(q):
        for kn, no in k[3]:
            if (kn, no) not in gor and (not kanun or kn == kanun):
                x = madde(kn, no)
                if x and _uyar(x, k[4]):
                    gor.add((kn, no))
                    l.append(dict(x, konu=k[1]))
    if s:
        yer = [kanun] if kanun else sorted({x["kanun"] for x in l})      # konu belliyse başka kanunlara dağılmaz («ev sahibi çıkarır mı» → İş Kanunu gelmesin)
        with _Bag() as c:
            r = c.execute("SELECT m.kanun, m.no, bm25(madde_ara, 4.0, 1.0) AS p FROM madde_ara JOIN madde m ON m.id = madde_ara.rowid WHERE madde_ara MATCH ?" + (" AND m.kanun IN (%s)" % ",".join("?" * len(yer)) if yer else "") + " ORDER BY p LIMIT 40", [s] + yer).fetchall()
        for x in r:
            if (x["kanun"], x["no"]) not in gor and len(l) < n:
                gor.add((x["kanun"], x["no"]))
                l.append(dict(madde(x["kanun"], x["no"]), konu=None))
    return l[:n]


def _uyar(x, rx):
    return bool(re.search(rx, duz(x["baslik"] + " " + x["metin"])))


def _konular(q):
    d = re.sub(r"\s+", " ", re.sub(r"[?!.,;«»\"]", " ", duz(q)))
    return [k for k in KONULAR if re.search(r"(?<!\w)(?:" + k[2] + r")", d)][:3]


_KONU = {"damga": None, "iyi": 0, "kotu": [], "liste": []}


def _konu_durumu():
    """Hazır konuların madde numaraları GERÇEK metinle uyuşuyor mu? Arşiv değişmedikçe yeniden bakılmaz."""
    with _Bag() as c:
        dm = (yol(),) + tuple(c.execute("SELECT count(*), sum(sayi), max(son_degisim), group_concat(damga) FROM kanun WHERE sayi > 0").fetchone())
        if _KONU["damga"] == dm:
            return _KONU
        var = {r[0] for r in c.execute("SELECT no FROM kanun WHERE sayi > 0")}
        m = {(r["kanun"], r["no"]): r for r in c.execute("SELECT kanun, no, baslik, metin FROM madde WHERE kanun || ' ' || no IN (%s)" % ",".join("?" * len({x for k in KONULAR for x in k[3]})), ["%d %s" % x for x in {x for k in KONULAR for x in k[3]}])}
    iyi, kotu, l = 0, [], []
    for i, k in enumerate(KONULAR):
        n = 0
        for kn, no in k[3]:
            if (kn, no) in m and _uyar(m[(kn, no)], k[4]):
                n += 1
            elif kn in var:
                kotu.append("%s m. %s (%s)" % (KISA.get(kn, LISTE[kn][1]), no, k[1]))
        iyi += n
        if n:
            l.append({"id": i + 1, "kume": k[0], "ad": k[1]})
    _KONU.update(damga=dm, iyi=iyi, kotu=kotu, liste=l)
    return _KONU


def konu_denetle():
    d = _konu_durumu()
    return d["iyi"], d["kotu"]


def konu_listesi():
    """Sayfadaki «Sık sorulanlar»: yalnız maddeleri arşivde bulunan ve metni tutan konular."""
    return _konu_durumu()["liste"]


def konu(i):
    if not 1 <= i <= len(KONULAR):
        raise Hata("Konu bulunamadı.")
    k = KONULAR[i - 1]
    return {"ad": k[1], "kume": k[0], "maddeler": [x for x in (madde(a, b) for a, b in k[3]) if x and _uyar(x, k[4])]}


def kanun_ekle(no):
    """Listede olmayan bir kanunu numarasıyla ekler (hemen indirir)."""
    n = re.sub(r"\D", "", str(no or ""))
    if not n or not 1 <= int(n) <= 9999:
        raise Hata("Kanunun numarasını yazın (örnek: 5393).")
    n = int(n)
    if hazir(n):
        raise Hata("Bu kanun zaten arşivde.")
    try:
        bir_guncelle(n)
    except Hata:
        if n not in LISTE:
            kanun_cikar(n)
        raise


def kanun_cikar(no):
    no = int(no)
    if no in LISTE:
        raise Hata("Bu kanun hazır listede; çıkarılamaz.")
    with _Bag() as c:
        c.execute("DELETE FROM madde_ara WHERE rowid IN (SELECT id FROM madde WHERE kanun = ?)", (no,))
        for t in ("madde", "degisim"):
            c.execute("DELETE FROM %s WHERE kanun = ?" % t, (no,))
        c.execute("DELETE FROM kanun WHERE no = ?", (no,))


def degisenler(n=60):
    with _Bag() as c:
        l = [dict(r) for r in c.execute("SELECT * FROM degisim ORDER BY id DESC LIMIT ?", (n,))]
    return [dict(r, kisa=ad_kisa(r["kanun"])) for r in l]


# ------------------------------------------------------------------ sohbet
_NO = r"(?:(?P<on>ek|gecici|mukerrer)\s+)?(?:madde(?:si|nin)?\s*(?P<a>\d{1,4}(?:/[a-z])?)|(?P<b>\d{1,4}(?:/[a-z])?)\s*(?:'?\s*(?:\.|inci|nci|uncu|ncu|ncı|uncü|si|i|u)?)\s*(?:madde\w*)|m\.\s*(?P<c>\d{1,4}(?:/[a-z])?))"


def kanun_bul(d):
    """Harfsiz cümlede adı / numarası geçen kanun."""
    m = re.search(r"\b(\d{3,4})\s*(?:sayili|nolu|no'?lu|numarali)", d)
    if m:
        return int(m[1])
    b = [(m.start(), -len(m[0]), no) for no, v in LISTE.items() for m in [re.search(r"(?<!\w)(?:%s)(?!\w)" % v[2], d)] if m]
    return min(b, key=lambda x: (x[1], x[0]))[2] if b else None


def ne_soruyor(metin):
    """("madde", kanun, no, sade mi) · ("kanun", no) · ("degisen",) · ("liste",) · ("konu",) · None"""
    d = re.sub(r"\s+", " ", re.sub(r"[?!,;«»\"]", " ", duz(metin))).strip()
    if len(d) > 700 or re.search(r"\b(?:hatirlat|not al|nota yaz|notlarim)\w*", d):
        return None
    kn = kanun_bul(d)
    m = re.search(r"(?<!\w)" + _NO, d)
    if kn is None and m and m["c"] is None and not _GENEL.search(d):
        m = None
    if m and kn is None:      # «TBK 344» biçimi aşağıda; kanun adı yoksa hangi kanun bilinmez
        m = None
    no = None
    if m:
        no = ((m["on"] + " ") if m["on"] else "") + (m["a"] or m["b"] or m["c"])
    elif kn:
        v = LISTE.get(kn)
        m = re.search(r"(?<!\w)(?:%s)\s+(?P<n>\d{1,4}(?:/[a-z])?)(?!\w|\s*(?:tl|lira|gun|ay|yil|sayili))" % v[2], d) if v else None
        no = m["n"] if m else None
    if no:
        return "madde", kn, _no_yaz(no), bool(_SADE.search(d)) or len(d.split()) > 12
    if re.search(r"\b(?:kanun|yasa|mevzuat|anayasa)\w*\b.{0,25}\b(?:degis(?:ti|en|iklik)\w*|yenilik\w*)|son degisen (?:kanun|madde)", d) and len(d.split()) <= 9:
        return ("degisen",)
    if re.search(r"\b(?:hangi|kac) (?:kanun|yasa)\w*\b.{0,20}\b(?:var|biliyor|arsiv)|kanun arsivi\w*(?: ne\w*| ac\w*| goster\w*)?$", d) and len(d.split()) <= 8:
        return ("liste",)
    if _konular(d) and (_HAK.search(d) or _GENEL.search(d)) or kn and len(d.split()) > 2 or _GENEL.search(d) and _HAK.search(d):
        return ("konu",)
    return None


def _tarih(t):
    return time.strftime("%d.%m.%Y", time.localtime(t)) if t else "?"


def _dis():
    from . import ayar
    return "https://%s/#kanun" % ayar.TUNEL_AD


def _bag(x):
    return _dis() + "/%d/%s" % (x["kanun"], x["no"].replace(" ", "-").replace("/", "_"))


def cevapla(metin):
    """Yapay zekâ gerektirmeyenler: maddenin kendisi, değişenler, liste. Ötekilerde None."""
    s = ne_soruyor(metin)
    if not s or s[0] == "konu":
        return None
    if s[0] == "liste":
        l = [r for r in liste() if r["sayi"]]
        if not l:
            return "Kanun arşivi daha inmedi. " + _bekleme()
        return "Arşivde %d kanun, %d madde var; hepsi resmî metin:\n%s\nAçmak için: %s" % (len(l), sum(r["sayi"] for r in l), "\n".join("• " + r["kisa"] for r in l), _dis())
    if s[0] == "degisen":
        l = degisenler(12)
        if not l:
            return "Arşiv kurulduğundan beri değişen madde olmadı." if hazir() else "Kanun arşivi daha inmedi. " + _bekleme()
        return "Son değişen maddeler:\n" + "\n".join("• %s m. %s %s (%s'de görüldü)" % (r["kisa"], r["no"], r["tur"], _tarih(r["zaman"])) for r in l) + "\nEski ve yeni hâli: " + _dis() + "/degisen"
    _, kn, no, sade = s
    if not hazir(kn):
        return "%s arşivde yok ya da daha inmedi. %s" % (ad_kisa(kn), _bekleme())
    x = madde(kn, no)
    if not x:
        k, l = maddeler(kn)
        return "%s içinde %s numaralı madde yok (son madde %s)." % (ad_kisa(kn), no, next((r["no"] for r in reversed(l) if r["no"].isdigit()), "?"))
    if sade:
        return None
    t = x["metin"]
    if len(t) > 1800:
        t = t[:1800].rsplit("\n" if "\n" in t[900:1800] else " ", 1)[0] + "\n… (maddenin tamamı aşağıdaki bağlantıda)"
    return "📖 %s, madde %s%s\n\n%s\n\nResmî metin, %s tarihinde denetlendi. Tamamı: %s\nİsterseniz «sade anlat» deyin." % (x["kisa"], x["no"], " (%s)" % x["baslik"].split(" › ")[-1] if x["baslik"] else "", t, _tarih(x["son_bakis"]), _bag(x))


def _bekleme():
    if DURUM["suruyor"]:
        return "Şu an iniyor (%s); birkaç dakika sonra yeniden sorun." % DURUM["satir"]
    return ("Son denemede: %s" % DURUM["hata"]) if DURUM["hata"] else "Araçlar → Kanunlar sayfasından «Şimdi güncelle»ye basın."


def dayanak(metin, onceki=None, en_cok=9000):
    """Soruya dayanak olacak maddeler ([] = kanun sorusu değil). onceki: bir önceki soru («sade anlat» gibi devam sorularında)."""
    s = ne_soruyor(metin)
    d = duz(metin)
    if not s and onceki and len(d.split()) <= 6 and _SADE.search(d):
        s = ne_soruyor(onceki)
        metin = onceki
    if not s or s[0] in ("liste", "degisen") or not hazir():
        return []
    if s[0] == "madde":
        x = madde(s[1], s[2])
        return [x] if x else []
    kn = kanun_bul(d)
    l = ara(metin, 8, kn if kn and hazir(kn) else None)
    top, r = 0, []
    for x in l:
        if r and top + min(len(x["metin"]), 2600) > en_cok:
            continue
        top += min(len(x["metin"]), 2600)
        r.append(x)
    return r


def sistem_eki(l):
    """Yapay zekâya verilecek kural + resmî maddeler."""
    if not l:
        return ""
    b = []
    for x in l:
        t = x["metin"] if len(x["metin"]) <= 2600 else x["metin"][:2600].rsplit(" ", 1)[0] + " … (devamı var)"
        b.append("### %s m. %s%s\n%s" % (x["kisa"], x["no"], " — " + x["baslik"] if x["baslik"] else "", t))
    return ("\n\nKANUN SORUSU. Aşağıda yürürlükteki RESMÎ metin var (son denetim %s). KURALLAR: Yalnız bu maddelere dayan; ezberindeki kanun eski olabilir, onunla tamamlama. "
            "Her iddianın yanına kanunun adını ve madde numarasını yaz (örnek: Türk Borçlar Kanunu m. 344). Metinde yazmayan süre, oran, tutar söyleme; metin bir sayıyı başka yere bırakıyorsa (yönetmelik, tebliğ, yıllık tutar) «güncel tutara ayrıca bakmak gerekir» de. "
            "«Geçici» maddelerin tarihi geçmiş olabilir; tarihine bak. «Mülga» ya da «İptal» yazan kısım yürürlükte değildir. Sorunun cevabı bu maddelerde yoksa açıkça «elimdeki maddelerde bunun cevabı yok» de. "
            "İş açma, internette arama; doğrudan cevap ver. Önce sorunun cevabını bir iki cümleyle söyle, sonra gerekçesini ve yapılacak ilk adımı sade Türkçeyle yaz; en çok 12 cümle. Kullanıcı hangi taraftaysa (işveren ya da işçi, kiracı ya da ev sahibi) iki tarafın hakkını da doğru söyle.\n\n" % _tarih(min(x["son_bakis"] for x in l))) + "\n\n".join(b)


_SOZ = {"bir": 1, "iki": 2, "uc": 3, "dort": 4, "bes": 5, "alti": 6, "yedi": 7, "sekiz": 8, "dokuz": 9, "on": 10, "yirmi": 20, "otuz": 30, "kirk": 40, "elli": 50, "altmis": 60, "yetmis": 70, "seksen": 80, "doksan": 90, "yuz": 100}
_BIRIM = {"gun": "gun", "is gunu": "gun", "hafta": "hafta", "ay": "ay", "yil": "yil", "saat": "saat", "yas": "yas", "sene": "yil"}


def _sayilar(t):
    """Metindeki süre ve oranlar: {(15, "gun"), (25, "yuzde")}. Yazıyla yazılanlar da («iki ay», «yüzde elli», «onbeş gün»)."""
    d = re.sub(r"\s+", " ", duz(t))
    for _ in range(3):      # kanunlar sayıyı bitişik yazar: «kırkbeş», «yüzyirmi»
        d = re.sub(r"\b(yuz|on|yirmi|otuz|kirk|elli|altmis|yetmis|seksen|doksan)(yuz|on|yirmi|otuz|kirk|elli|altmis|yetmis|seksen|doksan|bir|iki|uc|dort|bes|alti|yedi|sekiz|dokuz)", r"\1 \2", d)
        d = re.sub(r"\b(iki|uc|dort|bes|alti|yedi|sekiz|dokuz)(yuz)", r"\1 \2", d)
    w, o, i = d.split(" "), [], 0
    while i < len(w):
        k = re.match(r"([a-z]+)(.*)", w[i])
        if k and k[1] in _SOZ and (k[2] == "" or re.match(r"\W", k[2])):
            n, son = 0, k[2]
            while i < len(w):
                k = re.match(r"([a-z]+)(.*)", w[i])
                if not (k and k[1] in _SOZ):
                    break
                v = _SOZ[k[1]]
                n = n * 100 if v == 100 and n else n + v
                i, son = i + 1, k[2]
                if son:
                    break
            o.append(str(n) + son)
        else:
            o.append(w[i])
            i += 1
    d = " ".join(o)
    s = {(int(m[1]), _BIRIM[m[2]]) for m in re.finditer(r"\b(\d{1,4})\s*(?:\([^)]{1,20}\)\s*)?(is gunu|gun|hafta|ay|yil|sene|saat|yas)(?:lik\w*|luk\w*|[iuae]|[dt][ae]n?|[iu]n\w{0,3}|l[ae]r\w*|[dt][iu]r|y[aeiu]\w{0,2}|s[iu]\w{0,3})?\b", d)}
    s |= {(int(m[1] or m[2] or m[3]), "yuzde") for m in re.finditer(r"%\s*(\d{1,3})\b|\byuzde\s+(\d{1,3})\b|\b(\d{1,3})\s*%", d)}
    return s


def denetle(cevap, l):
    """Yapay zekânın cevabını resmî metinle karşılaştırır; sonuna dayanak bağlantılarını ve tutmayanları yazar."""
    if not l or not cevap:
        return cevap
    d = duz(cevap)
    gecen = []
    for m in re.finditer(r"(?:(ek|gecici|mukerrer)\s+)?(?:\bm(?:d)?\.\s*|\bmadde\s+)(\d{1,4}(?:/[a-z])?)(?!\s*(?:gun|ay|yil))|(?:(ek|gecici|mukerrer)\s+)?\b(\d{1,4}(?:/[a-z])?)\s*(?:\.|'?\s?(?:inci|nci|uncu|ncu|si|i|u))?\s*madde", d):
        n = _no_yaz(((m[1] or m[3] or "") + " " + (m[2] or m[4])).strip())
        if n and n not in gecen:
            gecen.append(n)
    var = {x["no"] for x in l}
    ic = " ".join(x["metin"] + " " + x["dipnot"] for x in l)
    icd = duz(ic)
    yok = [n for n in gecen if n not in var and not re.search(r"(?<!\d)%s(?!\d)" % re.escape(n.split(" ")[-1]), icd)]
    k = _sayilar(ic + " " + " ".join(x["baslik"] for x in l))
    say = sorted((n, b) for n, b in _sayilar(cevap) - k if not (b == "gun" and (n % 7 == 0 and (n // 7, "hafta") in k)) and not (b == "ay" and n % 12 == 0 and (n // 12, "yil") in k) and not (b == "yil" and (n * 12, "ay") in k) and not (b == "hafta" and (n * 7, "gun") in k))
    kul = [x for x in l if x["no"] in gecen] or (l if len(l) == 1 else [])
    ek = []
    if kul:
        ek.append("📖 Dayanak (resmî metin, %s):" % _tarih(min(x["son_bakis"] for x in kul)))
        ek += ["• %s m. %s%s: %s" % (x["kisa"], x["no"], ", " + x["baslik"].split(" › ")[-1] if x["baslik"] else "", _bag(x)) for x in kul[:5]]
    if yok:
        ek.append("⚠ Cevapta geçen %s sayılı maddeyi baktığım metinde bulamadım; ona güvenmeyin." % ", ".join(yok[:4]))
    if say:
        ek.append("⚠ Şu sayılar kanun metninde geçmiyor, güvenmeyin: %s." % ", ".join(("%%%d" % n) if b == "yuzde" else "%d %s" % (n, {"gun": "gün", "yil": "yıl", "yas": "yaş"}.get(b, b)) for n, b in say[:5]))
    if not kul and not yok:
        ek.append("⚠ Bu cevap madde göstermiyor. İlgili maddeler: " + ", ".join("%s m. %s" % (x["kisa"], x["no"]) for x in l[:3]) + ".")
    ek.append("Bilgi içindir. Süreli ve önemli işlerde avukata ya da baronun ücretsiz adli yardımına danışın.")
    return cevap.rstrip() + "\n\n" + "\n".join(ek)


def arsivsiz_eki(metin):
    """Kanun sorusu ama arşiv daha inmemiş: yapay zekâ ezberini kesin bilgi gibi söylemesin."""
    s = None if hazir() else ne_soruyor(metin)
    return "\n\nKANUN SORUSU, ama resmî metin arşivi daha inmedi. Hafızandaki kanun eski olabilir: bunu cevabın başında söyle, madde numarası, süre ve tutarı kesin bilgi gibi verme, mevzuat.gov.tr'den bakılmasını öner." if s and s[0] in ("konu", "madde") else ""


def anahtarlar(l):
    return [[x["kanun"], x["no"]] for x in l]


def bul(a):
    return [x for x in (madde(k, n) for k, n in a or []) if x]


def ek_dosyasi(metin):
    """Dilekçe / ihtarname / itiraz işi verilince Asıl bilgisayara giden dayanak dosyası (yoksa None)."""
    d = duz(metin)
    if not re.search(r"\b(?:dilekce|ihtar\w*|itiraz|sikayet|fesih|tutanak|sozlesme|savunma|basvuru)\w*", d) or not hazir():
        return None
    kn = kanun_bul(d)
    l = ara(metin, 8, kn if kn and hazir(kn) else None)
    return sistem_eki(l).strip() if l else None


if __name__ == "__main__" and len(sys.argv) == 3 and sys.argv[1] == "coz":
    sys.stdout.reconfigure(encoding="utf-8")
    json.dump(ayir(pdf_oku(sys.argv[2])), sys.stdout, ensure_ascii=False)
