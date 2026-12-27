# stm_ftrace · Reconstrução e ensaio

[Português](#português) · [English](#english)

## Português

**Boot e identidade aprovados no NX809J.** O candidato Coding-BR está ativo. A entrega real de eventos permanece sem teste. [Resultado físico](stm-ftrace-device-trial.md).

O `stm_ftrace` registra uma fonte STM que pode encaminhar eventos de ftrace quando vinculada a um dispositivo STM. Depende de `stm_core`. O aparelho informou os dois módulos ativos e a fonte `ftrace` sem vínculo.

### Reconstrução e testes

- O [fonte Linux v6.12.23](../references/linux-stm-ftrace/SOURCE.md) coincide com a cópia da árvore local. O candidato preserva o código e acrescenta a identificação Coding-BR.
- Os nove CRCs importados coincidem. O build corrige a identificação do provedor dos símbolos STM na lista de diagnóstico para preservar `depends=stm_core`.
- Código, dados, strings e relocações normalizadas de inicialização, saída e funções coincidem. [Comparação ELF](../validation/stm-ftrace-elf-comparison.json).
- Cinco cenários ARM64 simulados passaram. Eles cobrem diferentes máscaras de CPUs, escrita, desvínculo e falhas de registro da fonte e do exportador. [Resultados](../validation/stm-ftrace-arm64.json).
- A assinatura PKCS#7 foi verificada localmente com o [certificado Coding-BR](../certificates/coding-br-stm-ftrace.pem). [Auditoria](../validation/stm-ftrace-candidate.json).

O compilador e o release do build diferem dos usados pelo fabricante. O build de diagnóstico não dispõe do `Module.symvers` completo nem de `vmlinux` para BTF. O carregamento foi confirmado. A entrega de eventos em hardware continua sem teste.

### Imagens locais

As imagens estão em `.build/stm-ftrace-trial-images/`. Duas construções produziram pares idênticos. O [relatório](../validation/stm-ftrace-trial-images.json) registra os hashes. O teste altera somente `stm_ftrace.ko` na extração e preserva os metadados EROFS, a chave AVB, rollback e os outros 23 descritores.

O [pré-teste somente leitura](../validation/stm-ftrace-preflight.json) confirmou o par de recuperação no slot A. Uma gravação de `vendor_dlkm_a` e `vbmeta_a` exige autorização específica. Revalidar TWRP, mapeamentos, tamanhos, alvos desmontados e hashes antes de gravar. Uma falha pode impedir o boot. A recuperação exige restaurar o par anterior e reiniciar.

Vincular a fonte pode encaminhar eventos de rastreamento do kernel e afetar desempenho e exposição de dados. O ensaio de boot não ativa o rastreamento. A entrega de eventos exige um teste separado e controlado.

### Reprodução local

~~~sh
KERNEL_SOURCE=/caminho/kernel \
KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/kernel-corrected.symvers \
STOCK=/caminho/stm_ftrace.ko \
OUT=/caminho/saida-nova \
TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_stm_ftrace.sh
~~~

O Python de teste precisa de `unicorn` e `pyelftools`. O script trabalha localmente e não carrega módulos.

## English

Boot and loaded identity passed on the NX809J. The Coding-BR candidate is active. [Physical trial](stm-ftrace-device-trial.md#english).

All nine imported CRCs match. The build preserves the `stm_core` dependency. Code, data, strings and normalized relocations match stock. Five simulated ARM64 scenarios passed, including registration failures. The CMS signature was verified locally.

Two local image builds produced identical test and recovery pairs. The read-only preflight matched the active slot A pair. Module loading was observed. Kernel trust in the key and actual trace delivery remain unverified. Linking the source can expose kernel trace events and affect performance. A physical trial requires specific authorization for partition writes and reboot, with TWRP and the recovery pair revalidated first.
