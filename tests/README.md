# Testler

Tüm testleri çalıştırmak için (depo kök klasöründen):

```
python tests/run_tests.py
```

## Klasör yapısı

| Yer | İçerik |
|---|---|
| `tests/test_*.py` | Birim testleri (modül başına). Çıkış kodu 0 ise geçer. |
| `tests/programs/<ad>.txt` | Vole test programları (üye başına en az 2). |
| `tests/expected/<ad>.out` | `python vole.py tests/programs/<ad>.txt` çıktısının birebir beklenen hâli. |
| `tests/expected/<ad>.trace.out` | İsteğe bağlı: aynı programın `--trace` ile beklenen çıktısı. |

## Yeni test programı eklemek

1. `tests/programs/` altına programı yaz. Başına bir açıklama bloğu koy: ne test ediyor, beklenen yazmaç/bellek değerleri ve durma mesajı.
2. `--start` gibi ek argüman gerekiyorsa açıklama bloğuna `; args: --start 40` satırını ekle.
3. Beklenen çıktıyı hesapla ve `tests/expected/<ad>.out` dosyasına yaz.
4. `python tests/run_tests.py` ile dene.

## Test programları

| Program | Sahibi | Konu |
|---|---|---|
| `sample1_add.txt` | Ders (video) | Toplama ve `--trace`; `.trace.out` videodan birebir |
| `sample2_output.txt` | Ders (video) | Kayan nokta ve F'nin dört modu; videodan birebir |
| `sample3_errors.txt` | Ders (video) | Hatalı dosya, satır numaralı hata mesajları; videodan birebir |
| `float_basic.txt` | Efe (C) | Kayan nokta toplama, kesme (2½ + ⅛ = 2½), işaretler, F R03 |
| `berke_dolayli_kopyalama.txt` | Berke (A) | D/E ile dolaylı kopyalama döngüsü, ASCII çıktı, değişen hücreler |
| `berke_cikti_modlari.txt` | Berke (A) | F'nin dört biçimi, negatif kayan nokta, 3 ile kendini değiştiren kod (HALT'a dönüşen komut) |
| `float_edges.txt` | Efe (C) | Alttan taşma, eksi sıfır, normalleştirilmemiş girdi, FLOAT OVERFLOW |
| `taha_dongu_carpma.txt` | Taha (B) | Döngü ve atlamalar: geriye sayan sayaç, koşullu ve koşulsuz JUMP, tekrarlı toplamayla 6 × 7 |
| `taha_ikiye_tumleyen.txt` | Taha (B) | İkiye tümleyen: 7F + 01 ve 80 + 80 taşması (durmaz), negatif toplama, XOR ile negatif alma; `.trace.out` ile |

Çıktı biçimi için ana README'deki "Çıktı biçimi" bölümüne bakın.
