# qce50_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qce50-dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline.** O driver controla o mecanismo criptográfico Qualcomm e suas transferências SPS. A compilação local apresentou 59/59 funções idênticas em bytes, 78/78 CRCs de importação e 19/19 exportações iguais ao original. As seções e relocações comparadas coincidiram. Os 13 CRCs SPS também coincidiram com as exportações do `sps_drv` original. Passaram 15 verificações simuladas das decisões de capacidades, interrupções e limpeza de estatísticas. A assinatura PKCS#7 Coding-BR foi verificada localmente. A dependência `sps_drv` coincide com o original após identificar os símbolos exportados pelo provedor.

O prefixo de release de `vermagic` difere. O kernel de compilação não tinha seu `Module.symvers` completo, por isso foi usada a tabela diagnóstica de símbolos. A compilação não gerou BTF por falta de `vmlinux`. Aceitação pelo kernel do aparelho, inicialização do hardware, criptografia real e comportamento do firmware permanecem sem teste. Nenhuma instalação ou gravação no aparelho foi feita.

[Fontes](../references/nx809j-qce50-dlkm/SOURCE.md) · [Código](../drivers/qce50_dlkm/) · [Auditoria](../validation/qce50-dlkm-candidate.json) · [SPS](../validation/qce50-dlkm-sps-abi.json) · [Funções](../validation/qce50-dlkm-function-comparison.json) · [Seções](../validation/qce50-dlkm-runtime-comparison.json) · [Certificado](../certificates/coding-br-qce50-dlkm.pem)

## English

**Offline match.** The driver controls the Qualcomm crypto engine and its SPS transfers. The local build matched 59/59 function byte sequences, 78/78 import CRCs and 19/19 exports. Compared sections and relocations matched. All 13 SPS CRCs also matched the original `sps_drv` exports. Fifteen simulated capability, interrupt and statistics-reset checks passed. The local Coding-BR PKCS#7 signature was verified. The `sps_drv` dependency matches stock after identifying the provider exports.

The `vermagic` release prefix differs. The build kernel lacked its complete `Module.symvers`, so the diagnostic symbol table was used. BTF was skipped because `vmlinux` was unavailable. Device kernel acceptance, hardware initialization, real cryptography and firmware behavior remain untested. No installation or device write was performed.

[Sources](../references/nx809j-qce50-dlkm/SOURCE.md) · [Code](../drivers/qce50_dlkm/) · [Audit](../validation/qce50-dlkm-candidate.json) · [SPS](../validation/qce50-dlkm-sps-abi.json) · [Functions](../validation/qce50-dlkm-function-comparison.json) · [Sections](../validation/qce50-dlkm-runtime-comparison.json) · [Certificate](../certificates/coding-br-qce50-dlkm.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qce50_dlkm.ko SPS_PROVIDER=/path/sps_drv.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qce50_dlkm.sh
~~~

Use Android Clang 19 r536225, an ARM64 kernel build tree, and Python with pyelftools. The script only builds and compares locally. The private signing key is excluded from the repository.
