#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Record completed strict source builds from this project's local provider caches."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "validation/offline-provider-batch-index.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, action="append", required=True)
    args = parser.parse_args()
    entries = json.loads(INDEX.read_text()) if INDEX.exists() else {}
    tracked = set(subprocess.check_output(["git", "ls-files", "references"], cwd=ROOT,
                                          text=True).splitlines())
    for cache in args.cache:
        for cert_path in sorted(cache.glob("*/cache-certificate.json")):
            folder = cert_path.parent
            name = folder.name
            key = name.replace("_", "-")
            manifest = ROOT / "references/nx809j-boot-candidates" / (name + ".json")
            if not manifest.exists():
                manifest = ROOT / "references/nx809j-partial-candidates" / (name + ".json")
            reference = ROOT / "references" / ("nx809j-" + key + "-source-abi")
            report_path = ROOT / "validation" / (key + "-source-abi-candidate.json")
            if (key in entries or not manifest.exists()
                    or str((reference / "diagnostic.json").relative_to(ROOT)) in tracked):
                continue
            cert = json.loads(cert_path.read_text())
            report_file = folder / "report.json"
            candidate = folder / "module" / (name + ".ko")
            if sha(report_file) != cert["report_sha256"] or sha(candidate) != cert["candidate_sha256"]:
                raise SystemExit("Invalid cache artifacts: " + name)
            report = json.loads(report_file.read_text())
            config = json.loads((reference / "diagnostic.json").read_text())
            if (report["state"] != "offline_source_match" or not config.get("require_source_match")
                    or report["stock_sha256"] != config["stock_sha256"]
                    or not all(report.get(k) for k in ("versions_match", "exports_match",
                                                       "normalized_runtime_match", "dependencies_match"))
                    or report["matching_raw_functions"] != report["function_count"]):
                raise SystemExit("Incomplete strict report: " + name)
            if report_path.exists():
                destination = ROOT / "validation/provider-batch" / key
                destination.mkdir(parents=True, exist_ok=False)
                report_path = destination / "report.json"
            else:
                destination = ROOT / "validation/source-abi" / key
                destination.mkdir(parents=True, exist_ok=False)
            shutil.copyfile(report_file, report_path)
            for artifact in ("functions.json", "runtime.json", "kcfi.json", "data-exports.json"):
                if (folder / artifact).exists():
                    shutil.copyfile(folder / artifact, destination / artifact)
            entries[key] = {"module": name, "report": str(report_path.relative_to(ROOT)),
                            "reference": str(reference.relative_to(ROOT)),
                            "boot_manifest": str(manifest.relative_to(ROOT)),
                            "comparisons": str(destination.relative_to(ROOT)),
                            "functions": report["function_count"],
                            "kernel_imports": report["kernel_source_imports"],
                            "module_imports": len(report.get("source_provider_imports", {})),
                            "exports": report.get("matching_export_count", 0),
                            "stock_sha256": report["stock_sha256"]}
    write(INDEX, entries)
    lines = ["# Provedores e módulos · comparação offline / Providers and modules · offline comparison",
             "", "Cada linha exige compilação com fontes fixadas, CRCs de kernel e de módulos gerados de fonte, "
             "comparação de funções, dados exportados, KCFI, dependências e seções normalizadas. "
             "Os manifestos de origem vinculam revisões, hashes e adaptações. "
             "Os módulos estão sem assinatura e não foram instalados nem testados no aparelho.",
             "", "Each row passed the strict source comparison. Normalized matches do not prove full "
             "functional equivalence or hardware operation. Modules remain unsigned and uninstalled.",
             "", "[Proveniência e hashes / Source provenance and hashes](../references/offline-provider-source-provenance.json). "
             "As fontes adaptadas e os geradores estão identificados nesse arquivo.",
             "", "## Reprodução offline / Offline reproduction",
             "", "Prepare o kernel e a configuração conforme a [auditoria Kbuild](kbuild-crc-audit.md). "
             "Use Clang Android 12833971, Kbuild, `modprobe`, `modinfo` e Python com pyelftools. "
             "Aponte as variáveis para o ambiente preparado e escolha um cache novo.",
             "", "```bash",
             '"$TEST_PYTHON" tools/build_source_abi_batch.py --jobs 3 ' +
             '--kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" ' +
             '--stock-directory "$STOCK_DIRECTORY" --test-python "$TEST_PYTHON" ' +
             '--cache "$NEW_CACHE" clk-qcom qcom_rpmh',
             "```",
             "", "Em `qcom_rpmh`, a ordem dos objetos no Makefile foi ajustada à ordem observada "
             "no módulo original. A comparação de seções exige essa ordem.",
             "", "## Resultados / Results",
             "", "| Módulo | Funções | CRCs kernel + módulo | Exportações | Evidências |",
             "|---|---:|---:|---:|---|"]
    for key, e in sorted(entries.items()):
        def link(path):
            return "../" + path
        lines.append(f"| {e['module']} | {e['functions']}/{e['functions']} | "
                     f"{e['kernel_imports']} + {e['module_imports']} | {e['exports']}/{e['exports']} | "
                     f"[Relatório]({link(e['report'])}) · [Fontes]({link(e['boot_manifest'])}) · "
                     f"[Configuração]({link(e['reference'])}/) · [Comparações]({link(e['comparisons'])}/) |")
    (ROOT / "docs/offline-provider-batch.md").write_text("\n".join(lines) + "\n")
    print(len(entries), "strict offline modules recorded")


if __name__ == "__main__":
    main()
