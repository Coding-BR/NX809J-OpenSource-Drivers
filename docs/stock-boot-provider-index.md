# Índice dos módulos originais / Stock module index

## Português

A coleta original do NX809J contém 305 módulos em `vendor_dlkm` e 335 em `vendor_boot`. Há 224 nomes com SHA-256 idêntico nas duas partições. A união contém 416 módulos distintos, incluindo 111 exclusivos de `vendor_boot`. O [inventário adicional](../inventory/vendor_boot_only.csv) registra nomes e hashes. O inventário de 305 módulos e seus estados de reconstrução continuam separados em [reconstruction-status](../inventory/reconstruction-status.md).

O [índice de ABI](../validation/stock-boot-and-dlkm-abi-index.json) compara as importações com as exportações dos módulos originais. Foram encontradas 580 importações adicionais de `vendor_dlkm` atendidas pelos 111 módulos exclusivos de `vendor_boot`. Na união inteira, 1.073 importações correspondem a esses provedores e 1.894 a provedores de `vendor_dlkm`. Outras 20.579 não têm exportação de módulo correspondente neste índice e podem vir do kernel integrado.

Os números representam relações estáticas entre binários da coleta. Não demonstram que os 416 módulos foram reconstruídos ou carregados. Três candidatos adicionais passaram na comparação offline, [gh_mem_notifier](gh-mem-notifier-reconstruction.md), [qcom_ipc_logging](qcom-ipc-logging-reconstruction.md) e [gh_msgq](gh-msgq-reconstruction.md). [deferred-free-helper](deferred-free-helper-reconstruction.md) tem uma divergência de CRC de origem.

## English

The original NX809J snapshot contains 305 `vendor_dlkm` modules and 335 `vendor_boot` modules. There are 224 names with identical SHA-256 hashes in both partitions. Their union contains 416 distinct modules, including 111 exclusive to `vendor_boot`. The [additional inventory](../inventory/vendor_boot_only.csv) records names and hashes. The 305-module reconstruction status remains separate in [reconstruction-status](../inventory/reconstruction-status.md).

The [ABI index](../validation/stock-boot-and-dlkm-abi-index.json) compares imports against original module exports. The 111 boot-only providers account for 580 additional matching `vendor_dlkm` imports. Across the union, 1,073 imports match boot-only providers and 1,894 match `vendor_dlkm` providers. Another 20,579 have no matching module export in the index and may be built into the kernel.

These are static relationships in the captured binaries. The counts do not establish reconstruction or loading of all 416 modules. Three additional candidates passed offline comparison, [gh_mem_notifier](gh-mem-notifier-reconstruction.md), [qcom_ipc_logging](qcom-ipc-logging-reconstruction.md) and [gh_msgq](gh-msgq-reconstruction.md). [deferred-free-helper](deferred-free-helper-reconstruction.md) has one source CRC mismatch.

## Reproduzir / Reproduce

~~~sh
python3 tools/audit_vendor_boot_providers.py \
 --vendor-dlkm /path/verified-vendor-dlkm --vendor-boot /path/full_vendor_boot \
 --boot-manifest /path/FULL_VENDOR_BOOT_MANIFEST.json \
 --output /path/new-index.json --inventory-output /path/new-boot-only.csv
~~~

O script verifica os hashes das duas coletas antes da comparação. / The script verifies both snapshot hashes before comparison.

## Candidatos adicionais / Additional candidates

[SDAM](nvmem-spmi-sdam-reconstruction.md) · [Hardware spinlock](qcom-hwspinlock-reconstruction.md) · [Reboot reason](qcom-reboot-reason-reconstruction.md). Comparações offline aprovadas, sem instalação. / Offline comparisons passed, without installation.
