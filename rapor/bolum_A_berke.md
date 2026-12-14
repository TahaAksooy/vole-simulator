## Rol A: Bellek ve yükleyici (Berke Çoban)

### Neler yaptım

- `memory.py`: 256 hücreli bellek, program dosyasını okuyan yükleyici, satır numaralı hata
  mesajları, değeri değişen hücrelerin takibi ve 1, 2, 3, D, E, F işlem kodları.
- `vole.py`: komut satırı (`--trace`, `--start XY`) ve çıktının üç bölümü: OUTPUT, TRACE, FINAL STATE.
- `tests/test_memory.py` birim testleri ve iki test programım: `berke_dolayli_kopyalama.txt`
  (D/E ile dolaylı bellek erişimi) ve `berke_cikti_modlari.txt` (F'nin dört biçimi ve kendini
  değiştiren kod).
- README'deki "Arayüz kararları" bölümüne `memory.py` ve `vole.py` arayüzünü yazdım; Taha
  `cpu.py`'yi buna göre bağladı.

### Bellek ve yükleyici nasıl çalışıyor

**Bellek.** `Memory` sınıfı içinde 256 elemanlı bir liste tutuyor. `mem[adres]` ile okunuyor,
`mem[adres] = deger` ile yazılıyor. Hem adres hem değer `& 0xFF` ile 8 bite kırpılıyor; bu yüzden
`mem[0x100]` geçersiz bir yere değil `mem[0x00]`'a gidiyor ve bir hücreye asla 255'ten büyük bir
değer girmiyor. Program ve veri aynı bellekte: komutlar ayrı bir listede tutulmuyor, CPU her adımda
komutu bu bellekten okuyor.

**Yükleyici.** Dosya satır satır okunuyor:

1. `;` işaretinden sonrası açıklama olarak atılıyor; boş kalan satır geçiliyor.
2. Satır `:` işaretinden ikiye bölünüyor: solu adres, sağı değer.
3. Adres 2 onaltılık basamak, değer 2 ya da 4 onaltılık basamak olmalı. 4 basamaklı değer iki
   hücreye (`2005` → `20` ve `05`), 2 basamaklı değer tek hücreye yazılıyor.
4. Hatalı satırda program durmuyor; hata listeye eklenip okumaya devam ediliyor. Dosyanın sonunda
   liste boş değilse **bütün** hatalar satır numarasıyla yazdırılıyor ve program çalıştırılmıyor:

   ```
   LOAD ERRORS:
     Line 4: invalid hex value '04: 52G1'
     Line 5: missing ':' in '06 3280'
   2 error(s) found. Program not run.
   ```

Yakalanan diğer hatalar: eksik adres ya da değer, yanlış uzunlukta adres/değer, FF adresine 4
basamaklı komut (ikinci baytı belleğin dışına taşar), aynı adresin iki farklı satırda kullanılması.
Dosya yoksa, klasörse ya da metin dosyası değilse de aynı biçimde hata veriliyor; program çökmüyor.

**Benim işlem kodlarım** `memory.execute_a` fonksiyonunda. Her biri neyi değiştirdiğini metin
olarak döndürüyor ve bu metin izleme satırının etki sütunu oluyor:

| Kod | Ne yapar | Etki metni |
|---|---|---|
| `1RXY` | R ← bellek[XY] | `R1=99` |
| `2RXY` | R ← XY sayısı | `R2=A0` |
| `3RXY` | bellek[XY] ← R | `[80]=0C` |
| `DR0S` | R ← bellek[S yazmacındaki adres] | `R4=48` |
| `ER0S` | bellek[S yazmacındaki adres] ← R | `[A0]=48` |
| `FR0X` | R'yi yazdır: X=0 onaltılık, 1 işaretli onluk, 2 ASCII, 3 kayan nokta | `output: 12` |

D ve E, ders kitabındaki 1 ve 3'ün dolaylı hâli: adres komutun içinde değil, bir yazmacın içinde.
Bu sayede bir yazmacı artırarak bellekte sırayla ilerleyen döngüler yazılabiliyor; ilk test programım
tam olarak bunu yapıyor. F'de geçersiz bir X (örneğin `F004`) gelirse fonksiyon `None` döndürüyor ve
CPU `INVALID INSTRUCTION` ile duruyor.

**Çıktı (`vole.py`).** Komut satırı çözülüyor, dosya yükleniyor, Taha'nın `CPU`'su çalıştırılıyor
ve sonuç videodaki biçimde yazdırılıyor. FINAL STATE'te durma nedeni ve adım sayısı, iki satırda
16 yazmaç ve değişen bellek hücreleri var. `--start` tam olarak 2 onaltılık basamak bekliyor;
yanlış seçenekte kullanım bilgisi yazdırılıyor.

### Tasarım kararı: değişen hücreleri nasıl buluyoruz?

