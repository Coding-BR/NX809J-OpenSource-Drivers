# zte_ramdisk_reboot

## Português

A reconstrução permanece **parcial**. A candidata está em [drivers/zte_ramdisk_reboot](../drivers/zte_ramdisk_reboot/). A referência é o módulo original do NX809J, SHA-256 `598d5862b03a7f1fdc60318ca53fb6837716662c591991390e6f946aafb2d740`.

- O Kbuild gerou 30/30 CRCs de importação a partir do kernel local, incluindo `module_layout`.
- O CRC exportado de `zte_ramdisk_reboot_write` coincide com o original, `0x202c6005`. A assinatura candidata `int (u8 *ptr, int len)` foi confirmada pelo compilador após uma busca limitada que considerou também os nomes dos parâmetros. O CRC sozinho não prova que essa seja a única assinatura possível.
- A emulação ARM64 comparou 1.464 casos com serviços do kernel simulados. Foram 432 de escrita, 96 de extração, 120 de varredura, 600 de varredura com entradas variadas e 216 de inicialização. Não houve divergências nos resultados observados.
- Oito de 13 funções coincidem em bytes brutos e chamadas externas diretas. O layout e as seções normalizadas ainda divergem. A verificação estrita rejeita a candidata.

O código deriva da reconstrução anterior do projeto e da análise do ELF original. A [fonte SM8850 revisada](zte-source-leads.md) não foi incorporada. O [manifesto](../references/nx809j-boot-candidates/zte_ramdisk_reboot.json) registra arquivos, hashes, licenças e origens. A emulação não verifica concorrência, serviços reais do kernel ou hardware. Nenhum módulo foi instalado ou carregado.

[Diagnóstico](../validation/zte-ramdisk-reboot-diagnostic.json) · [Emulação](../validation/zte-ramdisk-reboot-arm64-emulation.json) · [Busca de parâmetros](../validation/zte-ramdisk-reboot-parameter-names.json) · [Funções](../validation/zte-ramdisk-reboot-functions.json) · [Layout](../validation/zte-ramdisk-reboot-layout.json) · [Provedores](../validation/zte-ramdisk-reboot-source-providers.json)

### Reprodução offline

Prepare o kernel e as ferramentas conforme o [processo de compilação](boot-qseecom-dma-reconstruction.md). Configure `KERNEL_SOURCE`, `KERNEL_OUT`, `VENDOR_BOOT`, `BOOT_MANIFEST` e `TEST_PYTHON`. O Python de emulação precisa de `tools/requirements-zte-misc-emulation.txt`.

```sh
export EMULATION_PYTHON=/caminho/para/python-com-unicorn
export OUT=/caminho/novo/ramdisk-diagnostic
bash tools/build_zte_ramdisk_diagnostic.sh
python3 tools/probe_zte_ramdisk_parameter_names.py \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --output /caminho/novo/parametros.json
```

A busca examinou 1.440 combinações de tipos e 183 nomes possíveis para cada parâmetro, totalizando 48.224.160 combinações. A [busca anterior](../validation/zte-ramdisk-reboot-export-types.json) usava nomes fixos.

## English

The reconstruction remains **partial**. All 30 import CRCs and the exported CRC `0x202c6005` match. The candidate signature `int (u8 *ptr, int len)` was compiler-confirmed after a bounded search including parameter names. CRC equality does not establish a unique original signature.

Selected ARM64 emulation paths passed 1,464 cases with modeled kernel services. Eight of 13 functions match in raw bytes and direct external calls. Normalized layout and runtime sections still differ, so the strict gate rejects the candidate. No installation or device test occurred. The sources, reports and reproduction commands above apply to both languages.
