# kmparam · Correspondência offline / Offline match

## Português

O código foi reconstruído da desmontagem ARM64 do módulo do NX809J. O parâmetro `mode` seleciona `g_boot_mode` pelos prefixos `ffbm-99`, `ffbm-02`, `recovery` e `charger`. O parâmetro `debug_policy` permanece independente e fornece os bits consultados pelos indicadores. A separação foi confirmada pelos endereços das variáveis e pelas comparações em emulação.

Os 6 CRCs importados foram gerados das fontes do kernel. Os 11 CRCs exportados e os metadados comparados coincidem. As 13/13 funções coincidem em bytes e destinos das chamadas externas diretas. As comparações de seções normalizadas e de layout passaram após alinhar a ordem das declarações.

A emulação ARM64 comparou 13 modos e 1.290 combinações de indicadores, com `printk` e `strncmp` simulados, sem divergências observadas. Os testes locais em C também passaram. Não houve assinatura, instalação ou teste no aparelho. A aceitação pelo kernel e o acesso real ao IMEM continuam sem validação.

[Código](../drivers/kmparam/) · [Fontes e hashes](../references/nx809j-boot-candidates/kmparam.json) · [Resultado](../validation/kmparam-source-abi-candidate.json) · [Funções](../validation/kmparam-source-abi-functions.json) · [Runtime](../validation/kmparam-source-abi-runtime.json) · [Layout](../validation/kmparam-source-abi-layout.json) · [CRCs](../validation/kmparam-source-abi-providers.json) · [Emulação](../validation/kmparam-source-abi-emulation.json)

## English

The source was reconstructed from the NX809J ARM64 module disassembly. The `mode` parameter selects `g_boot_mode` by prefix. The independent `debug_policy` parameter supplies the flag bits. Variable addresses and emulation confirmed the distinction.

All six import CRCs were generated from kernel source. All 11 export CRCs and compared metadata match. All 13 functions match in raw bytes and direct external calls. Normalized section and layout comparisons passed after aligning declaration order.

ARM64 emulation compared 13 modes and 1,290 flag combinations with modeled `printk` and `strncmp`, with no observed differences. Host C tests passed. No signing, installation or device testing occurred. Kernel acceptance and real IMEM access remain unverified.

## Reproduzir / Reproduce

Com o ambiente de compilação preparado e os caminhos apontando para os arquivos locais, use um diretório de saída novo e sem espaços. / With the prepared build environment and local paths set, use a new output directory without spaces.

```sh
OUT=/tmp/kmparam-review bash tools/build_boot_candidate.sh kmparam
"$TEST_PYTHON" tools/test_kmparam_emulation.py \
  --stock "$VENDOR_BOOT/kmparam.ko" --candidate /tmp/kmparam-review/module/kmparam.ko
cc -Wall -Wextra -Werror drivers/kmparam/tests/host_test.c -o /tmp/kmparam-host-test
/tmp/kmparam-host-test
```

`KERNEL_SOURCE`, `KERNEL_OUT`, `VENDOR_BOOT`, `BOOT_MANIFEST` e `TEST_PYTHON` seguem o [processo de compilação](boot-qseecom-dma-reconstruction.md). A correspondência offline ainda exige validação no aparelho. / These variables follow the linked build process. The offline match still requires device validation.
