# vole-simulator

BIL101 Bilgisayar Mühendisliğine Giriş dönem projesi: Brookshear Ek C makine dili için Vole makinesi simülatörü (D, E ve F komutları dahil).

## Çalıştırma

`python vole.py program.txt [--trace] [--start XY]`

## Dosyalar ve sahipleri

| Dosya | Sahibi | İçerik |
|---|---|---|
| memory.py | Rol A | Bellek, yükleyici, dosya okuma, hata mesajları; 1, 2, 3, D, E, F |
| vole.py | Rol A | Komut satırı, --start, son durum çıktısı |
| cpu.py | Rol B | Yazmaçlar, getir-çöz-yürüt döngüsü, ters çevirici, izleme; 4, 5, 7, 8, 9, A, B, C |
| float8.py | Rol C | 8 bitlik kayan nokta; 6 |
| tests/ | Rol C (herkes 2 test yazar) | Test programları, elle hesaplanmış beklenen çıktılar, test çalıştırıcı |

## Ekip

| Rol | Üye | GitHub |
|---|---|---|
| A · Bellek ve yükleyici | Berke Çoban | berkee0 |
| B · CPU çekirdeği | Taha Aksoy | TahaAksooy |
| C · Kayan nokta ve test | Efe Can Ertürk | efecnnrt |

## Arayüz kararları

### memory.py (Rol A)

- `memory.load_file(path) -> Memory`: dosyayı okur, belleğe yerleştirir. Hatalı satır varsa **tümünü** içeren `memory.LoadError` fırlatır (`e.errors = [(satır_no, mesaj), ...]`); program çalıştırılmaz. Dosya yoksa ya da metin değilse de çökmez.
- `Memory`: `mem[adres]` okur, `mem[adres] = deger` yazar (adres ve değer 8 bite kırpılır). `mem.changed()` yüklemeden sonra değeri değişen hücreleri `[(adres, değer), ...]` olarak verir (FINAL STATE için).
- `memory.execute_a(op, a, c, xy, mem, reg, output) -> str | None`: 1, 2, 3, D, E, F komutlarını yürütür, izleme metnini (etki sütunu) döndürür (`R1=05`, `[80]=0C`, `output: 12`). `None` dönerse komut geçersizdir (örn. `F R04`) ve CPU `INVALID INSTRUCTION` ile durur. `memory.ROLE_A_OPCODES` bu işlem kodlarının kümesidir. `cpu.py`'de bağlantı:

  ```python
  if op in memory.ROLE_A_OPCODES:
      change = memory.execute_a(op, a, c, xy, self.mem, reg, self.output)
      if change is None:
          self.stop("INVALID INSTRUCTION", addr)
          return ""
      return change
  ```
- `F` biçimleri: X=0 `0C`, X=1 `-12`, X=2 `A` (görünmeyen karakter `\x0A`), X=3 `2.5` (`float8.to_float` ile; −0 `0.0` yazılır).
- Yükleme hataları videodaki biçimde: `LOAD ERRORS:` başlığı, `  Line N: <mesaj> '<açıklaması atılmış satır>'`, sonda `K error(s) found. Program not run.` Dosya açılamazsa satır numarası olmadan `  File not found: 'x.txt'`.

### vole.py (Rol A)

- `vole.VoleCPU`, `cpu.CPU`'nun alt sınıfıdır: 1, 2, 3, D, E, F komutlarını `memory.execute_a`'ya yönlendirir, diğer işlem kodlarını `CPU.execute`'a bırakır. Bu yüzden `cpu.py`'nin Rol A komutlarını ayrıca bağlaması gerekmez (bağlarsa da sonuç aynıdır).
- `VoleCPU` ayrıca `float8.FloatOverflowError`'ı yakalayıp `FLOAT OVERFLOW` ile durdurur (cpu.py `OverflowError` yakalıyorsa da çalışsın diye).
- `VoleCPU(mem, start=XY)` oluşturur, `run()` çağırır; sonra `cpu.output`, `cpu.trace`, `cpu.reg`, `cpu.step_count`, `cpu.stop_message()` kullanılır.
- `TRACE:` başlığını ve `  STEP PC IR    INSTRUCTION            EFFECT` sütun başlığını vole.py basar; adım satırlarını `cpu.trace`'ten olduğu gibi yazar (biçim: `f"{adim:6d} {pc:02X} {ir:04X}  {komut:<23}{etki}"`, cpu.py üretir).

### float8.py (Rol C)

- `float8.add(a, b) -> int`: iki baytı 8 bitlik kayan nokta olarak toplar, sonuç baytını döndürür (6 işlem kodu). Normalleştirir ve keser, yuvarlamaz; üs -4'ün altına düşerse `0x00` döner.
- Üs 3'ü aşarsa `float8.FloatOverflowError` fırlatır. `cpu.py` bunu yakalayıp `FLOAT OVERFLOW` ile durur:

  ```python
  try:
      reg[r] = float8.add(reg[s], reg[t])
  except float8.FloatOverflowError:
      ...  # FLOAT OVERFLOW at PC=XY ile dur
  ```
