# qcedev-mod_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcedev-mod-dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline com revisão de dependência pendente.** O módulo oferece a interface de dispositivo para operações criptográficas QCE. As 46/46 funções coincidem em bytes, assim como os 91/91 CRCs de importação. As seções e relocações comparadas coincidem. O módulo não exporta símbolos. Passaram 22 verificações simuladas de parâmetros. A assinatura PKCS#7 Coding-BR foi verificada localmente.

Os 11 CRCs QCE coincidem com as exportações do `qce50_dlkm` original e reconstruído. A lista de dependências coincide com a original. Para gerar essa lista, a propriedade de `mem_buf_dma_buf_exclusive_owner` foi inferida a partir dos nomes das dependências do original. Seu CRC de importação coincide, mas a exportação do provedor `mem_buf_dev` ainda precisa ser conferida em seu binário. Por isso a revisão de ABI permanece aberta.

O prefixo de release de `vermagic` difere. A compilação usou a tabela diagnóstica e não gerou BTF por falta de `vmlinux`. Aceitação pelo kernel, operações criptográficas reais e caminhos de DMA/SMMU permanecem sem teste. Nenhuma instalação ou gravação no aparelho foi feita.

[Fontes](../references/nx809j-qcedev-mod-dlkm/SOURCE.md) · [Código](../drivers/qcedev-mod_dlkm/) · [Auditoria](../validation/qcedev-mod-dlkm-candidate.json) · [ABI QCE](../validation/qcedev-mod-dlkm-qce-abi.json) · [Funções](../validation/qcedev-mod-dlkm-function-comparison.json) · [Seções](../validation/qcedev-mod-dlkm-runtime-comparison.json) · [Certificado](../certificates/coding-br-qcedev-mod-dlkm.pem)

## English

**Offline match with dependency review pending.** The module provides the QCE cryptographic device interface. All 46 functions match in bytes, as do all 91 import CRCs. Compared sections and relocations match. The module exports no symbols. Twenty-two simulated parameter checks passed. The local Coding-BR PKCS#7 signature was verified.

All 11 QCE CRCs match the original and rebuilt `qce50_dlkm` exports. The dependency list matches stock. To generate it, ownership of `mem_buf_dma_buf_exclusive_owner` was inferred from stock dependency names. Its import CRC matches, but the `mem_buf_dev` provider export still needs an independent binary check. ABI review therefore remains open.

The `vermagic` release prefix differs. The build used a diagnostic symbol table and skipped BTF because `vmlinux` was unavailable. Device kernel acceptance, real cryptographic operations and DMA/SMMU paths remain untested. No installation or device write was performed.

[Sources](../references/nx809j-qcedev-mod-dlkm/SOURCE.md) · [Code](../drivers/qcedev-mod_dlkm/) · [Audit](../validation/qcedev-mod-dlkm-candidate.json) · [QCE ABI](../validation/qcedev-mod-dlkm-qce-abi.json) · [Functions](../validation/qcedev-mod-dlkm-function-comparison.json) · [Sections](../validation/qcedev-mod-dlkm-runtime-comparison.json) · [Certificate](../certificates/coding-br-qcedev-mod-dlkm.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcedev-mod_dlkm.ko QCE_PROVIDER=/path/qce50_dlkm.ko \
OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qcedev_mod_dlkm.sh
~~~

Use Android Clang 19 r536225, an ARM64 kernel build tree and Python with pyelftools. The script builds and compares locally.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-qcedev-mod-dlkm-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
