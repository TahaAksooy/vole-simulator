"""
vole.py — Vole makinesi simülatörünün komut satırı (Rol A · Berke Çoban)

Kullanım:
    python vole.py program.txt [--trace] [--start XY]

Çıktı sırası (biçim beklenen çıktı videosundan birebir, README > Çıktı biçimi):
    OUTPUT:
      12
    TRACE:                                  (yalnızca --trace ile)
      STEP PC IR    INSTRUCTION            EFFECT
         1 00 2005  LOAD R0 <- 05          R0=05
    FINAL STATE:
      HALT at PC=0A after 6 steps
      R0=05 R1=07 ... R7=00
      R8=00 ... RF=00
      Changed memory: [80]=0C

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


TRACE_HEADER = "  STEP PC IR    INSTRUCTION            EFFECT"


def final_state_lines(cpu, mem):
    """FINAL STATE bölümü: durma nedeni ve adım sayısı, 8'erli iki satır
    yazmaç, değişen hücreler (artan adres sırasıyla)."""
    lines = [f"  {cpu.stop_message()} after {cpu.step_count} steps"]
    regs = [f"R{i:X}={cpu.reg[i]:02X}" for i in range(16)]
    lines.append("  " + " ".join(regs[:8]))
    lines.append("  " + " ".join(regs[8:]))
    changed = mem.changed()
    if changed:
        cells = " ".join(f"[{addr:02X}]={value:02X}" for addr, value in changed)
    else:
        cells = "none"
    lines.append(f"  Changed memory: {cells}")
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
        return 1

    cpu = CPU(mem, start=start)
    cpu.run()

    print("OUTPUT:")
    for line in cpu.output:
        print(f"  {line}")

    if trace:
        print("TRACE:")
        print(TRACE_HEADER)
        for line in cpu.trace:
            print(line)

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
