# Katkı Günlüğü

Ekibin ortak tablosu. Herkes kendi satırlarını ekler; satırlar tarihe göre sıralıdır.
Süre, o gün o üyenin toplam çalışma süresidir (günün ilk satırında; ↑ = aynı günün devamı).
Commit bağlantıları: `https://github.com/TahaAksooy/vole-simulator/commit/<hash>`

| Tarih | Üye | Yapılan iş | Süre (saat) | Commit |
|---|---|---|---|---|
| 09.12.2026 | Taha (B) | Ekip toplantısı: projenin ne olduğu ve ne yapacağımız | 2 | — |
| 09.12.2026 | Efe (C) | Ekip toplantısı: projenin ne olduğu, rollerin dağılımı (Rol C: kayan nokta ve test) | 2 | — |
| 09.12.2026 | Berke (A) | Ekip toplantısı: projenin ne olduğu, rollerin dağılımı (Rol A: bellek ve yükleyici) | 2 | — |
| 11.12.2026 | Taha (B) | Proje PDF'ini okuma; bölümleri yapay zekâ aracıyla anlama | 2 | — |
| 12.12.2026 | Efe (C) | `float8.py`: çözme/kodlama, 6 işlem kodu toplaması (hizala, topla, normalleştir, kes), FLOAT OVERFLOW | 1,5 | [4f45133](https://github.com/TahaAksooy/vole-simulator/commit/4f4513326d719efa18dc75d49daddbef8ace3dd3) |
| 12.12.2026 | Efe (C) | README'ye float8 arayüzü (cpu.py ve F R03 için) | ↑ | [05ac5df](https://github.com/TahaAksooy/vole-simulator/commit/05ac5dff2072e345d76f54dd93e61771a6016917) |
| 12.12.2026 | Taha (B) | Ortak GitHub deposu; README: proje açıklaması, roller, çalışma kuralları; nereden başlanacağı (Efe ile) | 2 | [4fcf216](https://github.com/TahaAksooy/vole-simulator/commit/4fcf2165caea1540ac5be1d390ae35c3a8a5cb8d), [605b561](https://github.com/TahaAksooy/vole-simulator/commit/605b561893aee59cee5123835903ea0abd803e69), [a5024a4](https://github.com/TahaAksooy/vole-simulator/commit/a5024a4d270dc40a8ac1ca6db29af6c490f30d15) |
| 12.12.2026 | Berke (A) | Proje PDF'ini okuma, Rol A'nın kapsamını çıkarma; ekiple rol dağılımı konuşması | 3 | — |
| 13.12.2026 | Efe (C) | `test_float8.py`: birim testleri, 65.536 toplamanın hepsi referansla | 1 | [7e3b9fd](https://github.com/TahaAksooy/vole-simulator/commit/7e3b9fd8c52676a936bf4d283264935fd7c2128c) |
| 13.12.2026 | Efe (C) | Test programları `float_basic.txt`, `float_edges.txt` | ↑ | [908a960](https://github.com/TahaAksooy/vole-simulator/commit/908a960a261b827260f807e8f4f7fefb996a0abe) |
| 13.12.2026 | Efe (C) | Otomatik test çalıştırıcı `run_tests.py` ve test rehberi | ↑ | [ddcc09c](https://github.com/TahaAksooy/vole-simulator/commit/ddcc09c87607d22acc8e9297e74543ebbfd75839) |
| 13.12.2026 | Taha (B) | Günlük rapor klasörleri ve raporlarım | 3 | [247f83d](https://github.com/TahaAksooy/vole-simulator/commit/247f83d7809c44d380bc1a311cca3e0c2bef15b1), [9d344dd](https://github.com/TahaAksooy/vole-simulator/commit/9d344dd3dca5b1d92aeba2f68231ad67f1b25143) |
| 13.12.2026 | Taha (B) | `cpu.py` 1. kısım: yazmaçlar, PC/IR, getir-çöz-yürüt, JUMP, HALT, adım sınırı; `test_cpu.py` | ↑ | [f1228d6](https://github.com/TahaAksooy/vole-simulator/commit/f1228d6f715d32056bd79fd1cda901e914cd5a8a), [31441b6](https://github.com/TahaAksooy/vole-simulator/commit/31441b67d2d0c5ad08f476666a2b0361a9021856) |
| 13.12.2026 | Berke (A) | Ders kitabı Ek C çalışması (komut biçimi, LOAD/STORE, D/E); ekiple bellek arayüzü (`mem[adres]`) konuşması | 3 | — |
| 14.12.2026 | Efe (C) | Videodan kesin çıktı biçimi (README), 3 örnek program ve beklenen çıktıları, float testlerinin beklenen çıktıları | 1,75 | [c01f401](https://github.com/TahaAksooy/vole-simulator/commit/c01f40129ea5a06334ea5a379cb3d9656b7cc39f), [9e43fba](https://github.com/TahaAksooy/vole-simulator/commit/9e43fba687d0c6081eb38f377322a0a7349c54a7), [84491a0](https://github.com/TahaAksooy/vole-simulator/commit/84491a0812627ea869293ff56b57ee354cfb6636) |
| 14.12.2026 | Efe (C) | Yorumların sadeleştirilmesi; float testleri için `--trace` beklenen çıktıları | ↑ | [47d241f](https://github.com/TahaAksooy/vole-simulator/commit/47d241f3b8956b4f42b5a0c1b39de1d795a1d94b), [13da3b4](https://github.com/TahaAksooy/vole-simulator/commit/13da3b476b1c921e57a7d699dd6a2d0eb0d9a813) |
| 14.12.2026 | Efe (C) | Ekip test raporu (`tests/TEST_RAPORU.md`), tüm beklenen çıktıların bağımsız doğrulanması | ↑ | [28c9758](https://github.com/TahaAksooy/vole-simulator/commit/28c97587b127ae4dc5fbb9eb7716609d81e2c085), [c3cb27b](https://github.com/TahaAksooy/vole-simulator/commit/c3cb27bf6ae70688656888f782aa2c21824e78d4) |
| 14.12.2026 | Efe (C) | Rapor: Rol C bölümü (`rapor/bolum_C_efe.md`) | ↑ | [04956f0](https://github.com/TahaAksooy/vole-simulator/commit/04956f072437f87f58ebacf5c9cd1d1064680fd5) |
| 14.12.2026 | Taha (B) | `cpu.py` 2. kısım: ters çevirici, 4, 5, 7, 8, 9, A, ikiye tümleyen taşma, memory/float8 bağlantısı, videodaki izleme biçimi; CPU testleri | 3 | [5377c28](https://github.com/TahaAksooy/vole-simulator/commit/5377c28368ea33fa9a4fd8c625fcc7ea9caf8a43), [f7ff402](https://github.com/TahaAksooy/vole-simulator/commit/f7ff402ab514a07e73a60e4742849eb5767781fb) |
| 14.12.2026 | Taha (B) | Test programları `taha_dongu_carpma.txt`, `taha_ikiye_tumleyen.txt`; README ekip kararları; rapor: Rol B bölümü | ↑ | [14e6231](https://github.com/TahaAksooy/vole-simulator/commit/14e623145688a678953d2ee29a7f7b7846176f5b), [e5771cf](https://github.com/TahaAksooy/vole-simulator/commit/e5771cfbad6c2054a50732c10551796b7b277257), [e11dc87](https://github.com/TahaAksooy/vole-simulator/commit/e11dc87ca5887903dc7dcf1004cfc8f51a4ee91a) |
| 14.12.2026 | Berke (A) | `memory.py`: 256 hücreli bellek, dosya okuma, satır numaralı hata listesi; 1, 2, 3, D, E, F işlem kodları | 3 | [572679e](https://github.com/TahaAksooy/vole-simulator/commit/572679e23fa05e81230e24effa46e966364d9be8) |
| 14.12.2026 | Berke (A) | `vole.py`: komut satırı (`--trace`, `--start`), OUTPUT / TRACE / FINAL STATE; CPU'ya geçici bağlantı (VoleCPU) | ↑ | [a4d4654](https://github.com/TahaAksooy/vole-simulator/commit/a4d4654ec8457e971441e24e0e43cccf475f52f0), [7adf690](https://github.com/TahaAksooy/vole-simulator/commit/7adf6909ecf5f8971014c5bb94cb51a41b0089a6) |
| 14.12.2026 | Berke (A) | Test programları `berke_dolayli_kopyalama.txt`, `berke_cikti_modlari.txt`; `test_memory.py` birim testleri | ↑ | [c753d53](https://github.com/TahaAksooy/vole-simulator/commit/c753d53fedaeff893515fb1217b4b2ed80bf8c4b), [6cfeb21](https://github.com/TahaAksooy/vole-simulator/commit/6cfeb21adba73466d12e228af54e269558b4c85c) |
| 14.12.2026 | Berke (A) | Çıktı ve yükleme hatalarının videodaki biçime uyarlanması | ↑ | [48778fb](https://github.com/TahaAksooy/vole-simulator/commit/48778fba2964e80f8db48f8d5bba29834b244f7b), [d1634b8](https://github.com/TahaAksooy/vole-simulator/commit/d1634b8cd01b6992d0247d0bca2fe69feb7823b8) |
| 14.12.2026 | Berke (A) | README: `memory.py` ve `vole.py` arayüzü (Arayüz kararları); günlük rapor | ↑ | [7b8c910](https://github.com/TahaAksooy/vole-simulator/commit/7b8c91026225d8063118db3311d29048c1a8391c), [32b16dc](https://github.com/TahaAksooy/vole-simulator/commit/32b16dcea43ae346a5f41fcd8551a114cf099960) |
| 15.12.2026 | Berke (A) | VoleCPU kaldırıldı (cpu.py Rol A komutlarını kendisi çağırıyor); 3.000 rastgele dosyayla çökme testi | 2,5 | [d37efd0](https://github.com/TahaAksooy/vole-simulator/commit/d37efd08e4e810bc5807c5ee8b510081b1ad15e0) |
| 15.12.2026 | Berke (A) | Rapor: Rol A bölümü (`rapor/bolum_A_berke.md`) | ↑ | [32a44c1](https://github.com/TahaAksooy/vole-simulator/commit/32a44c1ecb4f15a7f0c724f58cf381fbd3ca6608) |
| 15.12.2026 | Berke (A) | Katkı günlüğüne satırlarım ve 15 Aralık günlük raporu | ↑ | bu commit |
| 15.12.2026 | Taha (B) | Sistemi test etme; simülatörün mantığını kavrama (sözlü kontrol ve kâğıt üzerinde izleme hazırlığı) | 1 | — |
| 16.12.2026 | Taha (B) | Ekip videosu çekimi | 1 | — |
| 16.12.2026 | Taha (B) | Üç rapor bölümünün tek raporda birleştirilmesi (`rapor/RAPOR.md` ve PDF) | ↑ | [fd8e37b](https://github.com/TahaAksooy/vole-simulator/commit/fd8e37bb33567736ec4485938081878711c54ab6), [f91fbb3](https://github.com/TahaAksooy/vole-simulator/commit/f91fbb35aa323cdfe058347f10c6237bf7ac92cf) |

**Efe toplam:** 4 gün (9, 12, 13, 14 Aralık), toplam 6 saat 15 dakika.

**Taha toplam:** 7 gün (9, 11, 12, 13, 14, 15, 16 Aralık), toplam 14 saat.

**Berke toplam:** 5 gün (9, 12, 13, 14, 15 Aralık), toplam 13 saat 30 dakika.
