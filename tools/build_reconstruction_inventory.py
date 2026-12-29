#!/usr/bin/env python3
"""Summarize local reconstruction evidence without accessing a device."""
import csv
import json
from pathlib import Path
import re
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
INV = ROOT / "inventory"
VAL = ROOT / "validation"
REF = ROOT / "references"


def read_json(path):
    return json.loads(path.read_text())


def norm(name):
    return name.removesuffix(".ko").replace("-", "_")


def main():
    with (INV / "vendor_dlkm.csv").open(newline="") as f:
        inventory = list(csv.DictReader(f))
    snapshot = read_json(VAL / "device-driver-status.json")
    dashboard = (INV / "device-status.md").read_text()
    live = {norm(m.group(1)) for line in dashboard.splitlines()
            if "🟢 Coding-BR · ativo / live" in line
            and (m := re.search(r"^\| \[([^\]]+)\]", line))}
    audits = {}
    trial_reports = {}
    for path in sorted(VAL.glob("*-trial.json")):
        obj = read_json(path)
        if obj.get("status") == "REVIEW_REQUIRED" and obj.get("stock_sha256"):
            trial_reports[obj["stock_sha256"]] = path.relative_to(ROOT).as_posix()
    priority = {"OFFLINE_RUNTIME_MATCH": 3, "OFFLINE_LAYOUT_MATCH": 3,
                "OFFLINE_MATCH_ABI_REVIEW": 2, "OFFLINE_SCOPED_MATCH": 1}
    for path in sorted(VAL.glob("*candidate.json")):
        obj = read_json(path)
        sha, state = obj.get("stock_sha256"), obj.get("status")
        if sha and state in priority:
            if sha not in audits or priority[state] > priority[audits[sha][0]]:
                audits[sha] = (state, path.relative_to(ROOT).as_posix())
    batch = read_json(REF / "nx809j-batch-review/results.json")
    supplemental = read_json(REF / "nx809j-batch-review/supplemental.json")
    trials = {}
    for row in [*batch, *supplemental.get("common_trials", []),
                *supplemental.get("composite_trials", []),
                *supplemental.get("configured_lpass_retries", []),
                *supplemental.get("kbuild_retries", [])]:
        key = norm(row["module"])
        if row.get("status") == "built" or key not in trials:
            trials[key] = row.get("status", "review")
    extra_review = "references/nx809j-zte-reconstruction-review/results.json"
    extra_trials = {norm(row["module"]): row["status"] for row in read_json(ROOT / extra_review)}
    trials.update(extra_trials)
    sm8850_review = "references/nx809j-sm8850-trial-review/results.json"
    sm8850_trials = {norm(row["module"]): row["status"] for row in read_json(ROOT / sm8850_review)}
    trials.update(sm8850_trials)
    round_review = "references/nx809j-offline-round-review/results.json"
    round_trials = {norm(row["module"]): row["status"] for row in read_json(ROOT / round_review)}
    trials.update(round_trials)
    index = read_json(REF / "nx809j-function-index/index.json")["modules"]
    leads = {norm(name): rows[0]["source_id"] for name, rows in index.items() if rows}
    legacy_root = REF / "nx809j-legacy-source-review"
    legacy_names = {norm(x["module"]): x["url"] for x in read_json(legacy_root / "name-leads.json")["matches"]}
    legacy_trials = {}
    for row in read_json(legacy_root / "trials.json"):
        if row["status"] not in ("built", "built_partial", "build_failed"):
            continue
        key = norm(row["module"])
        previous = legacy_trials.get(key)
        if previous is None or (row["status"].startswith("built") and
                not previous["status"].startswith("built")):
            legacy_trials[key] = row
    tree_root = REF / "nx809j-public-tree-review"
    tree_names = {}
    for row in read_json(tree_root / "name-matches.json"):
        url = f"https://github.com/{row['repository']}/blob/{row['revision']}/{row['path']}"
        tree_names.setdefault(norm(row["module"]), url)
    tree_trials = {}
    for row in read_json(tree_root / "trials.json"):
        if row["status"] not in ("built", "build_failed"):
            continue
        key = norm(row["module"])
        if key not in tree_trials or row["status"] == "built":
            tree_trials[key] = row["status"]
    for key, status in tree_trials.items():
        if key not in trials:
            trials[key] = status
    for item in read_json(REF / "oneplus-sm8850-recovery/sources.json"):
        if item["file"].endswith(".c"):
            leads[norm(Path(item["file"]).parent.name)] = item["url"]
    offline_reviews = {
        "cfg80211": ("abi_review", "cfg80211-wifi-review-candidate.json",
            "references/nx809j-wireless-stack/sources.json"),
        "mac80211": ("abi_review", "mac80211-wifi-review-candidate.json",
            "references/nx809j-wireless-stack/sources.json"),
        "mhi": ("abi_review", "mhi-wifi-review-candidate.json",
            "https://android.googlesource.com/kernel/google-modules/wlan/qcom/wcn6740/cnss2/+/109f2e08965e042007386ca0492fb119acaf3790/mhi/"),
        "qca_cld3_peach_v2": ("trial_partial", "qcacld3-qmi-oneplus-baseline.json",
            "https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/c36883418ca9ecd2c1e6e4a917ee319e3adaa6be/vendor/qcom/opensource/wlan/qcacld-3.0"),
        "qcom_spss": ("abi_review", "qcom-spss-compiled-provider-candidate.json",
            read_json(REF / "nx809j-qcom-spss/sources.json")[0]["source_url"]),
        "cnss2": ("offline_match", "cnss2-candidate.json",
            read_json(VAL / "cnss2-candidate.json")["source_url"]),
        "icnss2": ("offline_match", "icnss2-candidate.json",
            read_json(VAL / "icnss2-candidate.json")["source_url"]),
        "coresight_tmc": ("offline_match", "coresight-tmc-offline-review.json",
            read_json(REF / "nx809j-coresight-tmc/sources.json")[0]["source_url"]),
        "stm_core": ("abi_review", "stm-core-offline-review.json",
            read_json(REF / "nx809j-stm-core/sources.json")[0]["source_url"]),
        "qcom_glink": ("abi_review", "qcom-glink-offline-review.json",
            read_json(REF / "nx809j-qcom-glink/sources.json")[0]["source_url"]),
        "bam_dma": ("abi_review", "bam-dma-offline-review.json",
            read_json(REF / "nx809j-bam-dma/sources.json")[0]["source_url"]),
        "bcl_pmic5": ("abi_review", "bcl-pmic5-offline-review.json",
            read_json(REF / "nx809j-bcl-pmic5/sources.json")[0]["source_url"]),
        "altmode_glink": ("abi_review", "altmode-glink-offline-review.json",
            read_json(REF / "nx809j-altmode-glink/sources.json")[0]["source_url"]),
        "ipanetm": ("abi_review", "ipanetm-offline-review.json",
            read_json(REF / "nx809j-ipanetm/sources.json")[0]["source_url"]),
        "debugcc_alor": ("abi_review", "debugcc-alor-offline-review.json",
            read_json(REF / "nx809j-debugcc-alor/sources.json")[0]["source_url"]),
        "qcom_sdei": ("abi_review", "qcom-sdei-offline-review.json",
            read_json(REF / "nx809j-qcom-sdei/sources.json")[0]["source_url"]),
        "zte_reboot_ext": ("trial_partial", "zte-reboot-ext-offline-review.json",
            "https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/zte-drivers/zte_reboot_ext/zte_reboot_ext.c"),
        "gpio_keys_nubia": ("trial_partial", "gpio-keys-nubia-review-summary.json",
            "https://github.com/torvalds/linux/blob/2c85ebc57b3e1817b6ce1a6b703928e113a90442/drivers/input/keyboard/gpio_keys.c"),
        "spcom": ("abi_review", "spcom-qualcomm-offline-review.json",
            read_json(REF / "nx809j-spcom-qualcomm/sources.json")[0]["source_url"]),
        "msm_hw_fence": ("offline_match", "msm-hw-fence-offline-review.json",
            "https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/tree/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/mm-drivers/hw_fence"),
    }
    rows = []
    for item in inventory:
        key = norm(item["file"])
        state, evidence = "unmapped", ""
        if key in leads:
            state, evidence = "source_lead", "references/nx809j-function-index/index.json"
        if key in legacy_names and key not in leads:
            state, evidence = "source_lead", "references/nx809j-legacy-source-review/name-leads.json"
        if key in tree_names and key not in leads and key not in legacy_names:
            state, evidence = "source_lead", "references/nx809j-public-tree-review/name-matches.json"
        if key in legacy_trials and key not in trials:
            state = "trial_partial" if legacy_trials[key]["status"].startswith("built") else "trial_failed"
            evidence = "references/nx809j-legacy-source-review/trials.json"
        if key in trials:
            state = "trial_partial" if trials[key] == "built" else "trial_failed"
            evidence = "references/nx809j-batch-review/supplemental.json" if key not in {norm(r["module"]) for r in batch} else "references/nx809j-batch-review/results.json"
            if key in extra_trials:
                evidence = extra_review
            if key in sm8850_trials:
                evidence = sm8850_review
            if key in round_trials:
                evidence = round_review
            if key in tree_trials and key not in round_trials and key not in sm8850_trials and key not in extra_trials:
                evidence = "references/nx809j-public-tree-review/trials.json"
        if item["sha256"] in trial_reports:
            state, evidence = "trial_partial", trial_reports[item["sha256"]]
        if item["sha256"] in audits and not (item["sha256"] in trial_reports and
                audits[item["sha256"]][0] == "OFFLINE_SCOPED_MATCH"):
            audit_state, evidence = audits[item["sha256"]]
            state = {"OFFLINE_RUNTIME_MATCH": "offline_match",
                     "OFFLINE_LAYOUT_MATCH": "offline_match",
                     "OFFLINE_MATCH_ABI_REVIEW": "abi_review",
                     "OFFLINE_SCOPED_MATCH": "scoped_review"}[audit_state]
        if key in live:
            state, evidence = "device_coding_br_live", "inventory/device-status.md"
        if key == "ipclite_test" and (VAL / "ipclite-test-device-result.json").exists():
            installed = read_json(VAL / "ipclite-test-device-result.json")
            if (installed.get("status") == "PASS" and installed.get("loaded") is False
                    and snapshot["vendor_module_sha256"].get(item["file"]) == installed.get("candidate_file_sha256")
                    and key not in snapshot["loaded_modules"]):
                state, evidence = "device_installed_inactive", "docs/ipclite-test-device-trial.md"
        source_lead = leads.get(key, legacy_names.get(key, tree_names.get(key, "")))
        trial = trials.get(key, legacy_trials.get(key, {}).get("status", ""))
        if item["sha256"] in trial_reports:
            report = read_json(ROOT / trial_reports[item["sha256"]])
            if report.get("reconstruction_stage") == "PARTIAL":
                trial = "built_partial"
                source_lead = report.get("source_url", source_lead)
        # The reviewed ADSP candidate supersedes the historical failed build.
        reviewed_candidates = {
            "adsp_sleepmon": ("adsp-sleepmon-candidate.json", "adsp-sleepmon-offline-emulation.json"),
            "icnss2": ("icnss2-candidate.json", "icnss2-offline-emulation.json"),
            "pci_msm_drv": ("pci-msm-drv-candidate.json", "pci-msm-drv-offline-emulation.json"),
            "fp_goodix": ("fp-goodix-candidate.json", "fp-goodix-offline-emulation.json"),
            "pm_debug": ("pm-debug-candidate.json", "pm-debug-offline-emulation.json"),
        }
        if key in reviewed_candidates:
            candidate_file, evidence_file = reviewed_candidates[key]
            if (VAL / evidence_file).exists():
                source_lead = read_json(VAL / candidate_file).get("source_url", source_lead)
                trial = "built_abi_review"
        if key == "snd_usb_audio_qmi" and (VAL / "snd-usb-audio-qmi-core-trial.json").exists():
            source_lead = read_json(VAL / "snd-usb-audio-qmi-core-trial.json")["source_url"]
            trial = "built_partial"
        if key in offline_reviews and state != "device_coding_br_live":
            review_state, review_file, source_lead = offline_reviews[key]
            review = read_json(VAL / review_file)
            if review["stock_sha256"] != item["sha256"]:
                raise ValueError(f"Stock identity mismatch for {key}")
            state, evidence = review_state, (VAL / review_file).relative_to(ROOT).as_posix()
            trial = ("built_offline_match" if review_state == "offline_match" else
                     "built_partial" if review_state == "trial_partial" else "built_abi_review")
        if key == "icnss2" and (VAL / "icnss2-device-result.json").exists():
            installed = read_json(VAL / "icnss2-device-result.json")
            if (installed.get("status") == "PASS" and installed.get("loaded") is False
                    and snapshot["vendor_module_sha256"].get(item["file"]) == installed.get("candidate_file_sha256")
                    and key not in snapshot["loaded_modules"]):
                state, evidence = "device_installed_inactive", "docs/icnss2-device-trial.md"
        rows.append({"file": item["file"], "state": state, "evidence": evidence,
                     "source_lead": source_lead, "trial": trial})
    target = INV / "reconstruction-status.csv"
    with target.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    counts = Counter(r["state"] for r in rows)
    labels = {
        "device_coding_br_live": ("🟢", "Coding-BR ativo no snapshot / live in snapshot"),
        "device_installed_inactive": ("🟡", "Coding-BR instalado, não carregado / installed, not loaded"),
        "offline_match": ("🟡", "Comparação offline aprovada / offline match"),
        "abi_review": ("🟠", "ABI pendente / ABI review"),
        "scoped_review": ("🟠", "Comparação parcial / scoped comparison"),
        "trial_partial": ("🟠", "Build exploratório divergente / exploratory build differs"),
        "trial_failed": ("🔴", "Build exploratório falhou / exploratory build failed"),
        "source_lead": ("🔎", "Pista de fonte / source lead"),
        "unmapped": ("⚪", "Sem pista neste índice / no lead in this index"),
    }
    lines = ["# Reconstrução dos 305 módulos / Reconstruction status", "",
             f"Snapshot do aparelho / Device snapshot `{snapshot['collected_at_utc']}`.", "",
             "[CSV](reconstruction-status.csv) · [Estado físico](device-status.md) · [Registro de auditoria](../docs/driver-validation-log.md)", "",
             "A comparação offline não comprova aceitação pelo kernel ou funcionamento físico. As pistas são heurísticas. / Offline comparison does not establish kernel acceptance or hardware behavior. Leads are heuristic.", "",
             "| Estado / State | Quantidade / Count |", "|---|---:|"]
    for key, (icon, label) in labels.items():
        lines.append(f"| {icon} {label} | {counts[key]} |")
    lines += ["", "| Módulo / Module | Estado / State | Evidência / Evidence |", "|---|---|---|"]
    for row in rows:
        icon, label = labels[row["state"]]
        evidence = f"[Registro / Record](../{row['evidence']})" if row["evidence"] else "—"
        if row["file"] == "snd-usb-audio-qmi.ko":
            label = "Candidata offline, 22/22 funções nomeadas, 64/67 CRCs, hardware e carregamento pendentes / offline candidate, hardware and loading pending"
        lines.append(f"| `{row['file']}` | {icon} {label} | {evidence} |")
    (INV / "reconstruction-status.md").write_text("\n".join(lines) + "\n")
    print("Snapshot", snapshot["collected_at_utc"], "Modules", len(rows), dict(sorted(counts.items())))


if __name__ == "__main__":
    main()
