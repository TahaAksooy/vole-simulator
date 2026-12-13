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
- `memory.execute_a(op, a, c, xy, mem, reg, output) -> str | None`: 1, 2, 3, D, E, F komutlarını yürütür, izleme metnini döndürür (`R1=05`, `[80]=0C`, `output 12`). `None` dönerse komut geçersizdir (örn. `F R04`) ve CPU `INVALID INSTRUCTION` ile durur. `memory.ROLE_A_OPCODES` bu işlem kodlarının kümesidir. `cpu.py`'de bağlantı:

  ```python
  if op in memory.ROLE_A_OPCODES:
      change = memory.execute_a(op, a, c, xy, self.mem, reg, self.output)
      if change is None:
          self.stop("INVALID INSTRUCTION", addr)
          return ""
      return change
  ```
- `F` biçimleri: X=0 `0C`, X=1 `-12`, X=2 `A` (görünmeyen karakter `\x0A`), X=3 `2.5` (`float8.to_float` ile).

### vole.py (Rol A)

- `vole.VoleCPU`, `cpu.CPU`'nun alt sınıfıdır: 1, 2, 3, D, E, F komutlarını `memory.execute_a`'ya yönlendirir, diğer işlem kodlarını `CPU.execute`'a bırakır. Bu yüzden `cpu.py`'nin Rol A komutlarını ayrıca bağlaması gerekmez (bağlarsa da sonuç aynıdır).
- `VoleCPU(mem, start=XY)` oluşturur, `run()` çağırır; sonra `cpu.output`, `cpu.trace`, `cpu.reg`, `cpu.stop_message()` kullanılır.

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

## Çalışma kuralları

1. Herkes kendi dosyasını yalnızca kendi hesabından commit'ler.
2. Her gün en az bir küçük commit; commit mesajı ne yapıldığını söyler.
3. Testlerin beklenen çıktıları elle hesaplanır.
4. Katkı günlüğü her gün güncellenir.
