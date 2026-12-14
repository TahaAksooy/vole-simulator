## Rol C: Kayan nokta ve test (Efe Can Ertürk)

### Neler yaptım

- `float8.py`: 8 bitlik kayan nokta modülü (çözme, kodlama, 6 işlem kodunun toplaması, taşma).
- `tests/run_tests.py`: bütün testleri tek komutla çalıştıran otomatik çalıştırıcı.
- Test programlarım `float_basic.txt` ve `float_edges.txt`, `test_float8.py` birim testleri ve ekibin test raporu.
- Beklenen çıktı videosundan kesin çıktı biçimini çıkarıp README'ye yazdım; videodaki üç örnek
  programı ve çıktılarını testlere ekledim.

### float8 nasıl çalışıyor

Bir bayt `S EEE MMMM` olarak okunuyor: işaret biti, 4-fazlalık gösterimde 3 bitlik üs (−4 ile +3
arası) ve taban noktasının solunda 4 bitlik mantis. Yani değer = mantis/16 × 2^üs.
Örneğin `6A = 0 110 1010`: üs 6 − 4 = 2, mantis .1010 = 10/16, değer 10/16 × 4 = 2.5.

`6RST` komutu `float8.add(S, T)` fonksiyonunu çağırıyor. Toplama dört adımda yapılıyor:

1. **Hizalama:** iki sayı da 256 ile çarpılmış tam sayıya çevriliyor (`mantis << (üs + 4)`).
   2½ → 640, ⅛ → 32.
2. **Toplama:** 640 + 32 = 672. İşaretler farklıysa bu işlem kendiliğinden çıkarma oluyor.
3. **Normalleştirme:** en soldaki 1 bitinin yerinden üs bulunuyor (`üs = bit sayısı − 8`).
   672 = `1010100000`, 10 bit, üs 2.
4. **Kesme:** en üstteki 4 bit mantis oluyor, gerisi atılıyor: `1010`. Sonuç `6A` = 2½.
   Ders kitabındaki gibi 2½ + ⅛ sonucu 2.625 değil 2½ çıkıyor.

Üs 3'ü geçerse `FloatOverflowError` fırlatılıyor; `cpu.py` bunu yakalayıp programı
`FLOAT OVERFLOW at PC=XY` ile durduruyor. Üs −4'ün altına inerse sonuç 0 oluyor.
Proje kuralı gereği hesapta Python `float` hiç kullanılmıyor, sadece tam sayı ve bit işlemleri var.
`float` yalnızca `F R03` komutu değeri ekrana yazarken kullanılıyor.

### Tasarım kararı: neden 256 ile çarpıyoruz?

Mantisin en küçük biti 1/16, en küçük üs 2⁻⁴; ikisinin çarpımı 1/256. Her sayıyı 256 ile
çarpınca, en küçük değer bile tam sayı oluyor. Bu sayede hizalama sırasında küçük sayının
bitleri sağa kayıp kaybolmuyor ve kesme sadece en sonda, bir kez yapılıyor. Kitaptaki kural
da tam olarak bu: önce tam sonucu bul, sonra kes.

Bunu denedim: küçük sayının mantisini 4 bit içinde sağa kaydırıp taşan bitleri atan "naif"
yöntem, normalleştirilmiş girdilerde bile 5.700 toplamada yanlış sonuç veriyor. Örneğin
1/32 + (−½): doğru sonuç −0.46875 (`BF`) ve bu değer tam gösterilebiliyor, ama naif yöntem
hizalarken 1/32'yi tamamen kaybedip −½ (`C8`) buluyor.

### Karşılaştığım sorunlar ve çözümler

- **Toplamanın her durumda doğru olduğundan nasıl emin olacağız?** 256 × 256 = 65.536 olası
  toplamanın hepsini, Python'un kesirli sayılarıyla (`Fraction`) tam hesaplayıp kitaptaki kurala
  göre kesen ayrı bir yöntemle karşılaştıran bir test yazdım. Hiç fark çıkmadı.
- **Özel durumlar:** eksi sıfır (`80`) ile toplamada sonuç her zaman `00` olmalı; `01` gibi
  normalleştirilmemiş girdiler de doğru işlenmeli. İkisi de `float_edges.txt` içinde test ediliyor.
- **Çıktı biçimi belli değildi.** Hocanın beklenen çıktısı sadece videoda vardı. Videodan
  kareleri çıkarıp üç örneği harfi harfine yazdım. İzleme satırlarındaki sütun hizalarını piksel
  ölçümüyle buldum ve ekip için tek satırlık bir biçim kodu olarak README'ye ekledim. Videoda
  görünmeyen durumlar (birden çok değişen hücre, durma mesajları, ADD taşması) için ekipçe karar verdik.
- **Beklenen çıktıları doğrulamak:** kendi programlarımın sonuçlarını önce elle hesapladım, sonra
  ekibin kodundan bağımsız küçük bir referans simülatörle tekrar ürettim. Bu simülatör videodaki üç
  çıktıyı birebir üretiyor, yani biçimi doğru okuduğumuzu da kanıtlıyor.
- **Windows'ta satır sonları:** Windows'ta çıktı satırları `\r\n` ile bitebiliyor. Test çalıştırıcı
  karşılaştırmadan önce satır sonlarını ve satır sonundaki boşlukları eşitliyor; böylece aynı testler
  her bilgisayarda aynı sonucu veriyor.

### Testler

Ekibin tüm testleri `python tests/run_tests.py` ile çalışıyor; ayrıntılar `tests/TEST_RAPORU.md`
dosyasında. Son çalıştırmada 13 testin 13'ü geçti.
