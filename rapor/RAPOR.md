# Vole Makinesi Simülatörü: Proje Raporu

**BIL101 Bilgisayar Mühendisliğine Giriş · Dönem projesi · 16 Aralık 2026**

Ekip: Berke Çoban (Rol A), Taha Aksoy (Rol B), Efe Can Ertürk (Rol C)

Depo: https://github.com/TahaAksooy/vole-simulator

## 1. Simülatör nasıl çalışıyor

Simülatör, ders kitabının Ek C makine dilini (D, E ve F komutları dahil) Python ile çalıştırıyor:
`python vole.py program.txt [--trace] [--start XY]`. Bir programın yolculuğu dört adımdan oluşuyor:

1. **Yükleme (`memory.py`).** Dosya satır satır okunuyor (`ADRES: DEĞER ; açıklama`). 4 basamaklı
   değer iki hücreye, 2 basamaklı değer tek hücreye yazılıyor. Hatalı satırlarda durulmuyor; bütün
   hatalar satır numarasıyla listeleniyor ve program hiç çalıştırılmıyor.
2. **Bellek.** 256 hücreli tek bir liste; program ve veri aynı yerde. Komutlar ayrı bir listede
   tutulmuyor, bu yüzden bir STORE bir komutun baytını değiştirirse PC oraya gelince yeni komut çalışıyor.
3. **Getir–çöz–yürüt (`cpu.py`).** Her adımda PC'deki iki bayt IR'ye alınıyor, PC 2 artıyor
   (FE + 2 = 00), sonra IR'deki komut çalışıyor. 1, 2, 3, D, E, F için `memory.execute_a`, 6 için
   `float8.add` çağrılıyor; diğerleri CPU'nun içinde. Her komut neyi değiştirdiğini döndürüyor ve bu
   metin izleme satırının son sütunu oluyor. Program HALT, geçersiz komut, kayan nokta taşması ya da
   1000 adım sınırıyla duruyor.
4. **Çıktı (`vole.py`).** Beklenen çıktı videosundaki biçimle birebir: OUTPUT, istenirse TRACE ve
   FINAL STATE (durma nedeni ve adresi, adım sayısı, 16 yazmaç, değeri değişen bellek hücreleri).

## 2. Kim ne yaptı

Roller projenin başında seçildi ve değişmedi.

| Rol | Üye | Dosyalar | İşlem kodları | Test programları |
|---|---|---|---|---|
| A · Bellek ve yükleyici | Berke Çoban | `memory.py`<br>`vole.py`<br>`test_memory.py` | 1, 2, 3, D, E, F | `berke_dolayli_kopyalama`<br>`berke_cikti_modlari` |
| B · CPU çekirdeği | Taha Aksoy | `cpu.py`<br>`test_cpu.py` | 4, 5, 7, 8, 9, A, B, C, geçersiz kod, adım sınırı | `taha_dongu_carpma`<br>`taha_ikiye_tumleyen` |
| C · Kayan nokta ve test | Efe Can Ertürk | `float8.py`<br>`run_tests.py`<br>`test_float8.py` | 6 | `float_basic`<br>`float_edges` |

Ayrıca Taha ortak GitHub deposunu ve README'yi açtı; Berke `memory.py`/`vole.py` arayüzünü README'ye
yazdı; Efe videodan kesin çıktı biçimini çıkarıp README'ye ekledi ve test raporunu hazırladı.
Herkesin günlük çalışması `gunluk-raporlar/` klasöründe ve `KATKI_GUNLUGU.md` tablosunda.

## 3. Modüller ve tasarım kararları

**Rol A · Bellek ve yükleyici (Berke).** Adres ve değerler `& 0xFF` ile 8 bite kırpılıyor. D ve E,
1 ve 3'ün dolaylı hâli: adres bir yazmacın içinde, böylece yazmaç artırılarak bellekte sırayla
ilerlenebiliyor. *Tasarım kararı:* değişen hücreleri bulmak için her yazmayı kaydetmek yerine
yükleme bittiği anda belleğin kopyası alınıyor ve sonda karşılaştırılıyor. Böylece aynı değerin
yeniden yazılması "değişti" sayılmıyor, kendini değiştiren kod ise listede görünüyor.

