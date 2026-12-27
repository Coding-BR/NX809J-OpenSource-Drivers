# ledtrig-pattern · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Candidato local assinado. Ensaio físico pendente.** O original está carregado no NX809J. O gatilho `pattern` controla sequências de brilho de LEDs por temporizadores comuns, de alta resolução ou pela implementação do LED.

A [fonte Linux v6.12.23](../references/linux-ledtrig-pattern/SOURCE.md) coincidiu com a árvore local. O [candidato](../drivers/ledtrig_pattern/) preserva a lógica e acrescenta a identificação Coding-BR.

- As 28 entradas de versão coincidem com o original, incluindo `module_layout`. Ambos declaram nenhuma dependência de módulo.
- Onze cenários passaram no computador com funções selecionadas do código original e APIs simuladas. Cobrem leitura de padrões, interpolação, repetição, entradas inválidas e callbacks de hardware.
- A assinatura PKCS#7 foi verificada localmente com o [certificado Coding-BR](../certificates/coding-br-ledtrig-pattern.pem).
- Após normalizar o caminho de compilação, as strings e várias seções coincidem. A comparação ainda apresenta diferenças em `.text` e nas relocações. O original usa Clang Android 19 e o candidato usa Clang Ubuntu 18. As diferenças não foram integralmente explicadas. O build de diagnóstico também não gerou BTF por falta de `vmlinux`.
- O kernel do aparelho não recebeu o candidato. A compatibilidade funcional e a aceitação pelo carregador continuam sem confirmação.

### Origem dos CRCs

A compilação recebeu a tabela diagnóstica local `.build/reboot-mode-final-v2/providers.symvers` por `KBUILD_EXTRA_SYMBOLS`. Suas 28 entradas para este módulo coincidem com as do original e com a tabela anterior `.build/imem-audit/device.symvers`. O [coletor](../tools/imem_diagnostic_symvers.py) extrai versões dos arquivos `.ko` locais. Não houve nova captura de CRCs no aparelho nesta etapa.

O `modpost` usa a tabela fornecida para gravar as versões no candidato. A coincidência confirma que as entradas foram incorporadas como esperado. A equivalência de ABI ainda exige evidência independente. [Proveniência e hashes das tabelas](../validation/ledtrig-pattern-crc-provenance.json).

### Estado e identificação

| Etapa | Resultado |
|---|---|
| Fonte Linux v6.12.23 | ✅ Arquivo igual à árvore local |
| Compilação ARM64 | ✅ Concluída |
| CRC de importação | ✅ 28 de 28 |
| Testes locais | ✅ 11 de 11 cenários simulados |
| Assinatura Coding-BR | ✅ PKCS#7 verificado localmente |
| Comparação binária | 🟡 Código e relocações ainda diferem |
| Carregamento e teste no NX809J | ⚪ Pendentes |

- Versão do candidato `coding-br-ledtrig-pattern-1`
- Build ID do candidato `8cfc1b30b7502a16f12225804af1b7ac59631ab5`
- SHA-256 do módulo assinado `07ec9afad576fa4d871f0fac4122564381eb917db656344590aab3ad64206179`

O original permanece ativo no aparelho. O painel mantém a marcação azul para esse módulo. A contagem de variantes Coding-BR ativas continua em 17.

### Próxima etapa

Investigar as diferenças de código e relocações com uma toolchain mais próxima da original. Depois, preparar uma imagem isolada e verificar a recuperação antes de solicitar autorização específica para gravar e reiniciar. O teste funcional deverá observar o gatilho de padrões sem alterar outros LEDs.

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

The [Linux v6.12.23 source](../references/linux-ledtrig-pattern/SOURCE.md) matched the local tree. The candidate preserves the logic and adds Coding-BR metadata. All 28 version entries match, including `module_layout`. The build used the existing diagnostic provider table through `KBUILD_EXTRA_SYMBOLS`. Its entries also match the prior device table. No fresh device CRC capture was performed. The matching entries are supplied to modpost and do not independently prove ABI compatibility. [CRC provenance](../validation/ledtrig-pattern-crc-provenance.json). Eleven host scenarios passed with mocked kernel APIs. The PKCS#7 signature was verified locally.

After normalizing the build path, strings and several sections match. Code and relocations still differ. Stock uses Android Clang 19 and the candidate uses Ubuntu Clang 18. The differences remain partly unexplained. Diagnostic BTF was unavailable. Kernel acceptance and functional equivalence remain unverified. The original is still live, and the Coding-BR live count remains 17. The next steps are to investigate code and relocation differences, prepare a recovery plan, and obtain specific authorization before any partition write or reboot. [Audit](../validation/ledtrig-pattern-candidate.json).
