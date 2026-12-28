# q6_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Ensaio no aparelho / Device trial](q6-dlkm-device-trial.md)

## Português

**Correspondência offline.** As oito funções, os sete CRCs de importação e os seis CRCs de exportação coincidem. As seções e relocações normalizadas e as classes de exportação também coincidem. Os 12 cenários simulados das funções de notificação passaram. A assinatura PKCS#7 local foi verificada. Duas compilações independentes produziram arquivos idênticos.

O fonte dos notificadores atômicos e bloqueantes foi encontrado na árvore original e conferido com a revisão pública indicada nas fontes. O pequeno arquivo de entrada reproduz a inicialização e a saída vazias observadas no binário. Os testes simulam as cadeias do kernel. A aceitação pelo kernel e o funcionamento no aparelho permanecem sem teste. Nenhum módulo foi instalado ou carregado.

[Fontes](../references/nx809j-q6-dlkm/SOURCE.md) · [Código](../drivers/q6_dlkm/) · [Auditoria](../validation/q6-dlkm-candidate.json) · [Funções](../validation/q6-dlkm-function-comparison.json) · [Seções](../validation/q6-dlkm-runtime-comparison.json) · [Exportações](../validation/q6-dlkm-export-classes.json) · [Emulação](../validation/q6-dlkm-emulation.json) · [Reprodução](../validation/q6-dlkm-reproducibility.json) · [Certificado](../certificates/coding-br-q6-dlkm.pem)

## English

**Offline match.** All eight functions, seven import CRCs and six export CRCs match. Normalized sections, relocations and export classes also match. All 12 simulated notifier cases passed. The local PKCS#7 signature was verified. Two independent builds produced identical files.

The atomic and blocking notifier source was found in the original tree and checked against the public revision recorded in the source notes. The entry wrapper reproduces the empty initialization and exit observed in the binary. Tests simulate kernel notifier chains. Kernel acceptance and device behavior remain untested. No module was installed or loaded.

[Sources](../references/nx809j-q6-dlkm/SOURCE.md) · [Code](../drivers/q6_dlkm/) · [Audit](../validation/q6-dlkm-candidate.json) · [Functions](../validation/q6-dlkm-function-comparison.json) · [Sections](../validation/q6-dlkm-runtime-comparison.json) · [Exports](../validation/q6-dlkm-export-classes.json) · [Emulation](../validation/q6-dlkm-emulation.json) · [Reproduction](../validation/q6-dlkm-reproducibility.json) · [Certificate](../certificates/coding-br-q6-dlkm.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/q6_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_q6_dlkm.sh
~~~

Android Clang 12833971, pyelftools e Unicorn / Android Clang 12833971, pyelftools and Unicorn.
