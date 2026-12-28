# qcom_pdr_msg · Reconstrução / Reconstruction

> **Atualização / Update** [Ensaio no aparelho / Device trial](qcom-pdr-msg-device-trial.md) confirmou boot, identidade e dependentes da variante Coding-BR. As transações QMI permanecem sem teste. / The Coding-BR variant is live. QMI transactions remain untested.

[Português](#português) · [English](#english)

## Português

**Candidato offline.** Este módulo fornece tabelas de descrição QMI. O original não contém funções executáveis próprias. As 12 exportações e seus CRCs coincidem, assim como as 2 entradas de versão, os dados e as relocações selecionadas. O teste local verifica 12 esquemas e seus terminadores.

A assinatura PKCS#7 foi verificada com o certificado público Coding-BR. Os CRCs de importação vieram da tabela diagnóstica dos módulos originais. O prefixo de release de vermagic difere. A aceitação pelo kernel e a integração com o serviço QMI permanecem sem teste. Nenhum módulo foi instalado ou carregado.

[Fontes](../references/linux-qcom-pdr-msg/SOURCE.md) · [Código](../drivers/qcom_pdr_msg/) · [Auditoria](../validation/qcom-pdr-msg-candidate.json) · [Seções](../validation/qcom-pdr-msg-runtime-comparison.json) · [Teste local](../validation/qcom-pdr-msg-host-test.txt) · [Certificado](../certificates/coding-br-qcom-pdr-msg.pem).

Para reproduzir, prepare a [toolchain](../references/android-clang-r536225/SOURCE.md), o kernel e a tabela diagnóstica. Use um diretório de saída novo

~~~sh
KERNEL_SOURCE=/caminho/kernel KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/simbolos-diagnosticos.symvers STOCK=/caminho/qcom_pdr_msg.ko \
OUT=/caminho/saida-nova TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_qcom_pdr_msg.sh
~~~

O Python de teste requer pyelftools. A assinatura exige uma chave privada local e `scripts/sign-file` do kernel. As chaves privadas não são publicadas.

## English

**Offline candidate.** This module supplies QMI descriptor tables. The original contains no executable functions of its own. All 12 exports and their CRCs match, along with 2 version entries and the selected data and relocations. The host test checks 12 schemas and their terminators.

The local PKCS#7 signature was verified with the public Coding-BR certificate. Import CRCs came from the diagnostic table of original modules. The vermagic release prefix differs. Kernel acceptance and QMI service integration remain untested. No module was installed or loaded.

[Sources](../references/linux-qcom-pdr-msg/SOURCE.md) · [Code](../drivers/qcom_pdr_msg/) · [Audit](../validation/qcom-pdr-msg-candidate.json) · [Sections](../validation/qcom-pdr-msg-runtime-comparison.json) · [Host test](../validation/qcom-pdr-msg-host-test.txt) · [Certificate](../certificates/coding-br-qcom-pdr-msg.pem).

The command above builds locally with the matching toolchain and diagnostic symbol table. Private keys are not published.
