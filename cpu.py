"""
cpu.py — Vole makinesinin CPU çekirdeği (Rol B · Taha Aksoy)

Bu modülün sorumlulukları:
  * 16 yazmaç (R0..RF), program sayacı PC (1 bayt), komut yazmacı IR (2 bayt)
  * getir–çöz–yürüt (fetch–decode–execute) döngüsü
  * ters çevirici (disassembler)
  * izleme (trace) satırları
  * 4, 5, 7, 8, 9, A, B, C işlem kodları, geçersiz işlem kodu (0), adım sınırı

Diğer modüllerle bağlantı (README > Arayüz kararları):
  * memory.execute_a : 1, 2, 3, D, E, F komutları (Rol A)
  * float8.add       : 6 komutu; üs 3'ü aşarsa FloatOverflowError (Rol C)
"""

import float8
import memory

STEP_LIMIT = 1000


# ---------------------------------------------------------------------------
# Yardımcı fonksiyonlar
# ---------------------------------------------------------------------------

def split_ir(ir):
    """16 bitlik komutu 4 onaltılık basamağa ayırır: (işlem kodu, a, b, c).
    Örnek: 0x5201 -> (5, 2, 0, 1)"""
    return (ir >> 12) & 0xF, (ir >> 8) & 0xF, (ir >> 4) & 0xF, ir & 0xF


def to_signed(value):
    """8 bitlik baytı ikiye tümleyen işaretli tam sayıya çevirir.
    Örnek: 0x7F -> 127, 0x80 -> -128, 0xFF -> -1"""
    return value - 256 if value >= 128 else value


# ---------------------------------------------------------------------------
# Ters çevirici (disassembler) — yazımlar README > Çıktı biçimi'nden
# ---------------------------------------------------------------------------

OUT_MODES = {0: "hex", 1: "signed", 2: "char", 3: "float"}


def disassemble(ir):
    """Komutu okunabilir metne çevirir. Örnek: 0x5201 -> 'ADD R2 <- R0 + R1'"""
    op, a, b, c = split_ir(ir)
    xy = ir & 0xFF

    if op == 0x1:
        return f"LOAD R{a:X} <- [{xy:02X}]"
    if op == 0x2:
        return f"LOAD R{a:X} <- {xy:02X}"
    if op == 0x3:
        return f"STORE [{xy:02X}] <- R{a:X}"
    if op == 0x4:                       # 4 0RS : R'yi S'ye kopyala
        return f"MOVE R{c:X} <- R{b:X}"
    if op == 0x5:
        return f"ADD R{a:X} <- R{b:X} + R{c:X}"
    if op == 0x6:
        return f"ADDF R{a:X} <- R{b:X} + R{c:X}"
    if op == 0x7:
        return f"OR R{a:X} <- R{b:X} | R{c:X}"
    if op == 0x8:
        return f"AND R{a:X} <- R{b:X} & R{c:X}"
    if op == 0x9:
        return f"XOR R{a:X} <- R{b:X} ^ R{c:X}"
    if op == 0xA:                       # A R0X
        return f"ROR R{a:X}, {c:X}"
    if op == 0xB:
        if a == 0:
            return f"JUMP {xy:02X}"
        return f"JUMP {xy:02X} if R{a:X}=R0"
    if op == 0xC:
        return "HALT"
    if op == 0xD:                       # D R0S
        return f"LOAD R{a:X} <- [R{c:X}]"
    if op == 0xE:                       # E R0S
        return f"STORE [R{c:X}] <- R{a:X}"
    if op == 0xF and c in OUT_MODES:    # F R0X
        return f"OUT R{a:X} as {OUT_MODES[c]}"
    return "INVALID"


def trace_line(step, pc, ir, effect):
    """Videodaki biçim: '     3 04 5201  ADD R2 <- R0 + R1      R2=0C'"""
    line = f"{step:6d} {pc:02X} {ir:04X}  {disassemble(ir):<23}{effect}"
    return line.rstrip()                # etkisi olmayan satırın sonunda boşluk kalmaz


# ---------------------------------------------------------------------------
# CPU
# ---------------------------------------------------------------------------

