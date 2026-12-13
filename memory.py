"""
memory.py — Vole makinesinin belleği ve yükleyicisi (Rol A · Berke Çoban)

Bu modülün sorumlulukları:
  * 256 hücreli bellek (00..FF), her hücre 1 bayt
  * program dosyasını okuma, hatalı satırları satır numarasıyla listeleme
  * değeri değişen hücrelerin takibi (son durum çıktısı için)
  * 1, 2, 3, D, E, F işlem kodları

Program ve veri AYNI bellekte durur (kesin kural 3). Komutlar ayrı bir listede
tutulmaz; CPU her komutu bu bellekten PC'nin gösterdiği yerden okur.

Diğer modüllerle sözleşme (README > Arayüz kararları):
  * mem[adres]          -> hücrenin değeri (0..255)
  * mem[adres] = deger  -> hücreye yazar; adres ve değer 8 bite kırpılır
  * mem.changed()       -> [(adres, değer), ...] yüklemeden sonra değişen hücreler
  * execute_a(op, a, c, xy, mem, reg, output) -> izleme metni ya da None
  * output_text(value, mode)          -> F komutunun yazdıracağı metin ya da None
"""

import float8

MEMORY_SIZE = 256


# ---------------------------------------------------------------------------
# Bellek
# ---------------------------------------------------------------------------

class Memory:
    """256 hücreli bellek. Yüklemeden sonraki hâlini saklar ki hangi
    hücrelerin değiştiğini son durumda gösterebilelim."""

    def __init__(self):
        self.cells = [0] * MEMORY_SIZE
        self.initial = [0] * MEMORY_SIZE    # yükleme bittiğindeki hâli

    def __getitem__(self, addr):
        return self.cells[addr & 0xFF]

    def __setitem__(self, addr, value):
        self.cells[addr & 0xFF] = value & 0xFF

    def __len__(self):
        return MEMORY_SIZE

    def mark_loaded(self):
        """Yükleme bitti: bundan sonraki her değişiklik 'değişen hücre' sayılır."""
        self.initial = list(self.cells)

    def changed(self):
        """Değeri yüklemeden sonra değişen hücreler, adres sırasıyla.
        Bir hücreye aynı değer yazılırsa ya da hücre eski değerine dönerse
        değişmiş sayılmaz."""
        return [(addr, self.cells[addr])
                for addr in range(MEMORY_SIZE)
                if self.cells[addr] != self.initial[addr]]


# ---------------------------------------------------------------------------
# Yükleyici: program dosyasını okuma
# ---------------------------------------------------------------------------

class LoadError(Exception):
    """Dosyada hatalı satır varsa fırlatılır. errors: [(satır_no, mesaj), ...]
    satır_no dosya açılamadıysa None olur."""

    def __init__(self, errors):
        super().__init__(f"{len(errors)} error(s)")
        self.errors = errors


HEX_DIGITS = set("0123456789ABCDEFabcdef")


def _is_hex(text):
    return text != "" and all(ch in HEX_DIGITS for ch in text)


def parse_line(line):
    """Tek satırı çözer.
    Dönüş:
      None                      -> boş ya da yalnızca açıklama satırı
      (adres, [bayt, ...])      -> geçerli kayıt (1 ya da 2 bayt)
    Hatalı satırda ValueError fırlatır. Mesajın sonunda, açıklaması atılmış
    satır tırnak içinde yazılır (videodaki biçim):
      missing ':' in '06 3280'
      invalid hex value '04: 52G1'
    """
    code = line.split(";", 1)[0].strip()      # ';' sonrası açıklama
    if code == "":
        return None

    if ":" not in code:
        raise ValueError(f"missing ':' in '{code}'")
    addr_text, value_text = (part.strip() for part in code.split(":", 1))

    if addr_text == "":
        raise ValueError(f"missing address in '{code}'")
    if value_text == "":
        raise ValueError(f"missing value in '{code}'")
    if not _is_hex(addr_text) or not _is_hex(value_text):
        raise ValueError(f"invalid hex value '{code}'")
    if len(addr_text) != 2:
        raise ValueError(f"address must be 2 hex digits in '{code}'")
    if len(value_text) not in (2, 4):
        raise ValueError(f"value must be 2 or 4 hex digits in '{code}'")

    addr = int(addr_text, 16)
    if len(value_text) == 4:
        if addr == 0xFF:
            raise ValueError(f"instruction at FF does not fit in memory in '{code}'")
        data = [int(value_text[:2], 16), int(value_text[2:], 16)]
    else:
        data = [int(value_text, 16)]
    return addr, data


