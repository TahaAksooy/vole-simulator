# Test Raporu

Hazırlayan: Efe Can Ertürk (Rol C) · Son çalıştırma: 14 Aralık 2026

## Nasıl çalıştırılır

```
python tests/run_tests.py
```

Çalıştırıcı iki tür testi tek komutla çalıştırır:

- **Birim testleri** (`tests/test_*.py`): modülleri tek tek dener, çıkış kodu 0 ise geçer.
- **Program testleri** (`tests/programs/*.txt`): programı `vole.py` ile çalıştırır,
  ekran çıktısını `tests/expected/` altındaki dosyayla satır satır karşılaştırır.
  `.trace.out` dosyası varsa aynı programı `--trace` ile de dener.

Sonuçlar: GEÇTİ, KALDI (farklı satırlar gösterilir), ÇÖKTÜ (Python hatası veya 10 sn zaman aşımı), ATLANDI.

## Sonuç

**16 testin 16'sı geçti** (3 birim testi dosyası, 9 program, 4 tanesi ayrıca `--trace` ile).

Ekip toplam **6 test programı** yazdı (kişi başı 2); videodaki 3 örnek program da testlere dahil.

## Program testleri

| Program | Yazan | Ne test ediyor | Kenar durumları | `--trace` | Sonuç |
|---|---|---|---|---|---|
| `sample1_add.txt` | Ders | Tam sayı toplama, STORE, işaretli çıktı | — | ✓ | GEÇTİ |
| `sample2_output.txt` | Ders | Kayan nokta toplama, F'nin dört modu | Negatif onluk (F6 → -10) | — | GEÇTİ |
| `sample3_errors.txt` | Ders | Hatalı dosyanın yüklenmemesi | Geçersiz onaltılık, eksik `:` | — | GEÇTİ |
| `berke_dolayli_kopyalama.txt` | Berke (A) | D/E ile dolaylı kopyalama döngüsü, ASCII çıktı | Sonlandırıcıda atlama, çok sayıda değişen hücre | — | GEÇTİ |
| `berke_cikti_modlari.txt` | Berke (A) | F'nin dört biçimi | Negatif kayan nokta, kendini değiştiren kod (C0 yazılan komut HALT olur) | — | GEÇTİ |
| `float_basic.txt` | Efe (C) | 6 işlem kodu: kayan nokta toplama | Kesme (2½ + ⅛ = 2½), zıt işaret, sonucu sıfır olan toplama | ✓ | GEÇTİ |
| `float_edges.txt` | Efe (C) | Kayan nokta sınırları | Alttan taşma (→ 0), eksi sıfır, normalleştirilmemiş girdi, sınırda toplama (7.5 + 0), FLOAT OVERFLOW ile durma | ✓ | GEÇTİ |
| `taha_dongu_carpma.txt` | Taha (B) | Döngü ve atlamalar: tekrarlı toplamayla 6 × 7 = 42 | Geriye sayan sayaç (FF = −1 ekleyerek), koşullu çıkış ve koşulsuz geri dönüş | — | GEÇTİ |
| `taha_ikiye_tumleyen.txt` | Taha (B) | İkiye tümleyen toplama ve negatif sayılar | 7F + 01 = 80 ve 80 + 80 = 00 taşması (izde OVERFLOW, program durmaz), FB + 03 = FE, XOR ile negatif alma | ✓ | GEÇTİ |

Videodaki üç örnek programın beklenen çıktıları videodan harfi harfine alındı.

## Birim testleri

| Dosya | Yazan | Kontrol sayısı | Kapsam |
|---|---|---|---|
| `test_memory.py` | Berke (A) | 22 | Dosya okuma (2 ve 4 basamak, küçük harf, çakışan adres, FF'ye sığmayan değer, olmayan dosya), tüm hataların listelenmesi, 1/2/3/D/E/F işlem kodları, F'nin dört biçimi |
| `test_cpu.py` | Taha (B) | 17 | JUMP, HALT, geçersiz işlem kodu, 1000 adım sınırı, `--start`, izleme biçimi, ADD taşması (7F + 01 = 80, izde OVERFLOW, program durmuyor), FF + FF taşmasız, ROR, MOVE, OR/AND/XOR, döngü, kendini değiştiren kod, PC'nin FF'den 00'a sarması, FLOAT OVERFLOW, ters çevirici |
| `test_float8.py` | Efe (C) | 30 | Çözme/kodlama (256 baytın hepsi), kitap örneği, kesme, işaretler, eksi sıfır, alttan/üstten taşma, değişme özelliği, **256 × 256 = 65.536 toplamanın hepsi** |

## Beklenen çıktıları nasıl doğruladık

- **Video örnekleri:** ekrandan birebir aktarıldı; izleme satırlarındaki sütun hizaları piksel ölçümüyle kontrol edildi.
- **Her programın beklenen sonucu** önce elle hesaplandı ve programın başına yazıldı.
- **Bağımsız kontrol:** ekibin kodundan ayrı yazılmış bir referans simülatör, `tests/expected/` altındaki
  13 dosyanın hepsini birebir üretiyor (videodaki üç çıktı dahil). Yani beklenen çıktılar yalnızca
  bizim kodumuzla değil, ikinci bir hesapla da doğrulandı.
- **float8 toplaması:** `test_float8.py`, her çifti Python'un kesirli sayılarıyla (`Fraction`) tam
  hesaplayıp kitaptaki kurala göre kesen ayrı bir yöntemle karşılaştırıyor. Hiç fark çıkmadı.
- Yapay zekâ (Claude) test senaryolarını oluşturmada ve beklenen çıktıları doğrulamada kullanıldı (DIR formunda beyan).

## Ekip kararları (videoda görünmeyen)

Ana README'deki "Videoda görünmeyen, ekip kararı" bölümünde: birden çok değişen hücrenin yazımı,
F çıktısı olmayan programda boş `OUTPUT:`, durma mesajları, ters çevirici yazımları
(`ADDF`, `OR R1 <- R2 | R3` vb.), ADD taşmasının izde `R3=80 OVERFLOW` olarak yazılması ve
JUMP'ın etkisi (`PC=XY` ya da `no jump`).

## Açık işler

Yok. Teslimden önce `python tests/run_tests.py` son kez çalıştırılıp sonuç buraya yazılacak.