FINAL STATE "değeri değişen her bellek hücresini" istiyor. İki yol vardı: her yazmada adresi bir
listeye eklemek ya da yükleme bittiği anda belleğin bir kopyasını alıp sonunda karşılaştırmak.
İkincisini seçtim (`mark_loaded()` ve `changed()`), çünkü "değeri değişen" sorusunun doğrudan
cevabı bu:

- Bir hücreye zaten içindeki değer yazılırsa değişmiş sayılmıyor.
- Bir hücre değiştirilip sonra eski değerine döndürülürse de değişmiş sayılmıyor.
- Kopya yüklemeden **sonra** alındığı için programın kendi baytları değişmiş görünmüyor; ama
  program kendi komutunun üzerine yazarsa (kendini değiştiren kod) o hücre listede çıkıyor.

Ayrıca bu yöntem, yazmanın nereden geldiğine bakmıyor: 3, E ya da ileride eklenecek başka bir
komut belleğe yazsa da hiçbir ek kod gerekmiyor. Sonuç adres sırasıyla yazılıyor:
`Changed memory: [A0]=48 [A1]=49 [A2]=21`.

### Karşılaştığım sorunlar ve çözümler

- **Çıktı biçimi baştan belli değildi.** İlk sürümde OUTPUT, FINAL STATE ve hata mesajlarını tahminle
  yazmıştım. Efe videodan kesin biçimi README'ye çıkarınca girintileri (2 boşluk), `after N steps`
  ifadesini, `Changed memory:` başlığını ve `LOAD ERRORS:` biçimini birebir ona uydurdum. Hata
  mesajında tırnak içinde açıklaması atılmış satırın yazılması gerekiyordu; bunu da ekledim.
- **"Eksi sıfır" yazdırma.** `80` baytı kayan nokta olarak `1 000 0000`, yani −0. Python bunu
  `-0.0` diye yazıyor. Videoda ya da kitapta −0 diye bir çıktı olmadığı için `0.0` yazdırıyorum.
  Bu durumu ilk birim testimi yanlış yazınca fark ettim: `80`'in −0.5 olacağını sanmıştım, mantisi
  0 olduğu için değeri 0.
- **Görünmeyen karakterler.** F'nin X=2 modunda `0A` gibi yazdırılamayan bir bayt çıktıyı bozabilirdi.
  32–126 arası normal karakter olarak, geri kalanı `\x0A` biçiminde yazdırılıyor.
- **CPU'ya bağlanma.** Taha'nın CPU'su hazır olmadan önce kendi komutlarımı deneyebilmek için
  `vole.py`'de CPU'yu saran geçici bir sınıf yazmıştım. Taha `memory.execute_a`'yı `cpu.py`'ye
  bağlayınca bu sınıfı kaldırdım; böylece her komut yalnızca bir yerde yazılı.
- **Hiç çökmeme.** Laboratuvar oturumunda görülmemiş programlar verilecek ve çöken program puan
  almıyor. Yükleyiciyi rastgele üretilmiş 3.000 dosyayla (bozuk satırlar, garip karakterler,
  rastgele makine kodu, `--trace` ve `--start` ile) denedim; hiçbirinde çökme olmadı. Son güvenlik
  ağı olarak `vole.py` beklenmeyen bir Python hatasını da yakalayıp mesaj olarak yazıyor.

### Testler

- `tests/test_memory.py`: 22 kontrol. 2 ve 4 basamaklı değerler, küçük harf, tüm hatalı satırların
  listelenmesi, FF'ye sığmayan komut, çakışan adres, olmayan dosya, değişen hücreler, 1, 2, 3, D, E
  işlem kodları ve F'nin dört biçimi.
- `berke_dolayli_kopyalama.txt`: 80'deki `"HI!"` metnini (00 ile biter) D ve E ile A0'a kopyalıyor,
  her harfi ASCII olarak yazdırıyor. `H I ! A3 73` yazdırıp 31 adımda `HALT at PC=1C` ile duruyor;
  değişen hücreler `[A0]=48 [A1]=49 [A2]=21`.
- `berke_cikti_modlari.txt`: `FF`'yi onaltılık ve işaretli onluk (`FF`, `-1`), `41`'i karakter (`A`), `6A` ve `EA`'yı
  kayan nokta (`2.5`, `-2.5`) olarak yazdırıyor. Sonra 3 komutuyla ileriki bir komutun ilk baytına
  `C0` yazıyor; o komut HALT'a dönüşüyor ve program 14 adımda `HALT at PC=1A` ile duruyor.

Adım sayılarını ve yazmaç değerlerini önce elle hesapladım (ilk program: 4 hazırlık adımı +
3 harf × 7 adım + sonlandırıcıda 2 adım + 4 bitiş adımı = 31), sonra simülatörün çıktısıyla
karşılaştırdım. Kod ve testlerin yazımında Claude'dan yararlandım (DIR formunda beyan edilecek).