class CPU:
    def __init__(self, memory, start=0x00, step_limit=STEP_LIMIT):
        self.mem = memory           # 256 hücre, program ve veri aynı yerde
        self.reg = [0] * 16         # R0..RF, her biri 1 bayt
        self.pc = start & 0xFF      # bir sonraki komutun adresi
        self.ir = 0                 # o anda çalışan komut (2 bayt)

        self.step_limit = step_limit
        self.step_count = 0

        self.halted = False
        self.stop_reason = None     # "HALT", "STEP LIMIT REACHED", ...
        self.stop_pc = None         # durmanın gerçekleştiği adres

        self.output = []            # F komutunun ürettiği satırlar
        self.trace = []             # her adım için bir izleme satırı

    # ----- durma -------------------------------------------------------------

    def stop(self, reason, pc):
        self.halted = True
        self.stop_reason = reason
        self.stop_pc = pc

    def stop_message(self):
        """Örnek: 'HALT at PC=0A'"""
        return f"{self.stop_reason} at PC={self.stop_pc:02X}"

    # ----- ana döngü ---------------------------------------------------------

    def run(self):
        while not self.halted:
            self.step()
        return self

    def fetch(self):
        """(a) PC ve PC+1'deki 2 baytı IR'ye kopyala, (b) PC'ye 2 ekle.
        Komutun adresini döndürür (izleme ve hata mesajları için)."""
        addr = self.pc
        high = self.mem[addr]
        low = self.mem[(addr + 1) & 0xFF]   # FF'den sonra 00 gelir
        self.ir = (high << 8) | low
        self.pc = (self.pc + 2) & 0xFF      # FE + 2 = 00
        return addr

    def step(self):
        """Tek bir komutu getirir, yürütür ve izleme satırını kaydeder."""
        if self.halted:
            return
        if self.step_count >= self.step_limit:
            self.stop("STEP LIMIT REACHED", self.pc)
            return

        addr = self.fetch()
        self.step_count += 1
        effect = self.execute(addr)          # (c) IR'deki komutu çalıştır
        self.trace.append(trace_line(self.step_count, addr, self.ir, effect))

    # ----- çöz ve yürüt ------------------------------------------------------

    def execute(self, addr):
        """IR'deki komutu çalıştırır. Neyin değiştiğini anlatan metni döndürür."""
        op, a, b, c = split_ir(self.ir)
        xy = self.ir & 0xFF
        reg = self.reg

        # Rol A: 1, 2, 3, D, E, F -> memory.py
        if op in memory.ROLE_A_OPCODES:
            effect = memory.execute_a(op, a, c, xy, self.mem, reg, self.output)
            if effect is None:                          # örn. F R04
                self.stop("INVALID INSTRUCTION", addr)
                return ""
            return effect

        if op == 0x4:                                   # MOVE 0RS: R -> S
            reg[c] = reg[b]
            return f"R{c:X}={reg[c]:02X}"

        if op == 0x5:                                   # ADD ikiye tümleyen
            total = to_signed(reg[b]) + to_signed(reg[c])
            reg[a] = total & 0xFF                       # yalnızca düşük 8 bit
            if total > 127 or total < -128:             # taşma: bildir, durma
                return f"R{a:X}={reg[a]:02X} OVERFLOW"
            return f"R{a:X}={reg[a]:02X}"

        if op == 0x6:                                   # ADD kayan nokta (Rol C)
            try:
                reg[a] = float8.add(reg[b], reg[c])
            except float8.FloatOverflowError:
                self.stop("FLOAT OVERFLOW", addr)
                return ""
            return f"R{a:X}={reg[a]:02X}"

        if op == 0x7:                                   # OR
            reg[a] = reg[b] | reg[c]
            return f"R{a:X}={reg[a]:02X}"
        if op == 0x8:                                   # AND
            reg[a] = reg[b] & reg[c]
            return f"R{a:X}={reg[a]:02X}"
        if op == 0x9:                                   # XOR
            reg[a] = reg[b] ^ reg[c]
            return f"R{a:X}={reg[a]:02X}"

        if op == 0xA:                                   # ROTATE R0X sağa
            n = c % 8                                   # 8 kez döndürme = başa dönüş
            v = reg[a]
            reg[a] = ((v >> n) | (v << (8 - n))) & 0xFF
            return f"R{a:X}={reg[a]:02X}"

        if op == 0xB:                                   # JUMP RXY
            if reg[a] == reg[0]:                        # B0XY her zaman atlar
                self.pc = xy
                return f"PC={xy:02X}"
            return "no jump"

        if op == 0xC:                                   # HALT (işlenen önemsiz)
            self.stop("HALT", addr)
            return ""

        # op == 0: geçersiz komut
        self.stop("INVALID INSTRUCTION", addr)
        return ""
