# ledtrig-pattern · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Candidato local assinado. Ensaio físico pendente.** O original está carregado no NX809J. O gatilho `pattern` controla sequências de brilho de LEDs por temporizadores comuns, de alta resolução ou pela implementação do LED.

A [fonte Linux v6.12.23](../references/linux-ledtrig-pattern/SOURCE.md) coincidiu com a árvore local. O [candidato](../drivers/ledtrig_pattern/) preserva a lógica e acrescenta a identificação Coding-BR.

- Os 28 CRCs importados coincidem com o original. Ambos declaram nenhuma dependência de módulo.
- Onze cenários passaram no computador com funções selecionadas do código original e APIs simuladas. Cobrem leitura de padrões, interpolação, repetição, entradas inválidas e callbacks de hardware.
- A assinatura PKCS#7 foi verificada localmente com o [certificado Coding-BR](../certificates/coding-br-ledtrig-pattern.pem).
- Após normalizar o caminho de compilação, as strings e várias seções coincidem. A comparação ainda apresenta diferenças em `.text` e nas relocações. O original usa Clang Android 19 e o candidato usa Clang Ubuntu 18. As diferenças não foram integralmente explicadas. O build de diagnóstico também não gerou BTF por falta de `vmlinux`.
- O kernel do aparelho não recebeu o candidato. A compatibilidade funcional e a aceitação pelo carregador continuam sem confirmação.

[Evidências da auditoria](../validation/ledtrig-pattern-candidate.json) · [Comparação ELF](../validation/ledtrig-pattern-elf-comparison.json) · [Teste local](../validation/ledtrig-pattern-host-test.txt)

### Reprodução local

~~~sh
KERNEL_SOURCE=/caminho/kernel KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/simbolos-observados.symvers STOCK=/caminho/ledtrig-pattern.ko \
OUT=/caminho/saida-nova TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_ledtrig_pattern.sh
~~~

O Python de comparação precisa de `pyelftools`. O script não acessa o aparelho. Qualquer instalação ou substituição exige autorização específica e plano de recuperação.

## English

**Locally signed candidate. Physical trial pending.** The original is loaded on the NX809J. The `pattern` trigger controls LED brightness sequences through regular timers, high-resolution timers or hardware callbacks.

The [Linux v6.12.23 source](../references/linux-ledtrig-pattern/SOURCE.md) matched the local tree. The candidate preserves the logic and adds Coding-BR metadata. All 28 imported CRCs match. Eleven host scenarios passed with mocked kernel APIs. The PKCS#7 signature was verified locally.

After normalizing the build path, strings and several sections match. Code and relocations still differ. Stock uses Android Clang 19 and the candidate uses Ubuntu Clang 18. The differences remain partly unexplained. Diagnostic BTF was unavailable. Kernel acceptance and functional equivalence remain unverified. [Audit](../validation/ledtrig-pattern-candidate.json).
