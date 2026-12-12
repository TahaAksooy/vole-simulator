"""
cpu.py — Vole makinesinin CPU çekirdeği (Rol B)

Bu modülün sorumlulukları:
  * 16 yazmaç (R0..RF), program sayacı PC (1 bayt), komut yazmacı IR (2 bayt)
  * getir–çöz–yürüt (fetch–decode–execute) döngüsü
  * ters çevirici (disassembler)
  * izleme (trace) satırları
  * 4, 5, 7, 8, 9, A, B, C işlem kodları, geçersiz işlem kodu (0), adım sınırı

Diğer modüllerle sözleşme (ekipçe üzerinde anlaşılacak):
  * memory  : 256 hücreli, indekslenebilir bir nesne. mem[adres] okur,
              mem[adres] = deger yazar. (Düz bir Python listesi de olur,
              memory.py'deki Memory sınıfı da.)
  * float8.add(a, b)  : iki baytı 8 bitlik kayan nokta olarak toplar, sonuç
                        baytını döndürür; üs 3'ü aşarsa OverflowError fırlatır.
  * float8.decode(b)  : baytın değerini Python float'ı olarak döndürür
                        (yalnızca F komutunda X=3 için).
"""

STEP_LIMIT = 1000


# ---------------------------------------------------------------------------
# Yardımcı fonksiyonlar
# ---------------------------------------------------------------------------

def to_signed(value):
    """8 bitlik baytı ikiye tümleyen işaretli tam sayıya çevirir.
    Örnek: 0x7F -> 127, 0x80 -> -128, 0xFF -> -1"""
    return value - 256 if value >= 128 else value


def split_ir(ir):
    """16 bitlik komutu 4 onaltılık basamağa ayırır: (işlem kodu, a, b, c).
    Örnek: 0x5201 -> (5, 2, 0, 1)"""
    return (ir >> 12) & 0xF, (ir >> 8) & 0xF, (ir >> 4) & 0xF, ir & 0xF


# ---------------------------------------------------------------------------
# Ters çevirici (disassembler)
# ---------------------------------------------------------------------------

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
    if op == 0x4:                       # 4 0RS : R -> S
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
        return f"ROT R{a:X} >> {c:X}"
    if op == 0xB:
        if a == 0:
            return f"JUMP {xy:02X}"
        return f"JUMP {xy:02X} IF R{a:X} == R0"
    if op == 0xC:
        return "HALT"
    if op == 0xD:                       # D R0S
        return f"LOAD R{a:X} <- [R{c:X}]"
    if op == 0xE:                       # E R0S
        return f"STORE [R{c:X}] <- R{a:X}"
    if op == 0xF:                       # F R0X
        modes = {0: "HEX", 1: "DEC", 2: "CHAR", 3: "FLOAT"}
        if c in modes:
            return f"OUT R{a:X} {modes[c]}"
    return "INVALID"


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
        """Tek bir komutu getirir, çözer, yürütür ve izleme satırını kaydeder."""
        if self.halted:
            return
        if self.step_count >= self.step_limit:
            self.stop("STEP LIMIT REACHED", self.pc)
            return

        addr = self.fetch()
        self.step_count += 1
        change = self.execute(addr)          # (c) IR'deki komutu çalıştır

        line = (f"{self.step_count:4d}  PC={addr:02X}  IR={self.ir:04X}  "
                f"{disassemble(self.ir):<26}{change}")
        self.trace.append(line.rstrip())

    # ----- çöz ve yürüt ------------------------------------------------------

    def execute(self, addr):
        """IR'deki komutu çalıştırır. Neyin değiştiğini anlatan metni döndürür."""
        op, a, b, c = split_ir(self.ir)
        xy = self.ir & 0xFF
        reg = self.reg

        # --- Rol A işlem kodları (1, 2, 3, D, E, F) --------------------------
        # GEÇİCİ: CPU'yu şimdiden test edebilmek için buraya kısa sürümler
        # kondu. Rol A (Berke) memory.py'yi yazınca bu kısım oradaki
        # fonksiyonları çağıracak (README > Arayüz kararları).
        if op == 0x1:                                   # LOAD bellekten
            reg[a] = self.mem[xy]
            return f"R{a:X}={reg[a]:02X}"
        if op == 0x2:                                   # LOAD sabit
            reg[a] = xy
            return f"R{a:X}={reg[a]:02X}"
        if op == 0x3:                                   # STORE
            self.mem[xy] = reg[a]
            return f"[{xy:02X}]={reg[a]:02X}"
        if op == 0xD:                                   # LOAD dolaylı
            reg[a] = self.mem[reg[c]]
            return f"R{a:X}={reg[a]:02X}"
        if op == 0xE:                                   # STORE dolaylı
            self.mem[reg[c]] = reg[a]
            return f"[{reg[c]:02X}]={reg[a]:02X}"
        if op == 0xF:                                   # OUTPUT
            return self.output_register(a, c, addr)

        # --- Rol B işlem kodları -----------------------------------------
        if op == 0x4:                                   # MOVE 0RS: R -> S
            reg[c] = reg[b]
            return f"R{c:X}={reg[c]:02X}"

        if op == 0x5:                                   # ADD ikiye tümleyen
            total = to_signed(reg[b]) + to_signed(reg[c])
            reg[a] = total & 0xFF                       # yalnızca düşük 8 bit
            if total > 127 or total < -128:
                return f"R{a:X}={reg[a]:02X} OVERFLOW"
            return f"R{a:X}={reg[a]:02X}"

        if op == 0x6:                                   # ADD kayan nokta (Rol C)
            import float8
            try:
                reg[a] = float8.add(reg[b], reg[c])
            except OverflowError:
                self.stop("FLOAT OVERFLOW", addr)
                return "FLOAT OVERFLOW"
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
            n = c % 8                                   # 8 döndürme = başa dönüş
            v = reg[a]
            reg[a] = ((v >> n) | (v << (8 - n))) & 0xFF
            return f"R{a:X}={reg[a]:02X}"

        if op == 0xB:                                   # JUMP RXY
            if reg[a] == reg[0]:
                self.pc = xy
                return f"PC={xy:02X}"
            return "no jump"

        if op == 0xC:                                   # HALT (işlenen önemsiz)
            self.stop("HALT", addr)
            return ""

        # op == 0 (veya tanınmayan bir şey)
        self.stop("INVALID INSTRUCTION", addr)
        return ""

    # ----- F komutu (Rol A) ----------------------------------------------------

    def output_register(self, r, mode, addr):
        v = self.reg[r]
        if mode == 0:
            text = f"{v:02X}"
        elif mode == 1:
            text = str(to_signed(v))
        elif mode == 2:
            text = chr(v)
        elif mode == 3:
            import float8
            text = str(float8.decode(v))   # Python float yalnızca burada
        else:
            self.stop("INVALID INSTRUCTION", addr)
            return ""
        self.output.append(text)
        return f"output {text}"