- `float8.to_float(byte) -> float`: yalnızca `F R03` (X=3) çıktısında değeri yazdırmak için.
- `float8.decode(byte)` / `float8.encode(sign, exp, mant)` / `float8.to_bits(byte)`: alanları ayırma, paketleme ve izleme için `0 110 1010` biçimi.

## Çıktı biçimi (videodan, birebir)

Kaynak: `Vole_Expected_Output.mp4`. Üç örnek program ve videodaki çıktıları
`tests/programs/sample*.txt` ve `tests/expected/sample*` dosyalarında.
`python tests/run_tests.py` bunlarla karşılaştırır. Renk (ANSI) kullanmayın, düz metin.

```
OUTPUT:
  12
TRACE:
  STEP PC IR    INSTRUCTION            EFFECT
     1 00 2005  LOAD R0 <- 05          R0=05
     2 02 2107  LOAD R1 <- 07          R1=07
     3 04 5201  ADD R2 <- R0 + R1      R2=0C
     4 06 3280  STORE [80] <- R2       [80]=0C
     5 08 F201  OUT R2 as signed       output: 12
     6 0A C000  HALT
FINAL STATE:
  HALT at PC=0A after 6 steps
  R0=05 R1=07 R2=0C R3=00 R4=00 R5=00 R6=00 R7=00
  R8=00 R9=00 RA=00 RB=00 RC=00 RD=00 RE=00 RF=00
  Changed memory: [80]=0C
```

- **OUTPUT:** her F çıktısı ayrı satırda, 2 boşluk girintili. X=0 `5C`, X=1 `-10`, X=2 `H`, X=3 `1.5`.
- **TRACE:** (yalnızca `--trace` ile) başlık satırı aynen yukarıdaki gibi. Adım satırı:
  `f"{adim:6d} {pc:02X} {ir:04X}  {komut:<23}{etki}"`. Etkisi olmayan satırın (HALT) sonunda boşluk kalmaz.
- **Ters çevirici (videoda görünenler):** `LOAD R0 <- 05` (2), `ADD R2 <- R0 + R1` (5),
  `STORE [80] <- R2` (3), `OUT R2 as signed` (F, X=1), `HALT` (C).
- **Etki:** yazmaç `R2=0C`, bellek `[80]=0C`, çıktı `output: 12`.
- **FINAL STATE:** `<neden> at PC=XY after N steps` (HALT da bir adım sayılır), 8'erli iki satır yazmaç,
  `Changed memory: [80]=0C` ya da `Changed memory: none`.
- **Hatalı dosya:** program çalışmaz, çıktı şu:
  ```
  LOAD ERRORS:
    Line 4: invalid hex value '04: 52G1'
    Line 5: missing ':' in '06 3280'
  2 error(s) found. Program not run.
  ```
  Satır numarası dosyadaki gerçek satırdır (yorum satırları da sayılır); tırnak içinde yorumu atılmış satır yazılır.

**Videoda görünmeyen, ekip kararı (öneri, testler buna göre yazıldı):**
- Birden çok değişen hücre: `Changed memory: [80]=6A [81]=E9` (artan adres, boşlukla).
- Hiç F çıktısı yoksa `OUTPUT:` başlığı yine yazılır, altı boş kalır.
- Diğer durmalar: `FLOAT OVERFLOW at PC=16 after 12 steps`, `INVALID INSTRUCTION at PC=XY after N steps`,
  `STEP LIMIT REACHED at PC=XY after 1000 steps` (taşan/geçersiz komut da adım sayılır).
- Videoda olmayan komutların ters çevirici yazımı: `LOAD R1 <- [80]` (1), `MOVE R2 <- R1` (4),
  `ADDF R3 <- R1 + R2` (6), `OR R1 <- R2 | R3`, `AND R1 <- R2 & R3`, `XOR R1 <- R2 ^ R3` (7, 8, 9), `ROR R1, 3` (A),
  `JUMP 10 if R1=R0` / `JUMP 10` (B), `LOAD R1 <- [R2]` (D), `STORE [R2] <- R1` (E),
  F'de `OUT R2 as hex` / `signed` / `char` / `float`.
- ADD (5) taşması etki sütununda bildirilir, program durmaz: `R3=80 OVERFLOW`.
- B'de atlama olmazsa etki `no jump`, olursa `PC=XY`; geçersiz komutun ters çevirisi `INVALID`.

## Çalışma kuralları

1. Herkes kendi dosyasını yalnızca kendi hesabından commit'ler.
2. Her gün en az bir küçük commit; commit mesajı ne yapıldığını söyler.
3. Testlerin beklenen çıktıları elle hesaplanır.
4. Katkı günlüğü her gün güncellenir.
