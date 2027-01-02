"""NX809J Fedora/Silicium EDL helper. Windows + bundled Qualcomm tools only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import time
import uuid
import xml.etree.ElementTree as ET
import zlib

ROOT = Path(__file__).resolve().parent
TOOLBOX = ROOT.parent
BIN = TOOLBOX / "bin"
TOOLS = BIN / "tool" / "Win"
PROGRAMMER = BIN / "res" / "NX809J" / "devprg"
SECTOR = 4096
BOOT_HASH = "df83f4d1b59a302a36f864130b154e3d951c3ae7e6c2fd42229c04832a52a017"
DATA_HASH = "1254ebb0f33e5062bfad0288e4e7907fb06540723395c12a5f81578d4b3637d3"
BOOT = ROOT / "images" / "Mu-nx809j-UNVERIFIED.img"
DATA = ROOT / "images" / "userdata-UNVERIFIED.img"


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(4 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sparse_info(path, expanded_hash=False):
    """Validate Android sparse chunks. Reject holes for deterministic readback."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        head = f.read(28)
        if len(head) != 28:
            raise ValueError("Cabecalho sparse incompleto")
        magic, major, minor, fh, ch, block, blocks, chunks, checksum = struct.unpack("<IHHHHIIII", head)
        if magic != 0xed26ff3a or major != 1 or fh < 28 or ch < 12 or not block or block % SECTOR:
            raise ValueError("Formato sparse nao suportado")
        f.seek(fh)
        written = 0
        for _ in range(chunks):
            raw = f.read(ch)
            if len(raw) != ch:
                raise ValueError("Chunk sparse incompleto")
            kind, _, count, size = struct.unpack_from("<HHII", raw)
            length = count * block
            if kind == 0xcac1 and size == ch + length:
                remaining = length
                while remaining:
                    b = f.read(min(4 << 20, remaining))
                    if not b:
                        raise ValueError("Chunk RAW truncado")
                    if expanded_hash:
                        h.update(b)
                    remaining -= len(b)
            elif kind == 0xcac2 and size == ch + 4:
                pattern = f.read(4)
                if len(pattern) != 4:
                    raise ValueError("Chunk FILL truncado")
                if expanded_hash:
                    buf = pattern * (1 << 18)
                    remaining = length
                    while remaining:
                        n = min(remaining, len(buf))
                        h.update(buf[:n])
                        remaining -= n
            else:
                raise ValueError("Chunk sparse nao deterministico ou invalido")
            written += count
            if written > blocks:
                raise ValueError("Sparse excede tamanho declarado")
        if written != blocks or f.read(1):
            raise ValueError("Tamanho sparse inconsistente")
    return blocks * block, h.hexdigest() if expanded_hash else None


def parse_gpt(raw, lun):
    """Validate primary GPT header and partition array CRCs."""
    if len(raw) < 2 * SECTOR or raw[SECTOR:SECTOR + 8] != b"EFI PART":
        return []
    hdr = bytearray(raw[SECTOR:2 * SECTOR])
    size, crc = struct.unpack_from("<II", hdr, 12)
    if not 92 <= size <= SECTOR:
        raise ValueError(f"Cabecalho GPT invalido LUN {lun}")
    struct.pack_into("<I", hdr, 16, 0)
    if zlib.crc32(hdr[:size]) & 0xffffffff != crc:
        raise ValueError(f"CRC do cabecalho GPT invalido LUN {lun}")
    current, backup, first, last = struct.unpack_from("<QQQQ", hdr, 24)
    start, count, stride, expected = struct.unpack_from("<QIII", hdr, 72)
    if current != 1 or first > last or last >= backup or stride < 128 or stride % 8 or count > 4096:
        raise ValueError(f"Geometria GPT invalida LUN {lun}")
    a, b = start * SECTOR, start * SECTOR + count * stride
    if start < 2 or b > len(raw):
        raise ValueError(f"Entradas GPT fora da leitura LUN {lun}")
    table = raw[a:b]
    if zlib.crc32(table) & 0xffffffff != expected:
        raise ValueError(f"CRC das entradas GPT invalido LUN {lun}")
    parts = []
    for i in range(count):
        e = table[i * stride:(i + 1) * stride]
        if e[:16] == bytes(16):
            continue
        lo, hi = struct.unpack_from("<QQ", e, 32)
        if not first <= lo <= hi <= last:
            raise ValueError(f"Particao fora dos limites GPT LUN {lun}")
        name = e[56:128].decode("utf-16le", errors="strict").split("\0", 1)[0]
        parts.append({"name": name, "lun": lun, "start": lo, "sectors": hi - lo + 1})
    ordered = sorted(parts, key=lambda p: p["start"])
    for a, b in zip(ordered, ordered[1:]):
        if a["start"] + a["sectors"] > b["start"]:
            raise ValueError(f"Particoes GPT sobrepostas LUN {lun}")
    return parts


