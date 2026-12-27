# msm_show_epoch · Ensaio físico

[Português](#português) · [English](#english)

## Português

**Imagens locais prontas. Nenhuma partição foi gravada nesta etapa.** O original continua ativo no NX809J. O candidato é permanente depois de registrar os callbacks.

O [pré-teste somente leitura](../validation/msm-show-epoch-preflight.json) confirmou slot A, boot concluído, SELinux enforcing e hashes iguais ao par de recuperação. O TWRP ainda precisa ser revalidado antes de qualquer gravação.

### Imagens e recuperação

As imagens ficam em `.build/msm-show-epoch-trial-images/`. O [relatório](../validation/msm-show-epoch-trial-images.json) registra os hashes completos.

| Par | SHA-256 |
|---|---|
| Teste vendor_dlkm | `74daf9089d6e9977f29b1e92573a6099240d4d8ecb91d46560fabfa8e5125315` |
| Teste vbmeta | `1730e24086407948602d3d895b4e99bdcb141ee53d5a676a9df02fbcec6c022d` |
| Recuperação vendor_dlkm | `162cd2449761fb1efb0df1c748bb1d15c918b2ea128bee6fb45e754e0c8f556b` |
| Recuperação vbmeta | `2471b65e02b0b111f9c659675580ae830eb95f22e821d7ad3e4524544ae2be9b` |

Duas construções produziram os quatro arquivos idênticos. Apenas `msm_show_epoch.ko` mudou na extração. Os metadados EROFS foram preservados em 319 caminhos. A árvore de integridade e a assinatura de vbmeta passaram na verificação local. A chave AVB, os parâmetros de rollback e os outros 23 descritores permaneceram iguais.

O [preparador](../tools/prepare_msm_show_epoch_image.py) trabalha somente no computador e exige a chave AVB local correspondente. A [reconstrução](msm-show-epoch-reconstruction.md) descreve a assinatura e os limites do candidato.

### Ordem de um ensaio autorizado

1. Obter autorização específica para gravar `vendor_dlkm_a` e `vbmeta_a`, reiniciar e restaurar o par anterior se necessário. Uma falha pode impedir o boot.
2. Revalidar slot, hashes, tamanhos, acesso ao TWRP, mapeamentos e ausência de montagens dos alvos. Confirmar o par de recuperação antes de gravar.
3. No TWRP, gravar o par de teste e conferir os hashes. Se houver falha, restaurar e conferir o par anterior antes de sair da recuperação.
4. Após o boot, conferir identidade e logs. Como os callbacks são permanentes, qualquer reversão exige restaurar o par anterior pelo TWRP e reiniciar.
5. A ausência de erros não comprova os dois hooks. Observar mensagens de suspensão e retomada em condições normais quando disponíveis. Uma falha no segundo registro pode deixar apenas o primeiro hook ativo.

Verificação somente leitura após eventual ensaio

~~~sh
python3 tools/probe_msm_show_epoch_trial.py --adb /caminho/para/adb --mode trial
~~~

## English

The local test and recovery images were prepared and independently reproduced byte for byte. No device partitions were written. The read-only preflight confirmed the active slot A pair matches the recovery images. The original module remains live.

Only the target module changed in the extracted filesystem. EROFS metadata, AVB key, rollback settings and the other 23 descriptors were preserved. The hashtree and signatures passed local verification.

A physical trial requires specific authorization to write `vendor_dlkm_a` and `vbmeta_a`, reboot and restore the previous pair if needed. Revalidate TWRP, target mappings, sizes, mount state and hashes before writing. A failed write can prevent boot. The module is permanent, so rollback requires recovery and reboot. Boot identity alone cannot establish that both hooks registered successfully. Observe suspend/resume messages when available.
