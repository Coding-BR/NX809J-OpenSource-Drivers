# Ensaio do zte_misc no NX809J / NX809J device trial

**Ensaio posterior concluído / Later trial completed** · [Resultado / Result](zte-misc-device-result.md)

## Português

**Estado na etapa de preparação local.** Os módulos nativos `zte_misc` e `zte_charger_policy` foram assinados localmente com o certificado público [Coding-BR](../certificates/coding-br-zte-misc-protected.pem). A verificação CMS passou. A chave privada permanece fora do repositório. A assinatura é autoassinada e não comprova confiança pelo kernel.

O [relatório de imagens](../validation/zte-misc-protected-image.json) registra os hashes. O par de recuperação corresponde às partições ativas lidas por USB. O par de teste foi produzido duas vezes com resultados idênticos. A comparação confirmou que somente os dois módulos mudaram entre os arquivos extraídos. Os metadados de 319 caminhos foram preservados. A árvore de integridade e a assinatura de `vbmeta` foram verificadas, com a mesma chave AVB, configurações de rollback e 23 descritores inalterados.

O [teste em QEMU](zte-misc-qemu.md) validou o ciclo de vida do provedor em kernel ARM64 virtual. A política de carga passou por compilação e testes de host. Seu funcionamento com hardware ainda não foi validado.

### Condições para um ensaio físico

1. Obter autorização específica para gravar `vendor_dlkm_a` e `vbmeta_a`, reiniciar e restaurar o par anterior se houver falha. A gravação pode impedir o boot.
2. Confirmar acesso ao TWRP, slot ativo, mapeamentos e tamanhos reais. Confirmar que as partições estejam desmontadas e que os hashes de recuperação coincidam com os dados atuais. Interromper se houver divergência ou recuperação indisponível.
3. Somente após essas verificações, realizar a substituição do par no ambiente de recuperação e conferir os dois hashes antes de reiniciar. Em caso de falha de gravação ou divergência, restaurar e conferir o par anterior antes de sair do TWRP.
4. Após o boot, verificar por leitura o estado dos módulos, seus hashes e a versão em `/sys/module/zte_misc/version` e `/sys/module/zte_charger_policy/version`. Consultar os logs de inicialização e o estado de carregamento. A ausência de falha de boot não comprova funcionamento completo.
5. Se houver falha de boot, rejeição de módulo ou regressão, usar o par de recuperação verificado. Não executar mudanças de corrente, temperatura ou estado de carga como parte dessa verificação inicial.

O provedor original tem três dependentes carregados. Não tentar removê-lo com `rmmod` em funcionamento. Os consumidores legados `zlog_test` e `qti_battery_charger` ainda precisam migrar para o contrato de propriedade para proteção integral de duração. O TWRP não foi revalidado nesta etapa.

### Preparação local

Os arquivos de teste e recuperação ficam em `.build/zte-misc-protected-image/` no computador. Imagens e chaves privadas não são publicados. O script abaixo trabalha apenas com arquivos locais e exige a chave AVB correspondente à imagem de referência.

~~~sh
python3 tools/prepare_zte_misc_image.py \
  --previous-vendor /path/to/vendor_dlkm.img --previous-vbmeta /path/to/vbmeta.img \
  --candidate-dir /path/to/signed-modules --avb-key /path/to/avb-private-key \
  --avbtool /path/to/avbtool.py --erofs-bin /path/to/erofs/bin \
  --output /tmp/nx-misc-image-new
~~~

## English

**State at the local preparation stage.** Both native modules have a locally verified CMS signature using the public Coding-BR certificate. The self-signed certificate does not establish kernel trust. The test images were reproduced byte for byte, with only two extracted module files changed. EROFS metadata and AVB verification passed.

The [image report](../validation/zte-misc-protected-image.json) records hashes and limits. A physical trial requires specific authorization to write the two named partitions, reboot and restore the previous pair if needed. First revalidate TWRP access, active slot, mappings, sizes, unmounted targets and recovery hashes. The existing provider has three live holders and must not be removed from the running system.

After a controlled boot, check module identity, versions, logs and charging state read-only. Full hardware behavior and kernel acceptance remain unverified. The preparation script only handles local files.
