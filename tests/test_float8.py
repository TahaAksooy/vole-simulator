"""
test_float8.py — float8.py için birim testleri (Rol C · Efe Can Ertürk)
Çalıştırma (depo kök klasöründen):  python tests/test_float8.py

vole.py ve memory.py olmadan çalışır; sadece float8 modülünü dener.
"""
import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import float8
from float8 import add, decode, encode, to_float, FloatOverflowError


failures = 0


def check(name, condition):
    global failures
    print(("OK   " if condition else "FAIL ") + name)
    if not condition:
        failures += 1


def overflows(a, b):
    try:
        add(a, b)
        return False
    except FloatOverflowError:
        return True


# --- 1. Çözme / kodlama ---------------------------------------------------

check("decode(6A) = (0, 2, 10)  -> 2.5", decode(0x6A) == (0, 2, 10))
check("decode(EA) = (1, 2, 10)  -> -2.5", decode(0xEA) == (1, 2, 10))
check("decode(08) = (0, -4, 8)  -> en küçük üs", decode(0x08) == (0, -4, 8))
check("encode(0, 2, 10) = 6A", encode(0, 2, 10) == 0x6A)
check("256 baytın hepsi: encode(decode(b)) == b",
      all(encode(*decode(b)) == b for b in range(256)))

# --- 2. Değer (yalnızca F R03 yazdırma için) ------------------------------

check("to_float(6A) = 2.5", to_float(0x6A) == 2.5)
check("to_float(28) = 0.125", to_float(0x28) == 0.125)
check("to_float(EA) = -2.5", to_float(0xEA) == -2.5)
check("to_float(7F) = 7.5 (en büyük)", to_float(0x7F) == 7.5)
check("to_float(00) = 0", to_float(0x00) == 0)

# --- 3. Toplama: normal durumlar -------------------------------------------

check("0.5 + 0.5 = 1.0  (48 + 48 = 58)", add(0x48, 0x48) == 0x58)
check("1.0 + 0.5 = 1.5  (58 + 48 = 5C)", add(0x58, 0x48) == 0x5C)
check("2.5 + 0 = 2.5    (6A + 00 = 6A)", add(0x6A, 0x00) == 0x6A)

# --- 4. Kesme (yuvarlama YOK) ----------------------------------------------

check("Kitap örneği: 2½ + ⅛ = 2½  (6A + 28 = 6A)", add(0x6A, 0x28) == 0x6A)
check("⅛ + -2½ = -2.375 -> kesilir -2.25  (28 + EA = E9)",
      add(0x28, 0xEA) == 0xE9)
check("7.5 + 0.25 = 7.75 -> kesilir 7.5 (7F + 38 = 7F)", add(0x7F, 0x38) == 0x7F)

# --- 5. İşaretler ve sıfır --------------------------------------------------

check("2.5 + -2.5 = 0  (6A + EA = 00)", add(0x6A, 0xEA) == 0x00)
check("-0 + -0 = 00 (sonuç her zaman 00000000)", add(0x80, 0x80) == 0x00)
check("-1.0 + -0.5 = -1.5  (D8 + C8 = DC)", add(0xD8, 0xC8) == 0xDC)

# --- 6. Alttan taşma (üs < -4 -> 0) -----------------------------------------

check("1/32 + -9/256 = -1/256 -> 00  (08 + 89)", add(0x08, 0x89) == 0x00)
check("1/32 + 1/32 = 1/16  (08 + 08 = 18)", add(0x08, 0x08) == 0x18)
check("Normalleştirilmemiş girdi: 08 + 01 = 09", add(0x08, 0x01) == 0x09)

# --- 7. Üstten taşma (üs > 3 -> FLOAT OVERFLOW) -----------------------------

check("7.5 + 7.5 -> FLOAT OVERFLOW", overflows(0x7F, 0x7F))
check("4.0 + 4.0 -> FLOAT OVERFLOW", overflows(0x78, 0x78))
check("-7.5 + -7.5 -> FLOAT OVERFLOW", overflows(0xFF, 0xFF))
check("7.5 + 0.5 = 8 -> FLOAT OVERFLOW", overflows(0x7F, 0x48))
check("7.5 + 0 taşmaz (sınır)", not overflows(0x7F, 0x00))
check("7.5 + -7.5 taşmaz", not overflows(0x7F, 0xFF))

# --- 8. Tüm 65.536 çift: bağımsız bir yöntemle karşılaştırma ---------------
# Referans: Python'un kesirli sayılarıyla (Fraction) tam toplam, sonra
# kitaptaki kurala göre normalleştir ve kes. float8.add() ise sadece tam sayı
# ve bit işlemleri kullanır; iki yöntem her çift için aynı sonucu vermeli.

def value(b):
    s, e, m = decode(b)
    v = Fraction(m, 16) * Fraction(2) ** e
    return -v if s else v


def reference_add(a, b):
    x = value(a) + value(b)
    if x == 0:
        return 0x00
    sign = 1 if x < 0 else 0
    x = abs(x)
    e = 0
    while x >= Fraction(2) ** e:          # x < 2^e olana kadar
        e += 1
    while x < Fraction(1, 2) * 2 ** e:    # x >= 2^(e-1) olana kadar
        e -= 1
    if e > 3:
        return "OVERFLOW"
    if e < -4:
        return 0x00
    m = int(x / Fraction(2) ** e * 16)    # int() keser, yuvarlamaz
    return encode(sign, e, m)


mismatches = 0
symmetric = True
for a in range(256):
    for b in range(256):
        try:
            got = add(a, b)
        except FloatOverflowError:
            got = "OVERFLOW"
        if got != reference_add(a, b):
            mismatches += 1
        if b < a:
            try:
                other = add(b, a)
            except FloatOverflowError:
                other = "OVERFLOW"
            symmetric = symmetric and (other == got)

check("65.536 çiftin hepsi referansla aynı (%d fark)" % mismatches, mismatches == 0)
check("Değişme özelliği: add(a, b) == add(b, a)", symmetric)

print()
print("float8: %s" % ("TÜM TESTLER GEÇTİ" if failures == 0 else "%d TEST KALDI" % failures))
sys.exit(1 if failures else 0)
