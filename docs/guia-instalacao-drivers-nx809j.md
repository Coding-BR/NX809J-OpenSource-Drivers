# Instalar um driver no NX809J pelo TWRP

Este guia descreve o ensaio de um módulo reconstruído no NX809J com Android 16 e kernel 6.12.23. O exemplo histórico usa `gpio_keys_nubia`. Os scripts desse exemplo têm hashes, caminhos e slot fixos. Cada novo candidato exige sua própria preparação e revisão.

**A gravação pode impedir o boot ou afetar funções do aparelho.** Faça backup fora do telefone, confirme que consegue entrar no TWRP pelos botões e prepare a restauração antes de gravar. Não use uma candidata marcada como parcial ou `REVIEW_REQUIRED` como se estivesse pronta para instalação. Cada gravação precisa de autorização específica.

## 1. Conferir o aparelho e o candidato

No computador com ADB, conecte o telefone por USB. Os comandos abaixo apenas consultam o estado do Android.

~~~bash
adb devices -l
adb shell getprop ro.product.model
adb shell uname -r
adb shell getprop ro.boot.slot_suffix
adb shell getprop sys.boot_completed
adb shell su -c 'getenforce'
adb shell su -c 'cat /proc/modules'
~~~

Confira o modelo, o kernel, o slot e a identidade do módulo com o [painel](../inventory/device-status.md). Consulte o relatório do driver e seu registro de validação. Verifique arquitetura ARM64, `vermagic`, CRCs de importação e exportação, dependências, tipos e testes funcionais. Um CRC coincidente ou um boot bem-sucedido não comprova equivalência completa.

## 2. Assinar e verificar localmente

A assinatura Coding-BR identifica a chave local do projeto. Ela é independente da assinatura AVB e não garante que o kernel ou o bootloader aceite a imagem. Guarde a chave privada fora do repositório e do telefone.

O [utilitário de assinatura](../tools/sign_sensor_candidate.py) trabalha em uma cópia local. Ajuste os caminhos para a chave correspondente, o certificado público e o `sign-file` do kernel usado. A saída deve ser um arquivo novo.

~~~bash
python3 tools/sign_sensor_candidate.py \
  --input /caminho/candidato.ko \
  --output /caminho/candidato-assinado.ko \
  --key /caminho/privado/chave.pem \
  --cert /caminho/certificado-publico.pem \
  --sign-file /caminho/kernel/scripts/sign-file
modinfo -F signer /caminho/candidato-assinado.ko
modinfo -F vermagic /caminho/candidato-assinado.ko
sha256sum /caminho/candidato-assinado.ko
~~~

O utilitário foi usado no fluxo de sensores. Confirme a compatibilidade do formato de assinatura do candidato e use o certificado do ensaio correspondente. Veja o [registro da assinatura](coding-br-signature-and-safe-install.md).

## 3. Preparar a recuperação no TWRP

Entre no TWRP pelo método já validado para o aparelho. Se o Android estiver funcionando, `adb reboot recovery` solicita a reinicialização. Confirme que o ADB está conectado **ao TWRP** antes de continuar.

~~~bash
adb reboot recovery
adb wait-for-device
adb shell getprop ro.twrp.version
adb shell getprop ro.boot.slot_suffix
adb shell getprop ro.boot.snapshot_merge_status
~~~

O exemplo do projeto usa o slot A. Confira os mapeamentos reais e os tamanhos. Pare se o slot, os caminhos, a versão do TWRP ou o estado de atualização não corresponderem ao plano. Não grave com partições ou seus dispositivos dependentes montados.

~~~bash
adb shell 'readlink -f /dev/block/mapper/vendor_dlkm_a'
adb shell 'readlink -f /dev/block/by-name/vbmeta_a'
adb shell 'blockdev --getsize64 /dev/block/mapper/vendor_dlkm_a'
adb shell 'blockdev --getsize64 /dev/block/by-name/vbmeta_a'
adb shell 'sha256sum /dev/block/mapper/vendor_dlkm_a /dev/block/by-name/vbmeta_a'
adb shell 'cat /proc/self/mountinfo'
~~~

Os caminhos acima são os do ensaio histórico. Para outro slot ou mapeamento, pare e revise o procedimento. Verifique também as montagens do processo 1 e os dispositivos dependentes. Confirme espaço livre no computador e no armazenamento usado para recuperação.

Copie o par atual para uma pasta nova no computador. Confira o código de saída de cada comando e compare os hashes com os lidos no TWRP.

~~~bash
(
set -e
mkdir backup-nx809j
adb exec-out 'cat /dev/block/mapper/vendor_dlkm_a' > backup-nx809j/vendor_dlkm.img
adb exec-out 'cat /dev/block/by-name/vbmeta_a' > backup-nx809j/vbmeta.img
sha256sum backup-nx809j/vendor_dlkm.img backup-nx809j/vbmeta.img
wc -c backup-nx809j/vendor_dlkm.img backup-nx809j/vbmeta.img
)
~~~

Use uma pasta nova para não sobrescrever backups. Preserve também os backups de fábrica e o último par funcional. Uma transferência incompleta pode criar um arquivo vazio. Confira tamanho e SHA-256 antes de prosseguir.

## 4. Preparar as imagens de teste

O módulo assinado deve substituir somente o arquivo previsto na árvore de `vendor_dlkm`. Recrie a imagem e a árvore de integridade com os parâmetros do par anterior. Prepare o `vbmeta` correspondente e verifique os dois juntos. Uma chave AVB local pode ser rejeitada pelo bootloader.

