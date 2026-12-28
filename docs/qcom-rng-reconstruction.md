# qcom-rng · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-rng-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** Gerador de números aleatórios Qualcomm. 26/26 entradas de versão, 12/12 funções com bytes idênticos, seções selecionadas e relocações normalizadas coincidentes. Dez cenários de leitura, geração, relógio e erros foram simulados.

[Fontes](../references/linux-qcom-rng/SOURCE.md) · [Código](../drivers/qcom_rng/) · [Auditoria](../validation/qcom-rng-candidate.json) · [Teste local](../validation/qcom-rng-host-test.txt) · [Seções](../validation/qcom-rng-runtime-comparison.json) · [Funções](../validation/qcom-rng-function-comparison.json).

Versão `coding-br-qcom-rng-1` · Build ID `4628fae18ae3b5f1bb01f6540b84b5a7949f2b0c` · SHA-256 assinado `1f84d5a0d2cff5755e7bbe3a522725113c6c71c9089f05d0c4a8a459b2954e97`.

A assinatura PKCS#7 foi verificada com o [certificado público Coding-BR](../certificates/coding-br-qcom-rng.pem). Os CRCs de importação vieram da tabela diagnóstica de módulos originais. O prefixo de release de vermagic difere, enquanto os demais campos coincidem. A regra [same_magic](https://github.com/gregkh/linux/blob/v6.12.23/kernel/module/version.c) ignora o prefixo quando há CRCs. A aceitação real pelo kernel e o funcionamento no aparelho permanecem pendentes. Nenhum módulo foi instalado nesta rodada.

Para reproduzir o build, prepare a [toolchain](../references/android-clang-r536225/SOURCE.md), o kernel e a tabela diagnóstica correspondentes. Execute com diretório de saída novo

~~~sh
KERNEL_SOURCE=/caminho/kernel KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/simbolos-diagnosticos.symvers STOCK=/caminho/qcom-rng.ko \
OUT=/caminho/saida-nova TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_qcom_rng.sh
~~~

O Python de teste requer pyelftools. A assinatura exige uma chave privada local e o `scripts/sign-file` do kernel. As chaves privadas não são publicadas. Os hashes do build podem variar com os caminhos e a configuração.

## English

**Offline candidate.** Qualcomm random number generator. 26/26 version entries and 12/12 function byte sequences match. Selected sections and normalized relocations match. Ten read, generation, clock and error scenarios were simulated.

[Source](../references/linux-qcom-rng/SOURCE.md) · [Code](../drivers/qcom_rng/) · [Audit](../validation/qcom-rng-candidate.json) · [Teste local](../validation/qcom-rng-host-test.txt) · [Sections](../validation/qcom-rng-runtime-comparison.json) · [Functions](../validation/qcom-rng-function-comparison.json).

The public Coding-BR certificate verified the local PKCS#7 signature. Import CRCs came from the existing diagnostic table of original modules. The release prefix in vermagic differs while the remaining fields match. Kernel acceptance and physical behavior remain untested. No module was installed in this round. The build command above requires the matching toolchain, kernel configuration and diagnostic symbol table. Private keys stay local.
