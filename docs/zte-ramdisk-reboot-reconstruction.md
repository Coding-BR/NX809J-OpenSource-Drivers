# zte_ramdisk_reboot

## Português

A reconstrução permanece **parcial**. A candidata está em [drivers/zte_ramdisk_reboot](../drivers/zte_ramdisk_reboot/). A comparação utiliza o módulo original do NX809J, SHA-256 `598d5862b03a7f1fdc60318ca53fb6837716662c591991390e6f946aafb2d740`.

- O Kbuild gerou os 30 CRCs de importação, incluindo `module_layout`, a partir do kernel local. Todos coincidem com o original.
- A emulação ARM64 comparou 1.464 casos com serviços do kernel simulados. Foram 432 casos da escrita NVMEM, 96 de extração, 120 de varredura, 600 de varredura com entradas variadas e 216 de inicialização. Nenhum apresentou divergência nos resultados observados.
- Oito de 13 funções coincidem em bytes brutos e chamadas externas diretas. A comparação de layout permanece divergente.
- A exportação `zte_ramdisk_reboot_write` usa a classe comum `EXPORT_SYMBOL`. O CRC original é `0x202c6005` e o gerado é `0x478f535b`. Uma matriz de 1.440 combinações de tipos primitivos não encontrou o CRC original. A assinatura de tipos original continua desconhecida.

A emulação cobre caminhos selecionados e compara retornos, buffers e chamadas simuladas. Ela não valida o kernel real, concorrência, hardware ou todos os argumentos internos do kernel. Nenhum módulo foi instalado ou carregado nesta rodada.

O código deriva da reconstrução anterior do projeto e da análise do ELF original. A [fonte SM8850 revisada](zte-source-leads.md) não foi incorporada. O [manifesto](../references/nx809j-boot-candidates/zte_ramdisk_reboot.json) registra os arquivos, hashes, licenças e origens do kernel. Um arquivo do kernel está identificado pelo caminho local porque o hash difere da referência pública consultada.

[Diagnóstico](../validation/zte-ramdisk-reboot-diagnostic.json) · [Emulação](../validation/zte-ramdisk-reboot-arm64-emulation.json) · [Tipos](../validation/zte-ramdisk-reboot-export-types.json) · [Funções](../validation/zte-ramdisk-reboot-functions.json) · [Layout](../validation/zte-ramdisk-reboot-layout.json) · [Provedores](../validation/zte-ramdisk-reboot-source-providers.json)

### Reprodução offline

Prepare o kernel e as ferramentas conforme o [processo de compilação](boot-qseecom-dma-reconstruction.md). Configure `KERNEL_SOURCE`, `KERNEL_OUT`, `VENDOR_BOOT`, `BOOT_MANIFEST` e `TEST_PYTHON`. O Python de emulação precisa de `tools/requirements-zte-misc-emulation.txt`.

```sh
export EMULATION_PYTHON=/caminho/para/python-com-unicorn
export OUT=/caminho/novo/ramdisk-diagnostic
bash tools/build_zte_ramdisk_diagnostic.sh
```

O script preserva os relatórios quando a verificação estrita rejeita a candidata. Para repetir a busca de tipos, execute `python3 tools/probe_zte_ramdisk_export_types.py --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" --output /caminho/novo/tipos.json`.

## English

The reconstruction remains **partial**. All 30 import CRCs were generated from local kernel sources and match. Selected ARM64 emulation paths passed 1,464 cases with modeled kernel services. Eight of 13 functions match in raw bytes and direct external calls. Layout still differs.

The ordinary exported symbol `zte_ramdisk_reboot_write` has stock CRC `0x202c6005` and candidate CRC `0x478f535b`. A bounded matrix of 1,440 primitive type combinations found no match. The original type signature remains unresolved. The candidate was not installed or loaded. The reports and reproduction steps above apply to both languages.
