## Rol B: CPU çekirdeği (Taha Aksoy)

### Neler yaptım

- `cpu.py`: 16 yazmaç, program sayacı (PC), komut yazmacı (IR), getir-çöz-yürüt döngüsü,
  ters çevirici, izleme satırları; 4, 5, 7, 8, 9, A, B, C işlem kodları, geçersiz işlem kodu
  ve 1000 adım sınırı.
- Berke'nin `memory.execute_a` fonksiyonunu (1, 2, 3, D, E, F) ve Efe'nin `float8.add`
  fonksiyonunu (6) CPU'ya bağladım.
- `tests/test_cpu.py` birim testleri ve iki test programım: `taha_dongu_carpma.txt`
  (döngüler ve atlamalar) ve `taha_ikiye_tumleyen.txt` (ikiye tümleyen ve taşma).
- Ekibin ortak GitHub deposunu açtım; README'ye rolleri ve çalışma kurallarını yazdım.

### CPU nasıl çalışıyor

`CPU.run()` program durana kadar `step()` fonksiyonunu çağırıyor. Her adım üç parçadan oluşuyor:

1. **Getir (`fetch`):** PC'deki ve PC+1'deki iki bayt birleştirilip IR'ye konuyor:
   `ir = (mem[pc] << 8) | mem[pc + 1]`. Örneğin `52` ve `01` → `5201`.
2. **PC'yi ilerlet:** komut çalışmadan **önce** PC'ye 2 ekleniyor. PC 1 bayt olduğu için
   `& 0xFF` ile kırpılıyor, böylece FE + 2 = 00 oluyor.
3. **Çöz ve yürüt (`execute`):** IR dört onaltılık basamağa ayrılıyor
   (`5201` → işlem kodu 5, R=2, S=0, T=1) ve işlem koduna göre ilgili komut çalışıyor.
   Her komut neyi değiştirdiğini metin olarak döndürüyor (`R2=0C`); bu metin izleme
   satırının son sütunu oluyor.

Komutlar ayrı bir listede değil, belleğin içinde duruyor; her adımda bellekten yeniden
okunuyor. Bu yüzden bir STORE komutu başka bir komutun baytını değiştirirse, PC oraya
geldiğinde yeni komut çalışıyor (kendini değiştiren kod).

Benim işlem kodlarım:

- **ADD (5):** iki bayt önce işaretli sayıya çevriliyor (`80` → −128), toplanıyor ve yalnızca
  düşük 8 bit tutuluyor (`& 0xFF`). Toplam −128..127 dışına çıkarsa taşma var demektir:
  `7F + 01 = 80`, yani 127 + 1 = −128. Taşma izlemede `OVERFLOW` olarak bildiriliyor ama
  program durmuyor.
- **OR, AND, XOR (7, 8, 9):** Python'un `|`, `&`, `^` işleçleriyle bit bit yapılıyor.
- **ROTATE (A):** sağa kaydırma ile sola kaydırmanın birleşimi; sağdan düşen bitler sola geri
  geliyor: `((v >> n) | (v << (8 − n))) & 0xFF`. 8 kez döndürmek başa döndürdüğü için `n % 8`.
- **JUMP (B):** R yazmacı R0'a eşitse PC'ye XY yazılıyor. `B0XY` her zaman atlar, çünkü R0
  her zaman kendine eşittir.
- **HALT (C):** işlenen basamaklarına bakmadan durur. İşlem kodu 0 ise
  `INVALID INSTRUCTION` ile durur. 1000 adım dolunca `STEP LIMIT REACHED` ile durur.

### Tasarım kararı: PC neden komuttan önce artıyor?

Proje kuralındaki sıra bu, ama bir nedeni de var: JUMP komutu PC'nin üzerine yazabiliyor.
PC komuttan sonra artsaydı, atlanan adres de 2 kayardı. Bunun bir sonucu da şu: program
durduğunda PC zaten bir sonraki komutu gösteriyor. Bu yüzden `fetch()` komutun kendi adresini
ayrıca döndürüyor ve HALT, geçersiz komut ve FLOAT OVERFLOW mesajları bu adresi kullanıyor
(`HALT at PC=0A`). Adım sınırında ise henüz çalışmamış bir sonraki komutun adresi yazılıyor.

### Karşılaştığım sorunlar ve çözümler

- **İzleme biçimi:** ilk sürümde izleme satırlarının biçimini tahmin ederek yazmıştım. Efe
  videodan kesin biçimi çıkarınca satırı tek bir biçim koduna bağladım:
  `f"{adim:6d} {pc:02X} {ir:04X}  {komut:<23}{etki}"`. HALT gibi etkisi olmayan satırların
  sonunda boşluk kalmaması için `rstrip()` ekledim. Videodaki `sample1_add --trace` artık
  birebir geçiyor.
- **Modüller arası ad uyuşmazlığı:** taslağımda kayan nokta taşması için Python'un
  `OverflowError`'ını ve `float8.decode`'u kullanmıştım; Efe'nin modülünde ad
  `FloatOverflowError`. README'deki arayüze göre düzelttim.
- **Rol A komutları:** başta CPU'yu tek başına deneyebilmek için 1, 2, 3, D, E, F'nin kısa
  sürümlerini `cpu.py`'ye koymuştum. Berke `memory.execute_a`'yı yazınca bunları kaldırıp
  onun fonksiyonunu çağırdım; böylece her komut tek bir yerde yazılı.
- **Taşma nasıl anlaşılır?** Bayt olarak bakınca `7F + 01 = 80` normal görünüyor. Sayıları
  önce işaretliye çevirip toplayınca 128 çıkıyor; 127'den büyük olduğu için taşma. `FF + FF`
  ise −1 + −1 = −2, taşma yok, ama işaretsiz bakılsa 510 çıkardı. Bu iki durumu da test ettim.

### Testler

- `tests/test_cpu.py`: 17 kontrol (HALT, geçersiz işlem kodu, adım sınırı, `--start`, taşma,
  rotate, mantık işlemleri, döngü, kendini değiştiren kod, PC sarması, FLOAT OVERFLOW,
  ters çevirici, izleme biçimi).
- `taha_dongu_carpma.txt`: 6 × 7'yi tekrarlı toplamayla hesaplıyor; sayaç FF (−1) eklenerek
  geriye sayıyor, koşullu ve koşulsuz JUMP kullanılıyor. 42 ve 2A yazdırıp 34 adımda duruyor.
- `taha_ikiye_tumleyen.txt`: `7F + 01` ve `80 + 80` taşmaları, `FB + 03 = FE` (−5 + 3 = −2) ve
  XOR FF + 1 ile negatif alma. `--trace` beklenen çıktısı da var.

Beklenen çıktıları önce elle hesapladım, sonra simülatörün çıktısıyla karşılaştırdım.
