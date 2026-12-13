"""
test_memory.py — memory.py için hızlı kontroller (Rol A · Berke Çoban).
Çalıştırma (depo kök klasöründen):  python tests/test_memory.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import memory
from memory import LoadError, Memory, execute_a, load_text


def check(name, condition):
    print(("OK   " if condition else "FAIL ") + name)
    assert condition, name


def errors_of(text):
    try:
        load_text(text)
    except LoadError as e:
        return e.errors
    return []


# --- Yükleyici -------------------------------------------------------------
mem = load_text("; açıklama\n\n00: 2005 ; R0 <- 05\n80: 7F\n")
check("4 basamak iki hücre doldurur", mem[0x00] == 0x20 and mem[0x01] == 0x05)
check("2 basamak tek hücre doldurur", mem[0x80] == 0x7F)
check("küçük harf onaltılık kabul", load_text("10: c0ff")[0x11] == 0xFF)

errs = errors_of("00: 2005\n02 2107\n04: XYZW\n06: 123\nG0: C000\n08: C000\n")
check("tüm hatalı satırlar listelenir", [n for n, _ in errs] == [2, 3, 4, 5])
check("FF'ye 4 basamak sığmaz", [n for n, _ in errors_of("FF: C000")] == [1])
check("çakışan adres hatası", [n for n, _ in errors_of("00: 2005\n01: 33")] == [2])
check("eksik değer hatası", [n for n, _ in errors_of("00:")] == [1])

try:
    memory.load_file("bu_dosya_yok.txt")
    check("olmayan dosya LoadError", False)
except LoadError as e:
    check("olmayan dosya LoadError", e.errors[0][0] is None)

# --- Değişen hücreler -------------------------------------------------------
mem = load_text("00: C000\n80: 05")
mem[0x80] = 0x05            # aynı değer: değişmiş sayılmaz
mem[0x90] = 0x1FF           # 8 bite kırpılır
check("değişen hücreler", mem.changed() == [(0x90, 0xFF)])

# --- 1, 2, 3, D, E, F -------------------------------------------------------
mem, reg, out = Memory(), [0] * 16, []
mem[0x40] = 0x99
check("1: LOAD bellekten", execute_a(0x1, 1, 0, 0x40, mem, reg) == "R1=99" and reg[1] == 0x99)
check("2: LOAD sabit", execute_a(0x2, 2, 0, 0xA0, mem, reg) == "R2=A0" and reg[2] == 0xA0)
check("3: STORE", execute_a(0x3, 1, 0, 0x50, mem, reg) == "[50]=99" and mem[0x50] == 0x99)
check("D: dolaylı LOAD", execute_a(0xD, 3, 0x2, 0, mem, reg) == "R3=00")
reg[4] = 0xFF
check("E: dolaylı STORE", execute_a(0xE, 1, 0x4, 0, mem, reg) == "[FF]=99" and mem[0xFF] == 0x99)

reg[5] = 0x80
for mode, text in [(0, "80"), (1, "-128"), (2, "\\x80"), (3, "0.0")]:
    check(f"F R50{mode} -> {text}", execute_a(0xF, 5, mode, 0, mem, reg, out) == f"output: {text}")
check("F çıktıları sırayla toplanır", out == ["80", "-128", "\\x80", "0.0"])
check("F R04 geçersiz", execute_a(0xF, 0, 4, 0, mem, reg, out) is None)
check("80 = -0 -> 0.0 yazılır", memory.output_text(0x80, 3) == "0.0")
check("C8 = 1 100 1000 -> -0.5", memory.output_text(0xC8, 3) == "-0.5")
