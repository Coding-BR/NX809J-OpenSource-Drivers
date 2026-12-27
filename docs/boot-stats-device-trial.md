# boot_stats physical trial preparation

[Português](#português) · [English](#english)

## Português

**Imagens locais preparadas. Nenhuma partição foi gravada nesta etapa.** O original continua ativo no aparelho. A validação em hardware depende de autorização específica para gravar `vendor_dlkm_a` e `vbmeta_a`, reiniciar e restaurar o par anterior se houver falha. Uma gravação incorreta pode impedir o boot e exigir recuperação pelo TWRP.

O [pré-teste somente leitura](../validation/boot-stats-preflight.json) confirmou NX809J, slot A, boot concluído, SELinux enforcing, módulo original ativo e hashes das duas partições iguais ao par de recuperação. O TWRP ainda precisa ser revalidado nesta tentativa.

### Imagens

Os arquivos estão no computador em `.build/boot-stats-trial-images/`. O [relatório](../validation/boot-stats-trial-images.json) contém os hashes completos.

| Par | SHA-256 |
|---|---|
| Teste vendor_dlkm | `162cd2449761fb1efb0df1c748bb1d15c918b2ea128bee6fb45e754e0c8f556b` |
| Teste vbmeta | `2471b65e02b0b111f9c659675580ae830eb95f22e821d7ad3e4524544ae2be9b` |
| Recuperação vendor_dlkm | `c7bc6b853725231bdf4b91b1fc1a5b4f7a0a779600bf16b125230d313ad625b8` |
| Recuperação vbmeta | `8780c763f9b81ecf44f1ffee0d24e7a851d7f92cb15fd40492d7c7df65e07103` |

Duas construções produziram os quatro arquivos idênticos. A extração confirmou somente a troca de `boot_stats.ko`, com os metadados EROFS preservados em 319 caminhos. A assinatura CMS, a árvore de integridade e a assinatura de vbmeta passaram na verificação local. A chave AVB, os parâmetros de rollback e os outros 23 descritores permaneceram iguais. A aceitação da assinatura do módulo pelo kernel continua desconhecida.

### Ordem do ensaio autorizado

1. Confirmar novamente o slot, os hashes atuais, os tamanhos e a disponibilidade do par de recuperação.
2. Com autorização, entrar no TWRP e verificar acesso, mapeamentos e ausência de montagens nos alvos. Parar se houver divergência.
3. Gravar o par de teste somente no ambiente de recuperação, conferir os dois hashes e reiniciar. Se a gravação falhar, restaurar e conferir o par anterior antes de sair do TWRP.
4. Após o boot, verificar identidade e versão do módulo, hashes, SELinux e erros do kernel. Se o boot falhar, usar o TWRP para restaurar o par anterior e conferir os hashes.
5. A leitura dos contadores no boot e a ausência de erros são verificações iniciais. A precisão dos KPIs exige evidência adicional.

Pré-teste somente leitura

~~~sh
python3 tools/probe_boot_stats_trial.py --adb /caminho/para/adb
~~~

Verificação após um eventual ensaio autorizado

~~~sh
python3 tools/probe_boot_stats_trial.py --adb /caminho/para/adb --mode trial
~~~

O [preparador de imagens](../tools/prepare_boot_stats_image.py) exige as imagens anteriores, o candidato assinado, a chave AVB local correspondente e as ferramentas AVB/EROFS. Ele trabalha apenas no computador. A chave privada não é publicada.

## English

The local test and recovery image pairs are prepared and independently reproduced byte for byte. No device partitions were written. The read-only preflight confirmed the active slot A images match the recovery pair and the stock module is live. The [image report](../validation/boot-stats-trial-images.json) records the hashes.

Only `boot_stats.ko` changed in the extracted filesystem. EROFS metadata, the AVB key and rollback settings were preserved. The hashtree and signatures passed local verification. Kernel acceptance and physical behavior remain unverified.

A physical trial requires specific authorization to write `vendor_dlkm_a` and `vbmeta_a`, reboot and restore the previous pair if needed. Revalidate TWRP access, mappings, sizes, unmounted targets and current hashes before writing. A failed write can prevent boot. Use the read-only probe above before and after the trial.
