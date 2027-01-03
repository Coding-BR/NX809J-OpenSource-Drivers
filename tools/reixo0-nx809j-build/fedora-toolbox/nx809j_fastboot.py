"""Documented Super Fastboot installation. No EDL or bootloader modifications."""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path
import time
import uuid
import nx809j_images as images

ROOT = Path(__file__).resolve().parent
LOCAL_FASTBOOT = ROOT.parent / "bin" / "tool" / "Win" / "fastboot.exe"


def variable(output, key):
    pattern = r"(?im)^\s*(?:\(bootloader\)\s*)?" + re.escape(key) + r":\s*([^\r\n]+)"
    match = re.search(pattern, output)
    if not match:
        raise ValueError("Fastboot nao informou " + key)
    return match.group(1).strip().lower()


def number(value):
    return int(value, 16 if value.startswith("0x") else 10)


class Fastboot:
    def __init__(self):
        exe = shutil.which("fastboot.exe") or (str(LOCAL_FASTBOOT) if LOCAL_FASTBOOT.is_file() else None)
        if not exe:
            raise ValueError("fastboot.exe nao encontrado. Instale Android Platform Tools.")
        self.exe = exe
        self.serial = None
        self.logdir = ROOT / "logs" / ("fastboot-" + time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:8])
        self.logdir.mkdir(parents=True)
        self.count = 0

    def run(self, args, selected=True, flash=False):
        cmd = [self.exe]
        if selected:
            if not self.serial:
                raise ValueError("Dispositivo nao selecionado")
            cmd += ["-s", self.serial]
        cmd += list(args)
        if flash:
            chunks = []
            with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, errors="replace", bufsize=1) as p:
                for line in p.stdout:
                    print(line, end="", flush=True)
                    chunks.append(line)
                p.wait()
            output = "".join(chunks)
        else:
            p = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
            output = p.stdout + "\n" + p.stderr
        self.count += 1
        (self.logdir / f"{self.count:02d}.log").write_text(output, encoding="utf-8")
        if p.returncode or re.search(r"\bFAILED\b|fastboot: error:", output, re.I):
            raise RuntimeError("Fastboot falhou. Consulte " + str(self.logdir))
        if flash and "OKAY" not in output:
            raise RuntimeError("Gravacao nao confirmada. Nao reinicie; consulte " + str(self.logdir))
        return output

    def getvar(self, key):
        return variable(self.run(["getvar", key]), key)

    def preflight(self, logical):
        output = self.run(["devices"], selected=False)
        serials = [line.split()[0] for line in output.splitlines()
                   if len(line.split()) >= 2 and line.split()[1] == "fastboot"]
        if len(serials) != 1:
            raise ValueError(f"Esperado um dispositivo Fastboot; encontrados {len(serials)}. Entre em Super Fastboot.")
        self.serial = serials[0]
        product = self.getvar("product")
        if product not in ("canoe", "nx809j"):
            raise ValueError("Produto nao reconhecido como NX809J/canoe: " + product)
        unlocked = self.getvar("unlocked")
        if unlocked not in ("yes", "true", "1"):
            raise ValueError("Bootloader nao confirmado como desbloqueado. Operacao interrompida.")
        slot = self.getvar("current-slot").removeprefix("_")
        if slot not in ("a", "b"):
            raise ValueError("Slot ativo indeterminado")
        boot_size = number(self.getvar("partition-size:boot_" + slot))
        data_size = number(self.getvar("partition-size:userdata"))
        if images.BOOT.stat().st_size > boot_size or logical > data_size:
            raise ValueError("Imagem maior que a particao de destino")
        return self.serial, slot, boot_size, data_size


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["check", "inspect", "userdata", "install"])
    mode = parser.parse_args().mode
    logical = images.validate()
    print("userdata logico:", logical, "bytes")
    if mode == "check":
        return
    fb = Fastboot()
    state = fb.preflight(logical)
    print("Pre-voo Fastboot OK. Slot ativo:", state[1])
    print("A interface USB nao distingue Super Fastboot. Confira o nome na tela do aparelho.")
    print("Logs:", fb.logdir)
    if mode == "inspect":
        print("Nenhuma particao gravada.")
        return
    print("Confirme previamente firmware REDMAGICOS 11.0.18 UN/GB e recuperacao disponivel.")
    if mode == "userdata":
        print("Somente userdata sera gravada. Use apenas se o boot Silicium correto ja estiver instalado.")
        print("O Fastboot nao confirmou o conteudo do boot instalado.")
    else:
        print("A instalacao grava boot no slot ativo e substitui userdata.")
    print("A gravacao de userdata apaga todos os dados internos.")
    if input("Digite APAGAR para instalar: ").strip() != "APAGAR":
        print("Cancelado.")
        return
    if images.validate() != logical or fb.preflight(logical) != state:
        raise ValueError("Estado ou imagens mudaram. Instalacao cancelada.")
    if mode == "install":
        print("Gravando boot_" + state[1] + "...")
        fb.run(["flash", "boot_" + state[1], str(images.BOOT)], flash=True)
    print("Gravando userdata. Nao desconecte o USB...")
    fb.run(["flash", "userdata", str(images.DATA)], flash=True)
    print("Fastboot confirmou a gravacao. Reinicializacao nao automatica.")
    print("Confira os logs e reinicie pelo menu do aparelho quando estiver pronto.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as e:
        print("ERRO:", e, file=sys.stderr)
        print("Se uma gravacao ja iniciou, nao reinicie ate revisar o estado e a recuperacao.", file=sys.stderr)
        sys.exit(1)
