# float8.py - 8 bitlik kayan nokta (kitap Bolum 1.7)
# Efe - Rol C
#
# Bayt: S EEE MMMM
#   S    = isaret (1 ise negatif)
#   EEE  = us, excess-4 (000 = -4, 111 = +3)
#   MMMM = mantis, nokta solunda yani .MMMM
#
# deger = mantis/16 * 2^us
#
# Kurallar: sonuc normallestirilip kesilir (yuvarlama yok), sifir = 00,
# us 3'u gecerse FLOAT OVERFLOW, -4'un altina inerse sonuc 0.
# Toplamada float kullanmak yasak, sadece int ve bit islemleri.

EXCESS = 4
MIN_EXP = -4
MAX_EXP = 3

# Toplarken iki sayiyi da 256 ile carpilmis int'e ceviriyorum.
# En kucuk bit 1/16 * 2^-4 = 1/256 oldugu icin boyle hic bit kaybolmuyor,
# kesme sadece en sonda bir kere oluyor.
SCALE_SHIFT = 8


class FloatOverflowError(Exception):
    # cpu.py bunu yakalayip FLOAT OVERFLOW ile durduruyor
    pass


def decode(byte):
    """Bayti (isaret, us, mantis) olarak ayirir. Us -4..3 arasi gercek deger."""
    byte &= 0xFF
    sign = (byte >> 7) & 0b1
    exponent = ((byte >> 4) & 0b111) - EXCESS
    mantissa = byte & 0b1111
    return sign, exponent, mantissa


def encode(sign, exponent, mantissa):
    """decode'un tersi, 3 parcayi tek bayta koyar."""
    if not (MIN_EXP <= exponent <= MAX_EXP):
        raise ValueError("us -4 ile 3 arasinda olmali: %d" % exponent)
    if not (0 <= mantissa <= 15):
        raise ValueError("mantis 0 ile 15 arasinda olmali: %d" % mantissa)
    return ((sign & 1) << 7) | ((exponent + EXCESS) << 4) | mantissa


def _to_scaled(byte):
    # hizalama kismi: mantis << (us + 4)  ==  deger * 256
    # ornek: 6A -> us 2, mantis 10 -> 10 << 6 = 640 = 2.5 * 256
    # us en az -4 oldugu icin kaydirma hep >= 0
    sign, exponent, mantissa = decode(byte)
    magnitude = mantissa << (exponent + EXCESS)
    return -magnitude if sign else magnitude


def _from_scaled(value):
    # normallestirme + kesme burada
    if value == 0:
        return 0x00

    sign = 1 if value < 0 else 0
    magnitude = -value if sign else value

    # en soldaki 1'in yeri usu veriyor: us = bit sayisi - 8
    length = magnitude.bit_length()
    exponent = length - SCALE_SHIFT

    # ustteki 4 bit mantis, gerisi atiliyor (kesme)
    if length >= 4:
        mantissa = magnitude >> (length - 4)
    else:
        mantissa = magnitude << (4 - length)

    if exponent > MAX_EXP:
        raise FloatOverflowError("us %d > 3" % exponent)
    if exponent < MIN_EXP:
        return 0x00     # cok kucuk, 0 oluyor

    return encode(sign, exponent, mantissa)


def add(a, b):
    """6 islem kodu: iki bayti float olarak toplar, sonuc bayti dondurur.
    hizala -> topla -> normallestir -> kes
    Isaretler farkliysa toplama zaten cikarmaya donusuyor.
    Kitaptaki ornek: 6A + 28 = 6A (2.625 degil 2.5 cunku kesiliyor)"""
    return _from_scaled(_to_scaled(a) + _to_scaled(b))


def to_float(byte):
    """Sadece F R03 yazdirirken kullaniliyor, hesapta degil."""
    sign, exponent, mantissa = decode(byte)
    value = (mantissa / 16) * (2 ** exponent)
    return -value if sign else value


def to_bits(byte):
    """Debug icin: 6A -> '0 110 1010'"""
    b = format(byte & 0xFF, "08b")
    return "%s %s %s" % (b[0], b[1:4], b[4:])


# python float8.py ile hizli deneme
if __name__ == "__main__":
    examples = [
        (0x6A, 0x28, "2.5 + 0.125 -> 2.5 (kesme)"),
        (0x48, 0x48, "0.5 + 0.5 -> 1.0"),
        (0x6A, 0xEA, "2.5 + -2.5 -> 0"),
        (0x7F, 0x7F, "7.5 + 7.5 -> overflow"),
        (0x08, 0x88, "cok kucuk -> 0"),
    ]
    for a, b, note in examples:
        try:
            r = add(a, b)
            print("%02X + %02X = %02X  (%s = %g)   %s"
                  % (a, b, r, to_bits(r), to_float(r), note))
        except FloatOverflowError:
            print("%02X + %02X = FLOAT OVERFLOW   %s" % (a, b, note))
