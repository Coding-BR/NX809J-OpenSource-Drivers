# zte_imem_info · Auditoria do substituto / Replacement audit

> Resultado posterior / Later result · [IMEM instalado e validado](imem-deployment-result.md).

[Resultados da auditoria / Audit results](../validation/imem-candidate-audit.json) · [Fonte / Source](../drivers/zte_imem_info/) · [Certificado público / Public certificate](../validation/certificates/coding-br-imem.pem)

## Português

O substituto completo foi compilado para ARM64 e assinado localmente como **Coding-BR**. O certificado é próprio deste candidato IMEM e tem uma impressão digital diferente da usada no sensor. A assinatura foi verificada com OpenSSL. O candidato completo ainda não foi instalado ou executado no aparelho.

A análise do módulo original, SHA-256 `6a0fff182e40e9676a321e6c55796ed94d382faf3ec1e1999a53e5076ffd3e65`, confirmou a leitura dos nós de placa e DDR, as quatro interfaces em /proc e a exportação de `request_board_id`. O CRC da exportação no original e no candidato é `0x7851be11`. O candidato libera referências de nós e mapeamentos após cada leitura. A inicialização agora retorna erro se uma interface não puder ser criada e desfaz as entradas já criadas. O original retorna sucesso mesmo nesses caminhos de falha.

Os testes locais passaram, incluindo falhas simuladas de criação e limpeza. O módulo ARM64 foi compilado com a árvore local e CRCs extraídos dos módulos do aparelho. Os tipos de exportação na tabela de diagnóstico são valores provisórios. Essa compilação não substitui uma validação com a árvore e os símbolos oficiais completos do kernel.

O original está ativo e exporta o mesmo símbolo. A coexistência do substituto completo geraria conflito de símbolo e de caminhos /proc. O binário original não contém `cleanup_module`, portanto não se deve tentar removê-lo a quente. A [variante isolada](imem.md) continua sendo a opção já validada em paralelo.

### Próxima validação

A [imagem de teste e o par de recuperação](imem-image-preflight.md) já foram preparados offline. A gravação permanece pendente de autorização específica.

1. Preservar e verificar backups das partições afetadas, o slot ativo e o caminho de recuperação pelo TWRP.
2. Preparar uma imagem de teste offline que troque somente o módulo alvo. Conferir dependências, assinatura, CRCs, integridade da imagem e cadeia AVB antes de qualquer gravação.
3. Com autorização específica para instalar, testar a imagem em ambiente recuperável. Conferir boot, módulo ativo, hash do arquivo, leitura das quatro interfaces, exportação e erros do kernel.
4. Restaurar a imagem original se houver falha. A assinatura local não estabelece confiança OEM nem comprova compatibilidade integral.

## English

The full replacement was compiled for ARM64 and signed locally as **Coding-BR**. Its IMEM certificate has a different fingerprint from the sensor certificate. OpenSSL verified the signature. The full candidate has not been installed or run on the phone.

Static comparison with the original confirmed board and DDR node reads, four proc interfaces and the `request_board_id` export. The export CRC matches at `0x7851be11`. The candidate releases node references and mappings after each read. Initialization now reports failure and rolls back created entries when proc creation fails. The original returns success on these failure paths.

Host tests passed, including simulated creation failures and cleanup. The ARM64 diagnostic build used the local kernel tree and CRCs extracted from device modules. Export types in the diagnostic symbol table are placeholders. Full manufacturer kernel build metadata remains unavailable.

The active original exports the same symbol and owns the proc paths. The original binary has no `cleanup_module`, so hot removal is unsuitable. The [isolated probe](imem.md) remains the version validated in parallel.

Before installation, verify partition backups and TWRP recovery, prepare and inspect a replacement image and its AVB chain, then obtain specific installation authorization. After boot, check the module, file hash, proc readings and kernel logs. Restore the original image if needed. A local signature establishes project identity only.
