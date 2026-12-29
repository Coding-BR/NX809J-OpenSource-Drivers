# zlog_exception · Candidato Coding-BR / Coding-BR candidate

**Revisão atual offline / Current offline review.** Os [28 CRCs originais e o CRC adicional de limpeza](zlog-exception-source-abi.md) foram gerados das fontes do kernel. A revisão segue parcial e não foi instalada. / This revision remains partial and was not installed.

> **Atualização / Update:** O substituto está ativo após instalação pelo TWRP e passou pelo teste de escrita. As notas abaixo registram a etapa anterior. / The replacement is live after TWRP installation and passed the write test. Notes below record the earlier stage. [Resultado / Result](zlog-exception-deployment.md).

[Auditoria / Audit evidence](../validation/zlog-exception-audit.json) · [Fonte / Source](../drivers/zlog_exception/) · [Certificado / Certificate](../validation/certificates/coding-br-zlog-exception.pem)

## Português

O candidato foi compilado para ARM64 e assinado localmente como **Coding-BR**. A assinatura PKCS#7 foi verificada com o certificado público. O certificado é próprio deste driver e não estabelece confiança OEM. O módulo original continua ativo no NX809J. O candidato ainda não foi instalado.

A análise do binário confirmou a fila de mensagens, as operações de leitura, escrita e poll, o ioctl que retorna zero e o símbolo exportado `zlog_write_internal`. O CRC da exportação coincide com o original em `0xa6ebd9da`. Os 28 CRCs de importação compartilhados coincidem. O candidato acrescenta `misc_deregister` para liberar o dispositivo na saída.

A inicialização agora prepara a fila e as travas antes de publicar o dispositivo. A limpeza libera a fila e o nome alocado. O limite da fila é conferido sob a trava e o tamanho é validado antes da alocação. A leitura reavalia a fila após acordar.

Os testes locais passaram com AddressSanitizer e UndefinedBehaviorSanitizer. A compilação ARM64 usou uma tabela diagnóstica de CRCs extraídos de módulos do aparelho. Os tipos de exportação dessa tabela são provisórios. A equivalência completa da ABI e o funcionamento no kernel continuam sem teste.

[Preparação offline e testes adicionais](zlog-exception-image-preflight.md). A equivalência integral permanece sem comprovação.

### Próximo teste

Há 15 entradas do inventário que citam `zlog_exception` nas dependências. O original e o candidato usam o mesmo símbolo e o mesmo nome de dispositivo. A substituição integral exige planejar a imagem de teste e a recuperação. Não carregar ambos com a mesma identidade. Uma variante isolada pode ser estudada com nomes e exportação distintos, mantendo o original ativo. Qualquer instalação exige autorização específica.

## English

The ARM64 candidate is signed locally as **Coding-BR**. Its PKCS#7 signature was verified with the public certificate. The certificate is specific to this driver and provides no OEM trust. The original remains live on the NX809J. The candidate has not been installed.

Binary analysis confirmed the message queue, read, write, poll, zero-returning ioctl and the `zlog_write_internal` export. The export CRC matches at `0xa6ebd9da`. All 28 shared import CRCs match. The candidate adds `misc_deregister` for cleanup.

Initialization now prepares the queue and locks before publishing the device. Cleanup frees the queue and allocated name. Queue capacity is checked under the lock and sizes are checked before allocation. Reads recheck the queue after waking.

Host tests passed with AddressSanitizer and UndefinedBehaviorSanitizer. The ARM64 diagnostic build used CRCs extracted from device modules, with provisional export types. Full ABI and runtime compatibility remain unverified. Fifteen inventory entries reference this module. The original and candidate share an export and device name, so a full replacement needs a recovery plan and specific installation authorization.
