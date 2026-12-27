# platform_mpam · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Correspondência de execução offline.** O módulo expõe controles de particionamento e monitoramento de recursos de memória da plataforma.

- A fonte OnePlus SM8850 e o cabeçalho fixado coincidem em 11/11 funções, nas seções e relocações comparadas.
- Os 34 CRCs de importação e as exportações coincidem. Sete símbolos foram conferidos no provedor original `mpam.ko`.
- Duas compilações limpas produziram arquivos idênticos.
- O prefixo de `vermagic` difere. A candidata está sem assinatura. A aceitação pelo kernel e os controles físicos seguem sem teste. Nada foi instalado.

[Fontes](../references/nx809j-platform-mpam/SOURCE.md) · [Código](../drivers/platform_mpam/) · [Auditoria](../validation/platform-mpam-candidate.json) · [Relocações](../validation/platform-mpam-runtime.json) · [Reprodução](../validation/platform-mpam-reproducibility.json)

Para repetir, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `PROVIDER`, `TEST_PYTHON` e `OUT`, depois execute `tools/build_platform_mpam.sh`. `STOCK` e `PROVIDER` devem apontar para os módulos originais locais `platform_mpam.ko` e `mpam.ko`. Use uma saída nova. O script não acessa o aparelho.

## English

**Offline runtime match.** The module exposes platform memory-resource partitioning and monitoring controls.

- The pinned OnePlus SM8850 source and header match 11/11 functions and the compared sections and relocations.
- All 34 import CRCs and exports match. Seven symbols were checked against the original `mpam.ko` provider.
- Two clean builds produced identical files.
- The `vermagic` prefix differs. The candidate is unsigned. Kernel acceptance and physical controls remain untested. Nothing was installed.

[Sources](../references/nx809j-platform-mpam/SOURCE.md) · [Code](../drivers/platform_mpam/) · [Audit](../validation/platform-mpam-candidate.json) · [Relocations](../validation/platform-mpam-runtime.json) · [Reproducibility](../validation/platform-mpam-reproducibility.json)

To repeat, set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `PROVIDER`, `TEST_PYTHON` and `OUT`, then run `tools/build_platform_mpam.sh`. `STOCK` and `PROVIDER` must point to the original local `platform_mpam.ko` and `mpam.ko` files. Use a new output directory. The script does not access the phone.
