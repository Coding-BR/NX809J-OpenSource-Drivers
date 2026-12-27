# phy-generic · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Candidato offline.** Transceptor USB genérico. 32/32 entradas de versão, 5/5 CRCs de exportação e 13/14 funções com bytes idênticos. A função usb_phy_generic_register usa uma sequência diferente de inicialização da estrutura. A emulação comparou os campos enviados a platform_device_register_full. As seções .text e .init.eh_frame e as relocações de .rela.text diferem.

[Fontes](../references/linux-phy-generic/SOURCE.md) · [Código](../drivers/phy_generic/) · [Auditoria](../validation/phy-generic-candidate.json) · [Emulação](../validation/phy-generic-register-emulation.json) · [Seções](../validation/phy-generic-runtime-comparison.json) · [Funções](../validation/phy-generic-function-comparison.json).

Versão `coding-br-phy-generic-1` · Build ID `883520acd87055d6b13690c4e5148af623980768` · SHA-256 assinado `e047545a784bca0b593704ad774429c7d533c9e13174a81255a7a84b8363e873`.

A assinatura PKCS#7 foi verificada com o [certificado público Coding-BR](../certificates/coding-br-phy-generic.pem). Os CRCs de importação vieram da tabela diagnóstica de módulos originais. O prefixo de release de vermagic difere, enquanto os demais campos coincidem. A regra [same_magic](https://github.com/gregkh/linux/blob/v6.12.23/kernel/module/version.c) ignora o prefixo quando há CRCs. A aceitação real pelo kernel e o funcionamento no aparelho permanecem pendentes. Nenhum módulo foi instalado nesta rodada.

Para reproduzir o build, prepare a [toolchain](../references/android-clang-r536225/SOURCE.md), o kernel e a tabela diagnóstica correspondentes. Execute com diretório de saída novo

~~~sh
KERNEL_SOURCE=/caminho/kernel KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/simbolos-diagnosticos.symvers STOCK=/caminho/phy-generic.ko \
OUT=/caminho/saida-nova TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_phy_generic.sh
~~~

O Python de teste requer pyelftools, e Unicorn 2.1.2 para a emulação. A assinatura exige uma chave privada local e o `scripts/sign-file` do kernel. As chaves privadas não são publicadas. Os hashes do build podem variar com os caminhos e a configuração.

## English

**Offline candidate.** Generic USB transceiver. 32/32 version entries, 5/5 export CRCs and 13/14 function byte sequences match. usb_phy_generic_register initializes the structure with a different instruction sequence. Emulation compared the fields passed to platform_device_register_full. .text, .init.eh_frame and .rela.text differ.

[Source](../references/linux-phy-generic/SOURCE.md) · [Code](../drivers/phy_generic/) · [Audit](../validation/phy-generic-candidate.json) · [Emulação](../validation/phy-generic-register-emulation.json) · [Sections](../validation/phy-generic-runtime-comparison.json) · [Functions](../validation/phy-generic-function-comparison.json).

The public Coding-BR certificate verified the local PKCS#7 signature. Import CRCs came from the existing diagnostic table of original modules. The release prefix in vermagic differs while the remaining fields match. Kernel acceptance and physical behavior remain untested. No module was installed in this round. The build command above requires the matching toolchain, kernel configuration and diagnostic symbol table. Private keys stay local.
