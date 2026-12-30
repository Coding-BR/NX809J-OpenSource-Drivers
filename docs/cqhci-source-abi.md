# CQHCI · Reconstrução offline / Offline reconstruction

## Português

O `cqhci` implementa a interface de fila de comandos do controlador MMC. A candidata usa as fontes públicas OnePlus SM8850 na revisão fixada no [registro de origem](../references/nx809j-cqhci-source-abi/evidence.json). A configuração seleciona a implementação genérica de criptografia usada na referência NX809J. A rotina QTI presente na compilação é um stub que retorna zero, como na referência comparada.

As 26/26 funções coincidem em bytes e chamadas externas diretas. Os 37/37 CRCs de importação foram gerados de objetos das fontes do kernel local. As 6/6 exportações coincidem em CRC e prefixo KCFI. A comparação de seções de runtime normalizadas e de dependências passou.

O módulo não foi assinado nem instalado. A aceitação pelo kernel e o funcionamento do controlador físico seguem sem teste.

[Relatório](../validation/source-abi/cqhci/report.json) · [Funções](../validation/source-abi/cqhci/functions.json) · [Runtime](../validation/source-abi/cqhci/runtime.json) · [KCFI](../validation/source-abi/cqhci/kcfi.json) · [Código](../drivers/cqhci/)

## English

`cqhci` implements the MMC host command-queue interface. The candidate uses the pinned public OnePlus SM8850 sources in the [source record](../references/nx809j-cqhci-source-abi/evidence.json). The build selects generic crypto as in the NX809J reference. The QTI routine is a zero-returning stub, as in the compared reference.

All 26 functions match in raw bytes and direct external calls. All 37 import CRCs were generated from local kernel source objects. All six exports match in CRC and KCFI prefix. Normalized runtime sections and dependencies match.

The module remains unsigned and uninstalled. Kernel acceptance and physical controller operation remain untested.

## Reprodução / Reproduction

~~~sh
python3 tools/build_source_diagnostic.py --module cqhci --reference nx809j-cqhci-source-abi \
  --kernel-source /path/kernel_platform/common --kernel-out /path/prepared-kernel-output \
  --stock /path/full_vendor_boot/cqhci.ko --test-python /path/venv/bin/python3 \
  --output /path/new-output
~~~

Requer Clang Android 19 r536225, Kbuild ARM64, `modprobe` e pyelftools. / Requires Android Clang 19 r536225, ARM64 Kbuild, `modprobe` and pyelftools.
