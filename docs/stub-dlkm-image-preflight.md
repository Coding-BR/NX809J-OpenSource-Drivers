# stub_dlkm · Preparação do ensaio / Trial preparation

> **Atualização / Update** Boot, identidade e ALSA aprovados no aparelho. / Boot, identity and ALSA passed on the device. [Ensaio / Trial](stub-dlkm-device-trial.md). As notas abaixo descrevem a preparação.

[Português](#português) · [English](#english)

## Português

**Preparação local aprovada. O módulo original continua ativo.** O `stub_dlkm` registra os componentes de áudio MSM stub. O dispositivo de plataforma está vinculado ao driver. A leitura ALSA encontrou 37 entradas PCM, incluindo 12 com nomes MSM stub.

A [auditoria](../validation/stub_dlkm-candidate.json) registrou 4/4 funções com bytes iguais e 5/5 CRCs coincidentes. A assinatura Coding-BR foi verificada localmente. Os [testes simulados](../validation/stub_dlkm-host-test.txt) cobrem sucesso e erro no registro do componente.

### Imagens

A compactação inicial com limite de 8 KiB excedeu o espaço permitido pelo AVB. A imagem preparada usa LZ4HC com limite de 16 KiB. O kernel possui suporte a LZ4 e `big_pcluster`, recurso já presente na imagem ativa. A imagem de teste altera o arquivo do módulo selecionado. Os 319 caminhos preservam modo, UID, GID e atributos estendidos. A árvore AVB, a assinatura de vbmeta e os outros 23 descritores passaram na verificação.

O par de teste está em `.build/stub-dlkm-prepared-16k/test/`. O par anterior está em `.build/stub-dlkm-prepared-16k/recovery/` e corresponde às partições ativas no momento da coleta.

[Hashes e pré-verificação](../validation/stub-dlkm-image-preflight.json) · [Preparador](../tools/prepare_stub_dlkm_image.py) · [Sonda somente leitura](../tools/probe_stub_dlkm_trial.py) · [Fonte](../references/nx809j-codec-source-review/SOURCE.md)

### Limites

O candidato ainda não foi carregado no kernel. A aceitação no boot, o vínculo ALSA após a troca e a reprodução/captura física permanecem sem teste. O prefixo de versão do `vermagic` difere do original do inventário. A versão do candidato é `coding-br-stub_dlkm-review`. A confiança do kernel na chave local permanece sem comprovação.

A gravação de `vendor_dlkm_a` e `vbmeta_a` pelo TWRP e a reinicialização exigem autorização específica. Antes da escrita, conferir novamente slot, estado de atualização, mapeamentos, tamanhos, montagem e hashes. Após o boot, conferir identidade e registros ALSA com a sonda em modo `trial`.

## English

**Local preparation passed. The original module remains live.** The module registers MSM stub audio components. The platform device is bound. Read-only ALSA inspection found 37 PCM entries, including 12 MSM stub entries.

The audit recorded 4/4 matching function byte sequences and 5/5 matching CRCs. The Coding-BR signature was verified locally. Simulated tests cover component registration success and failure.

The initial 8 KiB compression limit exceeded the AVB space budget. The prepared image uses LZ4HC with a 16 KiB limit. The running kernel supports LZ4 and `big_pcluster`, which is present in the active image. The test changes the selected module file. All 319 paths retain metadata. AVB, vbmeta signature and the other 23 descriptors passed verification.

Test and recovery pairs are in the directories above. Kernel acceptance, post-replacement ALSA binding, and physical audio remain untested. The candidate version is `coding-br-stub_dlkm-review`. Kernel trust in the local key remains unproven. TWRP writes and reboot require specific authorization.