def parse_program(text):
    """Programın tamamını çözer. Hiç hata yoksa [(adres, bayt), ...] döner;
    hata varsa TÜM hatalı satırları içeren LoadError fırlatır.
    Satır numarası dosyadaki gerçek satırdır (açıklama satırları da sayılır)."""
    errors = []
    cells = []
    owner = {}                                # adres -> onu dolduran satır

    for line_no, line in enumerate(text.splitlines(), start=1):
        try:
            entry = parse_line(line)
        except ValueError as e:
            errors.append((line_no, str(e)))
            continue
        if entry is None:
            continue

        addr, data = entry
        clash = [a for a in range(addr, addr + len(data)) if a in owner]
        if clash:
            a = clash[0]
            code = line.split(";", 1)[0].strip()
            errors.append((line_no, f"address {a:02X} already used on line {owner[a]} in '{code}'"))
            continue
        for offset, byte in enumerate(data):
            owner[addr + offset] = line_no
            cells.append((addr + offset, byte))

    if errors:
        raise LoadError(errors)
    return cells


def load_text(text):
    """Metinden yüklenmiş bir Memory oluşturur (LoadError fırlatabilir)."""
    mem = Memory()
    for addr, byte in parse_program(text):
        mem[addr] = byte
    mem.mark_loaded()
    return mem


def load_file(path):
    """Program dosyasını okur ve belleğe yerleştirir.
    Dosya açılamazsa ya da metin değilse de çökmez: LoadError fırlatır."""
    try:
        with open(path, encoding="utf-8-sig") as f:   # BOM'lu dosyaları da oku
            text = f.read()
    except FileNotFoundError:
        raise LoadError([(None, f"File not found: '{path}'")])
    except IsADirectoryError:
        raise LoadError([(None, f"Not a file: '{path}'")])
    except UnicodeDecodeError:
        raise LoadError([(None, f"Not a text file: '{path}'")])
    except OSError as e:
        raise LoadError([(None, f"Cannot read '{path}': {e.strerror}")])
    return load_text(text)


def format_errors(errors):
    """Hata listesini videodaki biçimde yazdırılacak satırlara çevirir:
        LOAD ERRORS:
          Line 4: invalid hex value '04: 52G1'
          Line 5: missing ':' in '06 3280'
        2 error(s) found. Program not run.
    """
    lines = ["LOAD ERRORS:"]
    for line_no, message in errors:
        if line_no is None:
            lines.append(f"  {message}")
        else:
            lines.append(f"  Line {line_no}: {message}")
    lines.append(f"{len(errors)} error(s) found. Program not run.")
    return lines


# ---------------------------------------------------------------------------
# 1, 2, 3, D, E, F işlem kodları
# ---------------------------------------------------------------------------

def to_signed(value):
    """8 bitlik baytı ikiye tümleyen işaretli sayıya çevirir: FF -> -1."""
    return value - 256 if value >= 128 else value


def output_text(value, mode):
    """F R0X komutunun yazdırdığı metin.
      X=0: iki onaltılık basamak     (0C)
      X=1: işaretli onluk sayı       (-12)
      X=2: ASCII karakter            (A)
      X=3: kayan noktalı değer       (2.5)
    Geçersiz X için None döner (CPU 'INVALID INSTRUCTION' ile durur)."""
    if mode == 0:
        return f"{value:02X}"
    if mode == 1:
        return str(to_signed(value))
    if mode == 2:
        if 0x20 <= value <= 0x7E:               # yazdırılabilir ASCII
            return chr(value)
        return f"\\x{value:02X}"                # görünmeyen karakter: \x0A gibi
    if mode == 3:
        number = float8.to_float(value)         # Python float yalnızca burada
        return str(number + 0.0)                # -0.0 yerine 0.0
    return None


def execute_a(op, a, c, xy, mem, reg, output=None):
    """Rol A işlem kodlarını yürütür. Neyin değiştiğini anlatan izleme metnini
    döndürür. op bu modüle ait değilse ya da komut geçersizse None döner.

      1 RXY  R <- [XY]         LOAD bellekten
      2 RXY  R <- XY           LOAD sabit
      3 RXY  [XY] <- R         STORE
      D R0S  R <- [RS]         LOAD, adres S yazmacında
      E R0S  [RS] <- R         STORE, adres S yazmacında
      F R0X  R'yi yazdır       OUTPUT (X = biçim); metin output listesine eklenir
    """
    if op == 0x1:
        reg[a] = mem[xy]
        return f"R{a:X}={reg[a]:02X}"
    if op == 0x2:
        reg[a] = xy
        return f"R{a:X}={reg[a]:02X}"
    if op == 0x3:
        mem[xy] = reg[a]
        return f"[{xy:02X}]={reg[a]:02X}"
    if op == 0xD:
        addr = reg[c]
        reg[a] = mem[addr]
        return f"R{a:X}={reg[a]:02X}"
    if op == 0xE:
        addr = reg[c]
        mem[addr] = reg[a]
        return f"[{addr:02X}]={reg[a]:02X}"
    if op == 0xF:
        text = output_text(reg[a], c)
        if text is None:
            return None
        if output is not None:
            output.append(text)
        return f"output: {text}"
    return None


ROLE_A_OPCODES = {0x1, 0x2, 0x3, 0xD, 0xE, 0xF}
