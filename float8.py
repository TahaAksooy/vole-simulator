"""
float8.py — Vole makinesi için 8 bitlik kayan nokta (Brookshear, Bölüm 1.7)

Bayt düzeni:   S EEE MMMM
    S    : işaret biti (0 = pozitif, 1 = negatif)
    EEE  : üs, 4-fazlalık (excess-4) gösterim  -> 000 = -4 ... 111 = +3
    MMMM : mantis, taban noktası solunda       -> .MMMM

    değer = (-1)^S  *  (MMMM / 16)  *  2^(EEE - 4)

Kurallar (proje dokümanı, kesin kural 6):
    - Sonuçlar normalleştirilir ve KESİLİR, asla yuvarlanmaz.
    - Sıfır 00000000'dır.
    - Üs 3'ten büyük olursa  -> FloatOverflowError (CPU "FLOAT OVERFLOW" ile durur)
    - Üs -4'ten küçük olursa -> sonuç 0

Teknik kısıt: toplama Python float KULLANMADAN, sadece tam sayı ve bit
işlemleriyle yapılır. float yalnızca to_float() içinde, F komutunun X=3
modunda değeri yazdırmak için kullanılır.
"""

# --- Sabitler -------------------------------------------------------------

EXCESS = 4          # üs için fazlalık (bias)
MIN_EXP = -4        # 000
MAX_EXP = 3         # 111

# Toplama sırasında her iki sayıyı da ortak bir ölçekte tam sayıya çeviririz.
# En küçük bit ağırlığı: mantisin son biti (1/16) * en küçük üs (2^-4) = 2^-8.
# Yani her değeri 2^8 = 256 ile çarpılmış bir tam sayı olarak tutarsak
# hizalama sırasında HİÇ bit kaybolmaz.
SCALE_SHIFT = 8


class FloatOverflowError(Exception):
    """Sonucun üssü 3'ü aştığında fırlatılır. CPU bunu yakalayıp
    'FLOAT OVERFLOW' mesajıyla programı durdurur."""
    pass


# --- Çözme ve kodlama -----------------------------------------------------

def decode(byte):
    """Bir baytı alanlarına ayırır.
    Dönüş: (sign, exponent, mantissa)
        sign     : 0 veya 1
        exponent : -4 ... +3 (gerçek üs, fazlalık çıkarılmış)
        mantissa : 0 ... 15  (4 bitlik tam sayı, .MMMM'nin bitleri)
    """
    byte &= 0xFF
    sign = (byte >> 7) & 0b1
    exponent = ((byte >> 4) & 0b111) - EXCESS
    mantissa = byte & 0b1111
    return sign, exponent, mantissa


def encode(sign, exponent, mantissa):
    """Üç alanı tek bir bayta paketler. decode()'un tersidir."""
    if not (MIN_EXP <= exponent <= MAX_EXP):
        raise ValueError("üs -4 ile 3 arasında olmalı: %d" % exponent)
    if not (0 <= mantissa <= 15):
        raise ValueError("mantis 0 ile 15 arasında olmalı: %d" % mantissa)
    return ((sign & 1) << 7) | ((exponent + EXCESS) << 4) | mantissa


# --- Yardımcılar ----------------------------------------------------------

def _to_scaled(byte):
    """Baytı, 256 ile çarpılmış İŞARETLİ bir tam sayıya çevirir (HİZALAMA).

    mantis * 2^üs / 16 * 256  =  mantis << (üs + 4)

    Üs en az -4 olduğu için kaydırma miktarı her zaman >= 0'dır, bit kaybı yok.
    Örnek: 6A = 0 110 1010 -> üs 2, mantis 10 -> 10 << 6 = 640 (= 2.5 * 256)
    """
    sign, exponent, mantissa = decode(byte)
    magnitude = mantissa << (exponent + EXCESS)
    return -magnitude if sign else magnitude


def _from_scaled(value):
    """256 ile ölçeklenmiş işaretli tam sayıyı bayta çevirir.
    Burada NORMALLEŞTİRME ve KESME yapılır.
    """
    if value == 0:
        return 0x00                         # sıfır her zaman 00000000

    sign = 1 if value < 0 else 0
    magnitude = -value if sign else value

    # Normalleştirme: en soldaki 1 bitinin konumunu bul.
    # magnitude'un en yüksek biti (length-1). bitte, ağırlığı 2^(length-1-8).
    # Normal biçim .1xxx * 2^e'de en yüksek bitin ağırlığı 2^(e-1).
    # Eşitlersek:  e = length - 8
    length = magnitude.bit_length()
    exponent = length - SCALE_SHIFT

    # Mantis = en yüksek 4 bit. Fazla bitler sağdan ATILIR (kesme, yuvarlama yok).
    if length >= 4:
        mantissa = magnitude >> (length - 4)
    else:
        mantissa = magnitude << (4 - length)

    if exponent > MAX_EXP:
        raise FloatOverflowError("üs %d > 3" % exponent)
    if exponent < MIN_EXP:
        return 0x00                         # çok küçük -> 0

    return encode(sign, exponent, mantissa)


# --- 6 işlem kodunun kullandığı fonksiyon ---------------------------------

def add(a, b):
    """İki 8 bitlik kayan nokta baytını toplar, sonucu bayt olarak döndürür.

    Adımlar:
      1. Çöz + hizala : her iki sayı ortak ölçekte (x256) işaretli tam sayıya
      2. Topla        : işaretli tam sayı toplaması (zıt işaret = çıkarma)
      3. Normalleştir : en soldaki 1'i mantisin başına getir, üssü hesapla
      4. Kes          : 4 bite sığmayan bitleri at

    Taşmada FloatOverflowError fırlatır.

    Örnek (ders kitabı): 2½ + ⅛ = 6A + 28 -> 6A (2.625 değil 2.5, kesme)
    """
    return _from_scaled(_to_scaled(a) + _to_scaled(b))


# --- F komutu (X=3) için ---------------------------------------------------

def to_float(byte):
    """Baytın gerçek değerini Python float olarak döndürür.
    SADECE yazdırma için (F R03). Hesaplamada kullanılmaz."""
    sign, exponent, mantissa = decode(byte)
    value = (mantissa / 16) * (2 ** exponent)
    return -value if sign else value


def to_bits(byte):
    """İzleme/hata ayıklama için: 6A -> '0 110 1010'"""
    b = format(byte & 0xFF, "08b")
    return "%s %s %s" % (b[0], b[1:4], b[4:])


# --- Hızlı kendi kendine kontrol: python float8.py ------------------------

if __name__ == "__main__":
    examples = [
        (0x6A, 0x28, "2.5 + 0.125 -> 2.5 (kesme)"),
        (0x48, 0x48, "0.5 + 0.5 -> 1.0"),
        (0x6A, 0xEA, "2.5 + -2.5 -> 0"),
        (0x7F, 0x7F, "7.5 + 7.5 -> FLOAT OVERFLOW"),
        (0x08, 0x88, "küçük - küçük -> 0"),
    ]
    for a, b, note in examples:
        try:
            r = add(a, b)
            print("%02X + %02X = %02X  (%s = %g)   %s"
                  % (a, b, r, to_bits(r), to_float(r), note))
        except FloatOverflowError:
            print("%02X + %02X = FLOAT OVERFLOW   %s" % (a, b, note))
