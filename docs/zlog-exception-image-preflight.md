# zlog_exception · Preparação da imagem / Image preparation

> **Atualização / Update:** O substituto está ativo após instalação pelo TWRP e passou pelo teste de escrita. As notas abaixo registram a etapa anterior. / The replacement is live after TWRP installation and passed the write test. Notes below record the earlier stage. [Resultado / Result](zlog-exception-deployment.md).

[Auditoria / Audit](zlog-exception-candidate.md) · [Hashes e resultados / Hashes and results](../validation/zlog-exception-image-preflight.json)

## Português

**A equivalência de 100% ainda não foi comprovada.** A análise do original e os testes locais sustentam a reconstrução dos caminhos examinados. O comportamento do candidato no kernel do NX809J permanece sem teste.

### Verificações adicionais

- Modelo de fila com 30.000 operações, incluindo mensagens binárias, leituras parciais, fila cheia e poll.
- 40.000 mensagens com quatro produtores e quatro consumidores. O teste confere entrega única e conteúdo.
- Testes com AddressSanitizer e UndefinedBehaviorSanitizer aprovados.
- CRC da exportação `zlog_write_internal` e dos 28 imports compartilhados iguais aos do original. A limpeza adiciona `misc_deregister`.

Os testes usam substitutos das primitivas do kernel em espaço de usuário. Eles não executam o binário original nem comprovam equivalência completa de ABI, concorrência no kernel ou compatibilidade de todos os consumidores.

Para repetir os testes locais na raiz do repositório

```sh
python3 tests/run_host.py
mkdir -p .build/zlog-tests
gcc -std=gnu11 -O1 -g -fsanitize=address,undefined -pthread \
  drivers/zlog_exception/tests/thread_test.c -o .build/zlog-tests/thread-test
.build/zlog-tests/thread-test
```

O teste de modelo está incluído em `host_test.c` e na suíte principal.

### Imagens locais

A pasta `.build/zlog-exception-image/test/` contém `vendor_dlkm.img` e `vbmeta.img`. A pasta `recovery/` contém o par anterior, conferido com as partições ativas do slot A via USB. Nenhuma partição foi gravada nesta etapa.

A extração confirmou somente a alteração de `lib/modules/zlog_exception.ko`. Os módulos Coding-BR de sensor e IMEM foram preservados. Os 319 caminhos mantêm modo, UID, GID e atributos estendidos. A assinatura do vbmeta e a árvore de integridade passaram na verificação. Os outros 23 descritores permanecem iguais. A árvore não contém FEC e a chave AVB é local.

### Antes de instalar

O original e o candidato compartilham o símbolo exportado e o dispositivo. Há 15 entradas de dependência no inventário. A instalação exige autorização específica para gravar `vendor_dlkm_a` e `vbmeta_a` pelo TWRP e reiniciar.

No TWRP, confirme slot, mapeamentos, tamanhos, ausência de montagem das partições e hashes do par atual. Preserve os dois backups. Após qualquer escrita autorizada, confira os hashes de ambas as partições antes de reiniciar. Em caso de falha, restaure o par anterior no TWRP e confira os hashes. A aceitação no boot e o funcionamento dos consumidores continuam pendentes.

## English

**100% equivalence has not been established.** Static analysis and local tests cover the examined paths. The candidate has not run in the NX809J kernel.

The queue model passed 30,000 operations. A threaded test passed 40,000 messages with four producers and four consumers. AddressSanitizer and UndefinedBehaviorSanitizer passed. The exported CRC and 28 shared import CRCs match the original. These tests use user-space substitutes for kernel primitives.

The local `test/` pair contains the candidate and matching vbmeta. The `recovery/` pair matches the active slot A partitions by USB hash. Only the zlog module changed. The signed sensor and IMEM were preserved. All 319 paths retain mode, ownership and extended attributes. The AVB hashtree and vbmeta signature passed verification, with 23 other descriptors unchanged. The test uses a local AVB key and no FEC.

No partition was written. Installation requires specific authorization, current TWRP mapping and backup checks, verification of both partition hashes before reboot, and a recovery path. Runtime behavior and all dependent consumers still require testing.
