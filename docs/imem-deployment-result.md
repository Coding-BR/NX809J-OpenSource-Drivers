# IMEM Coding-BR · Resultado no NX809J / Device result

[Evidências / Evidence](../validation/imem-deployment.json) · [Preparação / Preflight](imem-image-preflight.md) · [Painel / Dashboard](../inventory/device-status.md)

## Português

O substituto completo `zte_imem_info` foi gravado pelo TWRP no slot A. O Android concluiu a inicialização e o módulo está em estado `live`. O arquivo ativo corresponde ao módulo assinado **Coding-BR**, cuja assinatura foi verificada com o [certificado IMEM](../validation/certificates/coding-br-imem.pem). O Build ID em execução corresponde ao candidato.

| Verificação | Resultado |
|---|---|
| Placa em /proc | 3 |
| DDR em /proc | SAMSUNG-NA-NA-16GB-LPDDR5 |
| Quatro interfaces e variante isolada | Leituras iguais |
| `request_board_id` | Símbolo exportado pelo módulo |
| Sensor Coding-BR | Hash preservado |
| SELinux e verity | Enforcing |
| Verified Boot | Orange |

O teste confirma a carga e as leituras observadas neste aparelho. Não comprova equivalência funcional integral nem confiança OEM.

### Método empregado

1. No Android, conferimos modelo, slot, ausência de atualização pendente e hashes das partições.
2. Reiniciamos no TWRP e conferimos root, slot, mapeamentos, tamanhos, acesso de escrita e ausência de montagem das partições alvo.
3. Copiamos as imagens de teste e recuperação para a memória temporária do TWRP. Conferimos os hashes antes de escrever.
4. Gravamos `vendor_dlkm_a` e `vbmeta_a`, verificando cada partição e o par final. O procedimento tinha restauração do par anterior em caso de falha de escrita ou verificação.
5. Após reiniciar, conferimos o boot, os hashes das partições e do módulo, a assinatura, o Build ID em execução e as leituras de placa e DDR.

O par anterior permanece no computador em `.build/imem-image/recovery/`. Os arquivos de imagem e as chaves privadas ficam fora do GitHub. Para uma eventual recuperação, confirme novamente o slot e os mapeamentos no TWRP antes de restaurar o par correspondente.

## English

The full `zte_imem_info` replacement was installed through TWRP on slot A. Android completed boot and the module is live. The active file matches the Coding-BR signed candidate, its signature was verified with the public IMEM certificate, and the live Build ID matches.

The board and DDR readings match across the four proc interfaces and the isolated probe. The exported symbol is present. The signed sensor file is unchanged. SELinux and verity are enforcing, and Verified Boot reports orange.

The TWRP procedure checked the slot, block mappings, sizes, writable state, mount state and recovery hashes before writing the two partitions. Both partition hashes were checked before reboot. The write procedure included rollback on a failed write or verification. The previous image pair remains on the computer in `.build/imem-image/recovery/`.

This verifies loading and observed readings on this device. Complete functional equivalence and OEM trust remain unproven.
