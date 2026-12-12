"""
cpu.py — Vole makinesinin CPU çekirdeği (Rol B · Taha Aksoy)

Bu modülün sorumlulukları:
  * 16 yazmaç (R0..RF), program sayacı PC (1 bayt), komut yazmacı IR (2 bayt)
  * getir–çöz–yürüt (fetch–decode–execute) döngüsü
  * ters çevirici (disassembler)
  * izleme (trace) satırları
  * 4, 5, 7, 8, 9, A, B, C işlem kodları, geçersiz işlem kodu (0), adım sınırı

Bellek: 256 hücreli, indekslenebilir bir nesne; mem[adres] okur,
mem[adres] = deger yazar (README > Arayüz kararları).
"""

STEP_LIMIT = 1000


def split_ir(ir):
    """16 bitlik komutu 4 onaltılık basamağa ayırır: (işlem kodu, a, b, c).
    Örnek: 0x5201 -> (5, 2, 0, 1)"""
    return (ir >> 12) & 0xF, (ir >> 8) & 0xF, (ir >> 4) & 0xF, ir & 0xF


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
        change = self.execute(addr)          # (c) IR'deki komutu çalıştır

        line = f"{self.step_count:4d}  PC={addr:02X}  IR={self.ir:04X}  {change}"
        self.trace.append(line.rstrip())

    # ----- çöz ve yürüt ------------------------------------------------------

    def execute(self, addr):
        """IR'deki komutu çalıştırır. Neyin değiştiğini anlatan metni döndürür."""
        op, a, b, c = split_ir(self.ir)
        xy = self.ir & 0xFF

        if op == 0xB:                                   # JUMP RXY
            if self.reg[a] == self.reg[0]:              # B0XY her zaman atlar
                self.pc = xy
                return f"PC={xy:02X}"
            return "no jump"

        if op == 0xC:                                   # HALT (işlenen önemsiz)
            self.stop("HALT", addr)
            return ""

        # TODO (14 Aralık): 4, 5, 7, 8, 9, A işlem kodları
        # TODO: Rol A'nın 1, 2, 3, D, E, F ve Rol C'nin 6 işlem kodu bağlanacak
        self.stop("INVALID INSTRUCTION", addr)
        return ""
