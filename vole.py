"""
vole.py — Vole makinesi simülatörünün komut satırı (Rol A · Berke Çoban)

Kullanım:
    python vole.py program.txt [--trace] [--start XY]

Çıktı sırası:
    1. OUTPUT       F komutlarının ürettiği satırlar
    2. TRACE        yalnızca --trace ile; her adım için bir satır
    3. FINAL STATE  neden/nerede durdu, 16 yazmaç, değişen bellek hücreleri

Program hiçbir girdide çökmemelidir: hatalı dosya, hatalı seçenek ve
beklenmeyen bir hata kullanıcıya mesaj olarak yazdırılır.
"""

import sys

import memory
from cpu import CPU

USAGE = "usage: python vole.py program.txt [--trace] [--start XY]"


class UsageError(Exception):
    pass


def parse_args(argv):
    """Komut satırını çözer. Dönüş: (dosya, trace, start)."""
    path = None
    trace = False
    start = 0x00
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--trace":
            trace = True
        elif arg == "--start":
            if i + 1 >= len(argv):
                raise UsageError("--start needs an address (2 hex digits)")
            start = parse_start(argv[i + 1])
            i += 1
        elif arg.startswith("--start="):
            start = parse_start(arg.split("=", 1)[1])
        elif arg.startswith("-"):
            raise UsageError(f"unknown option: {arg}")
        elif path is None:
            path = arg
        else:
            raise UsageError(f"unexpected argument: {arg}")
        i += 1
    if path is None:
        raise UsageError("missing program file")
    return path, trace, start


def parse_start(text):
    """--start XY: tam olarak 2 onaltılık basamak (00..FF)."""
    if len(text) != 2 or not memory._is_hex(text):
        raise UsageError(f"invalid --start address '{text}' (expected 2 hex digits)")
    return int(text, 16)


def final_state_lines(cpu, mem):
    """FINAL STATE bölümü: durma nedeni, 16 yazmaç, değişen hücreler."""
    lines = [cpu.stop_message()]
    regs = [f"R{i:X}={cpu.reg[i]:02X}" for i in range(16)]
    lines.append("Registers: " + " ".join(regs[:8]))
    lines.append("           " + " ".join(regs[8:]))
    changed = mem.changed()
    if changed:
        lines.append("Memory changed: " +
                     " ".join(f"[{addr:02X}]={value:02X}" for addr, value in changed))
    else:
        lines.append("Memory changed: none")
    return lines


def run(argv):
    """Simülatörü çalıştırır ve çıkış kodunu döndürür (0 = normal)."""
    try:
        path, trace, start = parse_args(argv)
    except UsageError as e:
        print(f"ERROR: {e}")
        print(USAGE)
        return 2

    try:
        mem = memory.load_file(path)
    except memory.LoadError as e:
        for line in memory.format_errors(e.errors):
            print(line)
        print("Program not run.")
        return 1

    cpu = CPU(mem, start=start)
    cpu.run()

    print("OUTPUT:")
    for line in getattr(cpu, "output", []):
        print(line)

    if trace:
        print()
        print("TRACE:")
        for line in cpu.trace:
            print(line)

    print()
    print("FINAL STATE:")
    for line in final_state_lines(cpu, mem):
        print(line)
    return 0


def main():
    try:
        return run(sys.argv[1:])
    except KeyboardInterrupt:
        print("\nInterrupted.")
        return 130
    except Exception as e:                       # son güvenlik ağı: asla çökme
        print(f"INTERNAL ERROR: {type(e).__name__}: {e}")
        return 3


if __name__ == "__main__":
    sys.exit(main())