**Rol B · CPU çekirdeği (Taha).** ADD'de iki bayt önce işaretli sayıya çevriliyor (`80` → −128);
toplam −128…127 dışındaysa taşma izde `OVERFLOW` olarak bildiriliyor, program durmuyor
(`7F + 01 = 80`). ROTATE sağdan düşen bitleri sola geri getiriyor; JUMP, R yazmacı R0'a eşitse
PC'ye XY yazıyor. *Tasarım kararı:* PC komut çalışmadan önce artıyor; böylece JUMP PC'nin üzerine
doğrudan yazabiliyor. Bu yüzden `fetch()` komutun kendi adresini ayrıca döndürüyor ve durma
mesajları (`HALT at PC=0A`) bu adresi kullanıyor.

**Rol C · Kayan nokta ve test (Efe).** Bir bayt `S EEE MMMM` olarak okunuyor (4-fazlalık üs,
taban noktasının solunda mantis); `6A` = 2.5. Toplama dört adımda: hizala, topla, normalleştir,
kes. Hesapta Python `float` kullanılmıyor. *Tasarım kararı:* iki sayı da 256 ile çarpılmış tam
sayıya çevriliyor; en küçük değer 1/256 olduğu için hizalamada hiçbir bit kaybolmuyor ve kesme en
sonda bir kez yapılıyor. Kitaptaki gibi 2½ + ⅛ = 2½ çıkıyor.

## 4. Çözdüğümüz sorunlar

- **Kesin çıktı biçimi yalnızca videodaydı.** Efe videodan kareleri çıkarıp üç örneği harfi harfine
  yazdı, izleme sütunlarını ölçüp tek bir biçim koduna bağladı. Taha ilk sürümde tahminle yazdığı
  izleme satırını, Berke de OUTPUT/FINAL STATE ve hata mesajlarını bu biçime uydurdu.
- **Modüller arası arayüz.** Taha'nın ilk taslağında kayan nokta hatasının adı farklıydı; Berke'nin
  `vole.py`'si CPU hazır olmadan geçici bir sınıf kullanıyordu. README'deki ortak arayüz kararlarıyla
  ikisi de düzeltildi; her komut artık tek bir yerde yazılı.
- **Kayan noktada naif hizalama yanlıştı.** Küçük sayıyı 4 bit içinde kaydırma yöntemi 5.700
  toplamada yanlış sonuç veriyordu (örn. 1/32 + (−½)). 65.536 toplamanın hepsi kesirli sayılarla
  tam hesaplanan bir referansla karşılaştırıldı; 256 ile ölçekleme hiç fark bırakmadı.
- **Eksi sıfır ve görünmeyen karakterler.** `80` (−0) `0.0` olarak, yazdırılamayan baytlar `\x0A`
  biçiminde yazdırılıyor.
- **Hiç çökmemek.** Yükleyici rastgele üretilmiş 3.000 bozuk dosyayla denendi, çökme olmadı;
  `vole.py` beklenmeyen bir hatayı da mesaj olarak yazıyor.

## 5. Testler

`python tests/run_tests.py` bütün testleri tek komutla çalıştırıyor ve çıktıları elle hesaplanmış
beklenen çıktılarla satır satır karşılaştırıyor: kişi başı ikişer, **toplam 6 test programı**, hocanın
3 örnek programı, 3 birim testi dosyası ve programların `--trace` çalıştırmaları. Son çalıştırmada
**18 kontrolün 18'i geçti.** Ayrıntılar `tests/TEST_RAPORU.md` dosyasında.

| Test programı | Sahibi | Neyi sınıyor |
|---|---|---|
| `berke_dolayli_kopyalama` | Berke | D/E ile dolaylı kopyalama, ASCII çıktı, değişen hücreler |
| `berke_cikti_modlari` | Berke | F'nin dört biçimi, kendini değiştiren kod |
| `taha_dongu_carpma` | Taha | Döngü, koşullu ve koşulsuz JUMP (6 × 7 = 42) |
| `taha_ikiye_tumleyen` | Taha | `7F + 01` ve `80 + 80` taşması, negatif toplama, XOR ile negatif alma |
| `float_basic` | Efe | 2½ + ⅛ = 2½ (kesme), zıt işaretli toplama |
| `float_edges` | Efe | Alttan taşma, eksi sıfır, normalleştirilmemiş girdi, FLOAT OVERFLOW |

Yapay zekâ araçları kodun, testlerin ve belgelerin hazırlanmasında kullanıldı; her üye kullanımını
kendi İSTÜN YZ Kullanım Beyanı (DIR) formunda belirtiyor.
