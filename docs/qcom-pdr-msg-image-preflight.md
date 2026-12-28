# qcom_pdr_msg · Preparação do ensaio / Trial preparation

> **Atualização / Update** [Ensaio no aparelho / Device trial](qcom-pdr-msg-device-trial.md) confirmou boot, identidade e dependentes. / Boot, identity and consumers passed. As notas abaixo descrevem a preparação.

[Português](#português) · [English](#english)

## Português

**Preparação local aprovada. O original continua ativo.** O módulo fornece tabelas QMI para mensagens de domínio de proteção. Não contém funções executáveis próprias. O aparelho registra `pdr_interface` e `qcom_pd_mapper` como dependentes ativos.

A auditoria confirmou 12/12 exportações, 2/2 CRCs de importação e dados normalizados coincidentes. Os 12 testes de esquema passaram. A assinatura Coding-BR foi verificada localmente. O prefixo de versão de `vermagic` difere do original do inventário.

### Imagens

O par de teste está em `.build/qcom-pdr-msg-prepared/test/`. O par anterior em `.build/qcom-pdr-msg-prepared/recovery/` coincide com as partições ativas na coleta. A imagem usa LZ4HC com limite de cluster de 16 KiB. Somente o arquivo `qcom_pdr_msg.ko` foi substituído. Os 319 caminhos mantêm seus metadados. A árvore AVB, vbmeta e os outros 23 descritores foram verificados.

[Hashes e pré-verificação](../validation/qcom-pdr-msg-image-preflight.json) · [Auditoria](../validation/qcom-pdr-msg-candidate.json) · [Fonte](../references/linux-qcom-pdr-msg/SOURCE.md) · [Preparador](../tools/prepare_qcom_pdr_msg_image.py) · [Sonda somente leitura](../tools/probe_qcom_pdr_msg_trial.py)

### Limites

O candidato ainda não foi carregado. A aceitação pelo kernel, as transações QMI e a recuperação de domínios permanecem sem teste. Os consumidores participam da comunicação com subsistemas, portanto uma falha pode afetar o boot e serviços do aparelho. A confiança do kernel na chave local permanece sem comprovação.

A gravação de `vendor_dlkm_a` e `vbmeta_a` pelo TWRP e a reinicialização exigem autorização específica. Antes de gravar, conferir slot, estado de atualização, mapeamentos, tamanhos, montagem e hashes. Preservar o par de recuperação. Após o boot, a sonda em modo `trial` confere identidade e dependentes sem disparar transações ou reinicializações de subsistemas.

## English

**Local preparation passed. The original remains live.** This module provides QMI tables for protection-domain messages. It has no executable functions of its own. The device lists `pdr_interface` and `qcom_pd_mapper` as live consumers.

The audit matched 12/12 exports, 2/2 import CRCs and normalized data. Twelve schema tests passed. The local Coding-BR signature was verified. The vermagic release prefix differs from the inventory original.

The test and recovery pairs are in the directories above. The recovery pair matched the active partitions at collection. The test uses LZ4HC with a 16 KiB cluster limit. Only the selected module file changed. All 319 paths retained metadata. AVB, vbmeta and the other 23 descriptors were verified.

Kernel acceptance, QMI transactions and domain recovery remain untested. The consumers communicate with subsystems and a failure could affect boot or services. Kernel trust in the local key remains unproven. TWRP writes and reboot require specific authorization.
