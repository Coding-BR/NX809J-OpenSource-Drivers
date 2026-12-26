# Assinatura Coding-BR e gravação do driver de sensores

## Português

### Estado atual

**O driver Coding-BR está instalado e ativo no NX809J.** Após a gravação no
TWRP e reinicialização, o Android concluiu o boot. O módulo
`zte_sensor_sensitivity` está em estado live, com versão de origem
`8D2754D43224F18C8707F94`. O SHA-256 do arquivo no aparelho é
`a8c52856168951892d9a27e088bf8ebd137b1005a185f157d7f569263d868522`.
Esse hash corresponde ao módulo assinado localmente como Coding-BR.

O Lab recebeu eventos do acelerômetro e do giroscópio. Os oito atributos
sysfs estavam nos valores iniciais. A variante isolada do Magisk continua
ausente. SELinux e verity estavam em enforcing. O verified boot estava orange.

A assinatura SHA-256 foi verificada com o [certificado público](../validation/certificates/coding-br-sensor.pem)
`CN=Coding-BR, O=Coding-BR`. A impressão SHA-256 do certificado é
`A0:F7:68:E0:10:9E:51:1C:95:95:C6:C6:70:13:21:61:15:6A:62:63:11:E0:C4:DA:DF:7F:39:4A:36:36:DD:2B`.
O certificado usa a mesma chave privada de projeto da assinatura anterior.
É autoassinado e não estabelece confiança oficial da Nubia ou do Android.
A chave privada permanece somente no computador.

[Resultado após a gravação](../validation/coding-br-deployment.json) ·
[Resumo da preparação](../validation/coding-br-sensor-signature.json)

### Assinar uma cópia local

O utilitário remove a assinatura anterior de uma cópia, preserva o conteúdo
ELF, assina com o certificado fornecido e verifica a assinatura CMS. Ele não
acessa o aparelho e não sobrescreve arquivos existentes.

~~~bash
python3 tools/sign_sensor_candidate.py \
  --input /caminho/modulo.ko \
  --output /caminho/novo-modulo.ko \
  --key /caminho/privado/chave.pem \
  --cert validation/certificates/coding-br-sensor.pem \
  --sign-file /caminho/kernel/scripts/sign-file
modinfo -F signer /caminho/novo-modulo.ko
sha256sum /caminho/novo-modulo.ko
~~~

A chave precisa corresponder ao certificado. A assinatura do módulo e a
chave AVB são independentes. A aceitação pelo kernel depende da política do
aparelho.

### Método usado para gravar

1. **Preparação** · Compilamos o candidato ARM64 para o kernel em uso e
   comparamos os CRCs de importação com o módulo isolado. O teste temporário
   dos oito atributos passou antes da substituição.
2. **Imagem** · Substituímos apenas `lib/modules/zte_sensor_sensitivity.ko`
   na árvore de `vendor_dlkm`. A extração de conferência verificou os demais
   arquivos. Recriamos a árvore de integridade e o `vbmeta` de teste.
3. **Recuperação** · Preservamos o par de imagens anterior no computador.
   Entramos no TWRP por USB e conferimos o slot A, os tamanhos, o acesso de
   escrita e os hashes das imagens e backups.
4. **Gravação** · Gravamos `vendor_dlkm_a` e `vbmeta_a` no TWRP, com verificação
   de hash após cada escrita e restauração do par anterior em caso de erro
   durante a gravação. Conferimos os hashes antes de reiniciar.
5. **Validação** · Após o boot, conferimos a versão carregada, o hash do
   módulo assinado, os atributos sysfs e os eventos dos sensores.

Os demais 304 módulos mantiveram o conteúdo original na comparação anterior
à nova assinatura. O `vbmeta` usa uma chave local de teste e a árvore de
`vendor_dlkm` não contém FEC. As duas partições permanecem experimentais.

### Recuperação e limites

Mantenha o computador e os backups disponíveis. Se uma nova tentativa falhar,
entre no TWRP, restaure o par de imagens correspondente ao estado desejado e
confira os SHA-256 antes de reiniciar. Os backups originais de fábrica e o
par de teste anterior foram preservados no computador. Confira slot, tamanhos,
acesso de escrita e ausência de atualização ou snapshot pendente antes de
qualquer gravação. Uma chave AVB local pode ser rejeitada pelo bootloader e
uma falha de boot pode exigir acesso físico ao modo de recuperação.

## English

The Coding-BR driver is installed and live after reboot. The active module
hash matches the locally verified signature. Both sensors delivered events.
The public certificate is self-signed and provides no OEM trust.

The procedure used TWRP to verify the active slot, partition sizes, writable
devices and backup hashes. Only the sensor module changed inside the
`vendor_dlkm` filesystem. The hashtree and test `vbmeta` were rebuilt, written
and checked before reboot. The AVB root key is local and the test hashtree
has no FEC. Keep both matching partition backups available for recovery.
A failed boot may require physical access to TWRP.
