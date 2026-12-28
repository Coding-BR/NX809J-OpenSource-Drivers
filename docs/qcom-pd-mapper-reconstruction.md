# qcom_pd_mapper · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Ensaio no aparelho / Device trial](qcom-pd-mapper-device-trial.md)

## Português

**Candidato offline.** O mapeador de domínios de proteção apresentou 31/31 entradas de versão e 8/8 funções com bytes idênticos. As seções e relocações selecionadas coincidem. Cinco verificações simuladas cobrem o registro de serviços e a propagação de erros.

A fonte Linux 6.12.23 inclui sete entradas de plataforma ausentes no original. A lista foi extraída da tabela ELF do módulo original e aplicada pelo preparador. Os CRCs de importação vieram da tabela diagnóstica dos módulos originais. O prefixo de release de vermagic difere. A assinatura PKCS#7 local foi verificada com o certificado público Coding-BR. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. Nenhum módulo foi instalado ou carregado.

[Fontes](../references/linux-qcom-pd-mapper/SOURCE.md) · [Código](../drivers/qcom_pd_mapper/) · [Auditoria](../validation/qcom-pd-mapper-candidate.json) · [Funções](../validation/qcom-pd-mapper-function-comparison.json) · [Seções](../validation/qcom-pd-mapper-runtime-comparison.json) · [Teste local](../validation/qcom-pd-mapper-host-test.txt) · [Certificado](../certificates/coding-br-qcom-pd-mapper.pem).

Para reproduzir, prepare a [toolchain](../references/android-clang-r536225/SOURCE.md), o kernel e a tabela diagnóstica. Use um diretório de saída novo

~~~sh
KERNEL_SOURCE=/caminho/kernel KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/simbolos-diagnosticos.symvers STOCK=/caminho/qcom_pd_mapper.ko \
OUT=/caminho/saida-nova TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_qcom_pd_mapper.sh
~~~

O Python de teste requer pyelftools. A assinatura exige uma chave privada local e `scripts/sign-file` do kernel. As chaves privadas não são publicadas.

## English

**Offline candidate.** The protection-domain mapper matched 31/31 version entries and 8/8 function byte sequences. Selected sections and relocations match. Five simulated checks cover service registration and error propagation.

Linux 6.12.23 includes seven platform entries absent from the original module. The preparation script applies the list inferred from its ELF table. Import CRCs came from the diagnostic table of original modules. The vermagic release prefix differs. The local PKCS#7 signature was verified with the public Coding-BR certificate. Kernel acceptance and physical behavior remain untested. No module was installed or loaded.

[Sources](../references/linux-qcom-pd-mapper/SOURCE.md) · [Code](../drivers/qcom_pd_mapper/) · [Audit](../validation/qcom-pd-mapper-candidate.json) · [Functions](../validation/qcom-pd-mapper-function-comparison.json) · [Sections](../validation/qcom-pd-mapper-runtime-comparison.json) · [Host test](../validation/qcom-pd-mapper-host-test.txt) · [Certificate](../certificates/coding-br-qcom-pd-mapper.pem).

The command above builds locally with the matching toolchain and diagnostic symbol table. Private keys are not published.
