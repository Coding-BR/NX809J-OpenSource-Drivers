# stm_heartbeat · Reconstrução e ensaio

[Português](#português) · [English](#english)

## Português

**Candidato preparado localmente. Ainda não instalado.** O aparelho continua com o módulo original. A contagem de módulos Coding-BR ativos permanece em 14.

O `stm_heartbeat` registra fontes STM que enviam mensagens periódicas a um destino de rastreamento quando vinculadas. Depende de `stm_core`. O pré-teste somente leitura encontrou o módulo original ativo, `stm_core` ativo e a fonte `heartbeat.0` sem vínculo.

### Evidências locais

- O [fonte Linux v6.12.23](../references/linux-stm-heartbeat/SOURCE.md) coincide com a árvore preparada. O candidato preserva a implementação e acrescenta autoria e versão Coding-BR.
- Os 11 CRCs importados coincidem com os do módulo original. A identificação do provedor STM foi corrigida na lista de símbolos usada no build para preservar `depends=stm_core`.
- Código, dados, strings e relocações normalizadas coincidem na [comparação ELF](../validation/stm-heartbeat-elf-comparison.json). Oito cenários ARM64 simulados e sete cenários de teste no computador passaram. Foram cobertos limites de quantidade, registro, falhas de alocação e registro, vínculo, escrita, temporizador, desvínculo e limpeza. [Resultados ARM64](../validation/stm-heartbeat-arm64.json).
- A assinatura PKCS#7 foi verificada localmente com o [certificado Coding-BR](../certificates/coding-br-stm-heartbeat.pem). A [auditoria](../validation/stm-heartbeat-candidate.json) registra os hashes e os CRCs.
- O compilador difere do usado pelo fabricante. O build de diagnóstico não dispõe do `Module.symvers` completo nem de `vmlinux` para BTF. A versão do módulo e o `vermagic` do candidato diferem dos metadados do original. O carregamento pelo kernel e a confiança na chave ainda exigem teste físico.

### Imagens e segurança

As imagens estão em `.build/stm-heartbeat-trial-images/`, com pares `test` e `recovery`. Duas construções produziram bytes idênticos. A extração confirmou alteração somente de `stm_heartbeat.ko`, preservação dos metadados EROFS de 319 caminhos, verificação da árvore de hashes e da assinatura AVB, mesma chave e parâmetros de rollback e outros 23 descritores inalterados. [Relatório de imagens](../validation/stm-heartbeat-trial-images.json).

O [pré-teste](../validation/stm-heartbeat-preflight.json) confirmou que o par de recuperação corresponde às partições ativas do slot A. O TWRP ainda precisa ser revalidado antes de qualquer gravação. A gravação de `vendor_dlkm_a` e `vbmeta_a` e o reinício exigem autorização específica. Uma falha pode impedir a inicialização e exigir restauração do par anterior pelo TWRP.

O parâmetro `interval_ms` tem valor padrão de 10 ms e é gravável sem validação de faixa no código original. O vínculo inicia um temporizador em modo absoluto e pode gerar tráfego frequente. O ensaio de boot não ativa o vínculo. A entrega e a temporização reais exigem teste separado e controlado.

### Reprodução local

~~~sh
KERNEL_SOURCE=/caminho/kernel \
KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/kernel-corrected.symvers \
STOCK=/caminho/stm_heartbeat.ko \
OUT=/caminho/saida-nova \
TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_stm_heartbeat.sh
~~~

O Python de teste precisa de `unicorn` e `pyelftools`. O script não acessa o aparelho.

## English

**Candidate prepared locally. Installation is pending.** The original module remains active on the phone. The count of active Coding-BR modules remains 14.

The driver registers STM sources that send periodic messages when linked to a trace destination. All 11 imported CRCs match stock. Normalized ELF code, data and relocations match. Eight ARM64 simulation cases and seven host scenarios passed. The Coding-BR PKCS#7 signature was verified locally.

Two independent image builds produced identical bytes. Only the target module changed. EROFS metadata, AVB verification, rollback settings and the other 23 descriptors were checked. The read-only preflight matched the recovery pair to active slot A. TWRP, kernel acceptance and physical behavior remain unverified.

The stock interval defaults to 10 ms and has no range validation. Linking starts the timer and may produce frequent trace traffic. Boot testing leaves the source unlinked. Partition writes and reboot require specific authorization. A failure may prevent boot and require restoring the previous pair through TWRP.
