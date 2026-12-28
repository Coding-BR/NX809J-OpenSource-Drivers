# governor-gpubw-mon · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Ensaio no aparelho / Device trial](governor-gpubw-mon-device-trial.md)

## Português

**Candidato offline.** Governador de largura de banda da GPU. 15/15 entradas de versão e 9/9 funções com bytes idênticos. As seções selecionadas e relocações coincidem. Oito verificações simuladas cobrem os sinais de votação.



[Fontes](../references/coding-br-governor-gpubw-mon/SOURCE.md) · [Código](../drivers/governor_gpubw_mon/) · [Auditoria](../validation/governor-gpubw-mon-candidate.json) · [Funções](../validation/governor-gpubw-mon-function-comparison.json) · [Seções](../validation/governor-gpubw-mon-runtime-comparison.json) · [Teste local](../validation/governor-gpubw-mon-host-test.txt).

Versão `coding-br-governor-gpubw-mon-1` · Build ID `64c1e57b43cb8aa2bb596d620b3a57c92a6c71fb` · SHA-256 assinado `5c77ddaf8c1f23dfc4c2b46a5df153e9287e0e5c3309bcd53bb0af198a3ebff3`.

A assinatura PKCS#7 foi verificada com o [certificado público](../certificates/coding-br-governor-gpubw-mon.pem). Os CRCs de importação vieram da tabela diagnóstica dos módulos originais. O prefixo de release de vermagic difere, enquanto os demais campos coincidem. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. Nenhum módulo foi instalado nesta rodada.

Para reproduzir, prepare a [toolchain](../references/android-clang-r536225/SOURCE.md), o kernel e a tabela diagnóstica. Execute com diretório de saída novo

~~~sh
KERNEL_SOURCE=/caminho/kernel KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/simbolos-diagnosticos.symvers STOCK=/caminho/governor_gpubw_mon.ko \
OUT=/caminho/saida-nova TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_governor_gpubw_mon.sh
~~~

O Python de teste requer pyelftools. A assinatura exige uma chave privada local e o `scripts/sign-file` do kernel. As chaves privadas não são publicadas.

## English

**Offline candidate.** GPU bandwidth governor. 15/15 version entries and 9/9 function byte sequences match. Selected sections and relocations match. Eight simulated checks cover voting hints.



[Sources](../references/coding-br-governor-gpubw-mon/SOURCE.md) · [Code](../drivers/governor_gpubw_mon/) · [Audit](../validation/governor-gpubw-mon-candidate.json) · [Functions](../validation/governor-gpubw-mon-function-comparison.json) · [Sections](../validation/governor-gpubw-mon-runtime-comparison.json) · [Host test](../validation/governor-gpubw-mon-host-test.txt).

The public Coding-BR certificate verified the local PKCS#7 signature. Import CRCs came from the diagnostic table of original modules. The release prefix in vermagic differs while the remaining fields match. Kernel acceptance and physical behavior remain untested. No module was installed in this round. The command above builds locally using the matching toolchain and diagnostic symbol table.
