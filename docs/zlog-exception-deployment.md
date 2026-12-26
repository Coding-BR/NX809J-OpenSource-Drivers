# zlog_exception no NX809J / zlog_exception on the NX809J

[Registro de validação / Validation record](../validation/zlog-exception-deployment.json) · [Fonte / Source](../drivers/zlog_exception/) · [Certificado / Certificate](../validation/certificates/coding-br-zlog-exception.pem)

## Português

Em 26 de dezembro de 2026, o substituto assinado Coding-BR foi instalado no slot A do NX809J. O Android concluiu a inicialização e o módulo aparece como `live`. O Build ID em execução coincide com o do candidato. A assinatura PKCS#7 do arquivo foi verificada com o certificado público do projeto. Esse certificado identifica a chave local Coding-BR e não estabelece confiança OEM.

### Evidências

- SHA-256 do módulo `f605df5c2aea3e4a17fdbf75809481eed91c0134c3810521a0631da7690314dc`
- Build ID `b9e631400e4029bb4befe4411b7cf651413e1130`
- SHA-256 do certificado `1ab388302810e14a0f7551bd0d7af18399311ec5ad5ce7e8d42b77bec20d96de`
- A exportação `zlog_write_internal` aparece associada ao módulo. O módulo `zlog_common` consta entre seus dependentes ativos.
- Uma mensagem identificada de teste foi escrita em `/dev/zlog_exception` com sucesso. A leitura da fila compartilhada não foi testada para preservar os registros de outros consumidores.
- SELinux e verity estavam em modo enforcing. O estado de inicialização verificada observado foi `orange`.

### Método de instalação

Antes da gravação, foram conferidos o modelo, o slot, a conclusão do boot, os tamanhos e os hashes das imagens e dos backups. No TWRP, os mapeamentos e a disponibilidade de escrita foram conferidos novamente. Foram gravadas somente as partições autorizadas `vendor_dlkm_a` e `vbmeta_a`, com verificação de hash após cada gravação. As imagens anteriores foram preservadas localmente para recuperação. O aparelho reiniciou normalmente. Imagens, módulos proprietários e chaves privadas não são publicados neste repositório.

O teste confirma o carregamento, a identidade e a escrita examinada. A equivalência integral de ABI e de comportamento, incluindo todos os consumidores e operações da fila, continua sem comprovação. Os [testes anteriores](zlog-exception-image-preflight.md) complementam esta evidência.

## English

On December 26, 2026, the Coding-BR signed replacement was installed on slot A. Android completed boot and the module was live. Its runtime Build ID matched the candidate. The file's PKCS#7 signature was verified using the project's public certificate. This identifies the local Coding-BR key and establishes no OEM trust.

The module hash, Build ID and certificate fingerprint are listed above and in the validation record. The `zlog_write_internal` export was associated with the module, and `zlog_common` appeared among its live holders. One labeled write to `/dev/zlog_exception` succeeded. Shared queue reads were left untested to preserve other consumers' logs. SELinux and verity were enforcing, and verified boot reported `orange`.

The device, slot, boot state, image sizes and backup hashes were checked before installation. TWRP mappings and write availability were checked again. Only the authorized `vendor_dlkm_a` and `vbmeta_a` partitions were written, with hashes verified afterward. Previous images were retained locally for recovery. The device rebooted successfully. Images, proprietary modules and private keys are excluded from this repository.

Loading, identity and the tested write are confirmed. Full ABI and behavioral equivalence across all consumers and queue operations remains unproven.
