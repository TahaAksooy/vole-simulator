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

Doldurulacak: bellek okuma/yazma fonksiyonlarının adları, değişen hücrelerin takibi, float8 toplama fonksiyonu ve FLOAT OVERFLOW'un nasıl bildirileceği.

## Çalışma kuralları

1. Herkes kendi dosyasını yalnızca kendi hesabından commit'ler.
2. Her gün en az bir küçük commit; commit mesajı ne yapıldığını söyler.
3. Testlerin beklenen çıktıları elle hesaplanır.
4. Katkı günlüğü her gün güncellenir.
