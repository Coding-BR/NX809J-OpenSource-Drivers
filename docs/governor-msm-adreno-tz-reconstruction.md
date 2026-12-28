# governor_msm_adreno_tz · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](governor-msm-adreno-tz-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline com revisão de ABI pendente.** O governador de frequência Adreno apresentou 34/34 entradas de versão, 1/1 exportação e 14/14 funções com bytes idênticos. Cinco verificações simuladas cobrem o despacho SCM. As seções e relocações selecionadas coincidem após normalizar dois números de linha das etiquetas de alocação.

As declarações SCM/DCVS e QTEE coincidem com os cabeçalhos públicos OnePlus SM8850. A sondagem reproduziu os 12 CRCs importados. A atribuição dos símbolos a `qcom-scm` foi inferida das dependências e o binário do provedor permanece indisponível. Os CRCs de importação vieram da tabela diagnóstica dos módulos originais. O prefixo de release de vermagic difere. A assinatura PKCS#7 local foi verificada com o certificado público Coding-BR. A confiança desse certificado pelo kernel não foi testada. Nenhum módulo foi instalado ou carregado.

[Fontes](../references/coding-br-governor-msm-adreno-tz/SOURCE.md) · [Código](../drivers/governor_msm_adreno_tz/) · [Auditoria](../validation/governor-msm-adreno-tz-candidate.json) · [Funções](../validation/governor-msm-adreno-tz-function-comparison.json) · [Seções](../validation/governor-msm-adreno-tz-runtime-comparison.json) · [Teste local](../validation/governor-msm-adreno-tz-host-test.txt) · [Certificado](../certificates/coding-br-adreno-governor-abi.pem).

Para reproduzir, prepare a [toolchain](../references/android-clang-r536225/SOURCE.md), o kernel e a tabela diagnóstica. Use um diretório de saída novo

~~~sh
KERNEL_SOURCE=/caminho/kernel KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/simbolos-diagnosticos.symvers STOCK=/caminho/governor_msm_adreno_tz.ko \
OUT=/caminho/saida-nova TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_governor_msm_adreno_tz.sh
~~~

O Python de teste requer pyelftools. A assinatura exige uma chave privada local e `scripts/sign-file` do kernel. As chaves privadas não são publicadas.

## English

**Offline candidate with ABI review pending.** The Adreno frequency governor matched 34/34 version entries, 1/1 export and 14/14 function byte sequences. Five simulated checks cover SCM dispatch. Selected sections and relocations match after normalizing two allocation-tag source line numbers.

SCM/DCVS and QTEE declarations match the public OnePlus SM8850 headers. The type probe reproduced all 12 stock import CRCs. Symbol ownership by `qcom-scm` was inferred from dependencies and the provider binary remains unavailable. Import CRCs came from the diagnostic table of original modules. The vermagic release prefix differs. The local PKCS#7 signature was verified with the public Coding-BR certificate. Kernel trust of that certificate remains untested. No module was installed or loaded.

[Sources](../references/coding-br-governor-msm-adreno-tz/SOURCE.md) · [Code](../drivers/governor_msm_adreno_tz/) · [Audit](../validation/governor-msm-adreno-tz-candidate.json) · [Functions](../validation/governor-msm-adreno-tz-function-comparison.json) · [Sections](../validation/governor-msm-adreno-tz-runtime-comparison.json) · [Host test](../validation/governor-msm-adreno-tz-host-test.txt) · [Certificate](../certificates/coding-br-adreno-governor-abi.pem).

The command above builds locally with the matching toolchain and diagnostic symbol table. Signing requires a local private key and the kernel's `scripts/sign-file`. Private keys are not published.

[Sondagem de ABI / ABI probe](../validation/governor-msm-adreno-tz-abi-probe.json) · [Fontes / Sources](../references/nx809j-governor-abi/SOURCE.md). Para reproduzir, execute `tools/build_governor_adreno_abi_probe.sh` com as mesmas variáveis de compilação e uma pasta `OUT` nova. Nunca carregue a sondagem. / Reproduce with the same build variables and a new `OUT` directory. Never load the probe.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-governor-msm-adreno-tz-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
