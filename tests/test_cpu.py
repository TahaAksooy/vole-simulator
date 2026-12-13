"""
test_cpu.py — cpu.py için hızlı kontroller (memory.py olmadan, düz liste bellekle).
Çalıştırma (depo kök klasöründen):  python tests/test_cpu.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from cpu import CPU, disassemble, to_signed


def make_memory(program):
    """program: {adres: '2005' veya '80'} sözlüğü -> 256 hücrelik liste."""
    mem = [0] * 256
    for addr, value in program.items():
        if len(value) == 4:
            mem[addr] = int(value[:2], 16)
            mem[(addr + 1) & 0xFF] = int(value[2:], 16)
        else:
            mem[addr] = int(value, 16)
    return mem


def run(program, start=0):
    return CPU(make_memory(program), start=start).run()


def check(name, condition):
    print(("OK   " if condition else "FAIL ") + name)
    assert condition, name


# HALT, durduğu komutun adresini bildirir (PC sıfırlanmaz)
cpu = run({0x00: "B004", 0x04: "C000"})
check("B0XY atlar, HALT at PC=04", cpu.stop_message() == "HALT at PC=04")

# C, işlenenleri ne olursa olsun durdurur
cpu = run({0x00: "C123"})
check("C123 de HALT", cpu.stop_reason == "HALT")

# 0 işlem kodu geçersiz
cpu = run({0x00: "B002", 0x02: "0123"})
check("INVALID INSTRUCTION at PC=02",
      cpu.stop_message() == "INVALID INSTRUCTION at PC=02")

# Sonsuz döngü -> 1000 adımdan sonra dur
cpu = run({0x00: "B000"})
check("STEP LIMIT REACHED, 1000 adım",
      cpu.stop_reason == "STEP LIMIT REACHED" and cpu.step_count == 1000)

# --start ile başka adresten başlama
cpu = run({0x40: "C000"}, start=0x40)
check("start=40: HALT at PC=40", cpu.stop_message() == "HALT at PC=40")

# --- 14 Aralık: ALU işlem kodları, ters çevirici, izleme biçimi ---------

# Kitaptaki örnek: 5 + 7 = 12 (Rol A komutları memory.execute_a üzerinden)
cpu = run({0x00: "2005", 0x02: "2107", 0x04: "5201",
           0x06: "3280", 0x08: "F201", 0x0A: "C000"})
check("örnek: çıktı 12, R2=0C, [80]=0C",
      cpu.output == ["12"] and cpu.reg[2] == 0x0C and cpu.mem[0x80] == 0x0C)
check("izleme satırı videodaki biçimde",
      cpu.trace[2] == "     3 04 5201  ADD R2 <- R0 + R1      R2=0C"
      and cpu.trace[5] == "     6 0A C000  HALT")

# İkiye tümleyen taşma: 7F + 01 = 80 (127 + 1 = -128); bildirilir, durmaz
cpu = run({0x00: "217F", 0x02: "2201", 0x04: "5312", 0x06: "C000"})
check("7F+01=80, OVERFLOW izde, program durmuyor",
      cpu.reg[3] == 0x80 and to_signed(0x80) == -128
      and cpu.trace[2].endswith("R3=80 OVERFLOW") and cpu.stop_reason == "HALT")

# Negatif + negatif: FF + FF = FE (-1 + -1 = -2), taşma yok
cpu = run({0x00: "21FF", 0x02: "5311", 0x04: "C000"})
check("FF+FF=FE, taşma yok", cpu.reg[3] == 0xFE and "OVERFLOW" not in cpu.trace[1])

# ROTATE: 81 sağa 2 kez -> 60
cpu = run({0x00: "2081", 0x02: "A002", 0x04: "C000"})
check("ROR: 81 >> 2 = 60", cpu.reg[0] == 0x60)

# MOVE, OR, AND, XOR
cpu = run({0x00: "21F0", 0x02: "4012", 0x04: "230F",
           0x06: "7413", 0x08: "8513", 0x0A: "9622", 0x0C: "C000"})
check("MOVE R1->R2", cpu.reg[2] == 0xF0)
check("OR/AND/XOR", cpu.reg[4] == 0xFF and cpu.reg[5] == 0x00 and cpu.reg[6] == 0x00)

# Döngü + koşullu atlama: 1+2+3+4+5 = 15 (0F)
cpu = run({0x00: "2005", 0x02: "2101", 0x04: "2200", 0x06: "2300",
           0x08: "5221", 0x0A: "5332", 0x0C: "B210", 0x0E: "B008",
           0x10: "C000"})
check("döngü: toplam 0F, 24 adım", cpu.reg[3] == 0x0F and cpu.step_count == 24)

# Kendini değiştiren kod: 06'daki komutun ilk baytına C0 yazılır -> HALT
cpu = run({0x00: "20C0", 0x02: "3006", 0x04: "2101",
           0x06: "2202", 0x08: "C000"})
check("kendini değiştiren kod: HALT at PC=06",
      cpu.stop_message() == "HALT at PC=06" and cpu.reg[2] == 0)

# PC sarması: FC'den başla, FE + 2 = 00
cpu = run({0xFC: "2101", 0xFE: "2202", 0x00: "C000"}, start=0xFC)
check("PC sarması: HALT at PC=00", cpu.stop_message() == "HALT at PC=00")

# Kayan nokta taşması: 7F (7.5) + 7F -> FLOAT OVERFLOW
cpu = run({0x00: "217F", 0x02: "6211", 0x04: "C000"})
check("FLOAT OVERFLOW at PC=02", cpu.stop_message() == "FLOAT OVERFLOW at PC=02")

# Ters çevirici
check("ters çevirici",
      disassemble(0x4012) == "MOVE R2 <- R1"
      and disassemble(0xB210) == "JUMP 10 if R2=R0"
      and disassemble(0xB008) == "JUMP 08"
      and disassemble(0xA302) == "ROR R3, 2"
      and disassemble(0xF201) == "OUT R2 as signed"
      and disassemble(0xF204) == "INVALID")

print("\nİz:")
cpu = run({0x00: "B004", 0x04: "C000"})
print("\n".join(cpu.trace))
print(cpu.stop_message())
