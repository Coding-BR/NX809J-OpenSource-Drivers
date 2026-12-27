# heap_mem_ext_v01 · Preparação do ensaio / Trial preparation

> **Atualização / Update** O ensaio posterior concluiu o boot e confirmou a identidade. / The subsequent trial passed boot and identity checks. [Resultado / Result](heap-mem-ext-v01-device-trial.md). As notas abaixo descrevem a preparação.

[Resultados e hashes / Results and hashes](../validation/heap_mem_ext_v01-image-preflight.json) · [Reconstrução / Reconstruction](heap-mem-ext-v01-reconstruction.md)

## Português

**Pré-verificação local aprovada. Nenhuma partição foi gravada.** O NX809J iniciou no slot A com SELinux enforcing. Os hashes das partições ativas coincidiram com o par de recuperação. O Build ID do módulo carregado corresponde ao original. O consumidor `msm_memshare` mantém uma referência ativa.

A assinatura PKCS#7 Coding-BR foi verificada localmente. A imagem de teste altera somente `lib/modules/heap_mem_ext_v01.ko`. Os 319 caminhos mantêm modo, UID, GID e atributos estendidos. A árvore AVB passou na verificação. A chave de vbmeta, os parâmetros de rollback e os outros 23 descritores foram preservados.

O `vermagic` do candidato corresponde à versão do kernel em execução. O original do inventário informa `maybe-dirty`. O aparelho informa `sig_enforce=N` e possui `CONFIG_MODULE_SIG_PROTECT=y`. A aceitação do candidato pelo kernel e as restrições de proteção continuam sem teste. A comunicação QMI do consumidor também permanece sem teste físico.

### Arquivos locais

- `.build/heap-mem-ext-v01-prepared/test/` contém o par de teste.
- `.build/heap-mem-ext-v01-prepared/recovery/` contém o par anterior verificado.
- [Preparador](../tools/prepare_heap_mem_ext_v01_image.py) verifica as imagens sem acessar o aparelho. Imagens e chaves privadas ficam fora do Git.

### Próxima etapa

A gravação de `vendor_dlkm_a` e `vbmeta_a` pelo TWRP e a reinicialização exigem autorização específica. Antes de gravar, conferir novamente slot, estado de atualização/snapshot, mapeamentos, tamanhos, alvos desmontados e hashes. Verificar cada leitura após a gravação. Se a gravação falhar, restaurar o par anterior e verificar a restauração. Manter o TWRP disponível para recuperar o aparelho se o boot falhar.

Após o boot, conferir identidade e estado do módulo, o consumidor e os logs do kernel. Planejar uma consulta QMI controlada para verificar a função de memória. A identidade e o boot, isoladamente, não comprovam equivalência funcional.

## English

**Local preflight passed. No partition was written.** The NX809J booted on slot A with SELinux enforcing. Active partition hashes matched the recovery pair. The loaded module Build ID matched stock. The `msm_memshare` consumer holds one reference.

The Coding-BR PKCS#7 signature passed local verification. Only `lib/modules/heap_mem_ext_v01.ko` changes in the test image. All 319 paths retain mode, UID, GID and extended attributes. The AVB hashtree passed verification. The vbmeta key, rollback settings and 23 other descriptors were preserved.

Candidate vermagic matches the running kernel release. The inventory's stock module reports `maybe-dirty`. The device reports `sig_enforce=N` and has `CONFIG_MODULE_SIG_PROTECT=y`. Kernel acceptance and protection restrictions remain untested. The consumer's QMI communication remains physically untested.

The local test and recovery pairs are in the directories above. Writing the two partitions through TWRP and rebooting requires specific authorization. Recheck mappings, slot, update state, mount state, sizes and hashes before any write. Verify readback and restore the previous pair if a write fails. Keep TWRP available for boot recovery. After boot, verify module identity, consumer status and kernel logs, then test a controlled QMI query.
