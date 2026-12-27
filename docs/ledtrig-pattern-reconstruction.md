# ledtrig-pattern · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Candidato Coding-BR assinado e imagens locais verificadas. Ensaio físico pendente.** O original continua ativo no NX809J. O gatilho `pattern` controla sequências de brilho de LEDs por temporizadores comuns, de alta resolução ou pela implementação do LED.

### Fontes e compilação

A [fonte Linux v6.12.23](../references/linux-ledtrig-pattern/SOURCE.md) coincidiu com a árvore local. O [candidato](../drivers/ledtrig_pattern/) preserva a lógica e acrescenta identificação Coding-BR.

A compilação inicial com Clang Ubuntu 18 apresentou diferenças de código. A recompilação com [Clang Android r536225](../references/android-clang-r536225/SOURCE.md) resolveu as diferenças nas seções de código comparadas. O prebuilt público tem o mesmo commit LLVM do original, com número de build diferente.

### Resultados

| Etapa | Resultado |
|---|---|
| Entradas de versão | ✅ 28 de 28 coincidentes, incluindo `module_layout` |
| Testes locais | ✅ 11 de 11 cenários simulados |
| Código das funções | ✅ 17 de 17 com bytes idênticos |
| Seções selecionadas | ✅ 14 de 14 com conteúdo idêntico |
| Relocações normalizadas | ✅ 11 de 11 seções, 157 entradas |
| Assinatura Coding-BR | ✅ PKCS#7 verificado localmente |
| Imagens EROFS e AVB | ✅ Dois builds idênticos, 319 caminhos com metadados preservados |
| Carregamento e teste no NX809J | ⚪ Pendentes |

A comparação normalizada resolve os destinos por símbolo e ignora a numeração automática de dois nomes gerados pelo Kbuild. A ordenação de objetos em `.data` difere. A comparação bruta de relocações permanece registrada separadamente.

Versão do candidato `coding-br-ledtrig-pattern-1`

- Build ID `3b7569c503d79e873295f6ad6213fb85c331223d`
- SHA-256 assinado `550cc5eb236d508b7d1f5a6614e46caf6486f64d0f5f019f7c3b4ec4508384c7`
- [Certificado público Coding-BR](../certificates/coding-br-ledtrig-pattern.pem)

### Origem dos CRCs

A compilação recebeu a tabela diagnóstica local `.build/reboot-mode-final-v2/providers.symvers` por `KBUILD_EXTRA_SYMBOLS`. As entradas coincidem com o original e com a tabela anterior `.build/imem-audit/device.symvers`. O [coletor](../tools/imem_diagnostic_symvers.py) extrai versões dos arquivos `.ko` locais. Não houve nova captura de CRCs no aparelho nesta etapa. A coincidência após o `modpost` não comprova por si só a ABI do kernel. [Proveniência](../validation/ledtrig-pattern-crc-provenance.json).

### Imagens e próximo ensaio

O par ativo foi conferido por leitura no aparelho. As imagens locais substituem somente `ledtrig-pattern.ko`. O hashtree, a assinatura AVB, a chave, o rollback e os outros 23 descritores foram verificados. O par anterior está preservado em `.build/ledtrig-pattern-trial-images/recovery/`. O par de teste está em `.build/ledtrig-pattern-trial-images/test/`.

O original permanece ativo e o painel continua azul. A contagem Coding-BR ativa permanece em 17. O TWRP ainda precisa ser revalidado antes de qualquer gravação. A troca de `vendor_dlkm_a` e `vbmeta_a` e a reinicialização exigem autorização específica. Há risco de falha no boot e necessidade de restauração pelo TWRP. O teste funcional deverá observar padrões sem alterar outros LEDs.

### Evidências e reprodução

[Auditoria](../validation/ledtrig-pattern-candidate.json) · [Funções](../validation/ledtrig-pattern-function-comparison.json) · [Seções e relocações](../validation/ledtrig-pattern-relocation-comparison.json) · [Comparação bruta](../validation/ledtrig-pattern-elf-comparison.json) · [Teste local](../validation/ledtrig-pattern-host-test.txt) · [Imagens](../validation/ledtrig-pattern-trial-images.json)

~~~sh
KERNEL_SOURCE=/caminho/kernel KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/simbolos-observados.symvers STOCK=/caminho/ledtrig-pattern.ko \
OUT=/caminho/saida-nova TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_ledtrig_pattern.sh
~~~

Use o Clang Android no `PATH` e `pyelftools` no Python de comparação. O [preparador de imagens](../tools/prepare_ledtrig_pattern_image.py) trabalha apenas com arquivos locais. A chave privada de assinatura fica fora do Git.

## English

**Signed Coding-BR candidate and verified local images. Physical trial pending.** The stock module remains live. The pattern trigger controls LED brightness sequences through regular timers, high-resolution timers or hardware callbacks.

The [Linux v6.12.23 source](../references/linux-ledtrig-pattern/SOURCE.md) matched the local tree. Rebuilding with [Android Clang r536225](../references/android-clang-r536225/SOURCE.md) made all 17 compared function bodies byte-identical. Fourteen selected content sections and 157 normalized relocations across 11 sections match. The public compiler has the same LLVM revision as stock and a different build number. Generated symbol counters and data object ordering are normalized in the relocation comparison.

All 28 version entries match and 11 host scenarios passed. The existing diagnostic symbol table supplied the CRCs to modpost, so this does not independently establish kernel ABI compatibility. No fresh CRC capture was performed. [CRC provenance](../validation/ledtrig-pattern-crc-provenance.json).

Two local image builds were identical. EROFS metadata, AVB signatures, the hashtree, rollback settings and the other 23 descriptors passed verification. The recovery pair matched a read-only device preflight. The device has received no writes. Kernel acceptance and physical behavior remain unverified. Revalidate TWRP and obtain specific authorization before writing either partition and rebooting. [Image report](../validation/ledtrig-pattern-trial-images.json) · [Binary comparison](../validation/ledtrig-pattern-relocation-comparison.json).