def unique(parts, name):
    matches = [p for p in parts if p["name"] == name]
    if len(matches) != 1:
        raise ValueError(f"Esperada uma particao {name}, encontradas {len(matches)}")
    return matches[0]


def xml_file(path, tag, attrs):
    root = ET.Element("data")
    ET.SubElement(root, tag, {k: str(v) for k, v in attrs.items()})
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def port_detect():
    cmd = ("$ErrorActionPreference='Stop'; "
           "@(Get-CimInstance Win32_PnPEntity | Where-Object { "
           "$_.Name -match 'Qualcomm.*9008.*\\(COM\\d+\\)' -and $_.Status -eq 'OK' "
           "} | ForEach-Object { $_.Name }) | ConvertTo-Json -Compress")
    result = subprocess.run(["powershell.exe", "-NoProfile", "-Command", cmd],
                            capture_output=True, text=True, errors="replace", check=True)
    names = json.loads(result.stdout.strip() or "[]")
    if isinstance(names, str):
        names = [names]
    ports = [re.search(r"\(COM(\d+)\)", n).group(1) for n in names]
    if len(ports) != 1:
        raise ValueError(f"Esperado um unico Qualcomm 9008 ativo; encontrados {len(ports)}")
    return ports[0]


class Edl:
    def __init__(self, work, port):
        self.work, self.port = work, port
        self.env = os.environ.copy()
        self.env["PATH"] = str(TOOLS) + os.pathsep + self.env.get("PATH", "")

    def run(self, args, log, require=None, cwd=None, probe=False, accepted_nonzero=()):
        trace = self.work / "port_trace.txt"
        if trace.exists():
            trace.unlink()
        out = self.work / log
        with open(out, "wb") as f:
            p = subprocess.run([str(a) for a in args], cwd=cwd or self.work,
                               env=self.env, stdout=f, stderr=subprocess.STDOUT)
        text = out.read_bytes().decode("utf-8", "replace")
        if trace.exists():
            text += "\n" + trace.read_bytes().decode("utf-8", "replace")
            shutil.copy2(trace, self.work / (log + ".trace"))
        target_errors = [line for line in text.splitlines() if "TARGET SAID: 'ERROR:" in line]
        if ((target_errors and not probe)
                or (p.returncode and not probe and not any(s in text for s in accepted_nonzero))
                or (require and not any(s in text for s in require))):
            important = [line for line in text.splitlines()
                         if "TARGET SAID:" in line or "ERROR:" in line and "printBuffer" not in line]
            print("Ultimas mensagens:", "\n".join(important[-10:]) or text[-1200:], file=sys.stderr)
            if "Tool doesn't come from ZTE." in text:
                print("O dispositivo recusou a ferramenta. Gravacao interrompida.", file=sys.stderr)
            raise RuntimeError(f"Falha em {log} (codigo {p.returncode}); consulte {self.work}")
        return text

    def connect(self):
        status = self.run([TOOLS / "QSaharaServer.exe", "-p", rf"\\.\COM{self.port}", "-d"],
                          "sahara-status.log", probe=True)
        if "[portstatus]firehose" in status:
            print("Firehose ja ativo; envio do programador dispensado.")
            self.configure()
            return
        tree = ET.parse(PROGRAMMER / "qsahara_device_programmer.xml")
        images = tree.findall(".//image")
        if not images:
            raise ValueError("Programador NX809J sem imagens")
        args = [TOOLS / "QSaharaServer.exe", "-p", rf"\\.\COM{self.port}"]
        for image in images:
            name = image.attrib["image_path"]
            if Path(name).name != name or not (PROGRAMMER / name).is_file():
                raise ValueError("Arquivo do programador ausente ou invalido")
            args += ["-s", image.attrib["image_id"] + ":" + str(PROGRAMMER / name)]
        self.run(args, "sahara.log", ["Successfully uploaded all images", "[portstatus]firehose"],
                 accepted_nonzero=("[portstatus]firehose",))
        self.configure()

    def configure(self):
        xml = self.work / "configure.xml"
        xml_file(xml, "configure", {"Oem": "ZTE", "MemoryName": "ufs", "Verbose": 0,
                                   "AlwaysValidate": 0, "MaxDigestTableSizeInBytes": 8192,
                                   "ZlpAwareHost": 1, "SkipStorageInit": 0})
        self.run([TOOLS / "fh_loader.exe", rf"--port=\\.\COM{self.port}", "--memoryname=ufs",
                  "--configure=" + str(xml), "--search_path=" + str(self.work),
                  "--mainoutputdir=" + str(self.work), "--noprompt"],
                 "configure.log", ["Got the ACK for the <configure>"])

    def read(self, lun, start, sectors, name, destination=None):
        destination = destination or self.work
        path = destination / name
        if path.exists():
            raise ValueError(f"Destino de leitura ja existe: {path}")
        xml = self.work / "read.xml"
        xml_file(xml, "read", {"filename": name, "physical_partition_number": lun,
                 "label": "readback", "start_sector": start, "num_partition_sectors": sectors,
                 "SECTOR_SIZE_IN_BYTES": SECTOR, "sparse": "false"})
        self.run([TOOLS / "fh_loader.exe", rf"--port=\\.\COM{self.port}", "--memoryname=ufs",
                  "--sendxml=" + str(xml), "--convertprogram2read",
                  "--mainoutputdir=" + str(destination), "--skip_configure",
                  "--showpercentagecomplete", "--noprompt"], "read-" + name + ".log")
        if not path.is_file() or path.stat().st_size != sectors * SECTOR:
            raise RuntimeError(f"Leitura incompleta: {path}")
        return path

    def write(self, part, image, sparse, image_bytes):
        # Only the caller's explicitly selected boot slot or userdata is allowed.
        if part["name"] not in ("boot_a", "boot_b", "userdata"):
            raise ValueError("Particao nao permitida")
        if image_bytes % SECTOR or image_bytes > part["sectors"] * SECTOR:
            raise ValueError("Tamanho de gravacao invalido")
        staged = self.work / ("userdata.img" if sparse else "boot.img")
        try:
            os.link(image, staged)
        except OSError:
            shutil.copyfile(image, staged)
        xml = self.work / "program.xml"
        xml_file(xml, "program", {"filename": staged.name, "physical_partition_number": part["lun"],
                 "label": part["name"], "start_sector": part["start"],
                 "num_partition_sectors": image_bytes // SECTOR, "SECTOR_SIZE_IN_BYTES": SECTOR,
                 "sparse": str(sparse).lower()})
        text = self.run([TOOLS / "fh_loader.exe", rf"--port=\\.\COM{self.port}", "--memoryname=ufs",
                  "--search_path=" + str(self.work), "--sendxml=" + str(xml),
                  "--mainoutputdir=" + str(self.work), "--skip_configure",
                  "--showpercentagecomplete", "--noprompt"], "write.log")
        for error in ("Couldn't find the file", "Failed to parse sparse file", "Filesize is 0 bytes"):
            if error in text:
                raise RuntimeError("Gravacao possivelmente incompleta. Nao reinicie; consulte os logs.")


