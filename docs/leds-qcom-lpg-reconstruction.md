# leds-qcom-lpg · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Candidato offline com equivalência limitada à análise descrita.** O driver LPG apresentou 38/38 entradas de versão e 23/24 funções com bytes idênticos. Em `lpg_probe`, o compilador compartilhou um bloco de retorno. A comparação verifica as instruções e os destinos de desvio desse bloco e das funções em `.text`.

Os 27 objetos nomeados de `.rodata` e as relocações selecionadas coincidem após mapear os nomes gerados pelo compilador. O preenchimento com zeros difere em tamanho. Os bytes de desenrolamento em `.init.eh_frame` diferem. A comparação semântica verificou CFA, registradores e estado de assinatura do endereço de retorno em 24 quadros e 2.639 posições de instrução. O teste local cobre oito cenários simulados de frequência PWM.

A assinatura PKCS#7 foi verificada localmente com o certificado público Coding-BR. Os CRCs de importação vieram da tabela diagnóstica dos módulos originais. O prefixo de release de vermagic difere. A aceitação pelo kernel, o controle físico dos LEDs e a confiança no certificado permanecem sem teste. Nenhum módulo foi instalado ou carregado.

[Fontes](../references/linux-leds-qcom-lpg/SOURCE.md) · [Código](../drivers/leds_qcom_lpg/) · [Auditoria atualizada](../validation/leds-qcom-lpg-candidate.json) · [Funções](../validation/leds-qcom-lpg-function-comparison.json) · [Teste local](../validation/leds-qcom-lpg-host-test.txt) · [Certificado](../certificates/coding-br-leds-qcom-lpg.pem).

Para reproduzir, prepare a [toolchain](../references/android-clang-r536225/SOURCE.md), o kernel e a tabela diagnóstica. Use um diretório de saída novo

~~~sh
KERNEL_SOURCE=/caminho/kernel KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/simbolos-diagnosticos.symvers STOCK=/caminho/leds-qcom-lpg.ko \
OUT=/caminho/saida-nova TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_leds_qcom_lpg.sh
~~~

A auditoria atual também executa a comparação de desenrolamento por meio de [compare_lpg_unwind.py](../tools/compare_lpg_unwind.py). Os bytes originais continuam diferentes.

Após assinar localmente, execute `tools/audit_lpg_scoped.py` com o original, candidato assinado, certificado, mapa de símbolos e resultado do teste local. O Python requer pyelftools. As chaves privadas não são publicadas.

## English

**Offline candidate with scoped equivalence.** The LPG driver matched 38/38 version entries and 23/24 function byte sequences. In `lpg_probe`, the compiler shares a return block. The comparison checks instructions and branch destinations for that block and the functions in `.text`.

The 27 named `.rodata` objects and selected relocations match after mapping compiler-generated names. Zero padding differs in size. Unwind bytes in `.init.eh_frame` differ. A semantic comparison verified CFA, register and return-address signing state across 24 frames and 2,639 instruction positions. Eight simulated checks cover PWM frequency calculation.

The local PKCS#7 signature was verified with the public Coding-BR certificate. Import CRCs came from the diagnostic table of original modules. The vermagic release prefix differs. Kernel acceptance, physical LED control and kernel trust in the certificate remain untested. No module was installed or loaded.

[Sources](../references/linux-leds-qcom-lpg/SOURCE.md) · [Code](../drivers/leds_qcom_lpg/) · [Updated audit](../validation/leds-qcom-lpg-candidate.json) · [Functions](../validation/leds-qcom-lpg-function-comparison.json) · [Host test](../validation/leds-qcom-lpg-host-test.txt) · [Certificate](../certificates/coding-br-leds-qcom-lpg.pem).

The audit also runs [compare_lpg_unwind.py](../tools/compare_lpg_unwind.py). The original unwind bytes still differ.

The command above builds locally. After signing locally, run `tools/audit_lpg_scoped.py` with the original, signed candidate, certificate, symbol map and host test result. Python requires pyelftools. Private keys are not published.
