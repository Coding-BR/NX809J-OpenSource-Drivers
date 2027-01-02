# CoreSight core · Pré-verificação / Preflight

> **Ensaio autorizado concluído / Authorized trial completed.** [Resultado no aparelho](../validation/coresight-core-device-result.json). Boot, identidade e 16 dependentes confirmados. Captura de rastreamento pendente. / Boot, identity and 16 consumers confirmed. Trace capture remains untested.

## Português

A candidata foi recompilada duas vezes com o mesmo SHA-256. As comparações com o módulo original passaram para 172 funções, 113 CRCs de importação, 56 exportações e 154 marcas KCFI compartilhadas. Os dados nomeados e as seções comparadas também coincidiram após normalização. Foram executados 3.000 cenários ARM64 simulados de busca de conexões de entrada e saída.

A configuração isolada usou `CONFIG_LOCALVERSION=-maybe-dirty-4k` para reproduzir o `vermagic` do módulo original. A versão do kernel em execução foi registrada separadamente. O resultado não comprova que o kernel aceitará a assinatura de teste nem que todas as operações de rastreamento funcionam no hardware.

A [pré-verificação das imagens](../validation/coresight-core-image-preflight.json) confirmou a assinatura CMS, o hashtree e o VBMeta com a mesma chave e 23 descritores preservados. Somente `coresight.ko` mudou entre os arquivos extraídos. Os metadados de 319 caminhos coincidiram. O par anterior foi preservado em armazenamento externo e seus hashes coincidiram com as partições lidas do aparelho.

Antes do ensaio, o original estava ativo no slot A e tinha 16 dependentes. O ensaio autorizado reiniciou pelo TWRP, verificou a recuperação e gravou somente as duas partições previstas. A leitura posterior confirmou os hashes. Após o boot, o Build ID e o hash da candidata coincidiram, os 16 dependentes estavam ativos e 144 dispositivos CoreSight estavam registrados. Não houve necessidade de restauração. Antes de qualquer gravação, é preciso autorizar especificamente este módulo e as duas partições, confirmar o TWRP, verificar a leitura da recuperação e conferir os hashes atuais. Em caso de falha de boot ou identidade, restaurar o par anterior pelo TWRP. Sem recuperação acessível, interromper antes da gravação. A captura física de rastreamento permanece pendente.

## English

Two independent builds produced the same SHA-256. Comparisons passed for 172 functions, 113 import CRCs, 56 exports and 154 shared KCFI tags. Named data and compared sections matched after normalization. The 3,000 simulated ARM64 input and output connection lookup cases passed.

The isolated build used `CONFIG_LOCALVERSION=-maybe-dirty-4k` to match the stock module's `vermagic`. The running kernel version was recorded separately. Kernel acceptance of the test signature and physical tracing remain unverified.

The image preflight verified the CMS signature, hashtree and VBMeta with the same key and 23 unchanged descriptors. Only `coresight.ko` changed in extracted file contents. Metadata matched for 319 paths. The previous pair was retained on external storage and matched the hashes read from the phone.

The pretrial snapshot found the original live on slot A with 16 holders. The authorized trial rebooted into TWRP, verified recovery and wrote only the two planned partitions. Readback matched both hashes. After boot, the candidate Build ID and hash matched, all 16 consumers were live and 144 CoreSight devices were registered. Rollback was unnecessary. Verify recovery access and current hashes before writing. Restore the previous pair through TWRP if boot or identity fails. Stop before writing if recovery is inaccessible. Physical trace capture remains pending.

## Evidências / Evidence

- [Auditoria](../validation/coresight-core-candidate.json) · [Comparações e coleta](../validation/coresight-core-preflight-20270102/)
- [Fontes e origem](../drivers/coresight/SOURCE.md) · [Recompilação](../tools/rebuild_coresight_core_preflight.py)
- [Teste de conexões](../tools/test_coresight_connection_types.py) · [Sonda somente de leitura](../tools/probe_coresight_core_readonly.py)
- [Preparação das imagens](../tools/prepare_coresight_core_trial_image.py) · [Gravação condicionada à autorização](../tools/write_coresight_core_trial.sh) · [Verificação após boot](../tools/probe_coresight_core_trial.py)

A [restauração](../tools/restore_coresight_core_trial.sh) verifica as imagens anteriores e aceita apenas hashes de partição conhecidos. Se uma gravação interrompida deixar um hash desconhecido, permaneça no TWRP e use o procedimento de recuperação manual com os backups externos verificados. Os arquivos devem ser preparados no TWRP somente após autorização.

The [restore script](../tools/restore_coresight_core_trial.sh) verifies the previous images and accepts only known partition hashes. If an interrupted write leaves an unknown hash, stay in TWRP and use the verified external backups for manual recovery. Stage files in TWRP only after authorization.