O [preparador de gpio_keys_nubia](../tools/prepare_gpio_keys_nubia_trial_image.py) mostra as verificações do exemplo. Ele exige a identidade da base `pm_debug`, os hashes esperados, ferramentas EROFS e AVB e uma chave AVB local. Não é um preparador genérico para qualquer driver.

~~~bash
python3 tools/prepare_gpio_keys_nubia_trial_image.py --help
python3 tools/verify_imem_avb.py --help
~~~

Para reproduzir **somente o exemplo gpio_keys_nubia**, o preparador aceita os caminhos abaixo. Substitua os valores pelos arquivos locais verificados. Os dois hashes esperados devem vir do registro aprovado da base. O diretório de saída precisa ser novo. O preparador confere a base registrada de `pm_debug` e o candidato assinado do exemplo.

~~~bash
python3 tools/prepare_gpio_keys_nubia_trial_image.py \
  --previous-vendor /caminho/backup-nx809j/vendor_dlkm.img \
  --previous-vbmeta /caminho/backup-nx809j/vbmeta.img \
  --expected-vendor-sha256 HASH_DA_BASE_VENDOR_APROVADA \
  --expected-vbmeta-sha256 HASH_DA_BASE_VBMETA_APROVADA \
  --candidate /caminho/gpio_keys_nubia.signed.ko \
  --avb-key /caminho/privado/chave-avb.pem \
  --avbtool /caminho/avbtool.py \
  --erofs-bin /caminho/erofs/bin \
  --output /caminho/preparacao-nova
~~~

A chave AVB deve ser a prevista para o ensaio. O exemplo depende do registro e certificado padrão definidos no script. Não publique chaves privadas.

Para cada ensaio, confira a extração da imagem nova e compare todos os arquivos com a base. Registre os hashes do par anterior e do par de teste. Revise os scripts de escrita e restauração para esses hashes, caminhos, tamanhos e slot. Não reutilize os hashes históricos como se fossem os atuais.

## 5. Ensaio autorizado

O [script de escrita do exemplo](../tools/write_gpio_keys_nubia_trial.sh) verifica o TWRP, o slot, a ausência de montagem, os tamanhos e os hashes antes de escrever. Ele grava o par `vendor_dlkm_a` e `vbmeta_a`, confere a leitura e tenta restaurar o par anterior se uma escrita falhar. O [script de restauração](../tools/restore_gpio_keys_nubia_trial.sh) também exige hashes específicos.

**Os comandos a seguir reproduzem a organização do exemplo histórico.** Só execute após revisar os scripts e confirmar que o aparelho e os quatro arquivos correspondem exatamente às condições deles. Para outro ensaio, use scripts e caminhos próprios, revisados e autorizados. O diretório temporário do TWRP pode desaparecer após reiniciar.

Com `PREP` apontando para a saída verificada do preparador no computador:

~~~bash
PREP=/caminho/da/preparacao-verificada
D=/tmp/nx809j-gpio-keys-98addd71
adb shell "mkdir -p $D"
adb push "$PREP/test/vendor_dlkm.img" "$D/test-vendor_dlkm.img"
adb push "$PREP/test/vbmeta.img" "$D/test-vbmeta.img"
adb push "$PREP/recovery/vendor_dlkm.img" "$D/recovery-vendor_dlkm.img"
adb push "$PREP/recovery/vbmeta.img" "$D/recovery-vbmeta.img"
adb push tools/write_gpio_keys_nubia_trial.sh "$D/write.sh"
adb push tools/restore_gpio_keys_nubia_trial.sh "$D/restore.sh"
adb shell "sha256sum $D/*.img"
~~~

Compare os quatro hashes com o registro aprovado. Após autorização específica e conferência da recuperação acessível, o script de escrita do exemplo é chamado assim.

~~~bash
adb shell "sh $D/write.sh"
~~~

O script não reinicia. Só solicite o boot do Android após a mensagem de hashes verificados e a conferência dos resultados. Se houver erro, permaneça no TWRP e verifique o estado das duas partições. A restauração automática não é garantida em caso de perda de energia ou USB.

## 6. Validar e restaurar se necessário

Após a escrita verificada, reinicie apenas dentro do ensaio autorizado.

~~~bash
adb reboot
adb wait-for-device
adb shell getprop sys.boot_completed
adb shell getprop ro.boot.slot_suffix
adb shell su -c 'getenforce'
~~~

Confira o SHA-256 do módulo instalado, o Build ID em execução, o vínculo com o dispositivo e os logs relevantes. Teste a função física do driver com um procedimento próprio. O [ensaio de gpio_keys_nubia](gpio-keys-nubia-device-trial.md) separa boot, identidade e eventos da chave.

Se o boot ou a função falhar, entre no TWRP. Para o exemplo, quando ambas as partições ainda correspondem ao par de teste, o script de restauração verificado é chamado assim.

~~~bash
adb shell "sh /tmp/nx809j-gpio-keys-98addd71/restore.sh"
~~~

Se o estado estiver misturado, o diretório tiver desaparecido ou uma verificação falhar, o script pode recusar a restauração. Use os backups externos e o plano de recuperação previamente validado. Não reinicie até verificar o par restaurado. Uma falha de conexão pode exigir acesso físico ao TWRP.

Registre hashes, versão carregada, resultados físicos, limitações e eventual restauração no relatório do driver. Atualize o [registro de validação](driver-validation-log.md), o README e o painel após a coleta somente leitura.

## Referências

- [Pipeline do projeto](pipeline.md)
- [Ensaio e evidências de gpio_keys_nubia](gpio-keys-nubia-device-trial.md)
- [Pré-verificação da imagem](../validation/gpio-keys-nubia-image-preflight.json)
- [Resultado da escrita histórica](../validation/gpio-keys-nubia-trial-write.json)
