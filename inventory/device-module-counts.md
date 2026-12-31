# Contagem real de módulos / Actual module count

Coleta somente de leitura no NX809J, slot ativo `_a`, concluída em 31/12/2026 às 03:53 UTC. A coleta ocorreu em etapas durante o mesmo boot.

| Medida / Measure | Quantidade / Count |
|---|---:|
| Nomes internos únicos nos arquivos do slot ativo / Unique internal names in active-slot files | **518** |
| Módulos carregados em `/proc/modules` / Loaded modules | **510** |
| Nomes presentes e não carregados / Present names not loaded | 8 |
| Entradas de arquivos, incluindo cópias / File entries including copies | 744 |
| SHA-256 distintos entre essas entradas / Distinct file hashes | 713 |

| Origem dos arquivos / File source | Entradas / Entries |
|---|---:|
| `vendor_dlkm` | 305 |
| `system_dlkm` | 103 |
| `vendor_boot_a` (ramdisks) | 335 |
| `/vendor/ifas.ko` | 1 |

Os 510 nomes carregados foram encontrados nos arquivos examinados. As cópias nas imagens de boot podem diferir das versões em `vendor_dlkm`. Um hash de arquivo não mede os bytes do módulo na memória do kernel.

Os oito nomes presentes e não carregados são `can_bcm`, `can_gw`, `can_raw`, `icnss2`, `ipclite_test`, `kheaders`, `ptp_kvm` e `zte_fingerprint`.

A contagem não inclui drivers embutidos no kernel, dados de armazenamento não examinados nem arquivos exclusivos do slot inativo. Ela não representa a quantidade de drivers reconstruídos. O [painel Coding-BR](device-status.md) continua classificando os 305 arquivos de `vendor_dlkm`.

[Inventário por nome interno, arquivo e hash](../validation/device-module-inventory.json) · [Ferramenta de contagem](../tools/inventory_live_modules.py)

Uma nova [checagem dos nomes carregados](../validation/device-loaded-names-check.json) em 2026-12-31T15:50:24.034393+00:00 encontrou 510 nomes em /proc/modules, todos iguais aos da coleta anterior. Os hashes das imagens de boot não foram coletados nessa checagem. [Repetir a checagem](../tools/check_loaded_module_names.py).

A [fresh loaded-name check](../validation/device-loaded-names-check.json) found the same 510 names in /proc/modules. Boot-image hashes were not reread by this check.

### Método

Foram lidos os arquivos das partições montadas, `/proc/modules` e as imagens `vendor_boot_a`, `boot_a` e `init_boot_a`. Os hashes dos arquivos extraídos foram comparados aos hashes obtidos no aparelho. Os nomes vieram de `modinfo -F name` nos arquivos ELF. O script recebe os hashes e as árvores extraídas por `--tree`, além das imagens e da coleta de `/proc/modules`. Requer `modinfo` e `lz4`.

### English

The active-slot inventory contains **518 unique internal module names**, with **510 loaded**. Its 744 file entries include copies and represent 713 distinct file hashes. All loaded names were found in the examined files. The count excludes built-in drivers, the inactive slot and unexamined storage. It does not count reconstructed drivers. The Coding-BR dashboard covers the 305 `vendor_dlkm` files.
