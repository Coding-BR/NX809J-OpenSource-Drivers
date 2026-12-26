"""Validação somente leitura da instalação de referência."""
import hashlib
import os
from pathlib import Path
import subprocess

def adb(command, transport="shell"):
    return subprocess.check_output([os.getenv("ADB", "adb"), transport, command], timeout=20)

def check(ok, label):
    if not ok:
        raise SystemExit("Falha: " + label)
    print("PASS", label)

name = "nx809j_imem_probe"
base = "/data/adb/modules/" + name
check(adb("getprop ro.product.model").strip() == b"NX809J", "NX809J")
check(adb("uname -r").strip() == b"6.12.23-android16-5-gf1bdb13583da-ab13761046-4k", "kernel")
check(adb("getprop sys.boot_completed").strip() == b"1", "boot completo")
check(adb("magisk -v").strip().startswith(b"31.1:"), "Magisk 31.1")
for path in sorted(Path(__file__).resolve().parents[1].joinpath("magisk", name).iterdir()):
    if path.name in {"module.prop", "service.sh", "skip_mount", "imem.pem"}:
        expected = hashlib.sha256(path.read_bytes()).hexdigest()
        check(adb(f"sha256sum {base}/{path.name}").split()[0].decode() == expected, path.name)
check(adb(f"sha256sum {base}/{name}.ko").split()[0] == b"b228d141b6ab4f7f081ca31b29e2c172c9fb3137300f6b0a02a9ecb977f422b0", "SHA-256 do módulo assinado")
check(b"OK" in adb(f"cat {base}/status.log").splitlines(), "serviço")
for module in (name, "zte_imem_info"):
    check(adb(f"cat /sys/module/{module}/initstate").strip() == b"live", module)
note = adb(f"cat /sys/module/{name}/notes/.note.gnu.build-id", "exec-out")
check(note.hex() == "040000001400000003000000474e55008499e2d74724de591df6a5b9b9264b0f69da9ef4", "Build ID ativo")
for field in ("board_id", "ddr_id"):
    values = [adb("cat /proc/" + prefix + field) for prefix in
              ("vendor_imem/", "driver/", name + "/", name + "/alias_")]
    check(len(set(values)) == 1 and values[0].strip(), field + " em quatro interfaces")
