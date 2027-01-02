#!/usr/bin/env python3
"""Gera links relativos para os arquivos locais, sem incluir metadados Git."""
from collections import defaultdict
import argparse
from pathlib import Path
from urllib.parse import quote
import os

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "INDICE-ARQUIVOS.md"


def markdown_label(value: str) -> str:
    return value.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")


def main() -> None:
    groups: dict[str, list[Path]] = defaultdict(list)
    files = {INDEX.relative_to(ROOT)}
    for directory, subdirs, names in os.walk(ROOT, followlinks=False):
        subdirs[:] = sorted(name for name in subdirs if name != ".git")
        for name in names:
            if name != ".git":
                files.add((Path(directory) / name).relative_to(ROOT))
    for path in files:
        groups[path.parent.as_posix()].append(path)

    lines = [
        "# Índice de arquivos",
        "",
        f"Arquivos locais indexados: **{len(files)}**.",
        "",
        "Os links são relativos a esta pasta. Metadados internos do Git não são incluídos.",
        "O kernel Linux está no volume Docker `reixo0-nx809j-work`, em `/work/project/linux`, e não neste índice.",
        "",
        "Para atualizar, execute `python gerar_indice.py` nesta pasta.",
        "",
    ]
    for folder in sorted(groups, key=lambda item: (item != ".", item.casefold(), item)):
        lines.extend([f"## {markdown_label(folder)}", ""])
        for path in sorted(groups[folder], key=lambda item: (item.name.casefold(), item.name)):
            target = quote(path.as_posix(), safe="/")
            lines.append(f"- [{markdown_label(path.name)}]({target})")
        lines.append("")
    INDEX.write_text("\n".join(lines), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gera o índice de arquivos locais.")
    parser.add_argument("--root", type=Path, default=ROOT, help="Pasta a indexar")
    ROOT = parser.parse_args().root.resolve()
    INDEX = ROOT / "INDICE-ARQUIVOS.md"
    main()
