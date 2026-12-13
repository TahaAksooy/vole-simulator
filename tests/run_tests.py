"""
run_tests.py — ekibin otomatik test çalıştırıcısı (Rol C · Efe Can Ertürk)
Çalıştırma (depo kök klasöründen):  python tests/run_tests.py

İki tür test çalıştırır:

1. Birim testleri: tests/test_*.py
   Her dosya ayrı bir Python süreci olarak çalışır; çıkış kodu 0 ise GEÇTİ.

2. Program testleri: tests/programs/<ad>.txt
   Program  python vole.py tests/programs/<ad>.txt [ek argümanlar]  ile
   çalıştırılır ve ekran çıktısı tests/expected/ altındaki dosyayla
   satır satır karşılaştırılır:
       tests/expected/<ad>.out        -> normal çalıştırma
       tests/expected/<ad>.trace.out  -> --trace ile çalıştırma
   Programın ilk satırlarında  "; args: --start 40"  gibi bir satır varsa
   bu argümanlar komut satırına eklenir.

Sonuçlar:
   GEÇTİ    çıktı beklenenle aynı
   KALDI    çıktı farklı (ilk farklı satırlar gösterilir)
   ÇÖKTÜ    Python hatası (Traceback) veya 10 saniyelik zaman aşımı
   ATLANDI  vole.py henüz yok ya da beklenen çıktı dosyası yok
"""
import difflib
import os
import subprocess
import sys

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TESTS_DIR)
PROGRAMS_DIR = os.path.join(TESTS_DIR, "programs")
EXPECTED_DIR = os.path.join(TESTS_DIR, "expected")
VOLE = os.path.join(ROOT, "vole.py")
TIMEOUT = 10  # saniye

results = []  # (durum, ad, ayrıntı)


def run_python(args):
    """Python'u verilen argümanlarla çalıştırır: (çıkış kodu, stdout, stderr).
    Zaman aşımında None döner."""
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    try:
        p = subprocess.run([sys.executable] + args, cwd=ROOT, env=env,
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return None
    return p.returncode, p.stdout, p.stderr


def normalize(text):
    """Satır sonu farklarını (Windows \\r\\n) ve satır sonundaki boşlukları yok say."""
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return lines


def program_args(path):
    """Programın başındaki '; args: ...' satırından ek argümanları okur."""
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith(";") and line[1:].strip().lower().startswith("args:"):
                return line[1:].strip()[5:].split()
            if line and not line.startswith(";"):
                break
    return []


# --- 1. Birim testleri ------------------------------------------------------

for name in sorted(os.listdir(TESTS_DIR)):
    if not (name.startswith("test_") and name.endswith(".py")):
        continue
    r = run_python([os.path.join("tests", name)])
    if r is None:
        results.append(("ÇÖKTÜ", name, "zaman aşımı"))
    elif r[0] == 0:
        results.append(("GEÇTİ", name, ""))
    else:
        detail = [l for l in (r[1] + r[2]).splitlines() if "FAIL" in l or "Error" in l]
        results.append(("KALDI", name, "\n".join(detail[-5:])))

# --- 2. Program testleri ----------------------------------------------------

programs = sorted(f for f in os.listdir(PROGRAMS_DIR) if f.endswith(".txt")) \
    if os.path.isdir(PROGRAMS_DIR) else []

for prog in programs:
    base = prog[:-4]
    prog_path = os.path.join("tests", "programs", prog)
    extra = program_args(os.path.join(PROGRAMS_DIR, prog))

    for suffix, flags in ((".out", []), (".trace.out", ["--trace"])):
        label = base + (" --trace" if flags else "")
        expected_path = os.path.join(EXPECTED_DIR, base + suffix)

        if not os.path.exists(VOLE):
            results.append(("ATLANDI", label, "vole.py henüz yok"))
            break
        if not os.path.exists(expected_path):
            if not flags:   # --trace dosyası isteğe bağlı, sadece .out eksikse bildir
                results.append(("ATLANDI", label, "beklenen çıktı yok: tests/expected/" + base + suffix))
            continue

        r = run_python(["vole.py", prog_path] + flags + extra)
        if r is None:
            results.append(("ÇÖKTÜ", label, "zaman aşımı (%d sn)" % TIMEOUT))
            continue
        code, out, err = r
        if "Traceback" in err:
            results.append(("ÇÖKTÜ", label, err.strip().splitlines()[-1]))
            continue

        with open(expected_path, encoding="utf-8") as f:
            expected = normalize(f.read())
        actual = normalize(out)
        if actual == expected:
            results.append(("GEÇTİ", label, ""))
        else:
            diff = list(difflib.unified_diff(expected, actual, "beklenen", "gerçek",
                                             lineterm="", n=0))
            results.append(("KALDI", label, "\n".join(diff[:12])))

# --- Özet -------------------------------------------------------------------

for status, name, detail in results:
    print("%-8s %s" % (status, name))
    if detail and status != "GEÇTİ":
        for line in detail.splitlines():
            print("         " + line)

counts = {s: sum(1 for r in results if r[0] == s) for s in ("GEÇTİ", "KALDI", "ÇÖKTÜ", "ATLANDI")}
print()
print("Toplam %d: %d geçti, %d kaldı, %d çöktü, %d atlandı"
      % (len(results), counts["GEÇTİ"], counts["KALDI"], counts["ÇÖKTÜ"], counts["ATLANDI"]))
sys.exit(1 if counts["KALDI"] or counts["ÇÖKTÜ"] else 0)
