# IMEM · Imagem de teste e recuperação / Test image and recovery

> Resultado posterior / Later result · [IMEM instalado e validado](imem-deployment-result.md).

[Resultados e hashes / Results and hashes](../validation/imem-image-preflight.json) · [Auditoria do driver / Driver audit](imem-full-candidate.md)

## Português

A imagem de teste foi preparada offline para o NX809J no slot A. Nenhuma partição foi gravada nesta etapa. Os arquivos ficam na pasta local `.build/imem-image/`, fora do GitHub.

| Pasta local | Conteúdo |
|---|---|
| `test/` | `vendor_dlkm.img` com o IMEM Coding-BR e `vbmeta.img` correspondente |
| `recovery/` | Par anterior de imagens, com o sensor Coding-BR já instalado |
| `check/` | Extração de conferência do sistema de arquivos de teste |

O par de recuperação teve seus hashes comparados diretamente com as partições ativas via ADB. O teste altera somente `lib/modules/zte_imem_info.ko`. As 319 entradas mantêm modo, proprietário, grupo e atributos estendidos, incluindo os rótulos de segurança. O sensor Coding-BR foi preservado. A assinatura do módulo foi verificada localmente.

O hashtree foi verificado. O `vbmeta` mantém a chave local anterior, flags zero, índices de rollback e os outros 23 descritores. A árvore não contém FEC. O certificado do módulo IMEM é diferente do certificado do sensor. A chave AVB local não é uma chave OEM.

### Antes de qualquer gravação

1. Confirmar autorização específica para alterar `vendor_dlkm_a` e `vbmeta_a` e reiniciar.
2. Confirmar acesso atual ao TWRP por USB, root, slot A, ausência de atualização/snapshot pendente e disponibilidade dos dois dispositivos de bloco. A sessão anterior do TWRP não foi repetida nesta etapa.
3. Conferir no TWRP o mapeamento real de `vendor_dlkm_a` e `vbmeta_a`, tamanhos de 27.422.720 e 65.536 bytes, acesso de escrita e hashes atuais. Manter os dois arquivos de `recovery/` no computador e verificar os hashes antes de qualquer alteração.
4. Somente após essas verificações, usar o mapeamento confirmado para gravar o par de teste. Conferir o hash de cada partição antes de reiniciar. Se uma escrita falhar, restaurar o par anterior ainda no TWRP e verificar os dois hashes.
5. Se o Android iniciar, conferir boot, hash do módulo, estado live, assinatura Coding-BR, Build ID `0c047fb15ed2185735d3ae5ab1ad80d242952478`, leituras de placa e DDR e logs do kernel. Se falhar, voltar ao TWRP e restaurar o par de `recovery/` com verificação dos hashes antes do boot.

O original não tem rotina de descarregamento. Não tentar removê-lo ao vivo. A preparação não garante que o bootloader aceite a imagem nem que o driver funcione. Os arquivos de firmware e as chaves privadas permanecem fora do repositório.

## English

The test image was prepared offline for slot A. No device partition was written. Local files are in `.build/imem-image/`, excluded from Git. The `test/` pair contains the new IMEM module and matching vbmeta. The `recovery/` pair matches the currently active partitions by SHA-256 and preserves the signed sensor.

Only the IMEM module changed. All 319 paths retain mode, ownership and extended attributes. The hashtree and signed vbmeta were verified. The same local AVB key, rollback settings, zero flags and 23 other descriptors were retained. The hashtree has no FEC.

Before writing, obtain specific authorization, confirm current TWRP access and the actual slot, block mappings, sizes, writable state and absence of pending snapshots. Check both recovery hashes. Write only the confirmed pair and verify both partition hashes before reboot. If writing or boot fails, restore both recovery images in TWRP and verify their hashes. After a successful boot, check module identity, Build ID, board and DDR readings and kernel logs. The prior TWRP session was not repeated during this preparation. OEM trust and successful boot remain unverified.
