"""Shared offline image validation for the NX809J toolbox."""
import hashlib
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent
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


def sparse_size(path):
    with open(path, "rb") as f:
        head = f.read(28)
        if len(head) != 28:
            raise ValueError("Cabecalho sparse incompleto")
        magic, major, _, fh, ch, block, blocks, chunks, _ = struct.unpack("<IHHHHIIII", head)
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
                f.seek(length, 1)
            elif kind == 0xcac2 and size == ch + 4:
                if len(f.read(4)) != 4:
                    raise ValueError("Chunk FILL truncado")
            else:
                raise ValueError("Chunk sparse invalido")
            written += count
            if written > blocks:
                raise ValueError("Sparse excede tamanho declarado")
        if written != blocks or f.tell() != path.stat().st_size:
            raise ValueError("Tamanho sparse inconsistente")
    return blocks * block


def validate():
    for path, expected in ((BOOT, BOOT_HASH), (DATA, DATA_HASH)):
        if not path.is_file() or digest(path) != expected:
            raise ValueError("Imagem ausente ou SHA256 incorreto: " + str(path))
        print("SHA256 OK:", path.name)
    return sparse_size(DATA)