def confirm(value, message):
    return input(message + "\nDigite " + value + " para confirmar: ").strip() == value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["check", "inspect", "boot", "userdata", "restore"])
    mode = parser.parse_args().mode
    print("NX809J Fedora/Silicium - imagens experimentais, boot fisico nao validado.")
    required = []
    if mode in ("check", "boot", "userdata"):
        required.append((BOOT, BOOT_HASH))
    if mode in ("check", "userdata"):
        required.append((DATA, DATA_HASH))
    for path, expected in required:
        if not path.is_file() or digest(path) != expected:
            raise ValueError(f"Imagem ausente ou hash incorreto: {path}")
        print("SHA256 OK:", path.name)
    logical = 0
    if mode in ("check", "userdata"):
        logical, _ = sparse_info(DATA)
        print("userdata logico:", logical, "bytes")
    if mode == "check":
        return
    for file in ("QSaharaServer.exe", "fh_loader.exe"):
        if not (TOOLS / file).is_file():
            raise ValueError("Ferramenta ausente: " + file)
    port = port_detect()
    print("9008 detectado na COM" + port)
    print("9008 nao identifica o modelo. Use somente com REDMAGIC 11 Pro NX809J.")
    logs = ROOT / "logs"
    logs.mkdir(exist_ok=True)
    work = logs / (time.strftime("nx809j-edl-%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:8])
    work.mkdir()
    print("Logs e arquivos de trabalho:", work)
    edl = Edl(work, port)
    edl.connect()
    parts = []
    for lun in range(6):
        path = edl.read(lun, 0, 64, f"gpt-{lun}.bin")
        parts.extend(parse_gpt(path.read_bytes(), lun))
    data = unique(parts, "userdata")
    boot_a, boot_b = unique(parts, "boot_a"), unique(parts, "boot_b")
    if logical and data["sectors"] * SECTOR < logical:
        raise ValueError("userdata menor que a imagem")
    for part in (boot_a, boot_b, data):
        print(part["name"], "LUN", part["lun"], "inicio", part["start"], "setores", part["sectors"])
    (work / "partitions.json").write_text(json.dumps(parts, indent=2), encoding="utf-8")
    if mode == "inspect":
        print("Inspecao concluida sem gravar particoes.")
        return
    if mode == "restore":
        base = ROOT / "backups"
        candidates = sorted(p.name for p in base.iterdir() if (p / "boot.json").is_file()) if base.exists() else []
        print("Backups de boot:", ", ".join(candidates) or "nenhum")
        stamp = input("Pasta do backup: ").strip()
        if stamp not in candidates or not re.fullmatch(r"\d{8}-\d{6}", stamp):
            raise ValueError("Backup invalido")
        folder = base / stamp
        meta = json.loads((folder / "boot.json").read_text(encoding="utf-8"))
        part = unique(parts, meta["partition"]["name"])
        if part["name"] not in ("boot_a", "boot_b") or part != meta["partition"]:
            raise ValueError("Geometria do backup nao corresponde ao aparelho")
        image = folder / "original-boot.img"
        if image.stat().st_size != part["sectors"] * SECTOR or digest(image) != meta["sha256"]:
            raise ValueError("Backup de boot invalido")
        if not confirm("RESTAURAR " + part["name"], "Restaura somente o boot indicado. Confirme o aparelho e o slot."):
            return
        edl.write(part, image, False, image.stat().st_size)
        check = edl.read(part["lun"], part["start"], part["sectors"], "restore-verify.img")
        if digest(check) != meta["sha256"]:
            raise RuntimeError("Restauracao nao verificada. Nao reinicie.")
        check.unlink()
        (work / "boot.img").unlink()
        print("Boot restaurado e conferido.")
        return
    backups = ROOT / "backups" / time.strftime("%Y%m%d-%H%M%S")
    backups.mkdir(parents=True, exist_ok=False)
    if mode == "boot":
        slot = input("Informe o slot ATIVO previamente confirmado no bootloader (a/b): ").strip().lower()
        if slot not in ("a", "b"):
            raise ValueError("Slot invalido")
        part = boot_a if slot == "a" else boot_b
        if BOOT.stat().st_size > part["sectors"] * SECTOR:
            raise ValueError("Imagem boot excede a particao")
        if not confirm("GRAVAR BOOT " + slot.upper(), "Sera feita copia do boot selecionado. "
                       "O slot nao e inferido pelo EDL. A imagem UEFI e experimental."):
            print("Cancelado.")
            return
        if shutil.disk_usage(backups).free < part["sectors"] * SECTOR * 2 + (1 << 30):
            raise ValueError("Espaco insuficiente para backup e verificacao de boot")
        backup = edl.read(part["lun"], part["start"], part["sectors"], "original-boot.img", backups)
        (backups / "boot.json").write_text(json.dumps({"partition": part, "sha256": digest(backup)}, indent=2), encoding="utf-8")
        edl.write(part, BOOT, False, BOOT.stat().st_size)
        check = edl.read(part["lun"], part["start"], BOOT.stat().st_size // SECTOR, "boot-verify.img")
        if digest(check) != BOOT_HASH:
            raise RuntimeError("Verificacao boot falhou. Nao reinicie; preserve o backup.")
        check.unlink()
        (work / "boot.img").unlink()
        print("Boot gravado e conferido. Backup:", backups)
        return
    slot = input("Informe o slot ATIVO previamente confirmado no bootloader (a/b): ").strip().lower()
    if slot not in ("a", "b"):
        raise ValueError("Slot invalido")
    part = boot_a if slot == "a" else boot_b
    n = BOOT.stat().st_size // SECTOR
    if n * SECTOR != BOOT.stat().st_size or n > part["sectors"]:
        raise ValueError("Tamanho boot invalido")
    boot_read = edl.read(part["lun"], part["start"], n, "active-boot.bin")
    if digest(boot_read) != BOOT_HASH:
        raise ValueError("Boot ativo nao corresponde ao candidato Silicium. Use a opcao boot primeiro.")
    need = logical + (0 if os.stat(DATA).st_dev == os.stat(work).st_dev else DATA.stat().st_size)
    if shutil.disk_usage(work).free < need + (1 << 30):
        raise ValueError("Espaco insuficiente para verificacao de leitura")
    print("ATENCAO: userdata apaga Android e todos os dados internos.")
    choice = input("Digite BACKUP para copiar userdata inteira ou SEM BACKUP para prosseguir sem copia: ").strip()
    if choice not in ("BACKUP", "SEM BACKUP"):
        print("Cancelado.")
        return
    if choice == "BACKUP":
        if shutil.disk_usage(backups).free < data["sectors"] * SECTOR + (1 << 30):
            raise ValueError("Espaco insuficiente para backup de userdata")
        backup = edl.read(data["lun"], data["start"], data["sectors"], "userdata-backup.img", backups)
        (backups / "sha256.txt").write_text(digest(backup) + "  " + backup.name + "\n")
    if not confirm("APAGAR", "A proxima etapa grava somente userdata. Nao interrompa o USB."):
        print("Cancelado.")
        return
    _, expected = sparse_info(DATA, expanded_hash=True)
    edl.write(data, DATA, True, logical)
    check = edl.read(data["lun"], data["start"], logical // SECTOR, "userdata-verify.img")
    if digest(check) != expected:
        raise RuntimeError("Verificacao userdata falhou. Nao reinicie; preserve logs e backup.")
    check.unlink()
    boot_read.unlink()
    (work / "userdata.img").unlink()
    print("userdata gravada e conferida. Nenhum reboot automatico.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, ET.ParseError) as e:
        print("ERRO:", e, file=sys.stderr)
        sys.exit(1)
