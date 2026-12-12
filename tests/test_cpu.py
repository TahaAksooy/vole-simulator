"""
test_cpu.py — cpu.py için hızlı kontroller (memory.py olmadan, düz liste bellekle).
Çalıştırma (depo kök klasöründen):  python tests/test_cpu.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from cpu import CPU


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

print("\nİz:")
cpu = run({0x00: "B004", 0x04: "C000"})
print("\n".join(cpu.trace))
print(cpu.stop_message())
