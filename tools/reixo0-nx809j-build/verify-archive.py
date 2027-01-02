#!/usr/bin/env python3
"""Verifica os artefatos e módulos de um arquivo exportado contra os relatórios."""
import argparse
import hashlib
from pathlib import Path
import tarfile


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument(
        "--reports", type=Path, default=Path(__file__).resolve().parent / "results/kernel-v1"
    )
    args = parser.parse_args()
    expected = {}
    for name in ("artifacts.sha256", "modules.sha256"):
        for line in (args.reports / name).read_text(encoding="utf-8").splitlines():
            digest, path = line.split("  ", 1)
            expected[path] = digest
    seen = set()
    with tarfile.open(args.archive, "r|gz") as archive:
        for member in archive:
            if member.name not in expected:
                continue
            if not member.isfile() or member.name in seen:
                raise ValueError(f"Entrada inválida: {member.name}")
            stream = archive.extractfile(member)
            if stream is None or hashlib.file_digest(stream, "sha256").hexdigest() != expected[member.name]:
                raise ValueError(f"Hash diferente: {member.name}")
            seen.add(member.name)
    if seen != set(expected):
        raise ValueError(f"Entradas ausentes: {sorted(set(expected) - seen)[:10]}")
    print(f"Artefatos e módulos verificados: {len(seen)}")


if __name__ == "__main__":
    main()
